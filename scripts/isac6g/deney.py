"""ISAC pilot deneyi. Ölçütler: OLCUTLER.md. Çalıştırma: python -X utf8 deney.py"""
import concurrent.futures as cf
import json
import pathlib

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier

import sim

CIKTI = pathlib.Path(__file__).resolve().parent / "cikti"
ALFA = 0.05
ADET = dict(egitim=3000, kal=1500, test=2000, saldiri=800)


def uret(is_):
    tohum, aile, n = is_
    rng = np.random.default_rng(tohum)
    h, a = zip(*[sim.sahne(rng, aile) for _ in range(n)])
    return pd.DataFrame(h), pd.DataFrame(a)


def veri(tohum, havuz):
    isler = {}
    for i, (ad, n) in enumerate([("egitim", ADET["egitim"]), ("kal", ADET["kal"]), ("test", ADET["test"])]):
        isler[ad] = (tohum * 1000 + i, None, n)
    for j, aile in enumerate(sim.AILELER):
        isler["s_" + aile] = (tohum * 1000 + 10 + j, aile, ADET["saldiri"])   # denetimli eğitim için
        isler["t_" + aile] = (tohum * 1000 + 30 + j, aile, ADET["saldiri"])   # test
    return dict(zip(isler, havuz.map(uret, isler.values())))


def p_deger(kal, x, iki_yonlu):
    """Normal kalibrasyona göre deneysel p-değeri (küçük = olağandışı)."""
    k = np.sort(kal)
    ust = (len(k) - np.searchsorted(k, x, side="left") + 1) / (len(k) + 1)
    if not iki_yonlu:
        return ust
    alt = (np.searchsorted(k, x, side="right") + 1) / (len(k) + 1)
    return np.minimum(1, 2 * np.minimum(ust, alt))


def banka(kal, x):
    """Klasik banka: her istatistiğin p-değerinin en küçüğü (eşik yine normal veriden)."""
    return -np.min([p_deger(kal[c].to_numpy(), x[c].to_numpy(), True) for c in kal.columns], axis=0)


def mahalanobis(egit):
    mu = egit.mean(0)
    C = np.cov(egit, rowvar=False) + 1e-6 * np.eye(egit.shape[1])
    Ci = np.linalg.inv(C)
    return lambda x: np.einsum("ij,jk,ik->i", x - mu, Ci, x - mu)


def alarm_orani(skor_kal, skor):
    n = len(skor_kal)
    k = int(np.ceil((n + 1) * (1 - ALFA)))
    return float((skor > np.sort(skor_kal)[k - 1]).mean())


def degerlendir(v):
    satir = []
    gorunum = {"haberlesme": lambda d: d[0], "algilama": lambda d: d[1],
               "ikisi": lambda d: pd.concat([d[0].add_prefix("h_"), d[1].add_prefix("a_")], axis=1)}
    for gad, sec in gorunum.items():
        egit, kal, test = sec(v["egitim"]), sec(v["kal"]), sec(v["test"])
        hedefler = {a: sec(v["t_" + a]) for a in sim.AILELER}
        yontemler = {}
        # klasik: her istatistik tek başına (iki yönlü), sonra banka
        for c in kal.columns:
            yontemler[("klasik_tek", c)] = lambda x, c=c: -p_deger(kal[c].to_numpy(), x[c].to_numpy(), True)
        yontemler[("klasik_banka", "")] = lambda x: banka(kal, x)
        # öğrenen, yalnız normal
        olcek_mu, olcek_s = egit.mean(), egit.std() + 1e-9
        z = lambda x: ((x - olcek_mu) / olcek_s).to_numpy()
        mah = mahalanobis(z(egit))
        yontemler[("mahalanobis", "")] = lambda x: mah(z(x))
        orman = IsolationForest(n_estimators=300, random_state=0).fit(z(egit))
        yontemler[("isolation_forest", "")] = lambda x: -orman.score_samples(z(x))
        for (yon, ist), f in yontemler.items():
            k = f(kal)
            fa = alarm_orani(k, f(test))
            for aile, h in hedefler.items():
                satir.append(dict(gorunum=gad, yontem=yon, istatistik=ist, aile=aile, yakalama=alarm_orani(k, f(h)), fa=fa))
        # denetimli açık küme: sınanan aile eğitimde YOK
        for aile, h in hedefler.items():
            diger = [sec(v["s_" + a]) for a in sim.AILELER if a not in (aile, "sahte_hedef")]
            X = pd.concat([egit] + diger)
            y = np.r_[np.zeros(len(egit)), np.ones(sum(map(len, diger)))]
            rf = RandomForestClassifier(n_estimators=200, min_samples_leaf=3, random_state=0, class_weight="balanced").fit(X, y)
            f = lambda x: rf.predict_proba(x)[:, 1]
            k = f(kal)
            satir.append(dict(gorunum=gad, yontem="rf_aile_disarida", istatistik="", aile=aile,
                              yakalama=alarm_orani(k, f(h)), fa=alarm_orani(k, f(test))))
    return satir


