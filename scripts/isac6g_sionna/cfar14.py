"""Klasik CFAR ailelerinin ayarlanabilir sürümü (OLCUTLER14.md). Eski guclu_klasik.py'ye dokunulmaz.

Ayar = (on, pencere, koruma, tip, komsu):
  on     : "ham" (anten toplamı güç) | "genel" (genel beyazlatma) | "satir_sutun" (menzil satırı + Doppler sütunu beyazlatma)
  pencere, koruma : kare referans penceresi ve dışlanan merkez (koruma) penceresi (tek sayılar)
  tip    : "CA" (hücre ortalaması) | "GO" (menzil ekseninde öndeki/arkadaki yarıların ortalamasının büyüğü)
           | "SO" (aynı, küçüğü) | "OS50" / "OS75" (sıralı istatistik: referans hücrelerin ortanca / %75'lik değeri)
  komsu  : False | True (CFAR'dan önce 3x3 ağırlıklı komşu toplamı; eski 'komsu' dedektörleriyle aynı çekirdek)
Çıktı: istatistik haritası = P / (referans tahmini), (N, M). Pencereler sarmalı (wrap), g.cfar ile aynı kenar kuralı.
"""
import numpy as np
from scipy.ndimage import convolve, correlate, percentile_filter

CEKIRDEK = np.outer([0.5, 1, 0.5], [0.5, 1, 0.5]).astype(np.float32)
TIPLER = ["CA", "GO", "SO", "OS50", "OS75"]
AILE = {"CA": "ca", "GO": "go", "SO": "so", "OS50": "os", "OS75": "os"}      # tuned aile adı (OS'te rütbe de bir ayar)

_onbellek = {}


def _halka(w, gd):
    f = np.ones((w, w), bool)
    c = w // 2
    f[c - gd // 2:c + gd // 2 + 1, c - gd // 2:c + gd // 2 + 1] = False
    return f


def _yarilar(w, gd):
    c, h = w // 2, gd // 2
    ust = np.zeros((w, w), np.float32)
    alt = np.zeros((w, w), np.float32)
    ust[:c - h, :] = 1
    alt[c + h + 1:, :] = 1
    return ust / ust.sum(), alt / alt.sum()


def baz(RD, on, g):
    """RD (N, M, A) -> güç haritası (N, M). g: guclu_klasik modülü (A ayarlı)."""
    if on == "ham":
        return (np.abs(RD) ** 2).sum(2).astype(np.float32)
    if on == "genel":
        return g.genel_beyaz(RD).astype(np.float32)
    return g.satir_sutun_beyaz(RD, 1).astype(np.float32)


def cfar(P, w, gd, tip):
    if tip == "CA":
        return g_cfar(P, w, gd)
    if tip in ("GO", "SO"):
        k = ("y", w, gd)
        if k not in _onbellek:
            _onbellek[k] = _yarilar(w, gd)
        ust, alt = _onbellek[k]
        a, b = correlate(P, ust, mode="wrap"), correlate(P, alt, mode="wrap")
        return P / (np.maximum(a, b) if tip == "GO" else np.minimum(a, b))
    k = ("h", w, gd)
    if k not in _onbellek:
        _onbellek[k] = _halka(w, gd)
    yuzde = 50 if tip == "OS50" else 75
    return P / np.maximum(percentile_filter(P, yuzde, footprint=_onbellek[k], mode="wrap"), 1e-12)


def g_cfar(P, w, gd):
    from scipy.ndimage import uniform_filter
    buyuk = uniform_filter(P, w, mode="wrap") * w ** 2
    ic = uniform_filter(P, gd, mode="wrap") * gd ** 2
    return P / ((buyuk - ic) / (w ** 2 - gd ** 2))


def haritalar(RD, ayarlar, g):
    """ayarlar: [(on, w, gd, tip, komsu)] -> {ayar: (N, M) harita}. Aynı (on, komsu) tabanı bir kez hesaplanır."""
    tabanlar = {}
    cikti = {}
    for a in ayarlar:
        on, w, gd, tip, komsu = a
        if (on, komsu) not in tabanlar:
            if on not in tabanlar:
                tabanlar[on] = baz(RD, on, g)
            tabanlar[(on, komsu)] = convolve(tabanlar[on], CEKIRDEK, mode="wrap") if komsu else tabanlar[on]
        cikti[a] = cfar(tabanlar[(on, komsu)], w, gd, tip).astype(np.float32)
    return cikti
