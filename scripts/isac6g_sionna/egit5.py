"""Kampüs sahnesinde ağ eğitimi (ölçütler: OLCUTLER5.md). Eğitim yordamı deney2.py'dekinin aynısıdır.

Normal Python, OMP_NUM_THREADS=1 ile:  python -X utf8 egit5.py TOHUM       (1, 2, 3; aynı anda çalıştırılabilir)
DUMAN=1 : 3 parça, 1 tur; yalnız hata arama.
Çıktı: cikti/d5/kampus_TOHUM_AD.pt (var olan ağ yeniden eğitilmez).
"""
import concurrent.futures as cf
import importlib.util
import json
import os
import pathlib
import sys
import time

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent
_tanim = importlib.util.spec_from_file_location("deney2_sionna", KOK / "deney2.py")
d = importlib.util.module_from_spec(_tanim)
_tanim.loader.exec_module(d)
d1, p, k = d.d1, d.p, d.k

DUMAN = bool(os.environ.get("DUMAN"))
BANT, A = "f28", 16
CIKTI = KOK / "cikti" / ("d5_duman" if DUMAN else "d5")


def isle(is_):
    """deney2.isle'nin eğitim dalı; veri kampüs klasöründen okunur."""
    sigma2, c, tohum, tekrar = is_
    p.A = A
    z = np.load(KOK / "cikti" / "veri5" / BANT / f"egitim_{c:03d}.npz")
    H = z["yanki"][:, :A]
    hed = [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in z["hedefler"]]
    q = np.empty((len(H), 2, p.N, p.M), np.float32)
    for i in range(len(H)):
        rng = np.random.default_rng([tohum, d1.KUME_NO["egitim"], c, 0, i, tekrar, 0])
        RD = d.sahne_rd(rng, H[i], None, None, A, sigma2)
        q[i, 0], q[i, 1] = k.onisle(RD)
    return q, hed


def main(tohum):
    import torch

    torch.set_num_threads(3)
    CIKTI.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    sigma2 = d.gurultu_gucu(BANT)          # cadde deneyiyle aynı gürültü gücü
    with cf.ProcessPoolExecutor(3) as h:
        parca = list(h.map(isle, [(sigma2, c, tohum, t) for t in (0, 1) for c in range(3 if DUMAN else 60)]))
    q = np.concatenate([x[0] for x in parca])
    hed = sum((x[1] for x in parca), [])
    del parca
    print(f"tohum {tohum} | gürültü gücü {sigma2:.3e} | eğitim verisi {len(q)} harita ({time.time() - t0:.0f} sn)", flush=True)
    for sira, ad in enumerate(d.AGLAR):
        dosya = CIKTI / f"kampus_{tohum}_{ad}.pt"
        if dosya.exists():
            continue
        for deneme in range(2):
            print("eğitim:", ad, "deneme", deneme, flush=True)
            m = d.egit(q[:, sira], hed, tohum + 30 * deneme, "cpu", tur=1 if DUMAN else 12)
            if DUMAN or float(d.ag_haritasi(m, q[:20, sira], "cpu").std()) > 1e-4:
                break
            print("  UYARI: ağ sabit çıktı veriyor, yeniden eğitiliyor", flush=True)
        torch.save(m.state_dict(), dosya)
        print(f"kaydedildi: {dosya.name} ({time.time() - t0:.0f} sn)", flush=True)
    print(f"bitti ({time.time() - t0:.0f} sn)", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]))
