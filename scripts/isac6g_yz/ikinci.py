"""İkinci deney (ölçütler: OLCUTLER_2.md): aynı ön işlemle CA-CFAR ve daha güçlü ağ.

Çalıştırma: python -X utf8 ikinci.py TOHUM      (1, 2, 3 ayrı ayrı ya da aynı anda)
            python -X utf8 ikinci.py ozet       (üç tohum bittikten sonra tablolar ve ölçütler)
"""
import concurrent.futures as cf
import json
import sys
import time

import numpy as np

import pilot as p

ONISLEM = ["genel", "satir_sutun"]
ADET = dict(egitim=6000, kal=2000, test=2000, saldiri=1000)


def kuadratik(X, atilan):
    """X: (satır, örnek, A). Her satır kendi kovaryansıyla beyazlatılır; en güçlü 'atilan' örnek kestirime girmez."""
    guc = (np.abs(X) ** 2).sum(2)
    sinir = np.sort(guc, axis=1)[:, -atilan - 1][:, None]
    w = (guc <= sinir)[:, :, None]
    R = (X * w).transpose(0, 2, 1) @ np.conj(X) / w.sum(1)[:, :, None]
    iz = np.einsum("sii->s", R).real / p.A
    R = 0.95 * R + 0.05 * iz[:, None, None] * np.eye(p.A)
    return np.linalg.solve(np.linalg.cholesky(R), X.transpose(0, 2, 1)).transpose(0, 2, 1)


