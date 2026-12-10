"""OLCUTLER12.md, müdahale A / A2: karıştırmalı eğitim (yalnız eğitim; en çok 3 iş parçacığı).

Normal Python, OMP_NUM_THREADS=3 ile:  python -X utf8 egit12.py A 1 2 3        (A: eğitimde geniş bant + ton)
                                         python -X utf8 egit12.py A2 1 2 3       (A2: darbeli dışarıda, öbür beş aile içeride)
DUMAN=1 : 3 parça, 1 tur, yalnız hata arama (sonuç değildir; cikti/d12_duman'a yazar).
Çıktı: cikti/d12/f28_16_<tohum>_<kol>.pt. Varsa atlar. Mevcut cikti/d2/*.pt dosyalarına dokunmaz.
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
sys.modules["deney2_sionna"] = d
_tanim.loader.exec_module(d)
d1, p = d.d1, d.p

DUMAN = bool(os.environ.get("DUMAN"))
BANT, A = "f28", 16
KOLLAR = dict(A=["genis_bant", "ton"],
              A2=["genis_bant", "kismi_bant", "ton", "menzil_seridi", "doppler_seridi"])
CIKTI = KOK / "cikti" / ("d12_duman" if DUMAN else "d12")


def isle12e(is_):
    """Bir eğitim parçası (50 sahne): yarısı karıştırmasız, yarısı kol ailelerinden biriyle karıştırılmış. (q genel, hedefler)."""
    sigma2, kol, c, tekrar, tohum = is_
    fam = KOLLAR[kol]
    p.A = A
    d.g.A = A
    z = np.load(d.veri_yolu(BANT, "egitim", c))
    H = z["yanki"][:, :A]
    hed = [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in z["hedefler"]]
    jam = np.load(d.veri_yolu(BANT, "jammer", c % 20))["kanal"][:, :A]       # eğitim havuzu 0-19; değerlendirmede 20+
    jam = jam / np.sqrt((np.abs(jam) ** 2).mean((1, 2), keepdims=True))
    n = len(H)
    q = np.empty((n, p.N, p.M), np.float32)
    for i in range(n):
        rng = np.random.default_rng([tohum, 1, c, 91, i, tekrar])
        aile = None if rng.random() < 0.5 else fam[rng.integers(len(fam))]
        RD = d.sahne_rd(rng, H[i], None if aile is None else jam[i], aile, A, sigma2)
        q[i] = d.k.onisle(RD)[0]
    return q, hed


def egit_tohum(kol, tohum, h):
    import torch

    CIKTI.mkdir(parents=True, exist_ok=True)
    hedef = CIKTI / f"{BANT}_{A}_{tohum}_{kol}.pt"
    if hedef.exists():
        print(f"{kol} tohum {tohum}: var, atlandı", flush=True)
        return
    t0 = time.time()
    sigma2 = d.gurultu_gucu(BANT)
    n_parca = 3 if DUMAN else 60
    parca = list(h.map(isle12e, [(sigma2, kol, c, t, tohum) for t in (0, 1) for c in range(n_parca)]))
    X = np.concatenate([x[0] for x in parca])
    hed = [e for x in parca for e in x[1]]
    del parca
    print(f"{kol} tohum {tohum}: eğitim verisi hazır, {len(X)} sahne ({time.time() - t0:.0f} sn)", flush=True)
    for deneme in range(2):
        m = d.egit(X, hed, tohum + 30 * deneme, "cpu", tur=1 if DUMAN else 12)
        if float(d.ag_haritasi(m, X[:20], "cpu").std()) > 1e-4:
            break
        print("  UYARI: ağ sabit çıktı veriyor, yeniden eğitiliyor", flush=True)
    torch.save(m.state_dict(), hedef)
    print(f"{kol} tohum {tohum}: bitti, deneme {deneme} ({time.time() - t0:.0f} sn)", flush=True)


if __name__ == "__main__":
    import torch

    torch.set_num_threads(3)
    kol = sys.argv[1]
    with cf.ProcessPoolExecutor(3) as h:
        for t in sys.argv[2:]:
            egit_tohum(kol, int(t), h)
