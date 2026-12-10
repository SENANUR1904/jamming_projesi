"""OLCUTLER6.md'deki betimleyici G-D dağılımı için: cadde ve ilk kampüs yolunun klasik düşüşü, eşik sahnelerinden.

Normal Python, OMP_NUM_THREADS=1 ile:  python -X utf8 dusus6.py       -> cikti/d6/dusus_eski.json
"""
import concurrent.futures as cf
import importlib.util
import json
import pathlib

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent
_tanim = importlib.util.spec_from_file_location("deney4_sionna", KOK / "deney4.py")
d4 = importlib.util.module_from_spec(_tanim)
_tanim.loader.exec_module(d4)
d3, d, g = d4.d3, d4.d, d4.g


def isle(is_):
    return d4.isle(is_)[1:]


def main():
    sigma2 = d.gurultu_gucu("f28")
    cikti = {}
    with cf.ProcessPoolExecutor(6) as h:
        for ad, veri, tohum in [("cadde", "veri3", d4.TOHUM_CADDE), ("kuzey", "veri4", d4.TOHUM_KAMPUS)]:
            parca = list(h.map(isle, [(veri, tohum, sigma2, "kal", c, None) for c in range(20)]))
            n = sum(len(x[0]) for x in parca)
            skor = [sum((x[1][j] for x in parca), []) for j in range(len(g.YONTEM))]
            hepsi = np.arange(n)
            pd = {str(fa): 100 * max(d3.yakalama(t, hepsi, d3.esikli(t, hepsi, fa)) for t in skor) for fa in d3.FA}
            cikti[ad] = dict(klasik=pd, G=pd["0.1"] - pd["0.01"])
            print(ad, {k: round(v, 1) for k, v in pd.items()}, "G", round(cikti[ad]["G"], 1), flush=True)
    json.dump(cikti, open(KOK / "cikti" / "d6" / "dusus_eski.json", "w", encoding="utf8"))


if __name__ == "__main__":
    main()