def main():
    CIKTI.mkdir(exist_ok=True)
    tum = []
    with cf.ProcessPoolExecutor(6) as havuz:
        for tohum in [1, 2, 3]:
            v = veri(tohum, havuz)
            tum += [dict(tohum=tohum, **s) for s in degerlendir(v)]
            print("bitti tohum", tohum, flush=True)
    t = pd.DataFrame(tum)
    t.to_csv(CIKTI / "sonuc.csv", index=False)
    pd.set_option("display.width", 220)
    o = t.groupby(["gorunum", "yontem", "istatistik", "aile"])[["yakalama", "fa"]].mean().reset_index()

    # klasik tek istatistiklerin aile başına en iyisi (seçim sonuca bakılarak yapıldığı için iyimser: klasik lehine)
    tek = o[o.yontem == "klasik_tek"]
    eniyi = tek.loc[tek.groupby(["gorunum", "aile"]).yakalama.idxmax()]
    print("\n=== Aile başına en iyi tek klasik istatistik ===")
    print(eniyi[["gorunum", "aile", "istatistik", "yakalama", "fa"]].round(3).to_string(index=False))

    print("\n=== Yöntemler (3 tohum ortalaması, yakalama) ===")
    m = o[o.yontem != "klasik_tek"].pivot_table(index=["gorunum", "yontem"], columns="aile", values="yakalama")
    print(m[sim.AILELER].round(2).to_string())
    print("\n=== Gerçekleşen yanlış alarm ===")
    print(o[o.yontem != "klasik_tek"].groupby(["gorunum", "yontem"]).fa.mean().round(3).to_string())

    jam = [a for a in sim.AILELER if a != "sahte_hedef"]
    klasik = o[o.yontem.isin(["klasik_tek", "klasik_banka"])].groupby("aile").yakalama.max()
    bankalar = o[o.yontem == "klasik_banka"].groupby("aile").yakalama.max()
    ogrenen = o[~o.yontem.isin(["klasik_tek", "klasik_banka"])]
    print("\n=== Ölçütler ===")
    print("E1 | aile başına en iyi klasik:", klasik[jam].round(3).to_dict())
    print("E1 | her aile >= 0.90 mı:", bool((klasik[jam] >= .90).all()))
    for a in jam:
        eni = ogrenen[ogrenen.aile == a].sort_values("yakalama").iloc[-1]
        print(f"E2 | {a:14s} klasik banka {bankalar[a]:.3f} | en iyi öğrenen {eni.yakalama:.3f} ({eni.gorunum}/{eni.yontem})"
              f" | fark {eni.yakalama - bankalar[a]:+.3f} | E2 adayı: {bool(bankalar[a] < .70 and eni.yakalama - bankalar[a] >= .10)}")
    json.dump(tum, open(CIKTI / "sonuc.json", "w", encoding="utf8"))


if __name__ == "__main__":
    main()
