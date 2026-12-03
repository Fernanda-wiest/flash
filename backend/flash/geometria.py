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
    @staticmethod
    def centroide_fatia(pontos):
        p = np.asarray(pontos, dtype=float)
        x, y = p[:, 0], p[:, 1]
        x_prox, y_prox = np.roll(x, -1), np.roll(y, -1)
        cruz = x * y_prox - x_prox * y
        area_com_sinal = 0.5 * np.sum(cruz)
        cx = np.sum((x + x_prox) * cruz) / (6 * area_com_sinal)
        cy = np.sum((y + y_prox) * cruz) / (6 * area_com_sinal)
        return cx, cy

    @staticmethod
    def centroide(contornos, z) -> np.ndarray:
        areas = np.array([GeometriaTumor.area_green(c) for c in contornos])
        centros = np.array([GeometriaTumor.centroide_fatia(c) for c in contornos])
        z = np.asarray(z, dtype=float)
        x_barra = np.sum(centros[:, 0] * areas) / np.sum(areas)
        y_barra = np.sum(centros[:, 1] * areas) / np.sum(areas)
        z_barra = np.sum(z * areas) / np.sum(areas)
        return np.array([x_barra, y_barra, z_barra])

    @staticmethod
    def profundidade(centro, direcao, hu, espacamento,
                     limiar: float = -300.0, passo: float = 0.05) -> float:
        u = np.asarray(direcao, dtype=float)
        u = u / np.linalg.norm(u)
        c = np.asarray(centro, dtype=float)
        esp = np.asarray(espacamento, dtype=float)
        t = 0.0
        while True:
            ponto = c - t * u
            indice = np.round(ponto / esp).astype(int)
            fora = np.any(indice < 0) or np.any(indice >= hu.shape)
            if fora or hu[tuple(indice)] < limiar:
                return t
            t += passo
