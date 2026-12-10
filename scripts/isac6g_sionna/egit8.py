"""Ek-C (OLCUTLER8.md): cadde sahnesi `ag_genel` ağlarını 4-8 tohumlarıyla deney2.py'deki tarifle eğitir (yalnız eğitim).

Normal Python, OMP_NUM_THREADS=1 ile:  python -X utf8 egit8.py 4 5 6 7 8
Çıktı: cikti/d2/f28_16_<tohum>_ag_genel.pt (mevcut tohum 1-3 dosyalarıyla aynı adlandırma). Varsa atlar.
"""
import concurrent.futures as cf
import importlib.util
import pathlib
import sys
import time

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent
_tanim = importlib.util.spec_from_file_location("deney2_sionna", KOK / "deney2.py")
d = importlib.util.module_from_spec(_tanim)
sys.modules["deney2_sionna"] = d          # alt süreçlerin d.isle'yi bulabilmesi için
_tanim.loader.exec_module(d)
d1, p = d.d1, d.p

BANT, A = "f28", 16


def egit_tohum(tohum, h):
    import torch

    hedef = d.CIKTI / f"{BANT}_{A}_{tohum}_ag_genel.pt"
    if hedef.exists():
        print(f"tohum {tohum}: var, atlandı", flush=True)
        return
    t0 = time.time()
    sigma2 = d.gurultu_gucu(BANT)
    temel = (BANT, A, sigma2)
    parca = list(h.map(d.isle, [(*temel, "egitim", c, None, tohum, t, False, None) for t in (0, 1) for c in range(60)]))
    egitim = d1.topla(parca)
    print(f"tohum {tohum}: eğitim verisi hazır ({time.time() - t0:.0f} sn)", flush=True)
    sira = d.AGLAR.index("ag_genel")
    for deneme in range(2):
        m = d.egit(egitim[0][:, sira], egitim[1], tohum + 30 * deneme, "cpu", tur=12)
        if float(d.ag_haritasi(m, egitim[0][:20, sira], "cpu").std()) > 1e-4:
            break
        print("  UYARI: ağ sabit çıktı veriyor, yeniden eğitiliyor", flush=True)
    torch.save(m.state_dict(), hedef)
    print(f"tohum {tohum}: bitti, deneme {deneme} ({time.time() - t0:.0f} sn)", flush=True)


if __name__ == "__main__":
    import torch

    torch.set_num_threads(6)
    with cf.ProcessPoolExecutor(6) as h:
        for t in sys.argv[1:]:
            egit_tohum(int(t), h)
