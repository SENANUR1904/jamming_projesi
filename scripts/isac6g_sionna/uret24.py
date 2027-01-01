"""Doğrulayıcı (onaylayıcı) deney için YENİ sahneler (ölçütler: OLCUTLER24.md). uret3.py ile aynı fizik ve aynı kurgu; yalnız yeni tohumlar.

Sionna RT kurulu ortamın Python'uyla:  python -X utf8 uret24.py f28
Çıktı: cikti/veri24/BANT/ (kal_000-019, test_000-019, jammer_020-139). Kaldığı yerden devam eder.
"""
import json
import pathlib
import sys
import time

import numpy as np

import uret as u
import uret2 as u2

ADET = dict(kal=1000, test=1000)
YENI = 20270102          # veri3 (20261203) ve veri2 üretimlerinde kullanılmayan tohum kökü
SIONNA_KAYMA = 50_000_000  # Sionna yol çözücü tohumlarını da eskilerden ayırır


def calistir(bant):
    u2.ayarla(bant)
    u.CIKTI = pathlib.Path(__file__).resolve().parent / "cikti" / "veri24" / bant
    u.CIKTI.mkdir(parents=True, exist_ok=True)
    s, arabalar = u.sahne_kur()
    coz = u.rt.PathSolver()
    t0 = time.time()
    for sira, (kume, n) in enumerate(ADET.items()):
        for p0 in range(0, n, u.PARCA):
            dosya = u.CIKTI / f"{kume}_{p0 // u.PARCA:03d}.npz"
            if dosya.exists():
                continue
            rng = np.random.default_rng([YENI, sira, p0])
            H, hed = [], []
            for i in range(u.PARCA):
                h = u.arabalari_yerlestir(s, arabalar, rng)
                H.append(u2.yanki(s, coz, SIONNA_KAYMA + 100_000 * (sira + 1) + p0 + i)[0])
                hed.append(json.dumps(h))
            np.savez(dosya, yanki=np.stack(H), hedefler=np.array(hed))
            print(f"{bant} {kume} {p0 + u.PARCA}/{n} | {time.time() - t0:.0f} sn", flush=True)
    # test aileleri için karıştırıcı kanalları (deney2.py ile aynı parça numaraları: 20-139)
    for p0 in range(1000, u.SALDIRI["adet"], u.PARCA):
        dosya = u.CIKTI / f"jammer_{p0 // u.PARCA:03d}.npz"
        if dosya.exists():
            continue
        rng = np.random.default_rng([YENI, 9, p0])
        G, K, i = [], [], 0
        while len(G) < u.PARCA:
            g, k = u.jammer_kanali(s, coz, rng, SIONNA_KAYMA + 500_000 + p0 * 7 + i)
            i += 1
            if g is not None:
                G.append(g)
                K.append(k)
        np.savez(dosya, kanal=np.stack(G), konum=np.array(K))
    print(f"{bant} bitti | {time.time() - t0:.0f} sn", flush=True)


if __name__ == "__main__":
    calistir(sys.argv[1])
