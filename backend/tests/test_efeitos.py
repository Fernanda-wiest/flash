import math
from flash.paciente import ParametrosTumor
from flash.radiobiologia import ModeloLQ, Crescimento, Convencional, Flash
from flash.efeitos import ControleTumor

CABECA = ParametrosTumor.do_csv("cabeca_pescoco")
LQ = ModeloLQ(CABECA.alfa, CABECA.alfa_beta)
CRESC = Crescimento(CABECA)
TUMOR_30_CM3 = ControleTumor(volume_cm3=30, densidade_celulas=CABECA.densidade_celulas)


def test_n0_e_densidade_vezes_volume():
    assert TUMOR_30_CM3.n0 == 3e8


def test_sem_crescimento_flash_e_convencional_empatam():
    conv = Convencional(2, 36, LQ, CRESC)
    flash = Flash(Flash.dose_equivalente(LQ.bed(2, 36), 5, 10), 5, LQ, CRESC)
    assert abs(TUMOR_30_CM3.tcp_planejado(conv) - TUMOR_30_CM3.tcp_planejado(flash)) < 1e-9


def test_crescimento_derruba_o_tcp_da_convencional():
    conv = Convencional(2, 30, LQ, CRESC)
    planejado = TUMOR_30_CM3.tcp_planejado(conv)
    real = TUMOR_30_CM3.tcp(conv)
    efeito_perdido = LQ.alfa * conv.dose_perdida() * 1.2
    assert abs(real - planejado ** math.exp(efeito_perdido)) < 1e-9
    assert real < planejado / 2


def test_flash_mantem_o_tcp_planejado():
    flash = Flash(8, 5, LQ, CRESC)
    assert abs(TUMOR_30_CM3.tcp(flash) - TUMOR_30_CM3.tcp_planejado(flash)) < 1e-12


import numpy as np
from flash.efeitos import TecidoSadio, DesgasteSistemico

PAROTIDA = TecidoSadio.do_csv("parotida")


def test_ntcp_na_td50_e_50_por_cento():
    assert abs(PAROTIDA.ntcp(PAROTIDA.td50) - 0.5) < 1e-12


def test_fmf_diminui_o_ntcp():
    assert PAROTIDA.ntcp(40, fmf=1.25) < PAROTIDA.ntcp(40)


def test_geud_de_dose_uniforme_e_a_propria_dose():
    assert abs(PAROTIDA.geud([30, 30, 30], [1, 2, 3]) - 30) < 1e-9


def test_geud_com_n_igual_1_e_a_media():
    assert abs(PAROTIDA.geud([10, 30], [1, 1]) - 20) < 1e-9


def test_dose_cai_com_a_profundidade():
    assert TecidoSadio.dose_profundidade(1.0) == 1.0
    assert abs(TecidoSadio.dose_profundidade(11.5) - np.exp(-0.5)) < 1e-12


def test_volume_atingido_conta_os_voxels_acima_do_limite():
    doses = [2, 6, 10, 12]
    assert TecidoSadio.volume_atingido(doses, dv_cm3=0.5, d_lim=5) == 1.5
    assert TecidoSadio.volume_atingido(doses, dv_cm3=0.5, d_lim=5, fmf=1.25) == 1.0


def test_dose_integral_de_1_kg_de_agua_com_2_gy_e_2_joules():
    assert abs(DesgasteSistemico.dose_integral([2] * 1000, [1] * 1000, 1) - 2) < 1e-9


def test_sangue_irradiado_convencional_e_flash():
    conv = DesgasteSistemico.fracao_sangue(1000 / 60, 60, 35)
    flash = DesgasteSistemico.fracao_sangue(1000 / 60, 0.1, 5)
    assert conv > 0.999
    assert abs(flash - 0.0017) < 0.0001


def test_risco_maximo_em_d_igual_1_sobre_alfa_linha():
    r = DesgasteSistemico.risco_segundo_cancer
    assert r(10) > r(9) and r(10) > r(11)
