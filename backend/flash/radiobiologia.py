"""Radiobiologia: modelo LQ, crescimento do tumor e esquemas de tratamento."""
import math
from abc import ABC, abstractmethod

from .paciente import ParametrosTumor


class ModeloLQ:
    def __init__(self, alfa: float, alfa_beta: float):
        self.alfa = alfa
        self.alfa_beta = alfa_beta
        self.beta = alfa / alfa_beta

    def efeito(self, d: float, n: int) -> float:
        return n * (self.alfa * d + self.beta * d**2)

    def sobrevivencia(self, d: float, n: int) -> float:
        return math.exp(-self.efeito(d, n))

    def bed(self, d: float, n: int) -> float:
        return n * d * (1 + d / self.alfa_beta)

    def eqd2(self, d: float, n: int) -> float:
        return self.bed(d, n) / (1 + 2 / self.alfa_beta)


class Crescimento:
    def __init__(self, p: ParametrosTumor):
        self.p = p

    def dose_perdida(self, duracao_dias: float) -> float:
        return self.p.d_prolif * max(0.0, duracao_dias - self.p.tk_dias)

    def razao_serie(self) -> float:
        return 0.7 * self.p.d_prolif

    def dose_extra_necessaria(self, duracao_dias: float) -> float:
        perda_inicial = self.dose_perdida(duracao_dias)
        r = self.razao_serie()
        if r >= 1:
            return math.inf
        return perda_inicial / (1 - r)


class Esquema(ABC):
    TAXA_DOSE = 0.1

    def __init__(self, d: float, n: int, lq: ModeloLQ, crescimento: Crescimento):
        self.d = d
        self.n = n
        self.lq = lq
        self.crescimento = crescimento

    @abstractmethod
    def duracao_dias(self) -> float:
        ...

    def dose_total(self) -> float:
        return self.n * self.d

    def tempo_feixe_s(self) -> float:
        return self.d / self.TAXA_DOSE

    def dose_perdida(self) -> float:
        return self.crescimento.dose_perdida(self.duracao_dias())

    def bed_efetiva(self) -> float:
        perda_em_bed = self.dose_perdida() * (1 + 2 / self.lq.alfa_beta)
        return self.lq.bed(self.d, self.n) - perda_em_bed

    def efeito_efetivo(self) -> float:
        return self.lq.alfa * self.bed_efetiva()


class Convencional(Esquema):
    TAXA_DOSE = 0.1

    def duracao_dias(self) -> float:
        semanas_completas = (self.n - 1) // 5
        dias_na_ultima = (self.n - 1) % 5
        return 7 * semanas_completas + dias_na_ultima


class Flash(Esquema):
    TAXA_DOSE = 100.0

    def __init__(self, d, n, lq, crescimento, fmf: float = 1.0):
        super().__init__(d, n, lq, crescimento)
        self.fmf = fmf

    def duracao_dias(self) -> float:
        return self.n - 1

    @staticmethod
    def dose_equivalente(bed_alvo: float, n: int, alfa_beta: float) -> float:
        return alfa_beta / 2 * (-1 + math.sqrt(1 + 4 * bed_alvo / (n * alfa_beta)))

    @staticmethod
    def fmf_minimo(bed_sadio_conv: float, n: int, d: float,
                   alfa_beta_sadio: float = 3.0) -> float:
        d_estrela = Flash.dose_equivalente(bed_sadio_conv, n, alfa_beta_sadio)
        return d / d_estrela
