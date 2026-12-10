"""Yerinde eğitim verisi (ölçütler: OLCUTLER5.md): kampüs sahnesi, 28 GHz, 16 anten; yeni çekimler.

Sionna RT kurulu ortamın Python'uyla:  python -X utf8 uret5.py
Çıktı: cikti/veri5/f28/ (egitim_000-059, jammer_020-139, kal_000-019, test_000-019). Kaldığı yerden devam eder.
"""
import json
import time

import numpy as np

import uret4 as u4
from uret4 import KOK, ks, u, u2

ADET = dict(egitim=3000, kal=1000, test=1000)
YENI = 20261205


def calistir():
    u2.ayarla("f28")
    cikti = KOK / "cikti" / "veri5" / "f28"
    cikti.mkdir(parents=True, exist_ok=True)
    k = ks.Kampus()
    s, arabalar = ks.sahne_kur(k)
    coz = ks.rt.PathSolver()
    t0 = time.time()

    def kume_uret(sira, kume):
        for p0 in range(0, ADET[kume], u.PARCA):
            dosya = cikti / f"{kume}_{p0 // u.PARCA:03d}.npz"
            if dosya.exists():
                continue
            rng = np.random.default_rng([YENI, sira, p0])
            H, hed = [], []
            for i in range(u.PARCA):
                h = ks.arabalari_yerlestir(k, s, arabalar, rng)
                H.append(u2.yanki(s, coz, 100_000 * (sira + 1) + p0 + i)[0])
                hed.append(json.dumps(h))
            gecici = dosya.with_name("_" + dosya.name)
            np.savez(gecici, yanki=np.stack(H), hedefler=np.array(hed))
            gecici.rename(dosya)
            print(f"{kume} {p0 + u.PARCA}/{ADET[kume]} | {time.time() - t0:.0f} sn", flush=True)

    kume_uret(0, "egitim")
    for p0 in range(1000, u.SALDIRI["adet"], u.PARCA):
        dosya = cikti / f"jammer_{p0 // u.PARCA:03d}.npz"
        if dosya.exists():
            continue
        rng = np.random.default_rng([YENI, 9, p0])
        G, K, i = [], [], 0
        while len(G) < u.PARCA:
            g, konum = u4.jammer_kanali(k, s, coz, rng, 700_000 + p0 * 7 + i)
            i += 1
            if g is not None:
                G.append(g)
                K.append(konum)
        np.savez(dosya, kanal=np.stack(G), konum=np.array(K))
    print(f"jammer bitti | {time.time() - t0:.0f} sn", flush=True)
    kume_uret(1, "kal")
    kume_uret(2, "test")
    print(f"bitti | {time.time() - t0:.0f} sn", flush=True)


if __name__ == "__main__":
    calistir()
