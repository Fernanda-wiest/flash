import numpy as np
import pydicom
from pydicom.dataset import Dataset, FileMetaDataset
from pydicom.uid import ExplicitVRLittleEndian, generate_uid

from flash.geometria import GeometriaTumor
from flash.imagem import Tomografia, ContornoTumor


def tomografia_com_esfera(raio=4.0, passo=0.2, tamanho=60):
    eixo = np.arange(tamanho) * passo
    z, y, x = np.meshgrid(eixo, eixo, eixo, indexing="ij")
    centro = tamanho * passo / 2
    dentro = (x - centro)**2 + (y - centro)**2 + (z - centro)**2 <= raio**2
    voxels = np.where(dentro, 60.0, 0.0)
    return Tomografia(voxels, passo, passo, passo), centro


def test_limiar_acha_o_volume_da_esfera():
    tomo, _ = tomografia_com_esfera()
    contorno = ContornoTumor(tomo)
    contorno.marcar_por_limiar(hu_min=30, hu_max=100)
    z, contornos = contorno.fatias()
    areas = [GeometriaTumor.area_green(c) for c in contornos]
    volume = GeometriaTumor.volume_riemann(areas, tomo.dz)
    assert abs(volume - 4 / 3 * np.pi * 4**3) / (4 / 3 * np.pi * 4**3) < 0.05


def test_limiar_acha_o_centro_da_esfera():
    tomo, centro = tomografia_com_esfera()
    contorno = ContornoTumor(tomo)
    contorno.marcar_por_limiar(hu_min=30, hu_max=100)
    z, contornos = contorno.fatias()
    c = GeometriaTumor.centroide(contornos, z)
    assert np.allclose(c, [centro, centro, centro], atol=0.1)


def test_densidade_da_agua_e_1():
    tomo = Tomografia(np.zeros((2, 2, 2)), 0.1, 0.1, 0.1)
    assert np.allclose(tomo.densidade(), 1)


def salvar_fatia(caminho, valores, z_mm):
    meta = FileMetaDataset()
    meta.MediaStorageSOPClassUID = "1.2.840.10008.5.1.4.1.1.2"
    meta.MediaStorageSOPInstanceUID = generate_uid()
    meta.TransferSyntaxUID = ExplicitVRLittleEndian
    ds = Dataset()
    ds.file_meta = meta
    ds.SOPClassUID = meta.MediaStorageSOPClassUID
    ds.SOPInstanceUID = meta.MediaStorageSOPInstanceUID
    ds.Rows, ds.Columns = valores.shape
    ds.SamplesPerPixel = 1
    ds.PhotometricInterpretation = "MONOCHROME2"
    ds.BitsAllocated = ds.BitsStored = 16
    ds.HighBit = 15
    ds.PixelRepresentation = 1
    ds.PixelSpacing = [2.0, 2.0]
    ds.ImagePositionPatient = [0, 0, z_mm]
    ds.RescaleSlope = 1
    ds.RescaleIntercept = -1024
    ds.PixelData = (valores + 1024).astype(np.int16).tobytes()
    ds.save_as(caminho, enforce_file_format=True)


def test_le_dicom_em_ordem_e_converte_para_hu(tmp_path):
    fatia = np.zeros((4, 4))
    salvar_fatia(tmp_path / "b.dcm", fatia + 100, z_mm=5.0)
    salvar_fatia(tmp_path / "a.dcm", fatia - 1000, z_mm=0.0)
    tomo = Tomografia.do_dicom([tmp_path / "b.dcm", tmp_path / "a.dcm"])
    assert tomo.n_fatias == 2
    assert tomo.fatia(0)[0, 0] == -1000
    assert tomo.fatia(1)[0, 0] == 100
    assert (tomo.dx, tomo.dz) == (0.2, 0.5)
