import numpy as np
from flash.geometria import GeometriaTumor


def test_quadrado_lado_2_tem_area_4():
    quadrado = [(0, 0), (2, 0), (2, 2), (0, 2)]
    assert GeometriaTumor.area_green(quadrado) == 4


def test_circulo_raio_10_tem_area_pi_r2():
    t = np.linspace(0, 2 * np.pi, 2000, endpoint=False)
    circulo = np.column_stack([10 * np.cos(t), 10 * np.sin(t)])
    assert abs(GeometriaTumor.area_green(circulo) - np.pi * 100) < 0.01


def test_sentido_horario_da_mesma_area():
    quadrado_invertido = [(0, 0), (0, 2), (2, 2), (2, 0)]
    assert GeometriaTumor.area_green(quadrado_invertido) == 4

Z = np.linspace(-5, 5, 21)
AREAS = np.pi * (25 - Z**2)
VOLUME_ESFERA = 4 / 3 * np.pi * 5**3   # ≈ 523,6


def test_simpson_acerta_esfera():
    assert abs(GeometriaTumor.volume_simpson(Z, AREAS) - VOLUME_ESFERA) < 1e-6


def test_riemann_erra_menos_de_1_porcento():
    v = GeometriaTumor.volume_riemann(AREAS, dz=0.5)
    assert abs(v - VOLUME_ESFERA) / VOLUME_ESFERA < 0.01


def test_elipsoide_com_3_diametros_iguais_e_esfera():
    assert abs(GeometriaTumor.volume_elipsoide(10, 10, 10) - VOLUME_ESFERA) < 1e-9


def contorno_circulo(cx, cy, r, n=2000):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return np.column_stack([cx + r * np.cos(t), cy + r * np.sin(t)])


def test_centroide_quadrado():
    quadrado = [(0, 0), (2, 0), (2, 2), (0, 2)]
    cx, cy = GeometriaTumor.centroide_fatia(quadrado)
    assert abs(cx - 1) < 1e-9 and abs(cy - 1) < 1e-9


def test_centroide_sentido_horario():
    quadrado_horario = [(0, 0), (0, 2), (2, 2), (2, 0)]
    cx, cy = GeometriaTumor.centroide_fatia(quadrado_horario)
    assert abs(cx - 1) < 1e-9 and abs(cy - 1) < 1e-9


def test_centroide_esfera():
    z = np.linspace(-4.5, 4.5, 10)
    contornos = [contorno_circulo(3, 4, np.sqrt(25 - zk**2)) for zk in z]
    centro = GeometriaTumor.centroide(contornos, z + 10)
    assert np.allclose(centro, [3, 4, 10], atol=1e-6)


def test_profundidade_corpo_de_agua():
    hu = np.full((100, 100, 100), -1000.0)
    hu[:, 20:, :] = 0.0
    p = GeometriaTumor.profundidade(centro=(5, 7, 5), direcao=(0, 1, 0),
                                    hu=hu, espacamento=(0.1, 0.1, 0.1))
    assert abs(p - 5.0) < 0.1