def onisle(RD):
    x = RD.reshape(-1, p.A)
    R = x.T @ np.conj(x) / len(x)
    Ri = np.linalg.inv(R + 1e-6 * np.trace(R).real / p.A * np.eye(p.A))
    genel = np.einsum("ij,jk,ik->i", np.conj(x), Ri, x).real.reshape(p.N, p.M)
    y = kuadratik(RD, 4)                                            # menzil satırları (64 örnek)
    z = kuadratik(y.transpose(1, 0, 2), p.N // 10).transpose(1, 0, 2)  # Doppler sütunları (256 örnek)
    return genel, (np.abs(z) ** 2).sum(2)


def uret(is_):
    tohum, aile, n = is_
    rng = np.random.default_rng(tohum)
    cikti = np.empty((2, n, p.N, p.M), np.float32)
    hedefler = []
    for i in range(n):
        a = aile
        if aile == "karisik":  # üst sınır ağının eğitimi: yarısı normal, yarısı rastgele bir jamming ailesi
            a = None if rng.random() < 0.5 else p.AILELER[rng.integers(len(p.AILELER))]
        RD, h = p.sahne(rng, a, tam=True)
        cikti[0, i], cikti[1, i] = onisle(RD)
        hedefler.append(h)
    return cikti, hedefler


def kume(havuz, taban, aile, n):
    parca = list(havuz.map(uret, [(taban + k, aile, n // 8) for k in range(8)]))
    return np.concatenate([x[0] for x in parca], axis=1), [h for x in parca for h in x[1]]


def ag_kur():
    import torch.nn as nn

    def kat(g, c, k, d):
        return [nn.Conv2d(g, c, k, padding=d * (k // 2), dilation=d, padding_mode="circular"), nn.ReLU()]

    class Ag(nn.Module):
        def __init__(self):
            super().__init__()
            k = 32
            self.govde = nn.Sequential(*kat(1, k, 5, 1), *kat(k, k, 3, 2), *kat(k, k, 3, 4), *kat(k, k, 3, 8), *kat(k, k, 3, 1))
            self.bas = nn.Conv2d(k, 1, 1)

        def forward(self, x):
            return self.bas(self.govde(x))

    return Ag()


def calistir(tohum):
    import torch

    torch.set_num_threads(5)
    p.ag_kur = ag_kur
    p.CIKTI.mkdir(exist_ok=True)
    taban = tohum * 100000 + 20000
    kosullar = ["kal", "test"] + p.AILELER
    t0 = time.time()
    with cf.ProcessPoolExecutor(4) as havuz:
        egitim = kume(havuz, taban, None, ADET["egitim"])
        karisik = kume(havuz, taban + 100, "karisik", ADET["egitim"])
        veri = {}
        for j, k in enumerate(kosullar):
            aile = k if k in p.AILELER else None
            veri[k] = kume(havuz, taban + 1000 + 100 * j, aile, ADET["saldiri" if aile else k])
    print(f"veri hazır ({time.time() - t0:.0f} sn)", flush=True)

    aglar = {}
    for ad, (X, h), sira in [("ag_genel", egitim, 0), ("ag_satir_sutun", egitim, 1), ("ust_sinir", karisik, 1)]:
        print("eğitim:", ad, flush=True)
        aglar[ad] = (*p.egit(X[sira], h, True, tohum, tur=12), sira)
        torch.save(aglar[ad][0].state_dict(), p.CIKTI / f"ikinci_{ad}_{tohum}.pt")

    skor = {}
    for k in kosullar:
        X, h = veri[k]
        for sira, on in enumerate(ONISLEM):
            skor[("cfar_" + on, k)] = p.tepeler(p.ca_cfar(X[sira]), h)
        for ad, (m, olcek, sira) in aglar.items():
            skor[(ad, k)] = p.tepeler(p.ag_calistir(m, olcek, X[sira], True)[0], h)
        print("değerlendirildi:", k, flush=True)

    satir = []
    for det in ["cfar_" + o for o in ONISLEM] + list(aglar):
        yk, _, nk = skor[(det, "kal")]
        t = p.esik_sec(yk, nk)
        for k in kosullar[1:]:
            y, h, n = skor[(det, k)]
            satir.append(dict(tohum=tohum, det=det, kosul=k, yt=float((y > t).sum() / n), pd=float((h > t).mean()),
                              pd_esit_yt=float((h > p.esik_sec(y, n)).mean())))
    json.dump(satir, open(p.CIKTI / f"ikinci_{tohum}.json", "w", encoding="utf8"))
    print(f"tohum {tohum} bitti ({time.time() - t0:.0f} sn)", flush=True)


def ozet():
    import pandas as pd

    pd.set_option("display.width", 200)
    t = pd.DataFrame([s for i in [1, 2, 3] for s in json.load(open(p.CIKTI / f"ikinci_{i}.json", encoding="utf8"))])
    o = t.groupby(["kosul", "det"])[["yt", "pd", "pd_esit_yt"]].mean()
    yt, pdd, es = o.yt.unstack(), o["pd"].unstack(), o.pd_esit_yt.unstack()
    sira = ["test"] + p.AILELER
    for tablo, baslik in [(yt, "Yanlış tespit / harita (eşik normal veriden; hedef 0.1)"),
                          (pdd, "Hedef yakalama (aynı eşik)"), (es, "Hedef yakalama (eşit yanlış tespit)")]:
        print(f"\n=== {baslik} ===")
        print(tablo.reindex(sira).round(3).to_string())

    print("\n=== Ölçütler ===")
    for on in ONISLEM:
        a, c = pdd.loc["test", "ag_" + on], pdd.loc["test", "cfar_" + on]
        print(f"S0 | {on}: ağ {a:.3f}, CFAR {c:.3f} -> geçerli: {bool(a >= c - .05)}")
    a, c = pdd.loc["test", "ust_sinir"], pdd.loc["test", "cfar_satir_sutun"]
    print(f"S0 | üst sınır: ağ {a:.3f}, CFAR {c:.3f} -> geçerli: {bool(a >= c - .05)}")
    for ad, aglar in [("Q1 (yalnız normal)", ["ag_genel", "ag_satir_sutun"]), ("Q2 (üst sınır)", ["ust_sinir"])]:
        kazanilan, farklar = [], {}
        for a in p.AILELER:
            klasik = es.loc[a, ["cfar_genel", "cfar_satir_sutun"]].idxmax()
            ag = es.loc[a, aglar].idxmax()
            fark = es.loc[a, ag] - es.loc[a, klasik]
            farklar[a] = round(float(fark), 3)
            if fark >= .05 and yt.loc[a, ag] <= max(2 * yt.loc[a, klasik], 0.2):
                kazanilan.append(a)
        print(f"{ad}: eşit yanlış tespitte ağ - klasik {farklar}\n    koşulu sağlayan aileler: {kazanilan or 'YOK'} -> {len(kazanilan) >= 2}")
    print("Q3 | satır-sütun CFAR yanlış tespit:", {a: round(float(yt.loc[a, "cfar_satir_sutun"]), 3) for a in ["menzil_seridi", "doppler_seridi"]})


if __name__ == "__main__":
    ozet() if sys.argv[1] == "ozet" else calistir(int(sys.argv[1]))
