"""API: liga os cálculos à interface React."""
import tempfile
import uuid
from pathlib import Path

from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .geometria import GeometriaTumor
from .imagem import Tomografia, ContornoTumor
from .paciente import Paciente, ParametrosTumor, Protocolo
from .radiobiologia import ModeloLQ, Crescimento, Convencional, Flash
from .efeitos import ControleTumor, TecidoSadio, DesgasteSistemico
from .probabilidade import ntcp_do_esquema
from .relatorio import Relatorio

app = FastAPI(title="Protótipo FLASH vs convencional")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"],
                   allow_methods=["*"], allow_headers=["*"])

TOMOGRAFIAS: dict[str, Tomografia] = {}


class Fatia(BaseModel):
    z: float
    pontos: list[list[float]]


class PedidoAnalise(BaseModel):
    paciente: Paciente
    fatias: list[Fatia] = []
    diametros_cm: list[float] | None = None
    profundidade_cm: float = 5.0
    fracao_orgao: float | None = None
    d_conv: float = 2.0
    n_conv: int | None = None
    n_flash: int | None = None
    fmf: float = 1.25


class PedidoLimiar(BaseModel):
    hu_min: float | None = None
    hu_max: float | None = None
    direcao: list[float] = [0, 1, 0]


@app.get("/saude")
def saude():
    return {"ok": True}


@app.get("/tumores")
def tumores():
    return ParametrosTumor.tipos_disponiveis()


@app.post("/tomografia")
async def enviar_tomografia(arquivos: list[UploadFile]):
    with tempfile.TemporaryDirectory() as pasta:
        caminhos = []
        for i, arquivo in enumerate(arquivos):
            caminho = Path(pasta) / f"{i}.dcm"
            caminho.write_bytes(await arquivo.read())
            caminhos.append(caminho)
        try:
            tomo = Tomografia.do_dicom(caminhos)
        except Exception as erro:
            raise HTTPException(400, f"Não consegui ler o DICOM: {erro}")
    identificador = uuid.uuid4().hex
    TOMOGRAFIAS[identificador] = tomo
    return {"id": identificador, "n_fatias": tomo.n_fatias,
            "espacamento_cm": tomo.espacamento_xyz()}


@app.post("/tomografia/{identificador}/limiar")
def contorno_por_limiar(identificador: str, pedido: PedidoLimiar):
    tomo = TOMOGRAFIAS.get(identificador)
    if tomo is None:
        raise HTTPException(404, "Tomografia não encontrada")
    contorno = ContornoTumor(tomo)
    if pedido.hu_min is None or pedido.hu_max is None:
        hu_min, hu_max = contorno.marcar_automatico()
    else:
        hu_min, hu_max = pedido.hu_min, pedido.hu_max
        contorno.marcar_por_limiar(hu_min, hu_max)
    z, contornos = contorno.fatias()
    if not contornos:
        raise HTTPException(422, "Nenhum pixel nessa faixa de HU")
    centro = GeometriaTumor.centroide(contornos, z)
    profundidade = GeometriaTumor.profundidade(
        centro, pedido.direcao, tomo.hu_xyz(), tomo.espacamento_xyz())
    return {"fatias": [{"z": zk, "pontos": c.tolist()} for zk, c in zip(z, contornos)],
            "profundidade_cm": profundidade, "hu_min": hu_min, "hu_max": hu_max}


