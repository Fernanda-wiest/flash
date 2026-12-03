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
