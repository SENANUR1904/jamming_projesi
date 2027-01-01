"""Uyarlanabilir dedektörlerin 0,01 noktasında yeniden ayarı (OLCUTLER22.md). ayar11.py'den türetildi; eskisine dokunulmadı.

  python -X utf8 ayar22.py dene      süre ölçümü (küçük sahne sayısı, hiçbir sonuç saklanmaz)
  python -X utf8 ayar22.py dogrula   yeniden üretilen sahneler eski (d11) sonuçlarla örtüşüyor mu
  python -X utf8 ayar22.py a1        aşama 1: egitim_000-001, tüm ızgara (1.890 ayar), aile başına en iyi 2 -> cikti/d22/ayar_a1.json
  python -X utf8 ayar22.py a2        aşama 2: egitim_004-007 (taze), finalistler x açı ızgarası -> ayar_a2.json, ayar_secilen.json
  python -X utf8 ayar22.py a3        kenar kuralı: seçilen ayar uç değerdeyse tek genişletme turu -> ayar_a3.json, ayar_son.json
OMP_NUM_THREADS=1, 3 işçi (IS=3). Parça sonuçları cikti/d22/ayar_tmp/ içinde saklanır (kesilirse kaldığı yerden sürer).
Seçim ölçütü: dört ana koşulda (kendi sahnelerinden ayarlanan eşik) harita başına 0,01 yanlış tespitte ortalama yakalama (OLCUTLER22).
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
PENCERE = [(9, 5), (13, 5), (17, 9), (25, 9), (25, 13), (33, 13)]
YUKLEME = [1e-4, 1e-3, 1e-2, 1e-1, 1.0]
TOPLA = ["max", "ort"]
SON = ["yok", "k3", "k3c"]
AILELER = ["amf", "kelly", "ace", "mah"]
FA = 0.01                  # seçim noktası (OLCUTLER22)
FA_ESKI = 0.03             # yalnız karşılaştırma için raporlanır
ESIT = 0.5                 # eşitlik payı (puan)
ACILAR_A2 = [32, 64, 128]
IS = int(os.environ.get("IS", 3))
CIKTI = KOK / "cikti" / "d22"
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
    with cf.ProcessPoolExecutor(IS) as h:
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


def maliyet(a):
    """Eşitlikte 'daha ucuz' sırası: önce açı sayısı, sonra pencere alanı, sonra ön işlem karmaşıklığı, topla, son işlem."""
    dd, on, pe, ko, yk, aci, t, so = a
    return (aci, pe * pe, ON.index(on), 0 if t in (None, "max") else 1, SON.index(so))


def en_iyi(adaylar, pz):
    """En yüksek puana <= ESIT puan içinde kalanlar arasından en ucuz olanı seçer (OLCUTLER22: eşitlikte daha ucuz)."""
    ust = max(pz[a][0] for a in adaylar)
    yakin = [a for a in adaylar if pz[a][0] >= ust - ESIT]
    return min(yakin, key=lambda a: (maliyet(a), -pz[a][0]))


def a1():
    anahtarlar = anahtarlar_a1()
    print(f"aşama 1: {len(anahtarlar)} ayar, gruplar {len(gruplar(anahtarlar))}", flush=True)
    tum = calistir("a1", [0, 1], anahtarlar, False, 2)
    pz = puan(tum)
    pze = puan(tum, FA_ESKI)
    finalist = {}
    for aile in AILELER:
        sira = sorted((a for a in pz if a[0] == aile), key=lambda a: (-pz[a][0], maliyet(a)))
        finalist[aile] = [list(a) for a in sira[:2]]
        print(aile, "aşama 1 ilk 5 (0,01 puanı; parantez 0,03):")
        for a in sira[:5]:
            print(f"   {pz[a][0]:5.1f} ({pze[a][0]:5.1f}) {ad_(a)}  " + " ".join(f"{k}:{v:.1f}" for k, v in pz[a][1].items()), flush=True)
    CIKTI.mkdir(parents=True, exist_ok=True)
    json.dump(dict(puan={ad_(a): v for a, v in pz.items()}, puan_fa003={ad_(a): v for a, v in pze.items()}, finalist=finalist),
              open(CIKTI / "ayar_a1.json", "w", encoding="utf8"))


def a2_():
    f = json.load(open(CIKTI / "ayar_a1.json", encoding="utf8"))["finalist"]
    anahtarlar = []
    for aile in AILELER:
        for dd, on, pe, ko, yk, aci, t, so in f[aile]:
            for ac in ([32] if aile == "mah" else ACILAR_A2):
                anahtarlar.append((dd, on, pe, ko, yk, ac, t, so))
    # bağlam: SONUC8 ayarı ve SONUC11'de (0,03'te) seçilen ayarlar (karşılaştırma; seçime girmez)
    eski = json.load(open(KOK / "cikti" / "d11" / "ayar_secilen.json", encoding="utf8"))
    baglam = [(dd, "ham", 9, 5, 1e-2, 32, "max", "yok") for dd in ("amf", "kelly", "ace")]
    for aile, v in eski.items():
        baglam.append((v["dedektor"], v["on"], v["pencere"], v["koruma"], v["yukleme"], v["aci"], v["topla"], v["son"]))
    adaylar_sirali = list(dict.fromkeys(anahtarlar))
    anahtarlar = list(dict.fromkeys(anahtarlar + baglam))
    print(f"aşama 2: {len(anahtarlar)} ayar, gruplar {len(gruplar(anahtarlar))}", flush=True)
    tum = calistir("a2", [4, 5, 6, 7], anahtarlar, True, 5)
    pz = puan(tum)
    pze = puan(tum, FA_ESKI)
    secilen = {}
    for aile in AILELER:
        aday = [a for a in adaylar_sirali if a[0] == aile]
        en = en_iyi(aday, pz)
        secilen[aile] = dict(dedektor=en[0], on=en[1], pencere=en[2], koruma=en[3], yukleme=en[4], aci=en[5], topla=en[6], son=en[7],
                             puan_a2=pz[en][0], puan_a2_fa003=pze[en][0])
        print(aile, "aşama 2 (0,01 puanı; parantez 0,03):")
        for a in sorted(aday, key=lambda a: -pz[a][0]):
            print(f"   {pz[a][0]:5.1f} ({pze[a][0]:5.1f}) {ad_(a)}  " + " ".join(f"{k}:{v:.1f}" for k, v in pz[a][1].items()), flush=True)
        print("   SEÇİLEN:", ad_(en), flush=True)
    print("bağlam (aşama 2 sahneleri):")
    for a, v in sorted(pz.items(), key=lambda x: -x[1][0]):
        if a[0] == "klasik" or a in baglam:
            print(f"   {v[0]:5.1f} ({pze[a][0]:5.1f}) {ad_(a)}  " + " ".join(f"{k}:{x:.1f}" for k, x in v[1].items()), flush=True)
    json.dump(dict(puan={ad_(a): v for a, v in pz.items()}, puan_fa003={ad_(a): v for a, v in pze.items()}),
              open(CIKTI / "ayar_a2.json", "w", encoding="utf8"))
    json.dump(secilen, open(CIKTI / "ayar_secilen.json", "w", encoding="utf8"), indent=1)


GENISLET = dict(pencere=((33, 13), (41, 17)), yukleme_alt=(1e-4, 1e-5), yukleme_ust=(1.0, 10.0), aci=(128, 256))


def a3():
    """Kenar kuralı (önceden yazıldı): seçilen ayar bir parametrenin en uç değerindeyse o parametre bir adım genişletilir, tek tur."""
    sec = json.load(open(CIKTI / "ayar_secilen.json", encoding="utf8"))
    anahtarlar, adaylar, kenar = [], {}, {}
    for aile, v in sec.items():
        taban = (v["dedektor"], v["on"], v["pencere"], v["koruma"], v["yukleme"], v["aci"], v["topla"], v["son"])
        sec_ = {"pencere": [(v["pencere"], v["koruma"])], "yukleme": [v["yukleme"]], "aci": [v["aci"]]}
        kn = []
        if (v["pencere"], v["koruma"]) == GENISLET["pencere"][0]:
            sec_["pencere"].append(GENISLET["pencere"][1]); kn.append("pencere")
        if v["yukleme"] == GENISLET["yukleme_alt"][0]:
            sec_["yukleme"].append(GENISLET["yukleme_alt"][1]); kn.append("yukleme_alt")
        if v["yukleme"] == GENISLET["yukleme_ust"][0]:
            sec_["yukleme"].append(GENISLET["yukleme_ust"][1]); kn.append("yukleme_ust")
        if aile != "mah" and v["aci"] == GENISLET["aci"][0]:
            sec_["aci"].append(GENISLET["aci"][1]); kn.append("aci")
        kenar[aile] = kn
        adaylar[aile] = [taban]
        for (pe, ko), yk, ac in itertools.product(sec_["pencere"], sec_["yukleme"], sec_["aci"]):
            a = (v["dedektor"], v["on"], pe, ko, yk, ac, v["topla"], v["son"])
            if a not in adaylar[aile]:
                adaylar[aile].append(a)
        anahtarlar += adaylar[aile]
    print("kenarda kalan parametreler:", kenar, flush=True)
    if not any(kenar.values()):
        print("hiçbir ailede kenar yok; ek tur gerekmez")
        json.dump(dict(secilen=sec, kenar=kenar, ek_tur=False), open(CIKTI / "ayar_son.json", "w", encoding="utf8"), indent=1)
        return
    anahtarlar = [a for a in dict.fromkeys(anahtarlar)]
    print(f"ek tur: {len(anahtarlar)} ayar", flush=True)
    tum = calistir("a3", [4, 5, 6, 7], anahtarlar, False, 5)
    pz = puan(tum)
    pze = puan(tum, FA_ESKI)
    son = {}
    for aile in AILELER:
        en = en_iyi(adaylar[aile], pz)
        taban = adaylar[aile][0]
        print(aile, "ek tur:")
        for a in sorted(adaylar[aile], key=lambda a: -pz[a][0]):
            print(f"   {pz[a][0]:5.1f} ({pze[a][0]:5.1f}) {ad_(a)}", flush=True)
        print("   SEÇİLEN:", ad_(en), "(değişti)" if en != taban else "(aynı)", flush=True)
        # bir parametre ek turdan sonra yine yeni uç değerdeyse 'kenarda' diye raporlanır
        yeni_kenar = en[2:4] == GENISLET["pencere"][1] or en[4] in (GENISLET["yukleme_alt"][1], GENISLET["yukleme_ust"][1]) or (aile != "mah" and en[5] == GENISLET["aci"][1])
        son[aile] = dict(dedektor=en[0], on=en[1], pencere=en[2], koruma=en[3], yukleme=en[4], aci=en[5], topla=en[6], son=en[7],
                         puan_ek_tur=pz[en][0], puan_ek_tur_fa003=pze[en][0], kenarda_kaldi=bool(yeni_kenar))
    json.dump(dict(secilen=son, kenar_oncesi=kenar, ek_tur=True), open(CIKTI / "ayar_son.json", "w", encoding="utf8"), indent=1)
    json.dump(dict(puan={ad_(a): v for a, v in pz.items()}), open(CIKTI / "ayar_a3.json", "w", encoding="utf8"))


def dene():
    """Süre ölçümü: tek işlemde, her koşul için 2 sahne, tüm aşama 1 ızgarası; sonuç saklanmaz."""
    global TMP
    import tempfile

    TMP = pathlib.Path(tempfile.mkdtemp(prefix="ayar22_dene_"))
    anahtarlar = anahtarlar_a1()
    gr = gruplar(anahtarlar)
    print(f"{len(anahtarlar)} ayar, {len(gr)} grup (ön işlem x pencere)", flush=True)
    for aile in ("test", "genis_bant"):
        t0 = time.time()
        isle(("dene", aile, 0, 0, 2, anahtarlar, False))
        print(f"{aile}: 2 sahne {time.time() - t0:.1f} sn (sahne başına {(time.time() - t0) / 2:.1f} sn)", flush=True)
    # tahmin: aşama 1'de 4 koşul x 2 parça x 50 sahne = 400 sahne-değerlendirmesi, IS işçi
    print("(aşama 1 tahmini = sahne başına süre x 400 / işçi sayısı)")


def dogrula():
    """Yeniden üretilen sahneler eski sonuçlarla (d11/ayar_tmp) örtüşüyor mu: 4 koşul, aşama 1 parça 0 ilk 3 sahne + aşama 2 parça 4 ilk 3 sahne."""
    global TMP
    import tempfile

    eski = KOK / "cikti" / "d11" / "ayar_tmp"
    TMP = pathlib.Path(tempfile.mkdtemp(prefix="ayar22_dogrula_"))
    anahtar_a1 = [("amf", "ham", 9, 5, 1e-3, 32, "max", "yok"), ("kelly", "genel", 13, 5, 1e-2, 32, "ort", "k3"),
                  ("ace", "satir_sutun", 17, 9, 1e-1, 32, "max", "k3c"), ("mah", "ham", 17, 9, 1.0, 32, None, "yok")]
    anahtar_a2 = [(dd, "ham", 9, 5, 1e-2, 32, "max", "yok") for dd in ("amf", "kelly", "ace")]      # eski aşama 2 bağlam ayarları
    kotu = 0
    for kume_c, c in (("a1", 0), ("a2", 4)):
        for aile in DORT:
            dosya = eski / (f"{kume_c}_{aile}_{c}_0_" + ("25" if kume_c == "a1" else "10") + ".pkl")
            if not dosya.exists():
                print("eski dosya yok:", dosya.name)
                continue
            es = pickle.load(open(dosya, "rb"))
            anahtar = anahtar_a1 if kume_c == "a1" else anahtar_a2
            yeni = isle(("dogrula", aile, c, 0, 3, anahtar, kume_c == "a2"))
            for a in anahtar + ([("klasik", g.YONTEM[0])] if kume_c == "a2" else []):
                if a not in es:
                    print(f"  {kume_c} {aile} c{c}: eski dosyada {a} yok (atlandı)")
                    continue
                fark = 0.0
                for (y1, h1), (y2, h2) in zip(es[a][:3], yeni[a][:3]):
                    fark = max(fark, float(np.abs(y1 - y2).max()), float(np.abs(h1 - h2).max()) if len(h1) else 0.0)
                gor = max(float(np.abs(y1).max()) for y1, _ in es[a][:3])
                ok = fark <= 1e-3 * gor
                kotu += (not ok)
                print(f"  {kume_c} {aile} c{c} {ad_(a)[:40]:40s} en büyük fark {fark:.3g} (ölçek {gor:.3g}) {'TAMAM' if ok else 'FARKLI'}", flush=True)
    print("sonuç:", "hepsi örtüşüyor" if kotu == 0 else f"{kotu} karşılaştırma farklı")


if __name__ == "__main__":
    {"a1": a1, "a2": a2_, "a3": a3, "dene": dene, "dogrula": dogrula}[sys.argv[1]]()
