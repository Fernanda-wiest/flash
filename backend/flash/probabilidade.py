"""Estimativa dos alunos: chance de o FLASH ser melhor, por Monte Carlo."""
import numpy as np

from .paciente import ParametrosTumor
from .radiobiologia import ModeloLQ, Crescimento, Convencional, Flash
from .efeitos import ControleTumor, TecidoSadio

PESO_ESPECIE = {"camundongo": 1, "animal_grande": 2, "humano": 4}


def ntcp_do_esquema(orgao: TecidoSadio, esquema, fracao_orgao: float,
                    fmf: float = 1.0) -> float:
    d_orgao = fracao_orgao * esquema.d / fmf
    eqd2 = ModeloLQ(alfa=0.1, alfa_beta=3).eqd2(d_orgao, esquema.n)
    return orgao.ntcp(eqd2)


class SimulacaoMonteCarlo:
    def __init__(self, n_pacientes: int = 10_000, semente: int = 42):
        self.n = n_pacientes
        self.rng = np.random.default_rng(semente)

    @staticmethod
    def fmf_ponderado(estudos: list[dict]) -> float:
        pesos = np.array([PESO_ESPECIE[e["especie"]] * np.sqrt(e["n"]) for e in estudos])
        fmfs = np.array([e["fmf"] for e in estudos])
        return float(np.sum(pesos * fmfs) / np.sum(pesos))

    def sortear_pacientes(self) -> dict:
        return {
            "alfa": np.clip(self.rng.normal(0.3, 0.05, self.n), 0.1, None),
            "tk": self.rng.uniform(21, 28, self.n),
            "d_prolif": self.rng.uniform(0.3, 0.9, self.n),
            "fmf": self.rng.uniform(1.0, 1.5, self.n),
        }

    def rodar(self, volume_cm3: float = 30, orgao: str = "parotida",
              fracao_orgao: float = 0.5, n_conv: int = 35, n_flash: int = 5) -> dict:
        sorteio = self.sortear_pacientes()
        tecido = TecidoSadio.do_csv(orgao)
        ganho_conv, ganho_flash = np.zeros(self.n), np.zeros(self.n)
        for i in range(self.n):
            p = ParametrosTumor(sorteio["alfa"][i], 10, sorteio["tk"][i],
                                sorteio["d_prolif"][i], 1e7, "sorteio")
            lq, cresc = ModeloLQ(p.alfa, p.alfa_beta), Crescimento(p)
            conv = Convencional(2, n_conv, lq, cresc)
            d_flash = Flash.dose_equivalente(lq.bed(2, n_conv), n_flash, 10)
            flash = Flash(d_flash, n_flash, lq, cresc, fmf=sorteio["fmf"][i])
            tumor = ControleTumor(volume_cm3, p.densidade_celulas)
            ganho_conv[i] = tumor.tcp(conv) - ntcp_do_esquema(tecido, conv, fracao_orgao)
            ganho_flash[i] = tumor.tcp(flash) - ntcp_do_esquema(
                tecido, flash, fracao_orgao, flash.fmf)
        return {
            "prob_flash_melhor": float(np.mean(ganho_flash > ganho_conv)),
            "ganho_medio_conv": float(np.mean(ganho_conv)),
            "ganho_medio_flash": float(np.mean(ganho_flash)),
            "diferencas": (ganho_flash - ganho_conv).tolist(),
        }
