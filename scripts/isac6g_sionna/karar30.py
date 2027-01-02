"""Deney 30 parça B ve C (OLCUTLER30.md): mevcut skorların yeniden çözümlemesi (yeni sahne/ağ/dedektör yok, hiçbir şey ayarlanmaz).

  OMP_NUM_THREADS=1 python -X utf8 karar30.py         (çıktı cikti/d30/karar30.md/json; B ortam değişkeni, varsayılan 1000)
  DUMAN=1 python -X utf8 karar30.py                   (hata arama: cikti/d24_duman, B=20; sayılar kullanılmaz)

Parça B: oracle eşit yanlış tespit noktalarında (0,003 / 0,01 / 0,03 / 0,1 harita başına) D = ağ(8 tohum ortalaması) - en iyi havuz dedektörü;
  yöntem deney 24 E1 ile AYNI (eşik test etiketli, referans nokta tahminiyle her noktada seçilir, test sahneleri yeniden örneklenir).
Parça C (G'): hayalet katmanlarına (deney 28 özelliği: n_g0 >= 1) ayrılmış sahnelerde, eşikler KATMAN İÇİNDE (0,03 ve 0,1 harita başına) alınır;
  D_var - D_yok. (Deney 28 parça G'de eşikler tüm sahnelerde 0,01'de alınmıştı.)
"""
import json
import os
import pathlib
import pickle

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent / "cikti"
DUMAN = bool(os.environ.get("DUMAN"))
VERILER = [("d24_duman", None)] if DUMAN else [("d24", "ozellik_d24.npz"), ("d22", "ozellik_d22.npz")]
CIKTI = KOK / ("d30_duman" if DUMAN else "d30")
ANA = ["test", "genis_bant", "kismi_bant", "ton"]
FA_B = [0.003, 0.01, 0.03, 0.1]
FA_C = [0.03, 0.1]
K = 32
B = int(os.environ.get("B", 20 if DUMAN else 1000))
TOHUM = 30030


def doldur(t):
    """(yanlış tepe skorları en çok K azalan, hedef skorları) -> (Y: (n, K) dolgu -inf, H: (n, kh) dolgu NaN; kaçırılan hedef = -inf)."""
    n = len(t)
    Y = np.full((n, K), -np.inf, np.float32)
    H = np.full((n, max(len(x[1]) for x in t)), np.nan, np.float32)
    for i, (y, hs) in enumerate(t):
        y = y[:K]
        Y[i, :len(y)] = y
        H[i, :len(hs)] = hs
    return Y, H


def esikler(Y, idx, fas):
    """Seçilen sahnelerde her fa için eşik (fa * len(idx). en büyük yanlış tepe; karar24.esik ile aynı tanım). Dönüş: dizi (len(fas),)."""
    y = -Y[idx].ravel()
    ms = [min(int(round(fa * len(idx))), len(y) - 1) for fa in fas]
    s = np.partition(y, ms)
    return np.array([-s[m] for m in ms])


def yakalama(H, nh, idx, e):
    return float((H[idx] > e).sum() / nh[idx].sum())


def yukle(ad, c):
    z = pickle.load(open(KOK / ad / f"skor_{c}.pkl", "rb"))
    sk = z["skor"]
    anah = list(sk.keys())
    YH = {a: doldur(sk[a]) for a in anah}
    return z["n"], anah, YH


def havuz(anah):
    adlar = [a[0] for a in anah if a[1] == 0]
    return dict(h10=adlar, h6=[a for a in adlar if not a.startswith("ay_")])


