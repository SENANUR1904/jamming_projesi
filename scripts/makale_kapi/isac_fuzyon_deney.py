"""ISAC kapı testi: iki gözün birleştirilmesi, 'biri alarm verirse yeter' (VEYA) kuralından
fazlasını sağlıyor mu? Tüm yöntemler yalnız saldırısız veriden eğitilir ve aynı toplam
yanlış alarma kalibre edilir.

Önce:  node isac_ozellik_uret.js <i> 4   (i = 0..3)
Sonra: python isac_fuzyon_deney.py
"""
import json
import pathlib

import numpy as np
import pandas as pd
from sklearn.covariance import LedoitWolf
from sklearn.ensemble import IsolationForest

B = pathlib.Path(__file__).resolve().parent
ALFALAR = [0.05, 0.01]

df = pd.concat([pd.read_csv(f) for f in sorted((B / "cikti").glob("isac_*.csv"))], ignore_index=True)
S = [c for c in df.columns if c.startswith("s_")]
H = [c for c in df.columns if c.startswith("h_")]
eg, kal, test = (df[df.kume == k] for k in ("egitim", "kalib", "test"))


def mahalanobis(sut):
    mu = eg[sut].mean().to_numpy()
    sd = eg[sut].std().to_numpy() + 1e-9
    P = LedoitWolf().fit((eg[sut].to_numpy() - mu) / sd).precision_

    def skor(d):
        z = (d[sut].to_numpy() - mu) / sd
        return np.einsum("ij,jk,ik->i", z, P, z)

    return skor


def tek_yanli(sut):
    """Her özniteliğin yukarı yönlü sağlam z-skorunun en büyüğü."""
    med = eg[sut].median().to_numpy()
    mad = (eg[sut] - eg[sut].median()).abs().median().to_numpy() * 1.4826
    mad = np.where(mad < 1e-6, eg[sut].std().to_numpy() + 1e-6, mad)

    def skor(d):
        return ((d[sut].to_numpy() - med) / mad).max(axis=1)

    return skor


def orman(sut):
    m = IsolationForest(n_estimators=200, random_state=0).fit(eg[sut].to_numpy())
    return lambda d: -m.score_samples(d[sut].to_numpy())


def p_degeri(kal_skor, skor):
    """Conformal p-değeri: kalibrasyonda bu skordan büyük olanların oranı."""
    k = np.sort(kal_skor)
    return (1 + len(k) - np.searchsorted(k, skor, side="left")) / (len(k) + 1)


sonuc = {}
for ad, uret in [("tek_yanli", tek_yanli), ("mahalanobis", mahalanobis), ("orman", orman)]:
    fs, fh, fb = uret(S), uret(H), uret(S + H)
    ks, kh, kb = fs(kal), fh(kal), fb(kal)

    def birlesik(d):
        ps, ph = p_degeri(ks, fs(d)), p_degeri(kh, fh(d))
        return {
            "algilama": -ps,
            "haberlesme": -ph,
            "veya": -np.minimum(ps, ph),
            "fisher": -(np.log(ps) + np.log(ph)),
            "ortak": -p_degeri(kb, fb(d)),
        }

    bk, bt = birlesik(kal), birlesik(test)
    # küçük rastgele ek: eşit skorlarda eşik tam hedef oranı verebilsin
    r = np.random.default_rng(1)
    for yontem in bk:
        sk = bk[yontem] + r.uniform(0, 1e-9, len(kal))
        st = bt[yontem] + r.uniform(0, 1e-9, len(test))
        for a in ALFALAR:
            esik = np.quantile(sk, 1 - a, method="higher")
            alarm = st > esik
            g = pd.DataFrame({"tur": test.tur.values, "seviye": test.seviye.values, "alarm": alarm})
            sonuc[(ad, yontem, a)] = g.groupby(["tur", "seviye"]).alarm.mean()

tablo = pd.DataFrame(sonuc).T
tablo.index.names = ["skor", "yontem", "alfa"]
normal = ("yok", 0)
saldiri = [c for c in tablo.columns if c[0] != "yok"]
gorunur = [c for c in saldiri if c[0] not in ("sahte", "doppler")]

ozet = pd.DataFrame({
    "yanlis_alarm": tablo[normal],
    "ort_yakalama_gorunur": tablo[gorunur].mean(axis=1),
    "ort_yakalama_sahte": tablo[[c for c in saldiri if c[0] in ("sahte", "doppler")]].mean(axis=1),
})
print("=== ÖZET (7 saldırı x 5 güç; 'görünür' = sahte ve doppler hariç) ===")
print(ozet.round(3).to_string())

print("\n=== En iyi kazanç: birleşik yöntem - VEYA, hücre hücre (aynı skor, aynı alfa) ===")
kazanc = {}
for ad in ["tek_yanli", "mahalanobis", "orman"]:
    for a in ALFALAR:
        for y in ["fisher", "ortak"]:
            d = (tablo.loc[(ad, y, a)] - tablo.loc[(ad, "veya", a)])[gorunur]
            kazanc[(ad, y, a)] = (round(float(d.mean()), 3), round(float(d.max()), 3), d.idxmax(), round(float(d.min()), 3), d.idxmin())
            print(f"{ad:12s} {y:7s} alfa={a}: ort {d.mean():+.3f} | en iyi {d.max():+.3f} {d.idxmax()} | en kötü {d.min():+.3f} {d.idxmin()}")

print("\n=== Mahalanobis, alfa=0.05: hücre tablosu (yakalama) ===")
alt = tablo.xs(("mahalanobis", 0.05), level=("skor", "alfa"))
print(alt[saldiri].T.round(2).to_string())

tablo.columns = [f"{t}|{s}" for t, s in tablo.columns]
tablo.reset_index().to_csv(B / "cikti" / "isac_fuzyon_tablo.csv", index=False)
(B / "cikti" / "isac_fuzyon_ozet.json").write_text(
    json.dumps({"|".join(map(str, k)): v for k, v in ozet.round(4).to_dict("index").items()}, indent=1), encoding="utf8")
