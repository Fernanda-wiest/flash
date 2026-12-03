from flash.paciente import ParametrosTumor
from flash.radiobiologia import ModeloLQ, Crescimento, Convencional, Flash
from flash.relatorio import Relatorio

CABECA = ParametrosTumor.do_csv("cabeca_pescoco")


def test_efeitos_da_cabeca_trazem_os_dois_esquemas_e_a_fadiga():
    efeitos = Relatorio.efeitos_colaterais("cabeca_pescoco")
    esquemas = {e["esquema"] for e in efeitos}
    assert esquemas == {"convencional", "flash"}
    assert any("fadiga" in e["efeito"] for e in efeitos)


def test_pulmao_usa_a_regiao_torax():
    efeitos = Relatorio.efeitos_colaterais("pulmao")
    assert all(e["regiao"] in ("torax", "todas") for e in efeitos)


def test_curvas_tcp_ntcp_vao_de_40_a_90_gy():
    pontos = Relatorio.tcp_ntcp_por_dose(CABECA, 30, "parotida", 0.5, fmf=1.25)
    assert pontos[0]["dose"] == 40 and pontos[-1]["dose"] == 90
    assert all(p["tcp_flash"] >= p["tcp_conv"] for p in pontos)
    assert all(p["ntcp_flash"] <= p["ntcp_conv"] for p in pontos)


def test_convencional_tem_35_dias_de_sessao_sem_fins_de_semana():
    lq, cresc = ModeloLQ(0.3, 10), Crescimento(CABECA)
    dias = Relatorio.dias_das_sessoes(Convencional(2, 35, lq, cresc))
    assert len(dias) == 35
    assert 5 not in dias and 6 not in dias


def test_celulas_caem_mais_no_flash():
    lq, cresc = ModeloLQ(0.3, 10), Crescimento(CABECA)
    conv = Relatorio.celulas_por_dia(CABECA, 30, Convencional(2, 35, lq, cresc))
    flash = Relatorio.celulas_por_dia(CABECA, 30, Flash(Flash.dose_equivalente(84, 5, 10), 5, lq, cresc))
    assert flash[-1]["log10_celulas"] < conv[-1]["log10_celulas"]