def parca_b(ad, satir, cikti, rng):
    kj = None
    if not DUMAN and (KOK / ad / "karar.json").exists():
        kj = json.load(open(KOK / ad / "karar.json", encoding="utf8"))["ayrinti"]
    kosullar = [c for c in ANA if (KOK / ad / f"skor_{c}.pkl").exists()]
    satir.append(f"\n## Parça B — {ad}: D (puan) = ağ − en iyi havuz dedektörü, oracle eşit yanlış tespit; [%95 aralık] (ref)\n")
    for hv in ("h10", "h6"):
        satir.append(f"\n### {ad} | {hv}\n")
        satir.append("| koşul | " + " | ".join(f"FA {fa}" for fa in FA_B) + " |")
        satir.append("|---|" + "---|" * len(FA_B))
        for c in kosullar:
            n, anah, YH = yukle(ad, c)
            hvh = havuz(anah)[hv]
            ag = [a for a in anah if a[0] == "ag_genel"]
            nh = (~np.isnan(YH[anah[0]][1])).sum(1)
            tum = np.arange(n)
            e0 = {a: esikler(YH[a][0], tum, FA_B) for a in anah}
            pd0 = {a: [yakalama(YH[a][1], nh, tum, e0[a][j]) for j in range(len(FA_B))] for a in anah}
            ref = [max(hvh, key=lambda x: pd0[(x, 0)][j]) for j in range(len(FA_B))]
            D0 = [100 * (np.mean([pd0[a][j] for a in ag]) - pd0[(ref[j], 0)][j]) for j in range(len(FA_B))]
            bs = [[] for _ in FA_B]
            for _ in range(B):
                sec = rng.integers(0, n, n)
                e = {a: esikler(YH[a][0], sec, FA_B) for a in anah}
                for j in range(len(FA_B)):
                    a_ = np.mean([yakalama(YH[x][1], nh, sec, e[x][j]) for x in ag])
                    r_ = yakalama(YH[(ref[j], 0)][1], nh, sec, e[(ref[j], 0)][j])
                    bs[j].append(100 * (a_ - r_))
            hucre = []
            for j, fa in enumerate(FA_B):
                lo, hi = np.percentile(bs[j], [2.5, 97.5])
                hucre.append(f"{D0[j]:+.1f} [{lo:+.1f}, {hi:+.1f}] ({ref[j].replace('_', ' ')})")
                cikti[f"B_{ad}_{hv}_{c}_{fa}"] = dict(D=float(D0[j]), alt95=float(lo), ust95=float(hi), ref=ref[j],
                                                      pd_ag=100 * float(np.mean([pd0[a][j] for a in ag])), pd_ref=100 * pd0[(ref[j], 0)][j])
            satir.append(f"| {c} | " + " | ".join(hucre) + " |")
            if kj is not None:                                                    # yeniden üretim denetimi: FA 0,01 = deney 24 E1
                fark = abs(D0[1] - kj[c][hv]["E1"]["D"])
                cikti[f"B_kontrol_{ad}_{hv}_{c}"] = float(fark)
                assert fark < 1e-8, f"FA 0,01 noktası karar24 E1 ile uyuşmuyor ({ad} {hv} {c}: fark {fark})"


def parca_c(ad, oz_ad, satir, cikti, rng):
    kosullar = [c for c in ANA if (KOK / ad / f"skor_{c}.pkl").exists()]
    for c in kosullar:
        n, anah, YH = yukle(ad, c)
        if oz_ad is None:
            var = (np.arange(n) % 3) == 0                                       # yalnız hata arama
        else:
            var = np.load(KOK / "d28" / oz_ad)["n_g0"] >= 1
            assert len(var) == n
        nh = (~np.isnan(YH[anah[0]][1])).sum(1)
        ag = [a for a in anah if a[0] == "ag_genel"]
        for hv, hvh in havuz(anah).items():
            for fa in FA_C:
                kat = {"yok": np.where(~var)[0], "var": np.where(var)[0]}
                ref = {}
                Dn = {}
                for kn, idx in kat.items():
                    e = {a: esikler(YH[a][0], idx, [fa])[0] for a in anah}
                    pdx = {a: yakalama(YH[a][1], nh, idx, e[a]) for a in anah}
                    ref[kn] = max(hvh, key=lambda x: pdx[(x, 0)])
                    Dn[kn] = 100 * (np.mean([pdx[a] for a in ag]) - pdx[(ref[kn], 0)])
                fark = []
                for _ in range(B):
                    sec = rng.integers(0, n, n)
                    d_ = {}
                    for kn, mk in (("yok", ~var), ("var", var)):
                        idx = sec[mk[sec]]
                        e = {a: esikler(YH[a][0], idx, [fa])[0] for a in ag + [(ref[kn], 0)]}
                        a_ = np.mean([yakalama(YH[a][1], nh, idx, e[a]) for a in ag])
                        d_[kn] = 100 * (a_ - yakalama(YH[(ref[kn], 0)][1], nh, idx, e[(ref[kn], 0)]))
                    fark.append(d_["var"] - d_["yok"])
                lo, hi, lo125 = np.percentile(fark, [2.5, 97.5, 1.25])
                cikti[f"C_{ad}_{hv}_{c}_{fa}"] = dict(D_yok=float(Dn["yok"]), D_var=float(Dn["var"]), fark=float(Dn["var"] - Dn["yok"]),
                                                      alt95=float(lo), ust95=float(hi), ref_yok=ref["yok"], ref_var=ref["var"])
                satir.append(f"| {ad} | {c} | {hv} | FA {fa} | {ref['yok']} / {ref['var']} | {Dn['yok']:+.1f} | {Dn['var']:+.1f} | **{Dn['var'] - Dn['yok']:+.1f}** | [{lo:+.1f}, {hi:+.1f}] |")


