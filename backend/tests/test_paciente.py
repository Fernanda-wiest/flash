import pytest
from flash.paciente import Paciente, ParametrosTumor, Protocolo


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


def test_volume_de_sangue_pela_formula_de_nadler():
    mulher = Paciente(60, 70, 170, "F", "cabeca_pescoco")
    homem = Paciente(60, 70, 170, "M", "cabeca_pescoco")
    assert abs(mulher.volume_sangue_ml() - 4248) < 5
    assert abs(homem.volume_sangue_ml() - 4660) < 5


def test_protocolo_padrao_de_cada_tumor():
    assert Protocolo.do_csv("cabeca_pescoco").n_conv == 35
    assert Protocolo.do_csv("pulmao").orgao_vizinho == "pulmao"
    assert Protocolo.do_csv("bexiga").orgao_vizinho == "reto"
