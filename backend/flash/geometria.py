import numpy as np


class GeometriaTumor:

    @staticmethod
    def area_green(pontos) -> float:
        """Área dentro de uma curva fechada pelo Teorema de Green.

        Green: A = ½ ∮ (x dy − y dx).
        Num polígono (o contorno clicado na fatia), a integral vira a soma
        A = ½ |Σ (x_i · y_{i+1} − x_{i+1} · y_i)|  (fórmula do laço).
        """
        p = np.asarray(pontos, dtype=float)
        x, y = p[:, 0], p[:, 1]
        x_prox, y_prox = np.roll(x, -1), np.roll(y, -1)  # ponto seguinte (o último liga no primeiro)
        return 0.5 * abs(np.sum(x * y_prox - x_prox * y))