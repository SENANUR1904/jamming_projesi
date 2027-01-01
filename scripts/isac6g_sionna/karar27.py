"""Deney 27 (OLCUTLER27.md): tam hat bootstrap'ı — kal sahneleri + test sahneleri + ağ tohumları + referans seçimi birlikte yeniden örneklenir;
alt sınır dört ana koşul ailesi için Bonferroni (yüzdelik 0,625). Keşifsel yeniden çözümleme; yeni sahne/ağ/dedektör çalıştırılmaz.

  python -X utf8 karar27.py d24|d22 [d24_duman]       (B ortam değişkeni ile, varsayılan 2000; çıktı cikti/d27/)
Girdi: cikti/<klasör>/skor_kal.pkl, skor_<koşul>.pkl  (deney24.py / skor22.py).
"""
import json
import os
import pathlib
import pickle
import sys

import numpy as np
from scipy.stats import chi2

KOK = pathlib.Path(__file__).resolve().parent / "cikti"
AD = sys.argv[1] if len(sys.argv) > 1 else "d24"
GIRDI = KOK / AD
CIKTI = KOK / "d27"
ANA = ["test", "genis_bant", "kismi_bant", "ton"]
TUM = ANA + ["darbeli", "menzil_seridi", "doppler_seridi"]
DUMAN = AD.endswith("duman")
if DUMAN:
    ANA = [c for c in ANA if (GIRDI / f"skor_{c}.pkl").exists()]
    TUM = [c for c in TUM if (GIRDI / f"skor_{c}.pkl").exists()]
B = int(os.environ.get("B", 20 if DUMAN else 2000))
FA, SINIR, TOHUM = 0.01, 0.02, 27027
YUZDELIK = dict(alt95=2.5, ust95=97.5, alt975=1.25, alt_bonf=0.625)


def hazirla(t, n, K):
    Y = np.full((n, 400), -np.inf, np.float32)
    kh = max(len(x[1]) for x in t)
    H = np.full((n, kh), np.nan, np.float32)        # NaN = dolgu; -inf = kaçırılan hedef (sayılır)
    for i, (y, h) in enumerate(t):
        Y[i, :len(y)] = y
        H[i, :len(h)] = h
    return dict(Y=Y, Yk=Y[:, :K].copy(), Y32=Y[:, :32].copy(), H=H, nh=(~np.isnan(H)).sum(1))


def esik(d, idx):
    y = d["Yk"][idx].ravel()
    m = min(int(round(FA * len(idx))), len(y) - 1)
    return -np.partition(-y, m)[m]


def pd_(d, idx, e):
    return float((d["H"][idx] > e).sum() / d["nh"][idx].sum())


def fa_(d, idx, e, tam):
    if tam:
        return float((d["Y"][idx] > e).sum() / len(idx))
    c = (d["Y32"][idx] > e).sum(1)
    return float("inf") if (c >= 32).any() else float(c.sum() / len(idx))


