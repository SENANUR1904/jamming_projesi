"""Uyarlanabilir dedektörlerin ayarı (OLCUTLER11.md): yalnız veri2 eğitim sahneleri, iki aşama.

  python -X utf8 ayar11.py a1     aşama 1: egitim_000-001, tüm ızgara (756 ayar), aile başına en iyi 2 -> cikti/d11/ayar_a1.json
  python -X utf8 ayar11.py a2     aşama 2: egitim_004-007 (taze), finalistler x açı ızgarası -> cikti/d11/ayar_a2.json, ayar_secilen.json
OMP_NUM_THREADS=1, 3 işçi. Parça sonuçları cikti/d11/ayar_tmp/ içinde saklanır (kesilirse kaldığı yerden sürer).
Seçim ölçütü: dört ana koşulda (kendi sahnelerinden ayarlanan eşik) harita başına 0,03 yanlış tespitte ortalama yakalama.
"""
import concurrent.futures as cf
import importlib.util
import itertools
import json
import os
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
import adaptif2 as a2  # noqa: E402

A, BANT = 16, "f28"
DORT = ["test", "genis_bant", "kismi_bant", "ton"]
TOHUM = 21
ON = ["ham", "genel", "satir_sutun"]
PENCERE = [(9, 5), (13, 5), (17, 9)]
YUKLEME = [1e-3, 1e-2, 1e-1, 1.0]
TOPLA = ["max", "ort"]
SON = ["yok", "k3", "k3c"]
AILELER = ["amf", "kelly", "ace", "mah"]
FA = 0.03
CIKTI = KOK / "cikti" / "d11"
TMP = CIKTI / "ayar_tmp"


def anahtarlar_a1():
    """Ayar = (dedektör, on, pencere, koruma, yükleme, aci, topla, son)."""
    k = []
    for on, (pe, ko), yk, so in itertools.product(ON, PENCERE, YUKLEME, SON):
        for dd in AILELER:
            if dd == "mah":
                k.append((dd, on, pe, ko, yk, 32, None, so))
            else:
                k += [(dd, on, pe, ko, yk, 32, t, so) for t in TOPLA]
    return k


def gruplar(anahtarlar):
    gr = {}
    for dd, on, pe, ko, yk, aci, t, so in anahtarlar:
        gr.setdefault((on, pe, ko, aci), []).append((dd, yk, t, so))
    return gr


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
    gr = gruplar(anahtarlar)
    sonuc = {}
    for i in range(i0, i1):
        rng = np.random.default_rng([TOHUM, d1.KUME_NO["egitim"], c, d1.AILE_NO.get(aile_, 0), i])
        RD = d.sahne_rd(rng, H[i], None if jam is None else jam[i], aile_, A, sigma2)
        if klasik:
            for j, S in enumerate(g.istatistikler(RD)):
                sonuc.setdefault(("klasik", g.YONTEM[j]), []).append(sahne_basi(S, hed[i]))
        for (on, pe, ko, aci), liste in gr.items():
            yk = sorted({x[1] for x in liste})
            ts = sorted({x[2] for x in liste if x[2] is not None})
            so = sorted({x[3] for x in liste})
            dd_ = sorted({x[0] for x in liste})
            hm = a2.haritalar(RD, on, pe, ko, yk, aci, ts or ["max"], so, dd_)
            for dd, y_, t, s_ in liste:
                sonuc.setdefault((dd, on, pe, ko, y_, aci, t, s_), []).append(sahne_basi(hm[(dd, y_, t, s_)], hed[i]))
    TMP.mkdir(parents=True, exist_ok=True)
    pickle.dump(sonuc, open(dosya, "wb"))
    return sonuc


