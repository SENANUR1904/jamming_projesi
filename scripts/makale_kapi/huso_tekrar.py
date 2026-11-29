"""Huso vd. (arXiv:2611.08118) Raw AE işlem hattının yeniden kurulumu (c = 1000) ve üç bulgumuzun sınanması.

Makaleden alınanlar: |I| veya |Q| >= 0,5 olan örnekler atılır; parça SNR'ı M2M4 ile kestirilir (genliği parça
ortancasının 3 katını aşan örnekler hariç), basıklık oranı 1-2 dışındaki parçalar geçersizdir; eğitim 3 dB'lik SNR
sınıflarına dengelenir (en az dolu kabul edilen sınıfın %80'i); örnekler eğitim parçalarının ortanca RMS'ine
bölünür; Raw AE = 32 giriş, 16 sigmoid, doğrusal çıkış, 16 örnek pencere / 8 adım, özellik başına min-max,
L2 = 1e-4; eşik = eğitim skorlarının P95'i.

Bizim varsayımlarımız (makalede açık değil ya da farklı araç): kabul edilen sınıflar = en dolu sınıflardan verinin
%97,5'ini kapsayacak kadarı (makale "%98-99 kapsıyor" diyor); MATLAB'ın SCG'si yerine L-BFGS; skor ölçeklenmiş uzayda.
Ön işleme mesaj başına modda ayrıca doğrulandı: mesaj sayıları makaleyle uyuşuyor; geçerli oranı .997/.936/.956/.588
(makale .996/.931/.953/.544).

Çalıştırma: python -X utf8 huso_tekrar.py
"""
import json
import re

import numpy as np
import pandas as pd
import torch
from scipy.io import loadmat

from iridium_deney import ALFA, BOZUK, CIKTI, KOK, VERI, auc
from iridium_uyarlanir import N, aci, kayan, sabit

C = 1000
SENARYO = {"HM-sabit": ("Higher-Multipath", "Static RX"), "LM-sabit": ("Lower-Multipath", "Static RX"),
           "HM-hareketli": ("Higher-Multipath", "Mobile RX"), "LM-hareketli": ("Lower-Multipath", "Mobile RX")}
# Tablo III, c = 1000, Raw AE sütunu
MAKALE_AUC = {("HM-sabit", "guc", 48): .79, ("HM-sabit", "guc", 58): .99, ("HM-sabit", "guc", 73): 1.00,
              ("HM-sabit", "awgn", 10): .98, ("HM-sabit", "awgn", 50): .80, ("HM-sabit", "awgn", 100): .87,
              ("LM-sabit", "awgn", 20): .86, ("LM-sabit", "awgn", 100): .43, ("LM-sabit", "awgn", 180): .22,
              ("HM-sabit", "aldatici", 20): .92, ("HM-sabit", "aldatici", 60): .58, ("HM-sabit", "aldatici", 120): .65,
              ("HM-hareketli", "awgn", 20): .99, ("HM-hareketli", "awgn", 60): .38, ("HM-hareketli", "awgn", 120): .65,
              ("LM-hareketli", "awgn", 40): .99, ("LM-hareketli", "awgn", 100): .93}


def zaman_sirasi():
    """Temiz dosyaların kayıt zamanı (.txt üst verisinden). Dosya numaraları kayıt sırasını GÖSTERMEZ."""
    d = pd.read_csv(KOK / "data" / "harici" / "iridium_ust_veri.csv")
    d = d[d.dosya.str.startswith("Benign")]
    z = d.oturum.str.extract(r"i-(\d+)")[0].astype(float) + d.ms / 1000.0
    return {k.rsplit("/", 1)[1][:-4]: v for k, v in z.groupby(d.dosya).min().items()}


def dosya_parcalari(f):
    x = np.asarray(loadmat(f)["jamming"], dtype=np.float64).ravel()
    n = len(x) // 2
    i, q = x[0:2 * n:2], x[1:2 * n:2]
    saglam = (np.abs(i) < BOZUK) & (np.abs(q) < BOZUK)
    iq = (i[saglam] + 1j * q[saglam]).astype(np.complex64)
    m = len(iq) // C
    return iq[:m * C].reshape(m, C)