@app.post("/analise")
def analisar(pedido: PedidoAnalise):
    geometria = calcular_geometria(pedido)
    volume = geometria["volume_cm3"]
    paciente = pedido.paciente
    p = ParametrosTumor.do_csv(paciente.tipo_tumor)
    prot = Protocolo.do_csv(paciente.tipo_tumor)
    orgao = paciente.orgao_vizinho or prot.orgao_vizinho
    n_conv = pedido.n_conv or prot.n_conv
    n_flash = pedido.n_flash or prot.n_flash
    fracao = pedido.fracao_orgao if pedido.fracao_orgao is not None else prot.fracao_orgao
    sangue_ml = paciente.volume_sangue_ml()

    lq, cresc = ModeloLQ(p.alfa, p.alfa_beta), Crescimento(p)
    tecido = TecidoSadio.do_csv(orgao)
    tumor = ControleTumor(volume, p.densidade_celulas)

    conv = Convencional(pedido.d_conv, n_conv, lq, cresc)
    d_flash = Flash.dose_equivalente(lq.bed(conv.d, conv.n), n_flash, p.alfa_beta)
    flash = Flash(d_flash, n_flash, lq, cresc, fmf=pedido.fmf)
    bed_sadio_conv = ModeloLQ(0.1, 3).bed(fracao * conv.d, conv.n)

    return {
        "geometria": geometria,
        "parametros": p,
        "protocolo": {"orgao_vizinho": orgao, "n_conv": n_conv, "n_flash": n_flash,
                      "fracao_orgao": fracao, "fmf": pedido.fmf, "fonte": prot.fonte},
        "volume_sangue_ml": sangue_ml,
        "convencional": resumo(conv, tumor, tecido, fracao, 1.0, sangue_ml),
        "flash": resumo(flash, tumor, tecido, fracao, pedido.fmf, sangue_ml),
        "dose_extra_convencional": cresc.dose_extra_necessaria(conv.duracao_dias()),
        "fmf_minimo": Flash.fmf_minimo(bed_sadio_conv, flash.n, fracao * flash.d),
        "fracao_dose_no_tumor": TecidoSadio.dose_profundidade(geometria["profundidade_cm"]),
        "graficos": {
            "tcp_ntcp": Relatorio.tcp_ntcp_por_dose(
                p, volume, orgao, fracao, pedido.fmf, n_flash),
            "celulas_conv": Relatorio.celulas_por_dia(p, volume, conv),
            "celulas_flash": Relatorio.celulas_por_dia(p, volume, flash),
        },
        "efeitos_colaterais": Relatorio.efeitos_colaterais(paciente.tipo_tumor),
        "aviso": Relatorio.AVISO,
    }


def calcular_geometria(pedido: PedidoAnalise) -> dict:
    resultado = {"profundidade_cm": pedido.profundidade_cm}
    if pedido.diametros_cm:
        resultado["volume_elipsoide"] = GeometriaTumor.volume_elipsoide(*pedido.diametros_cm)
    if len(pedido.fatias) >= 2:
        z = [f.z for f in pedido.fatias]
        contornos = [f.pontos for f in pedido.fatias]
        areas = [GeometriaTumor.area_green(c) for c in contornos]
        resultado["areas"] = areas
        resultado["volume_riemann"] = GeometriaTumor.volume_riemann(areas, z[1] - z[0])
        resultado["volume_simpson"] = GeometriaTumor.volume_simpson(z, areas)
        resultado["centroide"] = GeometriaTumor.centroide(contornos, z).tolist()
        resultado["volume_cm3"] = resultado["volume_simpson"]
    elif pedido.diametros_cm:
        resultado["volume_cm3"] = resultado["volume_elipsoide"]
    else:
        raise HTTPException(422, "Mande o contorno das fatias ou os 3 diâmetros do laudo")
    return resultado


def resumo(esquema, tumor, tecido, fracao_orgao, fmf, sangue_ml) -> dict:
    return {
        "dose_por_sessao": esquema.d,
        "sessoes": esquema.n,
        "dose_total": esquema.dose_total(),
        "duracao_dias": esquema.duracao_dias(),
        "dose_perdida": esquema.dose_perdida(),
        "bed_efetiva": esquema.bed_efetiva(),
        "tcp_planejado": tumor.tcp_planejado(esquema),
        "tcp": tumor.tcp(esquema),
        "ntcp": ntcp_do_esquema(tecido, esquema, fracao_orgao, fmf),
        "sangue_irradiado": DesgasteSistemico.fracao_sangue(
            1000 / 60, esquema.tempo_feixe_s(), esquema.n, sangue_ml),
    }
