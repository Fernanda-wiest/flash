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
