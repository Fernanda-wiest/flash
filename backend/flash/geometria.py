import numpy as np
from scipy.integrate import simpson


class GeometriaTumor:

    @staticmethod
    def area_green(pontos) -> float:
        """Área dentro de uma curva fechada pelo Teorema de Green.

        Green: A = ½ ∮ (x dy − y dx).
        Num polígono: A = ½ |Σ (x_i · y_{i+1} − x_{i+1} · y_i)|  (fórmula do laço).
        """
        p = np.asarray(pontos, dtype=float)
        x, y = p[:, 0], p[:, 1]
        x_prox, y_prox = np.roll(x, -1), np.roll(y, -1)
        return 0.5 * abs(np.sum(x * y_prox - x_prox * y))

    @staticmethod
    def volume_riemann(areas, dz: float) -> float:
        """V ≈ Σ A(z_k) · Δz  (cada fatia vira um 'cilindro' de altura Δz)."""
        return float(np.sum(areas) * dz)

    @staticmethod
    def volume_simpson(z, areas) -> float:
        """V = ∫ A(z) dz pela regra de Simpson (aproxima A(z) por parábolas)."""
        return float(simpson(areas, x=z))

    @staticmethod
    def volume_elipsoide(d1: float, d2: float, d3: float) -> float:
        """Volume pelo laudo: V = π · d1 · d2 · d3 / 6."""
        return np.pi * d1 * d2 * d3 / 6