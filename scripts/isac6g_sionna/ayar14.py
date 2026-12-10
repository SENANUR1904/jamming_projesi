"""Klasik CFAR ailelerinin ayarı (OLCUTLER14.md): yalnız veri2 eğitim sahneleri, iki aşama (ayar11.py ile aynı düzen).

  python -X utf8 ayar14.py a1     aşama 1: egitim_000-001, tüm ızgara (120 ayar), aile başına en iyi 3 -> cikti/d14/ayar_a1.json
  python -X utf8 ayar14.py a2     aşama 2: egitim_004-007 (taze), finalistler -> cikti/d14/ayar_a2.json, ayar_secilen.json
OMP_NUM_THREADS=1, 3 işçi. Parça sonuçları cikti/d14/ayar_tmp/ içinde saklanır (kesilirse kaldığı yerden sürer).
Seçim ölçütü: dört ana koşulda (kendi sahnelerinden ayarlanan eşik) harita başına 0,03 yanlış tespitte ortalama yakalama.
"""
import concurrent.futures as cf
import importlib.util
import itertools
import json
import pathlib
import pickle
import sys
import time

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent
_tanim = importlib.util.spec_from_file_location("deney3_sionna", KOK / "deney3.py")
d3 = importlib.util.module_from_spec(_tanim)
sys.modules["deney3_sionna"] = d3
_tanim.loader.exec_module(d3)
d, d1, p, g = d3.d, d3.d1, d3.p, d3.g
import cfar14 as c14  # noqa: E402

A, BANT = 16, "f28"
DORT = ["test", "genis_bant", "kismi_bant", "ton"]
TOHUM = 21
ON = ["ham", "genel", "satir_sutun"]
PENCERE = [(11, 5), (15, 7), (21, 9), (31, 11)]
KOMSU = [False, True]
AILELER = ["ca", "go", "so", "os"]
FA = 0.03
CIKTI = KOK / "cikti" / "d14"
TMP = CIKTI / "ayar_tmp"


def anahtarlar_a1():
    return [(on, w, gd, tip, ks) for on, (w, gd), tip, ks in itertools.product(ON, PENCERE, c14.TIPLER, KOMSU)]


def aile_of(a):
    return c14.AILE[a[3]]


def sahne_basi(S, hed):
    y, hs, _ = p.tepeler(S[None], [hed])
    return (-np.sort(-y)[:48], hs)


