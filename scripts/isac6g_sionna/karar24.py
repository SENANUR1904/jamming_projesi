"""OLCUTLER24 kararı: cikti/d24/skor_*.pkl -> E1, E2, ikincil çıktılar. Etiket yok, sayı var.

  python -X utf8 karar24.py [klasör]      (varsayılan cikti/d24; hata arama için cikti/d24_duman)

E1 (eşit yanlış tespit, 0,01/harita, test sahneleri yeniden örneklenir):  D = ağ(8 tohum ortalaması) - en iyi h10 dedektörü.
E2 (sabit eşik, eşik 'kal' sahnelerinden 0,01/harita):  tam hat bootstrap'ı = kal sahneleri + test sahneleri + ağ tohumları yeniden örneklenir.
Her iki uç nokta için alt sınır = yüzdelik 1,25 (iki uç noktalı aile için %97,5 aralığı); %95 alt sınır (yüzdelik 2,5) de raporlanır.
Bir koşul "sağlandı" = D >= 5 puan ve alt sınır (1,25) > 0 (E2'de ek olarak ağın test sahnesinde ortalama yanlış tespiti <= 0,02/harita).
Üç yollu sınıf: "destekleniyor" (sağlandı) | ">=5 puan üstünlük reddedildi" (%95 üst sınır < 5) | "belirsiz" (ikisi de değil).
"""
import json
import pathlib
import pickle
import sys

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent / "cikti"
DIZIN = KOK / (sys.argv[1] if len(sys.argv) > 1 else "d24")
ANA = ["test", "genis_bant", "kismi_bant", "ton"]
TUM = ANA + ["darbeli", "menzil_seridi", "doppler_seridi"]
DUMAN = DIZIN.name.endswith("duman")
if DUMAN:                                   # hata arama: yalnız var olan koşullar, küçük B
    ANA = [c for c in ANA if (DIZIN / f"skor_{c}.pkl").exists()]
    TUM = [c for c in TUM if (DIZIN / f"skor_{c}.pkl").exists()]
B = 20 if DUMAN else 1000
TOHUM_BS = 24024
FA = 0.01


def esik(t, secilen, fa):
    y = np.concatenate([t[i][0] for i in secilen])
    m = min(int(round(fa * len(secilen))), len(y) - 1)
    return -np.partition(-y, m)[m]


def pd_(t, secilen, e):
    hs = np.concatenate([t[i][1] for i in secilen])
    return float((hs > e).mean())


def yt(t, secilen, e):
    return float(sum((t[i][0] > e).sum() for i in secilen) / len(secilen))


def yukle(ad):
    return pickle.load(open(DIZIN / f"skor_{ad}.pkl", "rb"))


def sinif(r, sag):
    return "destekleniyor" if sag else (">=5 puan üstünlük reddedildi" if r["ust95"] < 5 else "belirsiz")


