"""Ek-B pencere seçimi (OLCUTLER8.md): veri2 cadde sahnesi egitim_000-003 (200 sahne), dört ana koşul, eşit yanlış tespit 0,03.

Normal Python, OMP_NUM_THREADS=1 ile:  python -X utf8 ayar8.py
Çıktı: cikti/d8/pencere.json (seçilen (pencere, koruma)) ve cikti/d8/ayar.json (tüm seçenekler).
"""
import concurrent.futures as cf
import importlib.util
import json
import pathlib
import sys
import time

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent
_tanim = importlib.util.spec_from_file_location("deney3_sionna", KOK / "deney3.py")
d3 = importlib.util.module_from_spec(_tanim)
sys.modules["deney3_sionna"] = d3
_tanim.loader.exec_module(d3)
d, d1, p, g = d3.d, d3.d1, d3.p, d3.g
import adaptif as ad  # noqa: E402

A, BANT = 16, "f28"
SECENEK = [(9, 5), (13, 5), (17, 9)]
DORT = ["test", "genis_bant", "kismi_bant", "ton"]
TOHUM = 21                                   # gürültü/dalga biçimi çekimi (değerlendirmede 9, kampüste 11/17)


def isle(is_):
    sigma2, pencere, koruma, ad_, c = is_
    p.A = g.A = A
    z = np.load(d.veri_yolu(BANT, "egitim", c))
    H = z["yanki"][:, :A]
    hed = [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in z["hedefler"]]
    jam = None
    aile = None if ad_ == "test" else ad_
    if aile is not None:
        sira = d1.AILE_NO[aile] - 1
        jam = np.load(d.veri_yolu(BANT, "jammer", (1000 + 1000 * sira) // 50 + c))["kanal"][:, :A]
        jam = jam / np.sqrt((np.abs(jam) ** 2).mean((1, 2), keepdims=True))
    istat = [np.empty((len(H), p.N, p.M), np.float32) for _ in ad.ADLAR]
    for i in range(len(H)):
        rng = np.random.default_rng([TOHUM, d1.KUME_NO["egitim"], c, d1.AILE_NO.get(aile, 0), i])
        RD = d.sahne_rd(rng, H[i], None if jam is None else jam[i], aile, A, sigma2)
        for j, S in enumerate(ad.istatistikler(RD, pencere, koruma)):
            istat[j][i] = S
    return [d3.sahne_basi(S, hed) for S in istat]


def main():
    t0 = time.time()
    sigma2 = d.gurultu_gucu(BANT)
    sonuc = {}
    with cf.ProcessPoolExecutor(8) as h:
        for pencere, koruma in SECENEK:
            for ad_ in DORT:
                parca = list(h.map(isle, [(sigma2, pencere, koruma, ad_, c) for c in range(4)]))
                for j, det in enumerate(ad.ADLAR):
                    t = sum((x[j] for x in parca), [])
                    n = len(t)
                    hepsi = np.arange(n)
                    sonuc[f"{pencere}_{koruma}|{ad_}|{det}"] = 100 * d3.yakalama(t, hepsi, d3.esikli(t, hepsi, 0.03))
            print(f"pencere {pencere}/{koruma} bitti ({time.time() - t0:.0f} sn)", flush=True)
    skor = {}
    for pencere, koruma in SECENEK:
        en_iyi = [max(sonuc[f"{pencere}_{koruma}|{a}|{det}"] for det in ad.ADLAR) for a in DORT]
        skor[f"{pencere}_{koruma}"] = float(np.mean(en_iyi))
    secilen = max(SECENEK, key=lambda s: skor[f"{s[0]}_{s[1]}"])
    out = pathlib.Path(KOK / "cikti" / "d8")
    out.mkdir(parents=True, exist_ok=True)
    json.dump(dict(sonuc=sonuc, skor=skor), open(out / "ayar.json", "w", encoding="utf8"))
    json.dump(dict(pencere=secilen[0], koruma=secilen[1]), open(out / "pencere.json", "w"))
    print("seçenek skorları (dört koşul ortalaması, en iyi uyarlanabilir):", skor, "-> seçilen", secilen, flush=True)


if __name__ == "__main__":
    main()
