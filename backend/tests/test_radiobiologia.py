import math
from flash.radiobiologia import ModeloLQ

LQ = ModeloLQ(alfa=0.3, alfa_beta=10)


def test_beta_sai_de_alfa_sobre_alfa_beta():
    assert abs(LQ.beta - 0.03) < 1e-12


def test_bed_de_35_sessoes_de_2_gy():
    assert abs(LQ.bed(2, 35) - 84) < 1e-9


def test_eqd2_de_sessoes_de_2_gy_e_a_propria_dose():
    assert abs(LQ.eqd2(2, 35) - 70) < 1e-9


def test_efeito_e_alfa_vezes_bed():
    assert abs(LQ.efeito(8, 5) - LQ.alfa * LQ.bed(8, 5)) < 1e-9


def test_sobrevivencia_e_exponencial_do_efeito():
    assert abs(LQ.sobrevivencia(2, 1) - math.exp(-(0.3 * 2 + 0.03 * 4))) < 1e-12


from flash.paciente import ParametrosTumor
from flash.radiobiologia import Crescimento

CABECA = ParametrosTumor.do_csv("cabeca_pescoco")


def test_nao_perde_dose_antes_do_dia_tk():
    assert Crescimento(CABECA).dose_perdida(20) == 0


def test_perde_10_8_gy_em_46_dias():
    assert abs(Crescimento(CABECA).dose_perdida(46) - 10.8) < 1e-9


def test_serie_geometrica_da_18_6_gy_extras():
    extra = Crescimento(CABECA).dose_extra_necessaria(46)
    assert abs(extra - 10.8 / (1 - 0.42)) < 1e-9
    assert abs(extra - 18.6) < 0.1


def test_serie_diverge_se_tumor_cresce_rapido_demais():
    rapido = ParametrosTumor(0.3, 10, 21, 1.47, 1e7, "pulmao com quimio")
    assert Crescimento(rapido).dose_extra_necessaria(46) == float("inf")
