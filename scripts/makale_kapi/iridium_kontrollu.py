"""Kapı testi, 3. adım: ikilem zayıf dedektörden mi geliyor, yapısal mı?

Gerçek temiz akışa gücü bilinen Gauss gürültü eklenir (gürültü tabanında +X dB). Eklenen saldırı
YAPAYDIR; temiz kayıtlar gerçektir. "ideal eşik" = temiz akışın tamamını bilip %5'i veren eşik
(gerçekte uygulanamaz, üst sınır olarak).

Çalıştırma: python -X utf8 iridium_kontrollu.py
"""
import json

import numpy as np
import pandas as pd

from iridium_deney import ALFA, CIKTI, Enerji, yukle
from iridium_uyarlanir import N, aci, kayan, sabit

UZUNLUK = 1000


def hiz_sinirli(s, adim=0.002):
    """Kayan pencere eşiği, ama eşik her parçada en fazla 'adim' kadar yükselebilir (düşüş serbest).
    adim, skorun ilk penceredeki yayılımıyla ölçeklenir."""
    ham = kayan(s)
    d = adim * (np.quantile(s[:N], 0.95) - np.quantile(s[:N], 0.05))
    e = np.empty_like(ham)
    onceki = ham[0]
    for i, h in enumerate(ham):
        onceki = min(h, onceki + d)
        e[i] = onceki
    return e


def main():
    temiz, _ = yukle(200)
    # gürültü tabanı: her ortamda temiz parçaların en düşük güçlü kısmının örnek gücü
    sonuc = []
    rng = np.random.default_rng(0)
    d = Enerji()
    for ortam, w in temiz.items():
        guc = (np.abs(w) ** 2).mean(1)
        taban = float(np.quantile(guc, 0.10))
        s = d.skor(w)
        ideal = np.quantile(s, 1 - ALFA)
        for db in [3, 6, 10, 20]:
            ek = taban * (10 ** (db / 10) - 1)
            for tekrar in range(5):
                bas = int(rng.integers(N + 100, len(w) - UZUNLUK - 50))
                gurultu = (rng.standard_normal((UZUNLUK, w.shape[1])) + 1j * rng.standard_normal((UZUNLUK, w.shape[1]))) * np.sqrt(ek / 2)
                x = s.copy()
                x[bas:bas + UZUNLUK] = d.skor((w[bas:bas + UZUNLUK] + gurultu).astype(np.complex64))
                dilim = slice(bas - N, bas - N + UZUNLUK)
                for ad, esik in [("ideal eşik (uygulanamaz)", np.full(len(x) - N, ideal)), ("sabit", sabit(x)),
                                 ("kayan pencere", kayan(x)), ("uyarlanır conformal", aci(x)), ("hız sınırlı", hiz_sinirli(x))]:
                    alarm = x[N:] > esik
                    temiz_maske = np.ones(len(alarm), bool)
                    temiz_maske[dilim] = False
                    sonuc.append(dict(ortam=ortam, db=db, yontem=ad, yakalama=float(alarm[dilim].mean()),
                                      ilk100=float(alarm[dilim][:100].mean()), temiz_fa=float(alarm[temiz_maske].mean())))
        print("bitti", ortam, flush=True)
    t = pd.DataFrame(sonuc)
    pd.set_option("display.width", 200)
    print("\n=== Akışa 1000 parçalık yapay jammer (enerji skoru; 4 ortam ortalaması) ===")
    print(t.groupby(["db", "yontem"])[["yakalama", "ilk100", "temiz_fa"]].mean().round(3).to_string())
    print("\n=== Ortam bazında, +10 dB ===")
    print(t[t.db == 10].pivot_table(index="yontem", columns="ortam", values="yakalama").round(2).to_string())
    json.dump(sonuc, open(CIKTI / "iridium_kontrollu.json", "w", encoding="utf8"))


if __name__ == "__main__":
    main()
