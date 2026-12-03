"""Dados do paciente e parâmetros do tipo de tumor."""
import csv
from dataclasses import dataclass
from pathlib import Path

PASTA_DADOS = Path(__file__).resolve().parent.parent / "dados"


@dataclass
class Paciente:
    idade: int
    peso_kg: float
    altura_cm: float
    sexo: str
    tipo_tumor: str
    orgao_vizinho: str
    quimio_junto: bool = False
    radioterapia_previa: bool = False


@dataclass
class ParametrosTumor:
    alfa: float
    alfa_beta: float
    tk_dias: float
    d_prolif: float
    densidade_celulas: float
    fonte: str

    @classmethod
    def do_csv(cls, tipo_tumor: str, caminho=None) -> "ParametrosTumor":
        caminho = caminho or PASTA_DADOS / "parametros_tumores.csv"
        with open(caminho, encoding="utf-8") as arquivo:
            for linha in csv.DictReader(arquivo):
                if linha["tipo_tumor"] == tipo_tumor:
                    return cls(
                        alfa=float(linha["alfa"]),
                        alfa_beta=float(linha["alfa_beta"]),
                        tk_dias=float(linha["tk_dias"]),
                        d_prolif=float(linha["d_prolif"]),
                        densidade_celulas=float(linha["densidade_celulas"]),
                        fonte=linha["fonte"],
                    )
        raise ValueError(f"Tipo de tumor desconhecido: {tipo_tumor}")

    @staticmethod
    def tipos_disponiveis(caminho=None) -> list[str]:
        caminho = caminho or PASTA_DADOS / "parametros_tumores.csv"
        with open(caminho, encoding="utf-8") as arquivo:
            return [linha["tipo_tumor"] for linha in csv.DictReader(arquivo)]
