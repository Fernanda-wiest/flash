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