def snr_m2m4(w):
    a = np.abs(w).astype(np.float64)
    tut = a <= 3 * np.median(a, axis=1, keepdims=True)
    say = tut.sum(1)
    m2 = (a ** 2 * tut).sum(1) / say
    m4 = (a ** 4 * tut).sum(1) / say
    oran = m4 / m2 ** 2
    gecerli = (oran > 1) & (oran < 2)
    s = np.sqrt(np.clip(2 * m2 ** 2 - m4, 0, None))
    with np.errstate(divide="ignore", invalid="ignore"):
        snr = 10 * np.log10(s / (m2 - s))
    return snr, gecerli


def yukle():
    zaman = zaman_sirasi()
    veri, sayim = {}, {}
    for ad, (ortam, hareket) in SENARYO.items():
        temiz_kl = VERI / "Benign" / ortam / hareket / "Matlab files"
        dosyalar = sorted(temiz_kl.glob("*.mat"), key=lambda f: zaman[f.stem])
        gruplar = {("temiz", 0): [dosya_parcalari(f) for f in dosyalar]}
        for tur, klasor in [("awgn", VERI / "Jammed" / ortam / "AWGN" / hareket / "Matlab files"),
                            ("guc", VERI / "Jammed" / ortam / "AWGN" / hareket / "Gain" / "Matlab files"),
                            ("aldatici", VERI / "Jammed" / ortam / "Deceptive" / hareket / "Matlab files")]:
            for f in sorted(klasor.glob("*.mat")):
                deger = int(re.search(r"_(\d+)(?:cm|dB)", f.stem).group(1))
                gruplar.setdefault((tur, deger), []).append(dosya_parcalari(f))
        v, tum, gec = {}, 0, 0
        for key, liste in gruplar.items():
            w = np.concatenate(liste)
            snr, g = snr_m2m4(w)
            tum += len(w)
            gec += int(g.sum())
            v[key] = (w[g], np.floor(snr[g] / 3).astype(int))  # zaman sırası korunur
        veri[ad] = v
        sayim[ad] = (gec, tum)
    return veri, sayim


def dengele(sinif, havuz, rng, kapsama=0.975):
    """havuz içindeki indislerden SNR sınıfı dengeli eğitim kümesi. Kabul edilen sınıflar: en dolu sınıflardan,
    havuzun en az 'kapsama' kadarını kapsayacak kadarı."""
    degerler, adet = np.unique(sinif[havuz], return_counts=True)
    sira = np.argsort(-adet)
    k = int(np.searchsorted(np.cumsum(adet[sira]) / adet.sum(), kapsama) + 1)
    kabul = degerler[sira][:k]
    n = max(1, int(0.8 * adet[sira][:k].min()))
    idx = np.concatenate([rng.choice(havuz[sinif[havuz] == s], n, replace=False) for s in kabul])
    return idx, n, len(kabul)


def pencere(w):
    v = torch.from_numpy(np.ascontiguousarray(w)).unfold(1, 16, 8)
    return torch.cat([v.real, v.imag], -1)


class RawAE:
    def __init__(self, w, tohum):
        self.rms = float(np.median(np.sqrt((np.abs(w) ** 2).mean(1))))
        torch.manual_seed(tohum)
        x = pencere(w / self.rms).reshape(-1, 32)
        self.alt = x.min(0).values
        self.aralik = (x.max(0).values - self.alt).clamp_min(1e-9)
        x = (x - self.alt) / self.aralik
        self.m = torch.nn.Sequential(torch.nn.Linear(32, 16), torch.nn.Sigmoid(), torch.nn.Linear(16, 32))
        with torch.no_grad():
            self.m[2].bias.copy_(x.mean(0))
        opt = torch.optim.LBFGS(self.m.parameters(), lr=1, max_iter=500, history_size=50,
                                tolerance_grad=1e-10, tolerance_change=1e-14, line_search_fn="strong_wolfe")

        def kayip():
            opt.zero_grad()
            l = ((self.m(x) - x) ** 2).mean() + 0.5e-4 * (self.m[0].weight.pow(2).sum() + self.m[2].weight.pow(2).sum())
            l.backward()
            return l

        opt.step(kayip)
        # kontrol: sabit ortalamayı tahmin etmeye göre ne kadar iyi
        with torch.no_grad():
            self.oran = float(((self.m(x) - x) ** 2).mean() / ((x - x.mean(0)) ** 2).mean())

    def skor(self, w):
        cikti = [np.zeros(0, np.float32)]
        with torch.no_grad():
            for i in range(0, len(w), 256):
                x = (pencere(w[i:i + 256] / self.rms) - self.alt) / self.aralik
                cikti.append(((self.m(x) - x) ** 2).mean((1, 2)).numpy())
        return np.concatenate(cikti)


