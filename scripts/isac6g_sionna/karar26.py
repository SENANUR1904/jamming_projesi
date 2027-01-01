"""Deney 26 (OLCUTLER26.md) parça P kararı: cikti/d26/skor_*.pkl + cikti/d24/skor_kal.pkl -> tablo ve karar. Etiket yok, sayı var.

  python -X utf8 karar26.py [klasör]     (varsayılan cikti/d26; hata arama için cikti/d26_duman)
Her koşulda: D (oracle, eşit yanlış tespit 0,01/harita; ağ 8 tohum ortalaması - en iyi h10 dedektörü; test sahneleri yeniden örneklenir, B = 1000, tohum 26026),
sabit eşik (kal = deney 24 eşik sahneleri, 0,01/harita) altında ağın ve referansın yanlış tespiti/harita ve yakalaması.
"""
import json
import pathlib
import pickle
import sys

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent / "cikti"
DIZIN = KOK / (sys.argv[1] if len(sys.argv) > 1 else "d26")
FA, B, TOHUM = 0.01, (20 if "duman" in str(DIZIN) else 1000), 26026
DUV = [0.10, 0.20, 0.30]


def esik(t, sec, fa=FA):
    y = np.concatenate([t[i][0] for i in sec])
    m = min(int(round(fa * len(sec))), len(y) - 1)
    return -np.partition(-y, m)[m]


def pd_(t, sec, e):
    return float((np.concatenate([t[i][1] for i in sec]) > e).mean())


def yt(t, sec, e):
    return float(sum((t[i][0] > e).sum() for i in sec) / len(sec))


