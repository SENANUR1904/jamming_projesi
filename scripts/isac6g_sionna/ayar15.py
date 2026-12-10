"""Klasik CFAR ayarı, seçim ölçütü 0,01 (OLCUTLER15.md): yalnız veri2 eğitim sahneleri, iki aşama (ayar14.py'nin 0,01 ölçütlü tekrarı).

  python -X utf8 ayar15.py a1     aşama 1: egitim_000-003, 120 ayar -> cikti/d15/ayar_a1.json (000-001 d14'ten kopya)
  python -X utf8 ayar15.py a2     aşama 2: egitim_004-015 (taze) -> cikti/d15/ayar_a2.json, ayar_secilen.json (Y), ayar_secilen_y0.json (Y0)
Y  : aşama 1 egitim_000-003 (200 sahne/koşul), aile başına en iyi 4; aşama 2 egitim_004-015 (600 sahne/koşul); ölçüt 0,01.
Y0 : d14 protokolü, yalnız ölçüt 0,01: aşama 1 egitim_000-001 (100), en iyi 3; aşama 2 egitim_004-007 (ilk 200 sahne).
OMP_NUM_THREADS=1, 4 işçi. Parça sonuçları cikti/d15/ayar_tmp/ içinde saklanır (kesilirse kaldığı yerden sürer).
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
FA = 0.01
CIKTI = KOK / "cikti" / "d15"
D14 = KOK / "cikti" / "d14"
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
    if kume_c == "a1" and c in (0, 1) and (D14 / "ayar_tmp" / ad).exists():      # aşama 1 parçaları FA'dan bağımsız: d14'ten aynen alınır
        sonuc = pickle.load(open(D14 / "ayar_tmp" / ad, "rb"))
        TMP.mkdir(parents=True, exist_ok=True)
        pickle.dump(sonuc, open(dosya, "wb"))
        return sonuc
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
    with cf.ProcessPoolExecutor(4) as h:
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


def sirala(pz, aile):
    return sorted((a for a in pz if aile_of(a) == aile), key=lambda a: -pz[a][0])


def dilim(tum, n):
    """Her koşulun ilk n sahnesi (sahneler koşul içinde parça sırasıyla gelir)."""
    return {a: {k: v[:n] for k, v in kos.items()} for a, kos in tum.items()}


def a1():
    anahtarlar = anahtarlar_a1()
    print(f"aşama 1: {len(anahtarlar)} ayar, egitim_000-003", flush=True)
    tum = calistir("a1", [0, 1, 2, 3], anahtarlar, False, 2)
    out = {}
    for pr, t_, n_ in (("Y", tum, 4), ("Y0", dilim(tum, 100), 3)):
        pz = puan(t_)
        pz03 = puan(t_, 0.03)
        fin = {}
        for aile in AILELER:
            sira = sirala(pz, aile)
            fin[aile] = [list(a) for a in sira[:n_]]
            print(f"{pr} {aile} aşama 1 ilk 6 (0,01 ölçütü):")
            for a in sira[:6]:
                print(f"   {pz[a][0]:5.1f} (0,03: {pz03[a][0]:5.1f}) {ad_(a)}  "
                      + " ".join(f"{k}:{v:.1f}" for k, v in pz[a][1].items()), flush=True)
        out[pr] = dict(puan={ad_(a): v for a, v in pz.items()},
                        puan_fa003={ad_(a): v for a, v in pz03.items()}, finalist=fin)
    CIKTI.mkdir(parents=True, exist_ok=True)
    json.dump(out, open(CIKTI / "ayar_a1.json", "w", encoding="utf8"))


def a2_():
    f = json.load(open(CIKTI / "ayar_a1.json", encoding="utf8"))
    fy, fy0 = f["Y"]["finalist"], f["Y0"]["finalist"]
    e = json.load(open(D14 / "ayar_secilen.json", encoding="utf8"))
    eski = {a: (e[a]["on"], e[a]["pencere"], e[a]["koruma"], e[a]["tip"], e[a]["komsu"]) for a in AILELER}
    kume = []
    for aile in AILELER:
        for x in fy[aile] + fy0[aile] + [list(eski[aile])]:
            if tuple(x) not in kume:
                kume.append(tuple(x))
    print(f"aşama 2: {len(kume)} ayar (Y finalistleri + Y0 finalistleri + d14 seçimi), egitim_004-015", flush=True)
    tum = calistir("a2", list(range(4, 16)), kume, True, 5)
    sonuc = {}
    cikis = {}
    for pr, n_, fin in (("Y", 600, fy), ("Y0", 200, fy0)):
        t_ = dilim(tum, n_)
        pz, pz03 = puan(t_), puan(t_, 0.03)
        secilen = {}
        for aile in AILELER:
            aday = [tuple(x) for x in fin[aile]]                   # sıra: aşama 1 sırası; eşitlikte (<=0,5) ilk
            sira = sorted(aday, key=lambda a: -pz[a][0])
            en = sira[0]
            secilen[aile] = dict(on=en[0], pencere=en[1], koruma=en[2], tip=en[3], komsu=en[4],
                                 puan_a2_fa001=pz[en][0], puan_a2_fa003=pz03[en][0])
            print(f"{pr} {aile} aşama 2 ({n_} sahne/koşul), ölçüt 0,01:")
            for a in sira:
                print(f"   {pz[a][0]:5.1f} (0,03: {pz03[a][0]:5.1f}) {ad_(a)}  "
                      + " ".join(f"{k}:{v:.1f}" for k, v in pz[a][1].items()), flush=True)
            ea = eski[aile]
            print(f"   [d14 seçimi {'|'.join(str(x) for x in ea)}: 0,01 {pz[ea][0]:.1f}, 0,03 {pz03[ea][0]:.1f}]")
            print("   SEÇİLEN:", "|".join(str(x) for x in en), flush=True)
        json.dump(secilen, open(CIKTI / ("ayar_secilen.json" if pr == "Y" else "ayar_secilen_y0.json"), "w", encoding="utf8"), indent=1)
        cikis[pr] = dict(puan={ad_(a): v for a, v in pz.items()},
                          puan_fa003={ad_(a): v for a, v in pz03.items()})
    pz, pz03 = puan(dilim(tum, 600)), puan(dilim(tum, 600), 0.03)
    print("bağlam (aşama 2, 600 sahne/koşul): eski altı klasik")
    for a, v in sorted(pz.items(), key=lambda x: -x[1][0]):
        if a[0] == "klasik":
            print(f"   {v[0]:5.1f} (0,03: {pz03[a][0]:5.1f}) {ad_(a)}  " + " ".join(f"{k}:{x:.1f}" for k, x in v[1].items()), flush=True)
    json.dump(cikis, open(CIKTI / "ayar_a2.json", "w", encoding="utf8"))


if __name__ == "__main__":
    {"a1": a1, "a2": a2_}[sys.argv[1]]()
