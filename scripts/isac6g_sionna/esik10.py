"""Sonradan (post hoc) ek: yanlış-tepe kuyruğu. Hedef gücü dağılımından bağımsız olarak, 0,1 ve 0,01 yanlış-tespit eşiklerinin oranı (dB).
Çıplak gürültü kuyruğu dar (oran küçük); hayalet yankılar kuyruğu uzatıyorsa oran büyük. Yalnız 'kal' sahneleri, 6 klasik dedektör, ağ yok.
python -X utf8 esik10.py   -> cikti/d10/esik.json  (OMP_NUM_THREADS=1; 3 işçi). OLCUTLER10'da yoktur; sonuç SONUC10'da 'sonradan' diye yazılır.
"""
import concurrent.futures as cf
import json
import sys
import time

import numpy as np

import deney10 as x

KOSUL = {  # ad: (veri, gürültü gücü çarpanı dB: sigma2 = s0 * 10^(c/10))
    "veri3_orijinal": ("veri3", 0.0),
    "B2_veri3_+4.86": ("veri3", 4.863),
    "A2_d1_-4.86": ("veri8/d1", -4.863),
}


def main():
    t0 = time.time()
    s0 = x.d.gurultu_gucu(x.BANT)
    cikti = {}
    with cf.ProcessPoolExecutor(3) as h:
        for ad, (veri, c) in KOSUL.items():
            sigma2 = s0 * 10 ** (c / 10)
            parca = list(h.map(x.isle10, [(veri, sigma2, "kal", i, None) for i in range(x.PARCA_SAYISI)]))
            skor = {det: sum((q[2][j] for q in parca), []) for j, det in enumerate(x.KLASIK6)}
            n = len(skor[x.KLASIK6[0]])
            hepsi = np.arange(n)
            satir = {}
            for det in x.KLASIK6:
                e = {fa: float(x.d3.esikli(skor[det], hepsi, fa)) for fa in (0.1, 0.03, 0.01)}
                y = np.concatenate([t[0] for t in skor[det]])
                satir[det] = dict(esik=e, oran_01_001_db=float(10 * np.log10(e[0.01] / e[0.1])),
                                  yanlis_tepe_medyan=float(np.median(y)), oran_001_medyan_db=float(10 * np.log10(e[0.01] / np.median(y))))
            cikti[ad] = satir
            print(ad, {det: round(s["oran_01_001_db"], 2) for det, s in satir.items()}, f"({time.time() - t0:.0f} sn)", flush=True)
    json.dump(cikti, open(x.KOK / "cikti" / "d10" / "esik.json", "w", encoding="utf8"))


if __name__ == "__main__":
    main()
