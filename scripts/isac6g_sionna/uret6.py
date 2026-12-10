"""Kampüsün öbür yolları için veri (ölçütler: OLCUTLER6.md), 28 GHz, 16 anten.

Sahne kodu docs/taslak/dergi altındadır (yalnız yerel; kampüs modeli depoda değildir).
Sionna RT kurulu ortamın Python'uyla:  python -X utf8 uret6.py            (y1-y4 sırayla; kaldığı yerden devam eder)
DUMAN=1 : yalnız y1'den birer parça.
Çıktı: cikti/veri6/<nokta>/f28/ (jammer, kal, test) ve cikti/veri6/<nokta>.bitti
"""
import json
import os
import pathlib
import sys
import time

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(KOK.parents[1] / "docs" / "taslak" / "dergi"))
import uret4 as u4  # noqa: E402
from uret4 import ks, u, u2  # noqa: E402
import kampus_yol_sahne as ky  # noqa: E402

DUMAN = bool(os.environ.get("DUMAN"))
NOKTALAR = ["y1"] if DUMAN else ["y1", "y2", "y3", "y4"]
ADET = dict(kal=1000, test=1000)
AILE_NO = dict(genis_bant=1, kismi_bant=2, ton=4)          # pilot.AILELER sırasındaki numaralar
YENI = 20261206
VERI = "veri6_duman" if DUMAN else "veri6"


def uret(sira_no, ad):
    k = ky.KampusYol(ad)
    s, arabalar = ks.sahne_kur(k)
    coz = ks.rt.PathSolver()
    cikti = KOK / "cikti" / VERI / ad / "f28"
    cikti.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    red = 0
    for no in AILE_NO.values():
        for c in range(1 if DUMAN else 20):
            p0 = 1000 + 1000 * (no - 1) + c * u.PARCA
            dosya = cikti / f"jammer_{p0 // u.PARCA:03d}.npz"
            if dosya.exists():
                continue
            rng = np.random.default_rng([YENI, sira_no, 9, p0])
            G, K, i = [], [], 0
            while len(G) < u.PARCA:
                g, konum = u4.jammer_kanali(k, s, coz, rng, 900_000 + sira_no * 100_000 + p0 * 7 + i)
                i += 1
                assert i < 40 * u.PARCA, "karıştırıcıdan yol bulunamıyor"
                if g is not None:
                    G.append(g)
                    K.append(konum)
            red += i - u.PARCA
            np.savez(dosya, kanal=np.stack(G), konum=np.array(K))
    print(f"{ad} jammer bitti | yolu olmadığı için yeniden çekilen {red} | {time.time() - t0:.0f} sn", flush=True)
    for sira, (kume, n) in enumerate(ADET.items()):
        for p0 in range(0, u.PARCA if DUMAN else n, u.PARCA):
            dosya = cikti / f"{kume}_{p0 // u.PARCA:03d}.npz"
            if dosya.exists():
                continue
            rng = np.random.default_rng([YENI, sira_no, sira, p0])
            H, hed, yol = [], [], []
            for i in range(u.PARCA):
                h = ks.arabalari_yerlestir(k, s, arabalar, rng)
                yanki, adet = u2.yanki(s, coz, 100_000 * (sira + 1) + p0 + i)
                H.append(yanki)
                yol.append(adet)
                hed.append(json.dumps(h))
            gecici = dosya.with_name("_" + dosya.name)
            np.savez(gecici, yanki=np.stack(H), hedefler=np.array(hed), yol_sayisi=np.array(yol))
            gecici.rename(dosya)
            print(f"{ad} {kume} {p0 + u.PARCA}/{n} | {time.time() - t0:.0f} sn", flush=True)
    (KOK / "cikti" / VERI / f"{ad}.bitti").write_text("tamam\n")
    print(f"{ad} bitti | {time.time() - t0:.0f} sn", flush=True)


if __name__ == "__main__":
    u2.ayarla("f28")
    for sira_no, ad in enumerate(NOKTALAR, 1):
        if not (KOK / "cikti" / VERI / f"{ad}.bitti").exists():
            uret(sira_no, ad)