class Enerji:
    def __init__(self, w, tohum):
        pass

    def skor(self, w):
        return (np.abs(w) ** 2).mean(1)


DEDEKTOR = {"raw_ae": RawAE, "enerji": Enerji}


def p95(s):
    return float(np.quantile(s, 0.95))


def main():
    torch.set_num_threads(4)
    veri, sayim = yukle()
    print("=== 0. Geçerli parça oranı, c = 1000 (temiz + saldırılı) ===")
    for a, (g, t) in sayim.items():
        print(f"  {a:13s} {g}/{t} = {g / t:.3f}")

    rapor = {k: [] for k in ["egitim", "auc", "aktarim", "bolme", "yutma"]}
    modeller = {}
    for tohum in [0, 1, 2]:
        for ad in SENARYO:
            w, sinif = veri[ad][("temiz", 0)]
            rng = np.random.default_rng(tohum)
            idx, n, kk = dengele(sinif, np.arange(len(w)), rng)
            kalan = np.setdiff1d(np.arange(len(w)), idx)
            for det, kls in DEDEKTOR.items():
                d = kls(w[idx], tohum)
                st = d.skor(w[idx])
                t = p95(st)
                modeller[(tohum, ad, det)] = (d, t, w[kalan])
                rapor["egitim"].append(dict(tohum=tohum, senaryo=ad, det=det, sinif=kk, sinif_basina=n, egitim=len(idx),
                                            test=len(kalan), yeniden_kurma_orani=getattr(d, "oran", np.nan)))
                temiz_s = d.skor(w[kalan])
                for key, (jw, _) in veri[ad].items():
                    if key[0] == "temiz" or not len(jw):
                        continue
                    js = d.skor(jw)
                    rapor["auc"].append(dict(tohum=tohum, senaryo=ad, det=det, tur=key[0], deger=key[1], parca=len(jw),
                                             auc=auc(temiz_s, js), tpr=float((js > t).mean())))
        print("eğitim bitti, tohum", tohum, flush=True)

    # 1. eşik aktarımı: makaledeki gibi, kaynak modelin eşiği ve normalizasyonu hedefin ayrılmış temiz verisinde
    for (tohum, kaynak, det), (d, t, _) in modeller.items():
        for hedef in SENARYO:
            test = modeller[(tohum, hedef, det)][2]
            rapor["aktarim"].append(dict(tohum=tohum, det=det, kaynak=kaynak, hedef=hedef,
                                         fa=float((d.skor(test) > t).mean())))

    # 2. zaman sıralı bölme ve karışık bölme (aynı oran, aynı dengeleme kuralı)
    for tohum in [0, 1, 2]:
        for ad in SENARYO:
            w, sinif = veri[ad][("temiz", 0)]
            kes = int(0.6 * len(w))
            for bolme in ["zaman", "karisik"]:
                rng = np.random.default_rng(tohum)
                sira = np.arange(len(w)) if bolme == "zaman" else rng.permutation(len(w))
                havuz, test = sira[:kes], sira[kes:]
                idx, n, _ = dengele(sinif, havuz, rng)
                for det, kls in DEDEKTOR.items():
                    d = kls(w[idx], tohum)
                    st = d.skor(w[test])
                    rapor["bolme"].append(dict(tohum=tohum, senaryo=ad, det=det, bolme=bolme, egitim=len(idx),
                                               fa_p95_egitim=float((st > p95(d.skor(w[idx]))).mean()),
                                               fa_p95_havuz=float((st > p95(d.skor(w[havuz]))).mean())))
        print("bölme bitti, tohum", tohum, flush=True)

    # 3. yutma: zaman sıralı temiz akışa uzun süren GERÇEK jamming parçaları
    for tohum in [0, 1, 2]:
        rng = np.random.default_rng(tohum)
        for ad in SENARYO:
            w = veri[ad][("temiz", 0)][0]
            for det in DEDEKTOR:
                d = modeller[(tohum, ad, det)][0]
                s = d.skor(w)
                uzun = min(1000, len(s) - N - 200)
                if uzun < 200:
                    continue
                ideal = p95(s)
                for key, (jw, _) in veri[ad].items():
                    if key[0] == "temiz" or len(jw) < 20:
                        continue
                    js = d.skor(jw)
                    if (js > ideal).mean() < 0.5:
                        continue  # ideal eşiğin bile yakalayamadığı koşulda yutma ölçülemez
                    bas = int(rng.integers(N + 50, len(s) - uzun - 20))
                    x = s.copy()
                    x[bas:bas + uzun] = rng.choice(js, uzun)
                    dilim = slice(bas - N, bas - N + uzun)
                    for yontem, esik in [("ideal", np.full(len(x) - N, ideal)), ("sabit", sabit(x)),
                                         ("kayan", kayan(x)), ("uyarlanir", aci(x))]:
                        alarm = x[N:] > esik
                        maske = np.ones(len(alarm), bool)
                        maske[dilim] = False
                        rapor["yutma"].append(dict(tohum=tohum, senaryo=ad, det=det, tur=key[0], deger=key[1],
                                                   uzunluk=uzun, yontem=yontem, yakalama=float(alarm[dilim].mean()),
                                                   temiz_fa=float(alarm[maske].mean())))
        print("yutma bitti, tohum", tohum, flush=True)

    json.dump(rapor, open(CIKTI / "huso_tekrar.json", "w", encoding="utf8"))
    yazdir(rapor)


