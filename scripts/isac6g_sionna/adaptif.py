"""Uyarlanabilir dizi dedektörleri (Kelly GLRT, AMF, ACE) - OLCUTLER8.md Ek-B.

Her menzil-Doppler hücresi için komşu hücrelerden (koruma penceresi dışında) yerel antenler arası kovaryans kestirilir;
geliş açısı ızgarada taranır ve en büyük istatistik alınır. RD: (N, M, A) karmaşık (deney2.sahne_rd çıktısı).
"""
import numpy as np
from scipy.ndimage import uniform_filter

ACI = 32                 # sin(aci) ızgarası: [-1, 1) üzerinde 32 nokta (16 elemanlı dizinin ışın genişliğinin yarısı)
YUKLEME = 1e-2           # köşegen yükleme: iz/A'nın bu kadarı


def yonlendirme(A):
    u = -1 + 2 * np.arange(ACI) / ACI
    return np.exp(1j * np.pi * np.outer(u, np.arange(A))) / np.sqrt(A)       # (ACI, A)


def yerel_kovaryans(RD, pencere, koruma):
    N, M, A = RD.shape
    dis = np.einsum("nma,nmb->nmab", RD, np.conj(RD)).reshape(N, M, A * A)
    parca = []
    for yarim in (dis.real, dis.imag):                  # uniform_filter karmaşık sayı almaz
        buyuk = uniform_filter(yarim, (pencere, pencere, 1), mode="wrap") * pencere ** 2
        ic = uniform_filter(yarim, (koruma, koruma, 1), mode="wrap") * koruma ** 2
        parca.append((buyuk - ic) / (pencere ** 2 - koruma ** 2))
    R = (parca[0] + 1j * parca[1]).reshape(N, M, A, A)
    iz = np.trace(R, axis1=2, axis2=3).real / A
    return R + (YUKLEME * iz)[:, :, None, None] * np.eye(A), pencere ** 2 - koruma ** 2


def ters(R):
    """Toplu ters alma (torch, tek iş parçacığı numpy'ye göre çok daha hızlı)."""
    import torch

    return torch.linalg.inv(torch.from_numpy(R.astype(np.complex64))).numpy().astype(np.complex128)


def istatistikler(RD, pencere=9, koruma=5):
    """[AMF, Kelly, ACE] haritaları (her biri (N, M), açı üzerinden en büyük)."""
    N, M, A = RD.shape
    S = yonlendirme(A)
    R, L = yerel_kovaryans(RD, pencere, koruma)
    Ri = ters(R.reshape(-1, A, A))                                            # (NM, A, A)
    x = RD.reshape(-1, A)
    z = (Ri @ x[:, :, None])[:, :, 0]                                         # R^-1 x
    pay = np.abs(z @ np.conj(S).T) ** 2                                       # |s^H R^-1 x|^2
    T = Ri @ S.T                                                              # (NM, A, ACI): R^-1 s
    payda = (np.conj(S).T[None] * T).sum(1).real                              # s^H R^-1 s
    xRx = (np.conj(x) * z).sum(1).real
    amf = pay / payda
    return [amf.max(1).reshape(N, M).astype(np.float32),
            (amf / (L + xRx[:, None])).max(1).reshape(N, M).astype(np.float32),
            (amf / xRx[:, None]).max(1).reshape(N, M).astype(np.float32)]


ADLAR = ["adaptif_amf", "adaptif_kelly", "adaptif_ace"]