def calistir(kume_c, chunklar, anahtarlar, klasik, bolum):
    """Tüm (koşul, parça, dilim) işleri; döndürür: {anahtar: {koşul: [sahne listesi]}}"""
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
    """{anahtar: (ortalama yakalama %, {koşul: yakalama %})}"""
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
    print(f"aşama 1: {len(anahtarlar)} ayar, gruplar {len(gruplar(anahtarlar))}", flush=True)
    tum = calistir("a1", [0, 1], anahtarlar, False, 2)
    pz = puan(tum)
    pz01 = puan(tum, 0.01)
    finalist = {}
    for aile in AILELER:
        sira = sorted((a for a in pz if a[0] == aile), key=lambda a: -pz[a][0])
        finalist[aile] = [list(a) for a in sira[:2]]
        print(aile, "aşama 1 ilk 5:")
        for a in sira[:5]:
            print(f"   {pz[a][0]:5.1f} (0,01: {pz01[a][0]:5.1f}) {ad_(a)}  " + " ".join(f"{k}:{v:.1f}" for k, v in pz[a][1].items()), flush=True)
    CIKTI.mkdir(parents=True, exist_ok=True)
    json.dump(dict(puan={ad_(a): v for a, v in pz.items()}, puan_fa001={ad_(a): v for a, v in pz01.items()}, finalist=finalist),
              open(CIKTI / "ayar_a1.json", "w", encoding="utf8"))


def a2_():
    f = json.load(open(CIKTI / "ayar_a1.json", encoding="utf8"))["finalist"]
    anahtarlar = []
    for aile in AILELER:
        for dd, on, pe, ko, yk, aci, t, so in f[aile]:
            for ac in ([32] if aile == "mah" else [32, 16, 64]):
                anahtarlar.append((dd, on, pe, ko, yk, ac, t, so))
    for dd in ("amf", "kelly", "ace"):                                   # SONUC8'deki ayar (bağlam)
        anahtarlar.append((dd, "ham", 9, 5, 1e-2, 32, "max", "yok"))
    anahtarlar = list(dict.fromkeys(anahtarlar))
    print(f"aşama 2: {len(anahtarlar)} ayar, gruplar {len(gruplar(anahtarlar))}", flush=True)
    tum = calistir("a2", [4, 5, 6, 7], anahtarlar, True, 5)
    pz = puan(tum)
    pz01 = puan(tum, 0.01)
    finalist_ac = {a: [tuple(x[:5]) + tuple(x[6:]) for x in f[a]] for a in AILELER}
    secilen = {}
    for aile in AILELER:
        aday = [a for a in anahtarlar if a[0] == aile and a[:5] + a[6:] in finalist_ac[aile]]       # sıra: aşama 1 sırası, aci 32 önce
        sira = sorted(aday, key=lambda a: -pz[a][0])           # sorted kararlı: eşitlikte yukarıdaki sıra korunur
        en = sira[0]
        secilen[aile] = dict(dedektor=en[0], on=en[1], pencere=en[2], koruma=en[3], yukleme=en[4], aci=en[5], topla=en[6], son=en[7],
                             puan_a2=pz[en][0], puan_a2_fa001=pz01[en][0])
        print(aile, "aşama 2:")
        for a in sira:
            print(f"   {pz[a][0]:5.1f} (0,01: {pz01[a][0]:5.1f}) {ad_(a)}  " + " ".join(f"{k}:{v:.1f}" for k, v in pz[a][1].items()), flush=True)
        print("   SEÇİLEN:", ad_(en), flush=True)
    print("bağlam (aşama 2 sahneleri, 0,03):")
    for a, v in sorted(pz.items(), key=lambda x: -x[1][0]):
        if a[0] == "klasik" or (a[1:] == ("ham", 9, 5, 1e-2, 32, "max", "yok")):
            print(f"   {v[0]:5.1f} (0,01: {pz01[a][0]:5.1f}) {ad_(a)}  " + " ".join(f"{k}:{x:.1f}" for k, x in v[1].items()), flush=True)
    json.dump(dict(puan={ad_(a): v for a, v in pz.items()}, puan_fa001={ad_(a): v for a, v in pz01.items()}),
              open(CIKTI / "ayar_a2.json", "w", encoding="utf8"))
    json.dump(secilen, open(CIKTI / "ayar_secilen.json", "w", encoding="utf8"), indent=1)


if __name__ == "__main__":
    {"a1": a1, "a2": a2_}[sys.argv[1]]()
