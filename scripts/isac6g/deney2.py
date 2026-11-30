"""İkinci sınama. Ölçütler: OLCUTLER_2.md. Çalıştırma: python -X utf8 deney2.py"""
import concurrent.futures as cf
import json

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from deney import ADET, CIKTI, alarm_orani, mahalanobis, p_deger, uret

IKI = ["genis_bant", "kismi_bant", "darbeli", "ton"]
HAB = ["pilot_hedefli", "ul_genis", "ul_darbeli"]
ALG = ["algi_genis", "algi_darbeli"]
MODEL = {
    "rf": lambda: RandomForestClassifier(n_estimators=200, min_samples_leaf=3, random_state=0, class_weight="balanced"),
    "lojistik": lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000, class_weight="balanced")),
    "sinir_agi": lambda: make_pipeline(StandardScaler(), MLPClassifier((64, 64), alpha=1e-3, max_iter=300,
                                                                      early_stopping=True, random_state=0)),
}
GORUNUM = {"haberlesme": lambda d: d[0], "algilama": lambda d: d[1],
           "ikisi": lambda d: pd.concat([d[0].add_prefix("h_"), d[1].add_prefix("a_")], axis=1)}


def veri(tohum, havuz):
    isler = {ad: (tohum * 1000 + 100 + i, None, ADET[ad]) for i, ad in enumerate(["egitim", "kal", "test"])}
    for j, a in enumerate(IKI + HAB + ALG):
        isler["s_" + a] = (tohum * 1000 + 120 + j, a, ADET["saldiri"])
        isler["t_" + a] = (tohum * 1000 + 140 + j, a, ADET["saldiri"])
    return dict(zip(isler, havuz.map(uret, isler.values())))


def degerlendir(v):
    satir = []
    g = {ad: {k: sec(d) for k, d in v.items()} for ad, sec in GORUNUM.items()}
    for aile in HAB + ALG:
        ilgili = "haberlesme" if aile in HAB else "algilama"
        tek = [a for a in HAB + ALG if a != aile]
        for karisim, egitim_aileleri in [("T1", IKI), ("T2", IKI + tek)]:
            for mad, kur in MODEL.items():
                skor = {}
                for gad, d in g.items():
                    X = pd.concat([d["egitim"]] + [d["s_" + a] for a in egitim_aileleri])
                    y = np.r_[np.zeros(len(d["egitim"])), np.ones(sum(len(d["s_" + a]) for a in egitim_aileleri))]
                    m = kur().fit(X, y)
                    skor[gad] = {k: m.predict_proba(d[k])[:, 1] for k in ["kal", "test", "t_" + aile]}
                    satir.append(dict(aile=aile, karisim=karisim, model=mad, gorunum=gad,
                                      yakalama=alarm_orani(skor[gad]["kal"], skor[gad]["t_" + aile]),
                                      fa=alarm_orani(skor[gad]["kal"], skor[gad]["test"])))
                # çare 1: taraf başına ayrı model + VEYA (ortak yanlış alarm bütçesi)
                birlesik = {k: -np.minimum(p_deger(skor["haberlesme"]["kal"], skor["haberlesme"][k], False),
                                           p_deger(skor["algilama"]["kal"], skor["algilama"][k], False))
                            for k in ["kal", "test", "t_" + aile]}
                satir.append(dict(aile=aile, karisim=karisim, model=mad, gorunum="veya",
                                  yakalama=alarm_orani(birlesik["kal"], birlesik["t_" + aile]),
                                  fa=alarm_orani(birlesik["kal"], birlesik["test"])))
        # çare 2: yalnız normal veriden Mahalanobis (iki taraf birlikte)
        d = g["ikisi"]
        mu, s = d["egitim"].mean(), d["egitim"].std() + 1e-9
        z = lambda x: ((x - mu) / s).to_numpy()
        f = mahalanobis(z(d["egitim"]))
        k = f(z(d["kal"]))
        satir.append(dict(aile=aile, karisim="-", model="mahalanobis", gorunum="ikisi",
                          yakalama=alarm_orani(k, f(z(d["t_" + aile]))), fa=alarm_orani(k, f(z(d["test"])))))
    return satir


def yazdir(t):
    pd.set_option("display.width", 220)
    o = t.groupby(["karisim", "model", "aile", "gorunum"]).yakalama.mean().unstack("gorunum")
    sira = HAB + ALG
    for karisim in ["T1", "T2"]:
        x = o.loc[karisim].copy()
        x["ilgili"] = [r.haberlesme if a in HAB else r.algilama for (_, a), r in x.iterrows()]
        x["fark"] = x.ilgili - x.ikisi
        x["veya_kaybi"] = x.ilgili - x.veya
        print(f"\n=== {karisim} ===")
        print(x[["ilgili", "ikisi", "fark", "veya", "veya_kaybi"]].reindex(pd.MultiIndex.from_product([list(MODEL), sira])).round(2).to_string())
    mah = t[t.model == "mahalanobis"].groupby("aile").yakalama.mean()
    print("\n=== Yalnız-normal Mahalanobis (iki taraf) ===")
    print(mah.reindex(sira).round(2).to_string())
    print("\nortalama yanlış alarm:", round(t.fa.mean(), 3), "| en büyük (koşul ortalaması):",
          round(t.groupby(["karisim", "model", "gorunum"]).fa.mean().max(), 3))

    fark = {}
    for karisim in ["T1", "T2"]:
        for mad in MODEL:
            for a in sira:
                r = o.loc[(karisim, mad, a)]
                ilg = r["haberlesme" if a in HAB else "algilama"]
                fark[(karisim, mad, a)] = (ilg - r["ikisi"], ilg - r["veya"], ilg - mah[a])
    print("\n=== Ölçütler ===")
    var = {m: (any(fark[("T1", m, a)][0] >= .20 for a in HAB), any(fark[("T1", m, a)][0] >= .20 for a in ALG)) for m in MODEL}
    print("S1/S2 | model başına (haberleşme yönünde var, algılama yönünde var):", var)
    print("S2 | iki yönde de gösteren model sayısı:", sum(a and b for a, b in var.values()))
    etkili = [(m, a) for m in MODEL for a in sira if fark[("T1", m, a)][0] >= .20]
    print("T1'de fark >= 20 puan olan (model, saldırı):", [(m, a, round(float(fark[("T1", m, a)][0]), 2)) for m, a in etkili])
    if etkili:
        print("S3 | VEYA ile kayıp <= 10 puan:", sum(fark[("T1", m, a)][1] <= .10 for m, a in etkili), "/", len(etkili),
              "| Mahalanobis ile kayıp <= 10 puan:", sum(fark[("T1", m, a)][2] <= .10 for m, a in etkili), "/", len(etkili))
        print("S4 | T2'de fark < 10 puan:", sum(fark[("T2", m, a)][0] < .10 for m, a in etkili), "/", len(etkili))


def main():
    CIKTI.mkdir(exist_ok=True)
    tum = []
    with cf.ProcessPoolExecutor(6) as havuz:
        for tohum in [1, 2, 3]:
            v = veri(tohum, havuz)
            tum += [dict(tohum=tohum, **s) for s in degerlendir(v)]
            print("bitti tohum", tohum, flush=True)
    t = pd.DataFrame(tum)
    t.to_csv(CIKTI / "sonuc2.csv", index=False)
    json.dump(tum, open(CIKTI / "sonuc2.json", "w", encoding="utf8"))
    yazdir(t)


if __name__ == "__main__":
    main()
