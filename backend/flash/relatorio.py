"""Relatório: efeitos colaterais e séries para os gráficos."""
import csv
import math

import numpy as np

from .paciente import PASTA_DADOS, ParametrosTumor
from .radiobiologia import ModeloLQ, Crescimento, Convencional, Flash
from .efeitos import ControleTumor, TecidoSadio
from .probabilidade import ntcp_do_esquema

REGIAO_DO_TUMOR = {"cabeca_pescoco": "cabeca_pescoco", "pulmao": "torax", "bexiga": "pelve"}


class Relatorio:
    AVISO = ("Protótipo acadêmico. Os resultados são estimativas dos alunos a partir "
             "dos estudos disponíveis e não servem para decisão clínica.")

    @staticmethod
    def efeitos_colaterais(tipo_tumor: str, caminho=None) -> list[dict]:
        caminho = caminho or PASTA_DADOS / "efeitos_colaterais.csv"
        regiao = REGIAO_DO_TUMOR.get(tipo_tumor, tipo_tumor)
        with open(caminho, encoding="utf-8") as arquivo:
            return [linha for linha in csv.DictReader(arquivo)
                    if linha["regiao"] in (regiao, "todas")]

    @staticmethod
    def tcp_ntcp_por_dose(p: ParametrosTumor, volume_cm3: float, orgao: str,
                          fracao_orgao: float, fmf: float, n_flash: int = 5) -> list[dict]:
        lq, cresc = ModeloLQ(p.alfa, p.alfa_beta), Crescimento(p)
        tumor, tecido = ControleTumor(volume_cm3, p.densidade_celulas), TecidoSadio.do_csv(orgao)
        pontos = []
        for dose_total in range(40, 92, 2):
            conv = Convencional(2, dose_total // 2, lq, cresc)
            d_flash = Flash.dose_equivalente(lq.bed(2, conv.n), n_flash, p.alfa_beta)
            flash = Flash(d_flash, n_flash, lq, cresc, fmf=fmf)
            pontos.append({
                "dose": dose_total,
                "dose_flash": round(flash.dose_total(), 1),
                "tcp_conv": tumor.tcp(conv),
                "tcp_flash": tumor.tcp(flash),
                "ntcp_conv": ntcp_do_esquema(tecido, conv, fracao_orgao),
                "ntcp_flash": ntcp_do_esquema(tecido, flash, fracao_orgao, fmf),
            })
        return pontos

    @staticmethod
    def celulas_por_dia(p: ParametrosTumor, volume_cm3: float, esquema) -> list[dict]:
        log_celulas = math.log10(volume_cm3 * p.densidade_celulas)
        cresce_por_dia = p.alfa * p.d_prolif * (1 + 2 / p.alfa_beta) / math.log(10)
        mata_por_sessao = esquema.lq.efeito(esquema.d, 1) / math.log(10)
        dias_de_sessao = Relatorio.dias_das_sessoes(esquema)
        serie = [{"dia": 0, "log10_celulas": log_celulas}]
        for dia in range(0, int(esquema.duracao_dias()) + 1):
            if dia > p.tk_dias:
                log_celulas += cresce_por_dia
            if dia in dias_de_sessao:
                log_celulas -= mata_por_sessao
            serie.append({"dia": dia + 1, "log10_celulas": log_celulas})
        return serie

    @staticmethod
    def dias_das_sessoes(esquema) -> set[int]:
        if isinstance(esquema, Convencional):
            return {7 * (i // 5) + i % 5 for i in range(esquema.n)}
        return set(range(esquema.n))