def isle(is_):
    kume_c, aile, c, i0, i1, anahtarlar, klasik = is_
    ad = f"{kume_c}_{aile}_{c}_{i0}_{i1}.pkl"
    dosya = TMP / ad
    if dosya.exists():
        return pickle.load(open(dosya, "rb"))
    import torch

    torch.set_num_threads(1)
    p.A = g.A = A
    sigma2 = d.gurultu_gucu(BANT)
    z = np.load(d.veri_yolu(BANT, "egitim", c))
    H = z["yanki"][:, :A]
    hed = [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in z["hedefler"]]
    jam = None
    aile_ = None if aile == "test" else aile
    if aile_ is not None:
        sira = d1.AILE_NO[aile_] - 1
        jam = np.load(d.veri_yolu(BANT, "jammer", (1000 + 1000 * sira) // 50 + c))["kanal"][:, :A]
        jam = jam / np.sqrt((np.abs(jam) ** 2).mean((1, 2), keepdims=True))
    sonuc = {}
    for i in range(i0, i1):
        rng = np.random.default_rng([TOHUM, d1.KUME_NO["egitim"], c, d1.AILE_NO.get(aile_, 0), i])
        RD = d.sahne_rd(rng, H[i], None if jam is None else jam[i], aile_, A, sigma2)
        if klasik:
            for j, S in enumerate(g.istatistikler(RD)):
                sonuc.setdefault(("klasik", g.YONTEM[j]), []).append(sahne_basi(S, hed[i]))
        hm = c14.haritalar(RD, anahtarlar, g)
        for a, S in hm.items():
            sonuc.setdefault(a, []).append(sahne_basi(S, hed[i]))
    TMP.mkdir(parents=True, exist_ok=True)
    pickle.dump(sonuc, open(dosya, "wb"))
    return sonuc


def calistir(kume_c, chunklar, anahtarlar, klasik, bolum):
    isler = []
    for aile in DORT:
        for c in chunklar:
            for k in range(bolum):
                isler.append((kume_c, aile, c, 50 * k // bolum, 50 * (k + 1) // bolum, anahtarlar, klasik))
    t0 = time.time()
    tum = {}
    with cf.ProcessPoolExecutor(3) as h:
        for sira, (is_, sonuc) in enumerate(zip(isler, h.map(isle, isler))):
            aile = is_[1]
            for a, t in sonuc.items():
                tum.setdefault(a, {}).setdefault(aile, []).extend(t)
            print(f"iş {sira + 1}/{len(isler)} bitti ({time.time() - t0:.0f} sn)", flush=True)
    return tum


def puan(tum, fa=FA):
    cikti = {}
    for a, kosullar in tum.items():
        pd = {}
        for aile, t in kosullar.items():
            hepsi = np.arange(len(t))
            pd[aile] = 100 * d3.yakalama(t, hepsi, d3.esikli(t, hepsi, fa))
        cikti[a] = (float(np.mean([pd[x] for x in DORT])), pd)
    return cikti


def ad_(a):
    return "|".join(str(x) for x in a)


def a1():
    anahtarlar = anahtarlar_a1()
    print(f"aşama 1: {len(anahtarlar)} ayar", flush=True)
    tum = calistir("a1", [0, 1], anahtarlar, False, 2)
    pz = puan(tum)
    pz01 = puan(tum, 0.01)
    finalist = {}
    for aile in AILELER:
        sira = sorted((a for a in pz if aile_of(a) == aile), key=lambda a: -pz[a][0])
        finalist[aile] = [list(a) for a in sira[:3]]
        print(aile, "aşama 1 ilk 6:")
        for a in sira[:6]:
            print(f"   {pz[a][0]:5.1f} (0,01: {pz01[a][0]:5.1f}) {ad_(a)}  " + " ".join(f"{k}:{v:.1f}" for k, v in pz[a][1].items()), flush=True)
    CIKTI.mkdir(parents=True, exist_ok=True)
    json.dump(dict(puan={ad_(a): v for a, v in pz.items()}, puan_fa001={ad_(a): v for a, v in pz01.items()}, finalist=finalist),
              open(CIKTI / "ayar_a1.json", "w", encoding="utf8"))


def a2_():
    f = json.load(open(CIKTI / "ayar_a1.json", encoding="utf8"))["finalist"]
    anahtarlar = [tuple(x) for aile in AILELER for x in f[aile]]
    print(f"aşama 2: {len(anahtarlar)} ayar", flush=True)
    tum = calistir("a2", [4, 5, 6, 7], anahtarlar, True, 5)
    pz = puan(tum)
    pz01 = puan(tum, 0.01)
    secilen = {}
    for aile in AILELER:
        aday = [tuple(x) for x in f[aile]]                      # sıra: aşama 1 sırası; eşitlikte (<=0,5) ilk
        sira = sorted(aday, key=lambda a: -pz[a][0])
        en = sira[0]
        secilen[aile] = dict(on=en[0], pencere=en[1], koruma=en[2], tip=en[3], komsu=en[4],
                             puan_a2=pz[en][0], puan_a2_fa001=pz01[en][0])
        print(aile, "aşama 2:")
        for a in sira:
            print(f"   {pz[a][0]:5.1f} (0,01: {pz01[a][0]:5.1f}) {ad_(a)}  " + " ".join(f"{k}:{v:.1f}" for k, v in pz[a][1].items()), flush=True)
        print("   SEÇİLEN:", ad_(en), flush=True)
    print("bağlam (aşama 2 sahneleri, 0,03): eski altı klasik")
    for a, v in sorted(pz.items(), key=lambda x: -x[1][0]):
        if a[0] == "klasik":
            print(f"   {v[0]:5.1f} (0,01: {pz01[a][0]:5.1f}) {ad_(a)}  " + " ".join(f"{k}:{x:.1f}" for k, x in v[1].items()), flush=True)
    json.dump(dict(puan={ad_(a): v for a, v in pz.items()}, puan_fa001={ad_(a): v for a, v in pz01.items()}),
              open(CIKTI / "ayar_a2.json", "w", encoding="utf8"))
    json.dump(secilen, open(CIKTI / "ayar_secilen.json", "w", encoding="utf8"), indent=1)


if __name__ == "__main__":
    {"a1": a1, "a2": a2_}[sys.argv[1]]()
