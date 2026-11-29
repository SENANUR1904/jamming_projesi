"""Kapı testi, 4. adım: alıcının raporladığı gürültü tabanı sorunu tek başına çözüyor mu?

Girdi: data/harici/iridium_ust_veri.csv (indir_ust_veri.py). Çalıştırma: python -X utf8 ust_veri_analiz.py
Birim = k ardışık mesajın ortanca gürültü tabanı (k = 1, 10, 50). Hedef yanlış alarm %5.
"""
import json
import pathlib
import re

import numpy as np
import pandas as pd

from iridium_deney import ALFA, CIKTI, KOK, auc, esik_conformal
from iridium_uyarlanir import N, aci, kayan, sabit

CSV = KOK / "data" / "harici" / "iridium_ust_veri.csv"
KLER = [1, 10, 50]


def hazirla():
    d = pd.read_csv(CSV)
    p = d.dosya.str.split("/")
    d["kume"] = p.str[0]
    d["ortam"] = [("HM" if x == "Higher-Multipath" else "LM") + ("-hareketli" if "Mobile RX" in y else "-sabit") for x, y in zip(p.str[1], d.dosya)]
    d["tur"] = np.where(d.kume == "Benign", "temiz", p.str[2])
    d.loc[d.dosya.str.contains("/Gain/|/Extended Distance/"), "tur"] += "-kontrol"
    d["mesafe"] = d.dosya.str.extract(r"_(\d+)cm")[0].astype(float)
    bas = d.oturum.str.extract(r"i-(\d+)")[0].astype(float)
    d["zaman"] = bas + d.ms / 1000.0
    return d.sort_values(["zaman", "dosya", "sira"]).reset_index(drop=True)


def obekle(g, k, sutun="gurultu"):
    """Her dosya içinde k ardışık mesajın ortancası; dosyalar arası karışmaz, zaman sırası korunur."""
    cikti = []
    for _, f in g.groupby("dosya", sort=False):
        v = f[sutun].to_numpy()
        m = len(v) // k
        if m:
            cikti.append((f.zaman.iloc[0], np.median(v[:m * k].reshape(m, k), axis=1)))
    cikti.sort(key=lambda t: t[0])
    return np.concatenate([c[1] for c in cikti]) if cikti else np.zeros(0)