def main():
    kal = pickle.load(open(KOK / "d24" / "skor_kal.pkl", "rb"))
    sk, nk, adlar, tohumlar = kal["skor"], kal["n"], kal["adlar"], kal["tohumlar"]
    agk = [("ag_genel", t) for t in tohumlar]
    tum_k = np.arange(nk)
    e_kal = {a: esik(sk[a], tum_k) for a in sk}
    rng = np.random.default_rng(TOHUM)
    kosullar = sorted(p.stem[5:] for p in DIZIN.glob("skor_*.pkl"))
    sonuc = {}
    for c in kosullar:
        z = pickle.load(open(DIZIN / f"skor_{c}.pkl", "rb"))
        s, n = z["skor"], z["n"]
        agk = [("ag_genel", t) for t in z["tohumlar"]]          # hata arama koşusunda 3, gerçekte 8 tohum
        tum = np.arange(n)
        adlar_ = [(x, 0) for x in adlar]
        eq = {a: pd_(s[a], tum, esik(s[a], tum)) for a in adlar_}
        ref = max(adlar_, key=lambda a: eq[a])
        ag_eq = np.mean([pd_(s[a], tum, esik(s[a], tum)) for a in agk])
        D = 100 * (ag_eq - eq[ref])
        dd = []
        for _ in range(B):
            sec = rng.integers(0, n, n)
            r = pd_(s[ref], sec, esik(s[ref], sec))
            a = np.mean([pd_(s[x], sec, esik(s[x], sec)) for x in agk])
            dd.append(100 * (a - r))
        ag_fa = float(np.mean([yt(s[a], tum, e_kal[a]) for a in agk]))
        ag_pd = 100 * float(np.mean([pd_(s[a], tum, e_kal[a]) for a in agk]))
        ref_fa = yt(s[ref], tum, e_kal[ref])
        ref_pd = 100 * pd_(s[ref], tum, e_kal[ref])
        # klasik CFAR en iyisi (h6) de raporlanır
        h6 = [a for a in adlar_ if not a[0].startswith("ay_")]
        ref6 = max(h6, key=lambda a: eq[a])
        sonuc[c] = dict(n=n, ref=ref[0], pd_ref_eq=100 * eq[ref], pd_ag_eq=100 * ag_eq, D=D,
                        alt95=float(np.percentile(dd, 2.5)), ust95=float(np.percentile(dd, 97.5)),
                        ag_fa_kal=ag_fa, ag_pd_kal=ag_pd, ref_fa_kal=ref_fa, ref_pd_kal=ref_pd,
                        ref_h6=ref6[0], pd_ref6_eq=100 * eq[ref6], D6=100 * (ag_eq - eq[ref6]))
        print(c, f"D {D:+.1f} ağ FA {ag_fa:.3f}", flush=True)

    satir = ["| koşul | n | ref (h10) | ref % | ağ % | D | %95 aralık | ağ yanlış tespit/harita (kal eşiği) | ağ yakalama % (kal eşiği) | ref yanlış tespit/harita | D (yalnız klasik h6) |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for c in kosullar:
        r = sonuc[c]
        satir.append(f"| {c} | {r['n']} | {r['ref']} | {r['pd_ref_eq']:.1f} | {r['pd_ag_eq']:.1f} | {r['D']:+.1f} | [{r['alt95']:+.1f}, {r['ust95']:+.1f}] | "
                     f"{r['ag_fa_kal']:.3f} | {r['ag_pd_kal']:.1f} | {r['ref_fa_kal']:.3f} | {r['D6']:+.1f} |")
    # ön kayıtlı karar (OLCUTLER26.md, parça P)
    karar = {}
    if all(f"{t}_{d:.2f}" in sonuc for t in ("blok", "kapi") for d in DUV):
        fark = {d: sonuc[f"kapi_{d:.2f}"]["D"] - sonuc[f"blok_{d:.2f}"]["D"] for d in DUV}
        oran = {d: sonuc[f"blok_{d:.2f}"]["ag_fa_kal"] / max(sonuc[f"kapi_{d:.2f}"]["ag_fa_kal"], 1e-3) for d in DUV}
        yapi = sum(1 for d in DUV if fark[d] >= 15 and oran[d] >= 5) >= 2
        blok_yayilma = max(sonuc[f"blok_{d:.2f}"]["D"] for d in DUV) - min(sonuc[f"blok_{d:.2f}"]["D"] for d in DUV)
        kapi_yayilma = max(sonuc[f"kapi_{d:.2f}"]["D"] for d in DUV) - min(sonuc[f"kapi_{d:.2f}"]["D"] for d in DUV)
        oran_d = blok_yayilma >= 15 and kapi_yayilma < 15
        karar = dict(fark_D_kapi_eksi_blok={str(d): fark[d] for d in DUV}, fa_orani_blok_kapi={str(d): oran[d] for d in DUV},
                     yapi_aciklar=bool(yapi), blok_yayilma=blok_yayilma, kapi_yayilma=kapi_yayilma, gorev_orani_aciklar=bool(oran_d))
        satir.append("")
        satir.append(f"Eşleşen görev oranlarında D(kapı) − D(blok): " + ", ".join(f"{d:.2f}: {fark[d]:+.1f} (ağ yanlış tespit oranı blok/kapı {oran[d]:.1f}×)" for d in DUV))
        satir.append(f"**Yapı açıklıyor (ölçüt: ≥ 2/3 görev oranında fark ≥ 15 puan ve yanlış tespit oranı ≥ 5×): {'EVET' if yapi else 'HAYIR'}**")
        satir.append(f"Blokta D yayılması (görev 0,10–0,30): {blok_yayilma:.1f}; kapıda: {kapi_yayilma:.1f}; **görev oranı açıklıyor (blok ≥ 15, kapı < 15): {'EVET' if oran_d else 'HAYIR'}**")
    (DIZIN / "karar26.md").write_text("\n".join(satir), encoding="utf8")
    json.dump(dict(kosullar=sonuc, karar=karar), open(DIZIN / "karar26.json", "w", encoding="utf8"), ensure_ascii=False, indent=1, default=float)
    print("\n".join(satir))


if __name__ == "__main__":
    main()
