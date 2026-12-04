"""Tomografia: lê o exame DICOM enviado e marca o contorno do tumor."""
import numpy as np
import pydicom
from scipy import ndimage
from scipy.spatial import ConvexHull, QhullError


class Tomografia:
    def __init__(self, voxels, dx: float, dy: float, dz: float):
        self.voxels = np.asarray(voxels, dtype=float)
        self.dx, self.dy, self.dz = dx, dy, dz

    @classmethod
    def do_dicom(cls, arquivos) -> "Tomografia":
        fatias = [pydicom.dcmread(a) for a in arquivos]
        fatias.sort(key=lambda f: float(f.ImagePositionPatient[2]))
        voxels = np.stack([
            f.pixel_array * float(getattr(f, "RescaleSlope", 1))
            + float(getattr(f, "RescaleIntercept", 0))
            for f in fatias
        ])
        dy_mm, dx_mm = (float(v) for v in fatias[0].PixelSpacing)
        if len(fatias) > 1:
            dz_mm = abs(float(fatias[1].ImagePositionPatient[2])
                        - float(fatias[0].ImagePositionPatient[2]))
        else:
            dz_mm = float(getattr(fatias[0], "SliceThickness", 1))
        return cls(voxels, dx_mm / 10, dy_mm / 10, dz_mm / 10)

    @property
    def n_fatias(self) -> int:
        return self.voxels.shape[0]

    def fatia(self, k: int) -> np.ndarray:
        return self.voxels[k]

    def densidade(self) -> np.ndarray:
        return np.clip(1 + self.voxels / 1000, 0, None)

    def hu_xyz(self) -> np.ndarray:
        return self.voxels.transpose(2, 1, 0)

    def espacamento_xyz(self) -> tuple:
        return (self.dx, self.dy, self.dz)


class ContornoTumor:
    HU_OSSO = 300.0

    def __init__(self, tomografia: Tomografia):
        self.tomo = tomografia
        self.contornos: dict[int, np.ndarray] = {}

    def marcar_manual(self, k: int, pontos_cm) -> None:
        self.contornos[k] = np.asarray(pontos_cm, dtype=float)

    def marcar_por_limiar(self, hu_min: float, hu_max: float) -> None:
        v = self.tomo.voxels
        self._marcar_mascara((v >= hu_min) & (v <= hu_max))

    def faixa_automatica(self) -> tuple[float, float]:
        v = self.tomo.voxels
        moles = v[(v > -100) & (v < 200)]
        contagem, bordas = np.histogram(moles, bins=np.arange(-100, 205, 5))
        pico = bordas[np.argmax(contagem)] + 2.5
        perto = moles[np.abs(moles - pico) < 50]
        sigma = float(np.std(perto))
        hu_min = pico + max(50.0, 5 * sigma)
        return float(hu_min), self.HU_OSSO

    def marcar_automatico(self) -> tuple[float, float]:
        hu_min, hu_max = self.faixa_automatica()
        v = self.tomo.voxels
        mascara = (v >= hu_min) & (v <= hu_max)
        rotulos, n = ndimage.label(mascara)
        if n == 0:
            return hu_min, hu_max
        tamanhos = ndimage.sum(mascara, rotulos, index=range(1, n + 1))
        maior = int(np.argmax(tamanhos)) + 1
        self._marcar_mascara(rotulos == maior)
        return hu_min, hu_max

    def _marcar_mascara(self, mascara: np.ndarray) -> None:
        for k in range(self.tomo.n_fatias):
            linhas, colunas = np.nonzero(mascara[k])
            if len(linhas) < 3:
                continue
            pontos = np.column_stack([colunas * self.tomo.dx, linhas * self.tomo.dy])
            try:
                casca = ConvexHull(pontos)
            except QhullError:
                continue
            self.contornos[k] = pontos[casca.vertices]

    def fatias(self):
        ks = sorted(self.contornos)
        z = [k * self.tomo.dz for k in ks]
        return z, [self.contornos[k] for k in ks]
