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