def main():
    rng = np.random.default_rng(TOHUM)
    satir, cikti = [f"# Deney 30 parça B ve C (B = {B}, tohum {TOHUM}; eşikler için her fa'da en çok {K} yanlış tepe / sahne)\n"], {}
    for ad, oz in VERILER:
        parca_b(ad, satir, cikti, rng)
    satir.append("\n## Parça C (G') — hayalet katmanı içinde eşit yanlış tespit; D yok | D var | D var − D yok [%95 aralık]\n")
    satir.append("| veri | koşul | havuz | nokta | referans (yok / var) | D yok | D var | fark | %95 aralık |")
    satir.append("|---|---|---|---|---|---|---|---|---|")
    for ad, oz in VERILER:
        parca_c(ad, oz, satir, cikti, rng)

    # ---- ön kayıtlı kararlar
    kar = []
    if not DUMAN:
        # B1: h10, 4 ana koşul, FA 0,03, iki veri kümesinde 8 hücrenin hepsinde D < 5
        b1 = all(cikti[f"B_{ad}_h10_{c}_0.03"]["D"] < 5 for ad, _ in VERILER for c in ANA)
        kar.append(f"B1 (h10, FA 0,03: 8 hücrenin hepsinde D < 5) → **{'ÜSTÜNLÜK (D ≥ 5) YOK' if b1 else 'en az bir hücrede D ≥ 5'}**")
        # B2: FA 0,01 → 0,1 düşüş (ana 4 koşul ortalaması), iki veri kümesinde ≥ 3 puan
        dus = {ad: np.mean([cikti[f"B_{ad}_h10_{c}_0.01"]["D"] - cikti[f"B_{ad}_h10_{c}_0.1"]["D"] for c in ANA]) for ad, _ in VERILER}
        b2 = all(v >= 3 for v in dus.values())
        kar.append(f"B2 (h10: ana 4 koşul ortalaması D(0,01) − D(0,1) ≥ 3 iki veri kümesinde; ölçülen {', '.join(f'{k}: {v:+.1f}' for k, v in dus.items())}) → **{'EVET, üstünlük eşik gevşedikçe azalıyor' if b2 else 'HAYIR'}**")
        # C: birincil G' (test, h10, FA 0,03, iki veri kümesi)
        g = [cikti[f"C_{ad}_h10_test_0.03"] for ad, _ in VERILER]
        aciklar = all(x["fark"] >= 5 and x["alt95"] > 0 for x in g)
        red = all(x["ust95"] < 5 for x in g)
        kar.append(f"G' birincil (test, h10, FA 0,03; fark {', '.join(f'{x['fark']:+.1f}' for x in g)}) → **{'AÇIKLIYOR' if aciklar else ('REDDEDİLDİ' if red else 'BELİRSİZ')}**")
    satir.append("\n# Ön kayıtlı kararlar (OLCUTLER30 §4)\n\n" + ("\n\n".join(kar) if kar else "DUMAN: karar yok"))
    CIKTI.mkdir(parents=True, exist_ok=True)
    (CIKTI / "karar30.md").write_text("\n".join(satir), encoding="utf8")
    json.dump(cikti, open(CIKTI / "karar30.json", "w", encoding="utf8"), ensure_ascii=False, indent=1, default=float)
    print("\n".join(satir))


if __name__ == "__main__":
    main()
