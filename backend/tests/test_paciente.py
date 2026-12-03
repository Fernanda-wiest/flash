import pytest
from flash.paciente import Paciente, ParametrosTumor


def test_le_cabeca_pescoco_do_csv():
    p = ParametrosTumor.do_csv("cabeca_pescoco")
    assert p.alfa == 0.3
    assert p.alfa_beta == 10
    assert p.tk_dias == 28
    assert p.d_prolif == 0.6
    assert "Withers" in p.fonte


def test_tumor_desconhecido_da_erro():
    with pytest.raises(ValueError):
        ParametrosTumor.do_csv("tumor_que_nao_existe")


def test_lista_os_tipos():
    assert ParametrosTumor.tipos_disponiveis() == ["cabeca_pescoco", "pulmao", "bexiga"]


def test_paciente_guarda_os_dados():
    paciente = Paciente(idade=60, peso_kg=70, altura_cm=170, sexo="F",
                        tipo_tumor="cabeca_pescoco", orgao_vizinho="parotida")
    assert paciente.quimio_junto is False
    assert paciente.tipo_tumor == "cabeca_pescoco"
