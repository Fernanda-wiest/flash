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
