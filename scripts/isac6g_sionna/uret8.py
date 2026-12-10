"""Ek-A ve Ek-D için cadde sahnesi değişkenleri (ölçütler: OLCUTLER8.md). uret3.py ile AYNI araba yerleşimleri.

Sionna RT kurulu ortamın Python'uyla:  python -X utf8 uret8.py d1 | s01 | s06        (DUMAN=1: yalnız bir parça)
  d1  : ışın derinliği 1 (yalnız doğrudan geri yansıma), saçılma 0,3
  s01 : derinlik 3, saçılma katsayısı 0,1
  s06 : derinlik 3, saçılma katsayısı 0,6
Çıktı: cikti/veri8/<ad>/f28/ (kal_000-019, test_000-019). Karıştırıcı kanalları veri3'ten alınır (burada üretilmez).
"""
import json
import os
import pathlib
import sys
import time

import numpy as np

import uret as u
import uret2 as u2

DEGISKEN = dict(d1=dict(derinlik=1, sacilma=0.3), s01=dict(derinlik=3, sacilma=0.1), s06=dict(derinlik=3, sacilma=0.6))
ADET = dict(kal=1000, test=1000)
YENI = 20261203          # uret3 ile aynı tohum kökü -> aynı araba yerleşimleri
DUMAN = bool(os.environ.get("DUMAN"))
MOBIL = bool(os.environ.get("MOBIL"))   # yalnız Doppler'i sıfır olmayan yollar (sonucu değiştirmez; s06 kalan kısmı için)


def yanki(s, coz, tohum, derinlik):
    """u2.yanki ile aynı; yalnız max_depth parametreli."""
    paths = coz(s, max_depth=derinlik, samples_per_src=u2.YOL_ORNEGI, los=False, specular_reflection=True,
                diffuse_reflection=True, refraction=False, synthetic_array=True, seed=tohum)
    a, tau = paths.cir(normalize_delays=False, out_type="numpy")
    a, tau, fd = a[0, :, 0, 0, :, 0], np.array(tau)[0, 0], np.array(paths.doppler)[0, 0]
    ok = tau > 0
    if MOBIL:                       # durağan yollar ortalama çıkarmada tam silinir (uret7 ile aynı); s06 için hız
        ok &= np.abs(fd) > 1e-3
    if not ok.any():
        return np.zeros((u.A, u.N, u.M), np.complex64), 0
    a, tau, fd = a[:, ok].astype(np.complex64), tau[ok], fd[ok]
    E = np.exp(-2j * np.pi * np.outer(u.FREKANS, tau)).astype(np.complex64)
    D = np.exp(2j * np.pi * np.outer(np.arange(u.M) * u.TS, fd)).astype(np.complex64).T
    cikti = np.empty((u.A, u.N, u.M), np.complex64)
    for i in range(0, u.A, 4):
        sol = (a[i:i + 4, None, :] * E[None]).reshape(-1, E.shape[1])
        cikti[i:i + 4] = (sol @ D).reshape(-1, u.N, u.M)
    return cikti, int(ok.sum())


def calistir(ad):
    ayar = DEGISKEN[ad]
    u2.ayarla("f28")
    u.CIKTI = pathlib.Path(__file__).resolve().parent / "cikti" / ("veri8_duman" if DUMAN else "veri8") / ad / "f28"
    u.CIKTI.mkdir(parents=True, exist_ok=True)
    s, arabalar = u.sahne_kur()
    for m in s.radio_materials.values():
        m.scattering_coefficient = ayar["sacilma"]
    coz = u.rt.PathSolver()
    t0 = time.time()
    for sira, (kume, n) in enumerate(ADET.items()):
        for p0 in range(0, u.PARCA if DUMAN else n, u.PARCA):
            dosya = u.CIKTI / f"{kume}_{p0 // u.PARCA:03d}.npz"
            if dosya.exists():
                continue
            rng = np.random.default_rng([YENI, sira, p0])
            H, hed, yol = [], [], []
            for i in range(u.PARCA):
                h = u.arabalari_yerlestir(s, arabalar, rng)
                Y, adet = yanki(s, coz, 100_000 * (sira + 1) + p0 + i, ayar["derinlik"])
                H.append(Y)
                hed.append(json.dumps(h))
                yol.append(adet)
            np.savez(dosya, yanki=np.stack(H), hedefler=np.array(hed), yol=np.array(yol))
            print(f"{ad} {kume} {p0 + u.PARCA}/{n} | {time.time() - t0:.0f} sn | ortalama yol {np.mean(yol):.0f}", flush=True)
    (u.CIKTI.parent / "bitti").write_text("tamam")
    print(f"{ad} bitti | {time.time() - t0:.0f} sn", flush=True)


if __name__ == "__main__":
    calistir(sys.argv[1])
