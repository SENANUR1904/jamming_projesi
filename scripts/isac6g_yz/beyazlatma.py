"""SONRADAN eklenen kontrol (ölçütlere dahil değil): klasik tarafa uzamsal beyazlatma eklenince sorun kalıyor mu?

Her harita için antenler arası kovaryans R tüm hücrelerden kestirilir; güç x^H R^-1 x ile hesaplanır (nokta kaynaklı
girişimin yönü bastırılır), ardından aynı CA-CFAR. Eşik yine yalnız normal veriden (harita başına 0,1 yanlış tespit).
Çalıştırma: python -X utf8 beyazlatma.py
"""
import concurrent.futures as cf
import json

import numpy as np

import pilot as p


def uret(is_):
    tohum, aile, n = is_
    rng = np.random.default_rng(tohum)
    duz = np.empty((n, p.N, p.M), np.float32)
    beyaz = np.empty_like(duz)
    hedefler = []
    for i in range(n):
        RD, h = p.sahne(rng, aile, tam=True)
        x = RD.reshape(-1, p.A)
        R = x.T @ np.conj(x) / len(x)
        Ri = np.linalg.inv(R + 1e-6 * np.trace(R).real / p.A * np.eye(p.A))
        beyaz[i] = np.einsum("ij,jk,ik->i", np.conj(x), Ri, x).real.reshape(p.N, p.M)
        duz[i] = (np.abs(RD) ** 2).sum(2)
        hedefler.append(h)
    return duz, beyaz, hedefler


def main():
    satir = []
    kumeler = [("kal", None, 2000), ("test", None, 2000)] + [(a, a, 1000) for a in p.AILELER]
    with cf.ProcessPoolExecutor(6) as havuz:
        for tohum in [1, 2, 3]:
            esik = {}
            for j, (ad, aile, n) in enumerate(kumeler):
                parca = list(havuz.map(uret, [(tohum * 10000 + 5000 + 100 * j + k, aile, n // 4) for k in range(4)]))
                hedefler = [h for x in parca for h in x[2]]
                for tur, sira in [("duz_cfar", 0), ("beyaz_cfar", 1)]:
                    y, h, nk = p.tepeler(p.ca_cfar(np.concatenate([x[sira] for x in parca])), hedefler)
                    if ad == "kal":
                        esik[tur] = p.esik_sec(y, nk)
                        continue
                    satir.append(dict(tohum=tohum, det=tur, kosul=ad, yt=float((y > esik[tur]).sum() / nk),
                                      pd=float((h > esik[tur]).mean())))
            print("bitti tohum", tohum, flush=True)
    json.dump(satir, open(p.CIKTI / "beyazlatma.json", "w", encoding="utf8"))
    import pandas as pd

    t = pd.DataFrame(satir).groupby(["kosul", "det"])[["yt", "pd"]].mean()
    sira = ["test"] + p.AILELER
    print("\n=== Yanlış tespit / harita (hedef 0.1) ===")
    print(t.yt.unstack().reindex(sira).round(3).to_string())
    print("\n=== Hedef yakalama ===")
    print(t["pd"].unstack().reindex(sira).round(3).to_string())


if __name__ == "__main__":
    main()