def main():
    d = hazirla()
    pd.set_option("display.width", 220)
    ortamlar = sorted(d.ortam.unique())
    temiz = d[d.kume == "Benign"]
    print("mesaj:", len(d), "| temiz:", len(temiz), "| saldırılı:", len(d) - len(temiz))

    print("\n=== A. Temiz kayıtlarda gürültü tabanı (dBFS/Hz) ve SNR ===")
    a = temiz.groupby("ortam").agg(mesaj=("gurultu", "size"), taban_ort=("gurultu", "median"),
                                   taban_p5=("gurultu", lambda x: x.quantile(.05)), taban_p95=("gurultu", lambda x: x.quantile(.95)),
                                   snr_p5=("snr", lambda x: x.quantile(.05)), snr_p95=("snr", lambda x: x.quantile(.95)))
    print(a.round(2).to_string())
    print("\nDosya (kayıt oturumu) bazında ortanca taban:")
    f = temiz.groupby(["ortam", "dosya"]).agg(taban=("gurultu", "median"), zaman=("zaman", "min"), n=("gurultu", "size"))
    for o in ortamlar:
        g = f.loc[o].sort_values("zaman")
        print(f"  {o:14s}", " ".join(f"{v:.1f}" for v in g.taban), f"| yayılım {g.taban.max() - g.taban.min():.1f} dB, {g.zaman.nunique()} oturum")

    print("\n=== B. Gerçek jamming tabanı ne kadar yükseltiyor? (aynı ortamın temiz ortancasına göre, dB) ===")
    ref = temiz.groupby("ortam").gurultu.median()
    p95 = temiz.groupby("ortam").gurultu.quantile(.95)
    j = d[d.kume == "Jammed"].copy()
    j["artis"] = j.gurultu - j.ortam.map(ref)
    j["ustunde"] = j.gurultu > j.ortam.map(p95)
    ks = j.groupby(["ortam", "tur", "dosya"]).agg(artis=("artis", "median"), ustunde=("ustunde", "mean"), n=("artis", "size"))
    print(ks.groupby(["ortam", "tur"]).agg(kayit=("n", "size"), artis_min=("artis", "min"), artis_ortanca=("artis", "median"),
                                         artis_max=("artis", "max"), p95_ustu_mesaj_orani=("ustunde", "mean")).round(2).to_string())
    for sinir in [1, 3, 9]:
        print(f"  tabanı > {sinir} dB yükselen saldırılı kayıt oranı: {(ks.artis > sinir).mean():.2f}")

    sonuc = {"aktarim": [], "zaman": [], "yakalama": [], "yutma": []}
    for k in KLER:
        s = {o: obekle(temiz[temiz.ortam == o], k) for o in ortamlar}
        js = {key: obekle(g, k) for key, g in j.groupby(["ortam", "tur"])}
        for kaynak in ortamlar:
            t_hepsi = esik_conformal(s[kaynak])
            for hedef in ortamlar:
                if hedef != kaynak:
                    sonuc["aktarim"].append(dict(k=k, kaynak=kaynak, hedef=hedef, fa=float((s[hedef] > t_hepsi).mean())))
        for o in ortamlar:
            x = s[o]
            yari = len(x) // 2
            t_ilk = esik_conformal(x[:yari])
            karisik = np.random.default_rng(0).permutation(x)
            sonuc["zaman"].append(dict(k=k, ortam=o, sirali_fa=float((x[yari:] > t_ilk).mean()),
                                       ilk200_fa=float((x[200:] > esik_conformal(x[:200])).mean()) if len(x) > 400 else np.nan,
                                       karisik_fa=float((karisik[yari:] > esik_conformal(karisik[:yari])).mean())))
            for (ortam, tur), y in js.items():
                if ortam == o and len(y):
                    sonuc["yakalama"].append(dict(k=k, ortam=o, tur=tur, auc=auc(x[yari:], y),
                                                  yakalama=float((y > t_ilk).mean()), temiz_fa=float((x[yari:] > t_ilk).mean())))
        if k > 10:
            continue
        # D. yutma: gerçek saldırılı öbeklerden uzun bir dilim temiz akışa yerleştirilir
        rng = np.random.default_rng(0)
        for o in ortamlar:
            x = s[o]
            kaynaklar = [y for (ortam, tur), y in js.items() if ortam == o and tur == "AWGN" and len(y)]
            if not kaynaklar:
                continue
            y = kaynaklar[0]
            y = y[y > np.quantile(x, 0.95)]  # yalnız tabanı belirgin yükselten saldırılı öbekler
            uzun = min(1000, len(x) - N - 200)
            if uzun < 100 or len(y) < 50:
                continue
            ideal = np.quantile(x, 1 - ALFA)
            for _ in range(5):
                bas = int(rng.integers(N + 50, len(x) - uzun - 20))
                z = x.copy()
                z[bas:bas + uzun] = rng.choice(y, uzun)
                dilim = slice(bas - N, bas - N + uzun)
                for ad, esik in [("ideal (uygulanamaz)", np.full(len(z) - N, ideal)), ("sabit (ilk 200)", sabit(z)),
                                 ("kayan pencere", kayan(z)), ("kayan + alarmı dışla", kayan(z, True)), ("uyarlanır conformal", aci(z))]:
                    alarm = z[N:] > esik
                    maske = np.ones(len(alarm), bool)
                    maske[dilim] = False
                    sonuc["yutma"].append(dict(k=k, ortam=o, yontem=ad, yakalama=float(alarm[dilim].mean()),
                                               temiz_fa=float(alarm[maske].mean())))

    a = pd.DataFrame(sonuc["aktarim"])
    print("\n=== C1. Gürültü tabanı eşiği başka ortama taşınınca yanlış alarm ===")
    print(a.groupby("k").fa.agg(ortalama="mean", en_kotu="max", iki_kat_ustu=lambda v: (v > 2 * ALFA).sum()).round(3).to_string())
    print("\n=== C2. Aynı ortam: zaman sırasıyla / ilk 200 ile / karışık bölme ===")
    print(pd.DataFrame(sonuc["zaman"]).set_index(["k", "ortam"]).round(3).to_string())
    print("\n=== C3. Gerçek jamming yakalama (eşik: aynı ortamın ilk yarısı) ===")
    print(pd.DataFrame(sonuc["yakalama"]).groupby(["k", "tur"])[["auc", "yakalama", "temiz_fa"]].mean().round(3).to_string())
    if sonuc["yutma"]:
        u = pd.DataFrame(sonuc["yutma"])
        print("\n=== D. Uzun süren gerçek jamming dilimi (tabanı yükselten kısım) ===")
        print(u.groupby(["k", "yontem"])[["yakalama", "temiz_fa"]].mean().round(3).to_string())
        print("ortamlar:", sorted(u.ortam.unique()))

    print("\n=== E. Mesaj hızı (mesaj/saniye, dosya ortancası) ===")
    hiz = d.groupby(["ortam", "tur", "dosya"]).agg(n=("zaman", "size"), sure=("zaman", lambda x: x.max() - x.min()))
    hiz["hiz"] = hiz.n / hiz.sure.clip(lower=1)
    print(hiz.groupby(["ortam", "tur"]).hiz.median().round(1).to_string())
    json.dump(sonuc, open(CIKTI / "ust_veri_sonuc.json", "w", encoding="utf8"))


if __name__ == "__main__":
    main()
