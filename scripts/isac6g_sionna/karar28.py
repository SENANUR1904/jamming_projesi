"""Deney 28 (OLCUTLER28.md) karar betiği: parça G (hayalet katmanlaması, mevcut skorlar) + parça F (yanlış tepe bileşimi ve hayalet-dışı etiketlerle D).

  python -X utf8 karar28.py [duman]          (B ortam değişkeni; varsayılan 2000; çıktı cikti/d28/karar28.md/json)
"""
import json
import os
import pathlib
import pickle
import sys

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent / "cikti"
DUMAN = len(sys.argv) > 1 and sys.argv[1] == "duman"
DIZ = KOK / ("d28_duman" if DUMAN else "d28")
ANA = ["test", "genis_bant", "kismi_bant", "ton"]
B = int(os.environ.get("B", 20 if DUMAN else 2000))
FA, TOHUM = 0.01, 28028
SINIF = {0: "diğer", 1: "hedef yakını", 2: "hayalet"}


def esik(Y, idx, K=16):
    y = Y[idx][:, :K].ravel()
    m = min(int(round(FA * len(idx))), len(y) - 1)
    return -np.partition(-y, m)[m]


def pd_(H, nh, idx, e):
    return float((H[idx] > e).sum() / nh[idx].sum())


def doldur(t, K):
    n = len(t)
    Y = np.full((n, K), -np.inf, np.float32)
    kh = max(len(x[-1]) for x in t)
    H = np.full((n, kh), np.nan, np.float32)
    for i, x in enumerate(t):
        y, h = x[0][:K], x[-1]
        Y[i, :len(y)] = y
        H[i, :len(h)] = h
    return Y, H


def havuzlar(adlar):
    return dict(h10=list(adlar), h6=[a for a in adlar if not a.startswith("ay_")])


# ------------------------------------------------------------------ parça G
def parca_g(girdi, ozel, satir, sonuc):
    rng = np.random.default_rng(TOHUM)
    for ad in ("d24", "d22"):
        oz = np.load(DIZ / f"ozellik_{ad}.npz")
        var = oz["n_g0"] >= 1
        satir.append(f"\n## Parça G — {ad}: hayalet katmanlaması (veri {'veri24' if ad == 'd24' else 'veri3'} test sahneleri; n = {len(var)}; "
                     f"hayalet var: {var.sum()} sahne = %{100 * var.mean():.0f}; ≥ 6 dB: %{100 * (oz['n_g6'] >= 1).mean():.0f})\n")
        satir.append(f"Hedef tepe SNR ortancası (dB): hayalet yok {np.nanmedian(oz['tepe_db'][~var]):.1f} | var {np.nanmedian(oz['tepe_db'][var]):.1f}; "
                     f"sahne başına ortalama hedef: yok {oz['n_hedef'][~var].mean():.2f} | var {oz['n_hedef'][var].mean():.2f}\n")
        for hv in ("h10", "h6"):
            satir.append(f"\n### {ad} | {hv} (oracle eşit yanlış tespit 0,01/harita; eşikler tüm sahnelerde; yakalama ve yanlış tespit katmana göre)\n")
            satir.append("| koşul | referans | ağ % (yok / var) | ref % (yok / var) | D yok | D var | **D var − D yok** | %95 aralık | ağ yanlış tespit/harita (yok / var) | ref yanlış tespit/harita (yok / var) |")
            satir.append("|---|---|---|---|---|---|---|---|---|---|")
            for c in ANA:
                z = pickle.load(open(KOK / ad / f"skor_{c}.pkl", "rb"))
                if DUMAN:
                    pass
                sk, n = z["skor"], z["n"]
                adlar = [a for a in sk if a[1] == 0]
                agk = [a for a in sk if a[0] == "ag_genel"]
                YH = {a: doldur(sk[a], 16) for a in sk}
                NH = {a: (~np.isnan(YH[a][1])).sum(1) for a in sk}
                hv_adlar = havuzlar([a[0] for a in adlar])[hv]
                tum = np.arange(n)
                kat = {"yok": ~var, "var": var}

                def olc(idx):
                    e = {a: esik(YH[a][0], idx) for a in sk}
                    cikti = {}
                    for kn, mk in kat.items():
                        sel = idx[mk[idx]]
                        pdx = {a: pd_(YH[a][1], NH[a], sel, e[a]) for a in sk}
                        fax = {a: float((YH[a][0][sel] > e[a]).sum() / max(len(sel), 1)) for a in sk}
                        cikti[kn] = (pdx, fax)
                    return cikti, e

                nokta, e0 = olc(tum)
                pd_tum = {a: pd_(YH[a][1], NH[a], tum, e0[a]) for a in sk}
                ref = max(hv_adlar, key=lambda x: pd_tum[(x, 0)])
                def D(cikti, kn):
                    pdx = cikti[kn][0]
                    return 100 * (np.mean([pdx[a] for a in agk]) - pdx[(ref, 0)])
                Dy, Dv = D(nokta, "yok"), D(nokta, "var")
                fark = []
                for _ in range(B):
                    cik, _e = olc(rng.integers(0, n, n))
                    fark.append(D(cik, "var") - D(cik, "yok"))
                fark = np.array(fark)
                lo, hi, lo125 = np.percentile(fark, [2.5, 97.5, 1.25])
                ag_pd = {kn: 100 * np.mean([nokta[kn][0][a] for a in agk]) for kn in kat}
                ag_fa = {kn: np.mean([nokta[kn][1][a] for a in agk]) for kn in kat}
                satir.append(f"| {c} | {ref} | {ag_pd['yok']:.1f} / {ag_pd['var']:.1f} | {100 * nokta['yok'][0][(ref, 0)]:.1f} / {100 * nokta['var'][0][(ref, 0)]:.1f} "
                             f"| {Dy:+.1f} | {Dv:+.1f} | **{Dv - Dy:+.1f}** | [{lo:+.1f}, {hi:+.1f}] | {ag_fa['yok']:.3f} / {ag_fa['var']:.3f} "
                             f"| {nokta['yok'][1][(ref, 0)]:.3f} / {nokta['var'][1][(ref, 0)]:.3f} |")
                sonuc[f"G_{ad}_{hv}_{c}"] = dict(ref=ref, D_yok=Dy, D_var=Dv, fark=Dv - Dy, alt95=float(lo), ust95=float(hi), alt125=float(lo125))


