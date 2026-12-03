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


from flash.radiobiologia import Convencional, Flash


def esquemas():
    lq = ModeloLQ(CABECA.alfa, CABECA.alfa_beta)
    cresc = Crescimento(CABECA)
    return Convencional(2, 35, lq, cresc), Flash(8, 5, lq, cresc, fmf=1.25)


def test_convencional_35_sessoes_termina_no_dia_46():
    conv, _ = esquemas()
    assert conv.duracao_dias() == 46


def test_convencional_30_sessoes_termina_no_dia_39():
    conv, _ = esquemas()
    conv.n = 30
    assert conv.duracao_dias() == 39


def test_flash_5_sessoes_termina_no_dia_4_e_nao_perde_dose():
    _, flash = esquemas()
    assert flash.duracao_dias() == 4
    assert flash.dose_perdida() == 0


def test_convencional_perde_bed_pelo_crescimento():
    conv, _ = esquemas()
    assert abs(conv.bed_efetiva() - (84 - 10.8 * 1.2)) < 1e-9


def test_dose_equivalente_flash_e_8_gy():
    assert abs(Flash.dose_equivalente(72, 5, 10) - 8.0) < 1e-9


def test_fmf_minimo_do_cenario_base_e_1_25():
    assert abs(Flash.fmf_minimo(100.8, 5, 8.0) - 1.25) < 0.01


def test_flash_e_muito_mais_rapido():
    conv, flash = esquemas()
    assert conv.tempo_feixe_s() == 20
    assert flash.tempo_feixe_s() == 0.08