def main():
    kal = pickle.load(open(GIRDI / "skor_kal.pkl", "rb"))
    adlar, tohumlar, nk = kal["adlar"], kal["tohumlar"], kal["n"]
    agk = [("ag_genel", t) for t in tohumlar]
    anah = [(a, 0) for a in adlar] + agk
    havuz = dict(h10=list(adlar), h6=[a for a in adlar if not a.startswith("ay_")])
    tz = {c: pickle.load(open(GIRDI / f"skor_{c}.pkl", "rb")) for c in TUM}
    K = int(round(FA * max([nk] + [z["n"] for z in tz.values()]))) + 3
    Dk = {a: hazirla(kal["skor"][a], nk, K) for a in anah}
    Dt = {c: {a: hazirla(tz[c]["skor"][a], tz[c]["n"], K) for a in anah} for c in TUM}
    nt = {c: tz[c]["n"] for c in TUM}
    nd = len(tohumlar)

    def degerlendir(ik, ts, it, c, tam):
        """Bir çekim (ya da nokta tahmini): her havuz ve uç nokta için ref, D ve ek ölçüler."""
        d = Dt[c]
        e1 = {a: esik(d[a], it[c]) for a in anah}                         # E1: test etiketli (oracle) eşik
        p1 = {a: pd_(d[a], it[c], e1[a]) for a in anah}
        ek = {a: esik(Dk[a], ik) for a in anah}                           # E2: kal eşiği
        p2 = {a: pd_(d[a], it[c], ek[a]) for a in anah}
        f2 = {a: fa_(d[a], it[c], ek[a], tam) for a in anah}
        ag1 = 100 * np.mean([p1[agk[j]] for j in ts])
        ag2 = 100 * np.mean([p2[agk[j]] for j in ts])
        fag = float(np.mean([f2[agk[j]] for j in ts]))
        sonuc = {}
        for hv, h in havuz.items():
            r1 = max(h, key=lambda x: p1[(x, 0)])
            ad_ = [x for x in h if f2[(x, 0)] <= SINIR] or list(h)
            r2 = max(ad_, key=lambda x: p2[(x, 0)])
            sonuc[hv] = dict(E1=dict(ref=r1, pd_ref=100 * p1[(r1, 0)], pd_ag=ag1, D=ag1 - 100 * p1[(r1, 0)]),
                             E2=dict(ref=r2, pd_ref=100 * p2[(r2, 0)], pd_ag=ag2, D=ag2 - 100 * p2[(r2, 0)], yt_ag=fag, yt_ref=f2[(r2, 0)]))
        return sonuc, p1, p2, f2

    tum_k, tum_ts = np.arange(nk), np.arange(nd)
    tum_t = {c: np.arange(nt[c]) for c in TUM}
    nokta, p1n, p2n, f2n = {}, {}, {}, {}
    for c in TUM:
        nokta[c], p1n[c], p2n[c], f2n[c] = degerlendir(tum_k, tum_ts, tum_t, c, True)
    # tutarlılık kontrolü: E1 noktası ilgili deneyin temel.json'ındaki (s8, fa0.01) değerle aynı olmalı
    tj = json.load(open(GIRDI / "temel.json", encoding="utf8")) if (GIRDI / "temel.json").exists() else []
    kontrol = []
    for s in tj:
        if s.get("det") == "FARK" and s.get("olcu") == "fa0.01" and s.get("tohumlar") == "s8" and s["kosul"] in TUM:
            kontrol.append(abs(s["fark"] - nokta[s["kosul"]][s["havuz"]]["E1"]["D"]))
    print(f"tutarlılık: E1 noktası ile temel.json arasında en büyük fark {max(kontrol) if kontrol else float('nan'):.2e} ({len(kontrol)} karşılaştırma)", flush=True)

    rng = np.random.default_rng(TOHUM)
    D = {(hv, ep, c): [] for hv in havuz for ep in ("E1", "E2") for c in TUM}
    for b in range(B):
        ik = rng.integers(0, nk, nk)
        ts = rng.integers(0, nd, nd)
        it = {c: rng.integers(0, nt[c], nt[c]) for c in TUM}
        for c in TUM:
            s, *_ = degerlendir(ik, ts, it, c, False)
            for hv in havuz:
                for ep in ("E1", "E2"):
                    D[(hv, ep, c)].append(s[hv][ep]["D"])
        if b % 200 == 0:
            print(f"çekim {b}/{B}", flush=True)

    def sag(r, c, ep, hv):
        ok = r["D"] >= 5 and r["alt_bonf"] > 0
        if ep == "E2":
            ok = ok and r["yt_ag"] <= SINIR and r["yt_ref"] <= SINIR
        return ok

    cikti, satir = {}, []
    for hv in havuz:
        for ep in ("E1", "E2"):
            cikti[f"{hv}_{ep}"] = {}
            for c in TUM:
                r = dict(nokta[c][hv][ep])
                v = np.array(D[(hv, ep, c)])
                for ad_, q in YUZDELIK.items():
                    r[ad_] = float(np.percentile(v, q))
                r["sapma"] = float(v.mean() - r["D"])      # bootstrap ortalaması − nokta: referans seçimi iyimserliği
                r["sag"] = bool(sag(r, c, ep, hv))
                cikti[f"{hv}_{ep}"][c] = r
            s4 = sum(cikti[f"{hv}_{ep}"][c]["sag"] for c in ANA)
            s7 = sum(cikti[f"{hv}_{ep}"][c]["sag"] for c in TUM)
            cikti[f"{hv}_{ep}"]["S4"], cikti[f"{hv}_{ep}"]["S7"] = int(s4), int(s7)
            satir.append(f"\n### {AD} | {hv} | {ep}   S4 = {s4}/4, S7 = {s7}/7   (B = {B})\n")
            satir.append("| koşul | referans (nokta) | ref % | ağ % | D | %95 aralık | alt sınır (1,25) | **alt sınır (Bonferroni 0,625)** | bootstrap−nokta | " + ("ağ yanlış tespit | ref yanlış tespit | " if ep == "E2" else "") + "sağlandı |")
            satir.append("|---|---|---|---|---|---|---|---|---|" + ("---|---|" if ep == "E2" else "") + "---|")
            for c in TUM:
                r = cikti[f"{hv}_{ep}"][c]
                ek = f" {r['yt_ag']:.2f} | {r['yt_ref']:.2f} |" if ep == "E2" else ""
                satir.append(f"| {c} | {r['ref']} | {r['pd_ref']:.1f} | {r['pd_ag']:.1f} | {r['D']:+.1f} | [{r['alt95']:+.1f}, {r['ust95']:+.1f}] | {r['alt975']:+.1f} | **{r['alt_bonf']:+.1f}** | {r['sapma']:+.1f} |{ek} {'evet' if r['sag'] else 'hayır'} |")

    # tohum başına betimleyici D (E1, nokta referansı)
    satir.append("\n### Tohum başına D (E1, noktadaki referansa göre; yalnız betimleyici)\n")
    satir.append("| havuz | koşul | tohum başına D (1..8) | en küçük | en büyük | D > 0 olan tohum |")
    satir.append("|---|---|---|---|---|---|")
    tohum_d = {}
    for hv in havuz:
        for c in ANA:
            r1 = nokta[c][hv]["E1"]["ref"]
            ds = [100 * (p1n[c][a] - p1n[c][(r1, 0)]) for a in agk]
            tohum_d[f"{hv}_{c}"] = ds
            satir.append(f"| {hv} | {c} | {', '.join(f'{x:+.1f}' for x in ds)} | {min(ds):+.1f} | {max(ds):+.1f} | {sum(x > 0 for x in ds)}/{nd} |")

    # yanlış tespit kalibrasyonu (karıştırıcısız test, kal eşiği): tam Poisson aralığı
    satir.append("\n### Sabit eşikte (kal) yanlış tespit kalibrasyonu, karıştırıcısız test sahneleri (tam Poisson %95 aralığı)\n")
    satir.append("| yöntem | yanlış tespit sayısı | sahne | oran/harita | %95 aralık |")
    satir.append("|---|---|---|---|---|")
    n0 = nt["test"]
    kal_tablo = {}
    for a in adlar:
        say = int(round(f2n["test"][(a, 0)] * n0))
        lo, hi = (chi2.ppf(0.025, 2 * say) / 2 / n0 if say else 0.0), chi2.ppf(0.975, 2 * say + 2) / 2 / n0
        kal_tablo[a] = (say, say / n0, lo, hi)
        satir.append(f"| {a} | {say} | {n0} | {say / n0:.4f} | [{lo:.4f}, {hi:.4f}] |")
    say_t = [int(round(f2n["test"][a] * n0)) for a in agk]
    satir.append(f"| ağ, tohum başına | {', '.join(map(str, say_t))} | {n0} | ort. {np.mean(say_t) / n0:.4f} (aralık {min(say_t) / n0:.4f}–{max(say_t) / n0:.4f}) | — |")
    satir.append(f"\nHedef 0,01/harita = {int(round(FA * n0))} olay/{n0} sahne; bu sayıda tam Poisson aralığı [{chi2.ppf(0.025, 2 * int(round(FA * n0))) / 2 / n0:.4f}, {chi2.ppf(0.975, 2 * int(round(FA * n0)) + 2) / 2 / n0:.4f}].")

    metin = "\n".join(satir)
    CIKTI.mkdir(parents=True, exist_ok=True)
    (CIKTI / f"karar27_{AD}.md").write_text(metin, encoding="utf8")
    json.dump(dict(B=B, sonuc=cikti, tohum_D=tohum_d, kal_yt=kal_tablo), open(CIKTI / f"karar27_{AD}.json", "w", encoding="utf8"), ensure_ascii=False, indent=1, default=float)
    print(metin)


if __name__ == "__main__":
    main()