def main():
    kal = yukle("kal")
    skor_k, nk, adlar, tohumlar = kal["skor"], kal["n"], kal["adlar"], kal["tohumlar"]
    havuzlar = dict(h10=list(adlar), h6=[a for a in adlar if not a.startswith("ay_")])
    agk = [("ag_genel", t) for t in tohumlar]
    rng = np.random.default_rng(TOHUM_BS)
    cikti = {}
    tum_k = np.arange(nk)
    for kosul in TUM:
        z = yukle(kosul)
        skor_t, nt = z["skor"], z["n"]
        tum_t = np.arange(nt)
        # --- nokta tahminleri
        e_ap = {det: esik(skor_t[(det, 0)], tum_t, FA) for det in adlar}          # eşit FA: test etiketli eşik
        pd_eq = {det: pd_(skor_t[(det, 0)], tum_t, e_ap[det]) for det in adlar}
        e_ag = {a: esik(skor_t[a], tum_t, FA) for a in agk}
        ag_eq = np.mean([pd_(skor_t[a], tum_t, e_ag[a]) for a in agk])
        e_kal = {det: esik(skor_k[(det, 0)], tum_k, FA) for det in adlar}
        e_kal_ag = {a: esik(skor_k[a], tum_k, FA) for a in agk}
        yt_kal = {det: yt(skor_t[(det, 0)], tum_t, e_kal[det]) for det in adlar}
        ag_kal_pd = np.mean([pd_(skor_t[a], tum_t, e_kal_ag[a]) for a in agk])
        ag_kal_yt = float(np.mean([yt(skor_t[a], tum_t, e_kal_ag[a]) for a in agk]))
        cikti[kosul] = dict(n_test=nt, hedef=int(sum(len(x[1]) for x in skor_t[(adlar[0], 0)])))
        for hv, havuz in havuzlar.items():
            ref1 = max(havuz, key=lambda x: pd_eq[x])
            adaylar = [x for x in havuz if yt_kal[x] <= 0.02] or list(havuz)
            ref2 = max(adaylar, key=lambda x: pd_(skor_t[(x, 0)], tum_t, e_kal[x]))
            # --- E1 bootstrap: test sahneleri
            d1 = []
            for _ in range(B):
                sec = rng.integers(0, nt, nt)
                r = pd_(skor_t[(ref1, 0)], sec, esik(skor_t[(ref1, 0)], sec, FA))
                a = np.mean([pd_(skor_t[x], sec, esik(skor_t[x], sec, FA)) for x in agk])
                d1.append(100 * (a - r))
            d1 = np.array(d1)
            D1 = 100 * (ag_eq - pd_eq[ref1])
            # --- E2 bootstrap: kal + test sahneleri + ağ tohumları (tam hat)
            d2, f2 = [], []
            for _ in range(B):
                sk = rng.integers(0, nk, nk)
                st = rng.integers(0, nt, nt)
                ts = rng.integers(0, len(agk), len(agk))
                r = pd_(skor_t[(ref2, 0)], st, esik(skor_k[(ref2, 0)], sk, FA))
                pa, fa_ = [], []
                for j in range(len(agk)):
                    a = agk[j]
                    e = esik(skor_k[a], sk, FA)
                    pa.append(pd_(skor_t[a], st, e))
                    fa_.append(yt(skor_t[a], st, e))
                d2.append(100 * (np.mean([pa[j] for j in ts]) - r))
                f2.append(np.mean([fa_[j] for j in ts]))
            d2, f2 = np.array(d2), np.array(f2)
            D2 = 100 * (ag_kal_pd - pd_(skor_t[(ref2, 0)], tum_t, e_kal[ref2]))
            cikti[kosul][hv] = dict(
                E1=dict(ref=ref1, pd_ref=100 * pd_eq[ref1], pd_ag=100 * ag_eq, D=D1,
                        alt95=float(np.percentile(d1, 2.5)), alt975=float(np.percentile(d1, 1.25)), ust95=float(np.percentile(d1, 97.5))),
                E2=dict(ref=ref2, pd_ref=100 * pd_(skor_t[(ref2, 0)], tum_t, e_kal[ref2]), pd_ag=100 * ag_kal_pd, D=D2,
                        alt95=float(np.percentile(d2, 2.5)), alt975=float(np.percentile(d2, 1.25)), ust95=float(np.percentile(d2, 97.5)),
                        yt_ag=ag_kal_yt, yt_ag_ust=float(np.percentile(f2, 97.5)), yt_ref=yt_kal[ref2]))
        print(f"{kosul:14s} tamam", flush=True)

    satir = []
    sonuc = {}
    for hv in ("h10", "h6"):
        for uc in ("E1", "E2"):
            def sag(kosul):
                r = cikti[kosul][hv][uc]
                ok = r["D"] >= 5 and r["alt975"] > 0
                if uc == "E2":
                    ok = ok and r["yt_ag"] <= 0.02
                return ok
            s4 = int(sum(sag(c) for c in ANA))
            s7 = int(sum(sag(c) for c in TUM))
            sonuc[f"{hv}_{uc}"] = dict(S4=s4, S7=s7)
            satir.append(f"\n### {hv} | {uc}  (S4 = {s4}/4, S7 = {s7}/7)\n")
            satir.append("| koşul | referans | ref % | ağ % | D | %95 aralık | alt sınır 1,25 | sağlandı | sınıf |" + (" ağ yanlış tespit/harita |" if uc == "E2" else ""))
            satir.append("|---|---|---|---|---|---|---|---|---|" + ("---|" if uc == "E2" else ""))
            for c in TUM:
                r = cikti[c][hv][uc]
                ek = f" {r['yt_ag']:.2f} |" if uc == "E2" else ""
                satir.append(f"| {c} | {r['ref']} | {r['pd_ref']:.1f} | {r['pd_ag']:.1f} | {r['D']:+.1f} | [{r['alt95']:+.1f}, {r['ust95']:+.1f}] | {r['alt975']:+.1f} | {'evet' if sag(c) else 'hayır'} | {sinif(r, sag(c))} |{ek}")
    metin = "\n".join(satir)
    json.dump(dict(sonuc=sonuc, ayrinti=cikti), open(DIZIN / "karar.json", "w", encoding="utf8"), ensure_ascii=False, indent=1, default=float)
    (DIZIN / "karar.md").write_text(metin, encoding="utf8")
    print(metin)
    print(json.dumps(sonuc))


if __name__ == "__main__":
    main()
