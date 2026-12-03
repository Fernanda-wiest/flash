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
