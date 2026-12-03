from flash.probabilidade import SimulacaoMonteCarlo


def test_media_ponderada_puxa_para_o_humano():
    estudos = [{"fmf": 1.4, "n": 16, "especie": "camundongo"},
               {"fmf": 1.0, "n": 1, "especie": "humano"}]
    # pesos: 1*4 = 4 e 4*1 = 4, então a média é (1.4 + 1.0) / 2
    assert abs(SimulacaoMonteCarlo.fmf_ponderado(estudos) - 1.2) < 1e-12


def test_mesma_semente_da_mesmo_resultado():
    a = SimulacaoMonteCarlo(n_pacientes=200, semente=1).rodar()
    b = SimulacaoMonteCarlo(n_pacientes=200, semente=1).rodar()
    assert a["prob_flash_melhor"] == b["prob_flash_melhor"]


def test_probabilidade_fica_entre_0_e_1_e_flash_ganha_na_maioria():
    r = SimulacaoMonteCarlo(n_pacientes=500).rodar()
    assert 0 <= r["prob_flash_melhor"] <= 1
    assert r["prob_flash_melhor"] > 0.5
    assert len(r["diferencas"]) == 500
