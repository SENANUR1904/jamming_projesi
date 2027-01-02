"""Deney 32 (OLCUTLER32.md) için TAZE sahneler (veri32): 3000 kal + 3000 test + 3 ana karıştırıcı ailesi x 3000 kanal. uret24.py ile aynı fizik ve kurgu; yalnız yeni tohumlar ve sayılar.

Sionna RT kurulu ortamın Python'uyla:  python -X utf8 uret32.py f28         (DUMAN=1: 50+50 sahne, aile başına 50 kanal, cikti/veri32_duman; hata arama)
Çıktı: cikti/veri32/BANT/ (kal_000-059, test_000-059, jammer_000-179: aile sırası genis_bant, kismi_bant, ton; aile f için dosya f*60 + c). Kaldığı yerden devam eder.
"""
import json
import os
import pathlib
import sys
import time

import numpy as np

import uret as u
import uret2 as u2

DUMAN = bool(os.environ.get("DUMAN"))
N_SAHNE = 50 if DUMAN else 3000
ADET = dict(kal=N_SAHNE, test=N_SAHNE)
AILELER3 = ["genis_bant", "kismi_bant", "ton"]
YENI = 20270103          # veri3 (20261203), veri24 (20270102) ve veri2 üretimlerinde kullanılmayan tohum kökü
SIONNA_KAYMA = 150_000_000  # Sionna yol çözücü tohumlarını da eskilerden (50 000 000 dahil) ayırır


def calistir(bant):
    u2.ayarla(bant)
    u.CIKTI = pathlib.Path(__file__).resolve().parent / "cikti" / ("veri32_duman" if DUMAN else "veri32") / bant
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
    # test aileleri için karıştırıcı kanalları: her ana aile için N_SAHNE kanal; aile f (0,1,2) için dosya f*(N_SAHNE//PARCA) + c
    toplam = len(AILELER3) * N_SAHNE
    for p0 in range(0, toplam, u.PARCA):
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
        print(f"{bant} jammer {p0 + u.PARCA}/{toplam} | {time.time() - t0:.0f} sn", flush=True)
    print(f"{bant} bitti | {time.time() - t0:.0f} sn", flush=True)


if __name__ == "__main__":
    calistir(sys.argv[1])
