"""SONRADAN eklenen kontrol (OLCUTLER_2.md'de yok): klasik tarafta hücreye yayılma kaybı giderilince ağın farkı kalıyor mu?

CA-CFAR tek hücreye bakar; hedef iki hücre arasına düşünce enerjisi komşulara yayılır. İki öğrenmesiz çare denenir:
  - komsu: beyazlatılmış güç haritasında 3x3 ağırlıklı toplam, sonra CA-CFAR
  - ikikat: menzil-Doppler haritası 2 kat sık örneklenir (sıfır ekleme), aynı beyazlatma ve CA-CFAR
Sahneler ikinci.py'nin değerlendirme sahneleriyle aynı tohumlardan üretilir (aynı sahneler).

Çalıştırma: python -X utf8 guclu_klasik.py dene        (az sahneyle hızlı bakış)
            python -X utf8 guclu_klasik.py             (üç tohumun tamamı)
"""
import concurrent.futures as cf
import json
import sys

import numpy as np
from scipy.ndimage import convolve, uniform_filter

import ikinci as k
import pilot as p

N, M, A = p.N, p.M, p.A
CEKIRDEK = np.outer([0.5, 1, 0.5], [0.5, 1, 0.5]).astype(np.float32)
YONTEM = [f"{y}_{o}" for y in ["tek", "komsu", "ikikat"] for o in k.ONISLEM]


def cfar(P, pencere, koruma):
    buyuk = uniform_filter(P, pencere, mode="wrap") * pencere ** 2
    ic = uniform_filter(P, koruma, mode="wrap") * koruma ** 2
    return P / ((buyuk - ic) / (pencere ** 2 - koruma ** 2))


def sik_ornekle(RD):
    DW = np.fft.ifft(np.fft.fft(RD, axis=0), axis=1)  # frekans-sembol düzlemine dön
    return np.fft.ifft(np.fft.fft(DW, n=2 * M, axis=1), n=2 * N, axis=0) * 2


def genel_beyaz(RD):
    x = RD.reshape(-1, A)
    R = x.T @ np.conj(x) / len(x)
    Ri = np.linalg.inv(R + 1e-6 * np.trace(R).real / A * np.eye(A))
    return np.einsum("ij,jk,ik->i", np.conj(x), Ri, x).real.reshape(RD.shape[:2])


def satir_sutun_beyaz(RD, kat):
    y = k.kuadratik(RD, 4 * kat)
    z = k.kuadratik(y.transpose(1, 0, 2), kat * N // 10).transpose(1, 0, 2)
    return (np.abs(z) ** 2).sum(2)


def istatistikler(RD):
    sik = sik_ornekle(RD)
    cikti = []
    kaba = [genel_beyaz(RD), satir_sutun_beyaz(RD, 1)]
    cikti += [cfar(P, 11, 5) for P in kaba]
    cikti += [cfar(convolve(P, CEKIRDEK, mode="wrap"), 15, 7) for P in kaba]
    for P in [genel_beyaz(sik), satir_sutun_beyaz(sik, 2)]:
        c = cfar(P, 21, 9)
        c = np.roll(c, (1, 1), (0, 1))  # her kaba hücre: kendisi ve önceki sık hücre
        cikti.append(c.reshape(N, 2, M, 2).max((1, 3)))
    return cikti


def uret(is_):
    tohum, aile, n = is_
    rng = np.random.default_rng(tohum)
    S = np.empty((len(YONTEM), n, N, M), np.float32)
    hedefler = []
    for i in range(n):
        RD, h = p.sahne(rng, aile, tam=True)
        S[:, i] = istatistikler(RD)
        hedefler.append(h)
    sonuc = []
    for j in range(len(YONTEM)):
        y, hs, _ = p.tepeler(S[j], hedefler)
        sonuc.append((y, hs))
    return sonuc, n


def kume(havuz, taban, aile, n):
    parca = list((havuz.map if havuz else map)(uret, [(taban + i, aile, n // 8) for i in range(8)]))
    toplam = sum(x[1] for x in parca)
    return {ad: (np.concatenate([x[0][j][0] for x in parca]), np.concatenate([x[0][j][1] for x in parca]), toplam)
            for j, ad in enumerate(YONTEM)}


def degerlendir(havuz, tohum, adet, aileler):
    taban = tohum * 100000 + 20000
    kosullar = ["kal", "test"] + p.AILELER
    satir, esik = [], {}
    for j, ad in enumerate(kosullar):
        if ad in p.AILELER and ad not in aileler:
            continue
        aile = ad if ad in p.AILELER else None
        s = kume(havuz, taban + 1000 + 100 * j, aile, adet["saldiri" if aile else ad])
        for det, (y, h, n) in s.items():
            if ad == "kal":
                esik[det] = p.esik_sec(y, n)
                continue
            satir.append(dict(tohum=tohum, det=det, kosul=ad, yt=float((y > esik[det]).sum() / n),
                              pd=float((h > esik[det]).mean()), pd_esit_yt=float((h > p.esik_sec(y, n)).mean())))
        print("bitti", tohum, ad, flush=True)
    return satir


def yazdir(satir):
    import pandas as pd

    pd.set_option("display.width", 200)
    t = pd.DataFrame(satir).groupby(["kosul", "det"])[["yt", "pd_esit_yt"]].mean()
    for c, baslik in [("yt", "Yanlış tespit / harita (eşik normal veriden)"), ("pd_esit_yt", "Hedef yakalama (eşit yanlış tespit)")]:
        print(f"\n=== {baslik} ===")
        print(t[c].unstack().reindex(["test"] + p.AILELER).dropna()[YONTEM].round(3).to_string())


if __name__ == "__main__":
    if len(sys.argv) > 1:
        satir = degerlendir(None, 1, dict(kal=400, test=400, saldiri=200), ["menzil_seridi", "ton"])
    else:
        satir = []
        with cf.ProcessPoolExecutor(6) as havuz:
            for tohum in [1, 2, 3]:
                satir += degerlendir(havuz, tohum, k.ADET, p.AILELER)
        json.dump(satir, open(p.CIKTI / "guclu_klasik.json", "w", encoding="utf8"))
    yazdir(satir)