# ------------------------------------------------------------------ parça F
def parca_f(satir, sonuc):
    rng = np.random.default_rng(TOHUM + 1)
    for c in (["test"] if DUMAN else ["test", "genis_bant"]):
        z = pickle.load(open(DIZ / f"skor28_{c}.pkl", "rb"))
        sk, n, adlar, tohumlar = z["skor"], z["n"], z["adlar"], z["tohumlar"]
        agk = [("ag_genel", t) for t in tohumlar]
        anah = [(a, 0) for a in adlar] + agk
        # --- yeniden üretim denetimi (deney 24 ile aynı tohum: ilk 200 yanlış tepe skoru birebir aynı olmalı)
        ag = ""
        if not DUMAN:
            z24 = pickle.load(open(KOK / "d24" / f"skor_{c}.pkl", "rb"))["skor"]
            esit = {}
            for a in anah:
                esit[a] = float(np.mean([np.array_equal(x[0], y[0][:len(x[0])]) for x, y in zip(sk[a], z24[a])]))
            ag = f"Yeniden üretim denetimi (ilk 200 yanlış tepe skoru birebir aynı olan sahne oranı, deney 24 ile): en küçük {min(esit.values()):.4f}, ortalama {np.mean(list(esit.values())):.4f}\n"
            sonuc[f"F_{c}_uretim"] = dict(en_kucuk=min(esit.values()), ort=float(np.mean(list(esit.values()))))
        K = 200
        Y, Cl, Hh = {}, {}, {}
        for a in anah:
            y = np.full((n, K), -np.inf, np.float32)
            cl = np.zeros((n, K), np.int8)
            kh = max(len(x[2]) for x in sk[a])
            h = np.full((n, kh), np.nan, np.float32)
            for i, x in enumerate(sk[a]):
                y[i, :len(x[0])] = x[0]
                cl[i, :len(x[1])] = x[1]
                h[i, :len(x[2])] = x[2]
            Y[a], Cl[a], Hh[a] = y, cl, h
        nh = {a: (~np.isnan(Hh[a])).sum(1) for a in anah}
        # değişkenler: hangi sınıflar yanlış tepe sayılır
        VAR = {"tum": (0, 1, 2), "hayalet_yok": (0, 1), "hayalet_ve_yakin_yok": (0,)}
        Yv = {}
        for v, cs in VAR.items():
            for a in anah:
                t = np.where(np.isin(Cl[a], cs), Y[a], -np.inf)
                Yv[(v, a)] = -np.sort(-t, axis=1)[:, :16]        # azalan; eşik için en çok m+1 tepe gerekir
        tum = np.arange(n)
        # --- bileşim (nokta): kendi oracle eşiğinde (tüm sınıflar sayılırken) yanlış tepelerin sınıf payı
        satir.append(f"\n## Parça F — {c} (veri24, 1000 sahne)\n")
        if ag:
            satir.append(ag)
        satir.append("### Yanlış tepelerin bileşimi: her yöntemin kendi oracle eşiğinde (0,01/harita) eşik üstü yanlış tepe sayısı ve sınıf payı\n")
        satir.append("| yöntem | eşik üstü yanlış tepe | diğer % | hedef yakını % | hayalet % |")
        satir.append("|---|---|---|---|---|")
        bilesim = {}
        for a in adlar + ["ag"]:
            anahl = [(a, 0)] if a != "ag" else agk
            say = np.zeros(3)
            for x in anahl:
                e = esik(Yv[("tum", x)], tum)
                ust = Y[x] > e
                for s in range(3):
                    say[s] += (ust & (Cl[x] == s)).sum()
            tp = say.sum()
            bilesim[a] = say / max(tp, 1)
            satir.append(f"| {a if a != 'ag' else 'ağ (8 tohum toplamı)'} | {int(tp)} | {100 * say[0] / max(tp, 1):.0f} | {100 * say[1] / max(tp, 1):.0f} | {100 * say[2] / max(tp, 1):.0f} |")
        sonuc[f"F_{c}_bilesim"] = {a: v.tolist() for a, v in bilesim.items()}
        # --- D: üç etiketleme altında (her çekimde referans yeniden seçilir)
        hp = havuzlar(adlar)

        def degerlendir(idx):
            cikti = {}
            for v in VAR:
                e = {a: esik(Yv[(v, a)], idx) for a in anah}
                pdx = {a: pd_(Hh[a], nh[a], idx, e[a]) for a in anah}
                agm = 100 * np.mean([pdx[a] for a in agk])
                for hv, h in hp.items():
                    r = max(h, key=lambda x: pdx[(x, 0)])
                    cikti[(hv, v)] = (agm - 100 * pdx[(r, 0)], r, agm, 100 * pdx[(r, 0)])
            return cikti

        nokta = degerlendir(tum)
        drw = {kk: [] for kk in nokta}
        for _ in range(B):
            cik = degerlendir(rng.integers(0, n, n))
            for kk, vv in cik.items():
                drw[kk].append(vv[0])
        satir.append("\n### D (ağ − en iyi referans, oracle eşit yanlış tespit 0,01/harita) üç etiketlemeyle; her çekimde referans yeniden seçilir\n")
        satir.append("| havuz | etiketleme | referans | ref % | ağ % | D | %95 aralık | Δ = D(tüm) − D(bu etiketleme) | Δ %95 aralık |")
        satir.append("|---|---|---|---|---|---|---|---|---|")
        for hv in hp:
            for v in VAR:
                Dn, r, agm, rp = nokta[(hv, v)]
                dv = np.array(drw[(hv, v)])
                dt = np.array(drw[(hv, "tum")])
                delta = dt - dv
                lo, hi = np.percentile(dv, [2.5, 97.5])
                dl, dh = np.percentile(delta, [2.5, 97.5])
                dn = nokta[(hv, "tum")][0] - Dn
                satir.append(f"| {hv} | {v} | {r} | {rp:.1f} | {agm:.1f} | {Dn:+.1f} | [{lo:+.1f}, {hi:+.1f}] | {dn:+.1f} | [{dl:+.1f}, {dh:+.1f}] |")
                sonuc[f"F_{c}_{hv}_{v}"] = dict(ref=r, D=Dn, alt95=float(lo), ust95=float(hi), delta=dn, delta_alt95=float(dl), delta_ust95=float(dh))


def main():
    satir, sonuc = [], {}
    if not DUMAN:
        parca_g(None, None, satir, sonuc)
    parca_f(satir, sonuc)
    metin = "\n".join(satir)
    DIZ.mkdir(parents=True, exist_ok=True)
    (DIZ / "karar28.md").write_text(metin, encoding="utf8")
    json.dump(sonuc, open(DIZ / "karar28.json", "w", encoding="utf8"), ensure_ascii=False, indent=1, default=float)
    print(metin)


if __name__ == "__main__":
    main()