def yazdir(rapor):
    pd.set_option("display.width", 200)
    e = pd.DataFrame(rapor["egitim"])
    print("\n=== Eğitim kümesi (c = 1000) ===")
    print(e[e.det == "raw_ae"].groupby("senaryo", sort=False)[["sinif", "sinif_basina", "egitim", "test", "yeniden_kurma_orani"]].mean().round(3).to_string())
    a = pd.DataFrame(rapor["auc"])
    g = a.groupby(["senaryo", "tur", "deger", "det"]).auc.mean().unstack()
    print("\n=== Doğrulama: Tablo III (c = 1000) ===")
    t = pd.DataFrame([dict(senaryo=s, tur=tu, deger=v, makale=m, **g.loc[(s, tu, v)].to_dict())
                      for (s, tu, v), m in MAKALE_AUC.items() if (s, tu, v) in g.index])
    print(t.round(2).to_string(index=False))
    for det in ["raw_ae", "enerji"]:
        fark = t[det] - t.makale
        print(f"  {det}: {len(t)} koşul | ort mutlak fark {fark.abs().mean():.3f} | |fark|<=0.05: {(fark.abs() <= .05).sum()} | korelasyon {np.corrcoef(t[det], t.makale)[0, 1]:.2f}")

    x = pd.DataFrame(rapor["aktarim"]).groupby(["det", "kaynak", "hedef"]).fa.mean()
    print("\n=== 1. Eşik aktarımı: yanlış alarm (satır kaynak, sütun hedef) ===")
    for det in ["raw_ae", "enerji"]:
        m = x.loc[det].unstack()
        print(det)
        print(m.round(3).to_string())
        dis = x.loc[det][x.loc[det].index.get_level_values(0) != x.loc[det].index.get_level_values(1)]
        print(f"  başka ortam 12 çift: >%10: {(dis > .10).sum()} | <=%7: {(dis <= .07).sum()} | <%1: {(dis < .01).sum()}")
    print("  makale (Raw AE): HMs->LMs .61, LMs->HMs .00, LMm->HMm .01, HMm->LMm .13")

    b = pd.DataFrame(rapor["bolme"])
    print("\n=== 2. Zaman sıralı / karışık bölme: yanlış alarm ===")
    print(b.groupby(["det", "senaryo", "bolme"])[["egitim", "fa_p95_egitim", "fa_p95_havuz"]].mean().round(3).to_string())

    y = pd.DataFrame(rapor["yutma"])
    print("\n=== 3. Uzun süren gerçek jamming (ideal eşiğin >= %50 yakaladığı koşullar) ===")
    print(y.groupby(["det", "yontem"])[["yakalama", "temiz_fa"]].mean().round(3).to_string())
    print("\nsenaryo bazında yakalama:")
    print(y.pivot_table(index=["det", "yontem"], columns="senaryo", values="yakalama").round(2).to_string())
    print("koşul sayısı:", y[y.tohum == 0].drop_duplicates(["senaryo", "det", "tur", "deger"]).groupby(["det", "senaryo"]).size().to_dict())


if __name__ == "__main__":
    main()
