"""Efeitos: controle do tumor, dano ao tecido sadio e desgaste do corpo todo."""
import csv
import math

import numpy as np
from scipy.stats import norm

from .paciente import PASTA_DADOS
from .radiobiologia import Esquema


class ControleTumor:
    def __init__(self, volume_cm3: float, densidade_celulas: float):
        self.n0 = volume_cm3 * densidade_celulas

    def tcp_planejado(self, esquema: Esquema) -> float:
        efeito = esquema.lq.efeito(esquema.d, esquema.n)
        return math.exp(-self.n0 * math.exp(-efeito))

    def tcp(self, esquema: Esquema) -> float:
        return math.exp(-self.n0 * math.exp(-esquema.efeito_efetivo()))


class TecidoSadio:
    def __init__(self, td50: float, m: float, n_volume: float):
        self.td50 = td50
        self.m = m
        self.n_volume = n_volume

    @classmethod
    def do_csv(cls, orgao: str, caminho=None) -> "TecidoSadio":
        caminho = caminho or PASTA_DADOS / "orgaos.csv"
        with open(caminho, encoding="utf-8") as arquivo:
            for linha in csv.DictReader(arquivo):
                if linha["orgao"] == orgao:
                    return cls(float(linha["td50"]), float(linha["m"]),
                               float(linha["n_volume"]))
        raise ValueError(f"Órgão desconhecido: {orgao}")

    @staticmethod
    def dose_profundidade(profundidade_cm: float, mu: float = 0.05,
                          x_max: float = 1.5) -> float:
        return math.exp(-mu * max(0.0, profundidade_cm - x_max))

    def geud(self, doses, volumes) -> float:
        doses = np.asarray(doses, dtype=float)
        v = np.asarray(volumes, dtype=float)
        v = v / v.sum()
        return float(np.sum(v * doses ** (1 / self.n_volume)) ** self.n_volume)

    def ntcp(self, geud: float, fmf: float = 1.0) -> float:
        t = (geud / fmf - self.td50) / (self.m * self.td50)
        return float(norm.cdf(t))

    @staticmethod
    def volume_atingido(doses, dv_cm3: float, d_lim: float, fmf: float = 1.0) -> float:
        doses = np.asarray(doses, dtype=float)
        return float(np.sum(doses / fmf >= d_lim) * dv_cm3)


class DesgasteSistemico:
    @staticmethod
    def dose_integral(doses, densidades_g_cm3, dv_cm3: float) -> float:
        doses = np.asarray(doses, dtype=float)
        rho = np.asarray(densidades_g_cm3, dtype=float)
        return float(np.sum(doses * rho * dv_cm3) / 1000)

    @staticmethod
    def fracao_sangue(fluxo_ml_s: float, tempo_s: float, n: int,
                      volume_sangue_ml: float = 5000.0) -> float:
        f = min(1.0, fluxo_ml_s * tempo_s / volume_sangue_ml)
        return 1 - (1 - f) ** n

    @staticmethod
    def risco_segundo_cancer(dose: float, mu: float = 0.055,
                             alfa_linha: float = 0.1) -> float:
        return mu * dose * math.exp(-alfa_linha * dose)
