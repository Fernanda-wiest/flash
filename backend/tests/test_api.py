import numpy as np
from fastapi.testclient import TestClient

from flash.api import app

cliente = TestClient(app)
PACIENTE = {"idade": 60, "peso_kg": 70, "altura_cm": 170, "sexo": "F",
            "tipo_tumor": "cabeca_pescoco", "orgao_vizinho": "parotida"}


def test_saude():
    assert cliente.get("/saude").json() == {"ok": True}


def test_lista_tumores():
    assert "cabeca_pescoco" in cliente.get("/tumores").json()


def test_analise_pelo_laudo():
    resposta = cliente.post("/analise", json={"paciente": PACIENTE,
                                              "diametros_cm": [4, 4, 3.6]})
    assert resposta.status_code == 200
    r = resposta.json()
    assert abs(r["geometria"]["volume_cm3"] - np.pi * 4 * 4 * 3.6 / 6) < 1e-9
    assert r["convencional"]["duracao_dias"] == 46
    assert r["flash"]["dose_perdida"] == 0
    assert r["flash"]["tcp"] > r["convencional"]["tcp"]
    assert r["flash"]["ntcp"] < r["convencional"]["ntcp"]
    assert "estimativas" in r["aviso"]


def test_analise_pelas_fatias_da_esfera():
    z = np.linspace(-4.5, 4.5, 10)
    t = np.linspace(0, 2 * np.pi, 400, endpoint=False)
    fatias = [{"z": float(zk), "pontos": np.column_stack(
        [np.sqrt(25 - zk**2) * np.cos(t), np.sqrt(25 - zk**2) * np.sin(t)]).tolist()}
        for zk in z]
    r = cliente.post("/analise", json={"paciente": PACIENTE, "fatias": fatias}).json()
    assert abs(r["geometria"]["centroide"][2]) < 1e-6
    assert len(r["graficos"]["tcp_ntcp"]) == 26


def test_sem_contorno_e_sem_laudo_da_erro():
    resposta = cliente.post("/analise", json={"paciente": PACIENTE})
    assert resposta.status_code == 422


from test_imagem import salvar_fatia


def test_envia_dicom_e_marca_por_limiar(tmp_path):
    y, x = np.mgrid[0:20, 0:20]
    arquivos = []
    for k in range(6):
        fatia = np.where((x - 10)**2 + (y - 10)**2 <= 16, 60, 0)
        fatia[:2, :] = -1000
        caminho = tmp_path / f"{k}.dcm"
        salvar_fatia(caminho, fatia, z_mm=2.0 * k)
        arquivos.append(("arquivos", (caminho.name, caminho.read_bytes())))
    envio = cliente.post("/tomografia", files=arquivos).json()
    assert envio["n_fatias"] == 6
    r = cliente.post(f"/tomografia/{envio['id']}/limiar",
                     json={"hu_min": 30, "hu_max": 100}).json()
    assert len(r["fatias"]) == 6
    assert abs(r["profundidade_cm"] - 1.7) < 0.1


def test_marca_o_tumor_sozinho_sem_faixa_de_hu(tmp_path):
    rng = np.random.default_rng(1)
    y, x = np.mgrid[0:30, 0:30]
    arquivos = []
    for k in range(6):
        fatia = np.full((30, 30), -1000.0)
        corpo = (x - 15)**2 + (y - 15)**2 <= 13**2
        fatia[corpo] = 40 + rng.normal(0, 8, corpo.sum())
        if 1 <= k <= 4:
            fatia[(x - 12)**2 + (y - 15)**2 <= 5**2] = 150
        caminho = tmp_path / f"{k}.dcm"
        salvar_fatia(caminho, np.round(fatia), z_mm=2.0 * k)
        arquivos.append(("arquivos", (caminho.name, caminho.read_bytes())))
    envio = cliente.post("/tomografia", files=arquivos).json()
    r = cliente.post(f"/tomografia/{envio['id']}/limiar", json={}).json()
    assert 60 < r["hu_min"] < 150
    assert len(r["fatias"]) == 4


def test_so_com_dados_basicos_o_app_escolhe_o_resto():
    basico = {"idade": 60, "peso_kg": 70, "altura_cm": 170, "sexo": "F", "tipo_tumor": "pulmao"}
    r = cliente.post("/analise", json={"paciente": basico, "diametros_cm": [3, 3, 3]}).json()
    assert r["protocolo"]["orgao_vizinho"] == "pulmao"
    assert r["convencional"]["sessoes"] == 30
    assert r["flash"]["sessoes"] == 5
    assert abs(r["volume_sangue_ml"] - 4248) < 5


def test_cors_libera_o_front_local():
    resposta = cliente.get("/saude", headers={"Origin": "http://localhost:5173"})
    assert resposta.headers["access-control-allow-origin"] == "http://localhost:5173"
