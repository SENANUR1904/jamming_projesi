"""Gerçek veri kapı testi (Iridium I/Q, Huso vd. veri seti, MIT lisansı).

Soru 1: Bir ortamda seçilen alarm eşiği başka ortamda yanlış alarmı ne yapıyor?
Soru 2: Yeni ortamın temiz verisiyle yeniden kalibrasyon bunu düzeltiyor mu; kaç parça gerekiyor?
Soru 3: Yeniden kalibrasyondan sonra jamming yakalanıyor mu; kalibrasyona jammer karışırsa ne oluyor?

Veri: data/harici/iridium/ (yalnız .mat dosyaları). Çalıştırma: python -X utf8 iridium_deney.py
Ön işleme Huso vd. (arXiv:2611.08118) ile uyumlu: |I| veya |Q| >= 0,5 olan bozuk örnekler atılır, tüm örnekler
eğitim parçalarının ortanca RMS genliğine bölünür. Onların SNR dengelemesi ve geçerlilik süzgeci UYGULANMAZ,
dedektörler de birebir aynı değildir: sayılar makaleyle doğrudan karşılaştırılamaz.
"""
import json
import pathlib
import re

import numpy as np
import pandas as pd
import torch
from scipy.io import loadmat
from sklearn.ensemble import IsolationForest

KOK = pathlib.Path(__file__).resolve().parents[2]
VERI = KOK / "data" / "harici" / "iridium"
CIKTI = pathlib.Path(__file__).resolve().parent / "cikti"
CIKTI.mkdir(exist_ok=True)
ALFA = 0.05
TOHUMLAR = [0, 1, 2]
BOZUK = 0.5
ATILAN = [0, 0]


def dogal(yol):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", str(yol))]


def parcalar(dosyalar, c):
    """(N, c) karmaşık dizi. Her dosya ayrı kesilir; dosya ve zaman sırası korunur."""
    cikti = [np.zeros((0, c), np.complex64)]
    for f in sorted(dosyalar, key=dogal):
        x = np.asarray(loadmat(f)["jamming"], dtype=np.float64).ravel()
        n = len(x) // 2
        i, q = x[0:2 * n:2], x[1:2 * n:2]
        saglam = (np.abs(i) < BOZUK) & (np.abs(q) < BOZUK)
        ATILAN[0] += int((~saglam).sum())
        ATILAN[1] += n
        iq = (i[saglam] + 1j * q[saglam]).astype(np.complex64)
        m = len(iq) // c
        cikti.append(iq[:m * c].reshape(m, c))
    return np.concatenate(cikti)


def yukle(c):
    temiz = {}
    for coklu, kisa in [("Higher-Multipath", "HM"), ("Lower-Multipath", "LM")]:
        for hareket, h in [("Mobile RX", "hareketli"), ("Static RX", "sabit")]:
            klasor = VERI / "Benign" / coklu / hareket / "Matlab files"
            temiz[f"{kisa}-{h}"] = parcalar(klasor.glob("*.mat"), c)
    dosya = {}
    for f in (VERI / "Jammed").rglob("*.mat"):
        p = f.relative_to(VERI / "Jammed").parts
        kisa = "HM" if p[0] == "Higher-Multipath" else "LM"
        h = "hareketli" if "Mobile RX" in p else "sabit"
        ek = "-kontrol" if ("Gain" in p or "Extended Distance" in p) else ""
        dosya.setdefault((f"{kisa}-{h}", p[1] + ek), []).append(f)
    saldiri = {k: parcalar(v, c) for k, v in dosya.items()}
    rms = np.median(np.concatenate([np.sqrt((np.abs(v[:int(.4 * len(v))]) ** 2).mean(1)) for v in temiz.values()]))
    temiz = {k: (v / rms).astype(np.complex64) for k, v in temiz.items()}
    saldiri = {k: (v / rms).astype(np.complex64) for k, v in saldiri.items()}
    return temiz, saldiri


def oznitelik(w):
    a = np.abs(w)
    p = a ** 2
    P = p.mean(1) + 1e-20
    an = a / np.sqrt(P)[:, None]
    d = w[:, 1:] * np.conj(w[:, :-1])
    d4 = (d / (np.abs(d) + 1e-20)) ** 4
    S = np.abs(np.fft.fft(w, axis=1)) ** 2 + 1e-20
    duzluk = np.exp(np.log(S).mean(1)) / S.mean(1)
    ac1 = np.abs(d.mean(1)) / P
    return np.column_stack([
        10 * np.log10(P), an.std(1), (an ** 4).mean(1), np.quantile(p, 0.95, axis=1) / P,
        np.abs(d4.mean(1)), duzluk, ac1, 10 * np.log10(np.median(p, axis=1) + 1e-20),
    ])


class Enerji:
    ad = "enerji"

    def egit(self, w, tohum):
        return self

    def skor(self, w):
        return 10 * np.log10((np.abs(w) ** 2).mean(1) + 1e-20)


class Orman:
    ad = "isolation_forest"

    def egit(self, w, tohum):
        self.m = IsolationForest(n_estimators=200, random_state=tohum).fit(oznitelik(w))
        return self

    def skor(self, w):
        return -self.m.score_samples(oznitelik(w))


class Otoenkoder:
    """16 ardışık I/Q örneği (32 giriş), 8 adım; parça skoru ortalama yeniden kurma hatası."""
    ad = "otoenkoder"

    @staticmethod
    def _x(w):
        v = torch.from_numpy(np.ascontiguousarray(w)).unfold(1, 16, 8)
        return torch.cat([v.real, v.imag], -1)

    def egit(self, w, tohum):
        torch.manual_seed(tohum)
        g = torch.Generator().manual_seed(tohum)
        x = self._x(w).reshape(-1, 32)
        if len(x) > 60000:
            x = x[torch.randperm(len(x), generator=g)[:60000]]
        self.m = torch.nn.Sequential(
            torch.nn.Linear(32, 24), torch.nn.Tanh(), torch.nn.Linear(24, 8), torch.nn.Tanh(),
            torch.nn.Linear(8, 24), torch.nn.Tanh(), torch.nn.Linear(24, 32))
        opt = torch.optim.Adam(self.m.parameters(), 3e-3)
        for _ in range(25):
            for i in torch.randperm(len(x), generator=g).split(256):
                opt.zero_grad()
                ((self.m(x[i]) - x[i]) ** 2).mean().backward()
                opt.step()
        return self

    def skor(self, w):
        cikti = [np.zeros(0, np.float32)]
        with torch.no_grad():
            for i in range(0, len(w), 512):
                x = self._x(w[i:i + 512])
                cikti.append(torch.log(((self.m(x) - x) ** 2).mean((1, 2)) + 1e-12).numpy())
        return np.concatenate(cikti)


def esik_conformal(kal_skor, alfa=ALFA):
    """k = ceil((n+1)(1-alfa)). Bağımsız ve aynı dağılımlı veride P(yanlış alarm) <= alfa."""
    n = len(kal_skor)
    k = int(np.ceil((n + 1) * (1 - alfa)))
    return np.inf if k > n else np.sort(kal_skor)[k - 1]


def auc(neg, poz):
    r = np.argsort(np.argsort(np.r_[neg, poz]))
    return float((r[len(neg):].sum() - len(poz) * (len(poz) - 1) / 2) / (len(neg) * len(poz)))


def deney(c):
    ATILAN[0] = ATILAN[1] = 0
    temiz, saldiri = yukle(c)
    print(f"\n########## PARÇA = {c} örnek ##########")
    print(f"atılan bozuk örnek: {ATILAN[0]} / {ATILAN[1]} (%{100 * ATILAN[0] / ATILAN[1]:.2f})")
    print("Temiz parça sayıları:", {k: len(v) for k, v in temiz.items()})
    print("Saldırılı parça sayıları:", {" / ".join(k): len(v) for k, v in sorted(saldiri.items())})
    ortamlar = list(temiz)
    # zaman sırası: ilk %40 eğitim, sonraki %20 kaynak kalibrasyonu, son %40 test
    egitim = {e: temiz[e][:int(.4 * len(temiz[e]))] for e in ortamlar}
    kaynak_kal = {e: temiz[e][int(.4 * len(temiz[e])):int(.6 * len(temiz[e]))] for e in ortamlar}
    havuz = {e: temiz[e][:int(.6 * len(temiz[e]))] for e in ortamlar}
    test = {e: temiz[e][int(.6 * len(temiz[e])):] for e in ortamlar}

    aktarim, yeniden, karisik, yakalama, kirlenme, bagimlilik, aucler = [], [], [], [], [], [], []
    for sinif in [Enerji, Orman, Otoenkoder]:
        for tohum in TOHUMLAR if sinif is not Enerji else [0]:
            rng = np.random.default_rng(100 + tohum)
            for kaynak in ortamlar:
                d = sinif().egit(egitim[kaynak], tohum)
                t0 = esik_conformal(d.skor(kaynak_kal[kaynak]))
                for hedef in ortamlar:
                    st = d.skor(test[hedef])
                    aktarim.append(dict(det=sinif.ad, tohum=tohum, kaynak=kaynak, hedef=hedef, fa=float((st > t0).mean())))
                    if hedef == kaynak:
                        continue
                    sh = d.skor(havuz[hedef])
                    tum = d.skor(temiz[hedef])
                    for n in [20, 50, 100, 200, 500]:
                        if n <= len(sh):
                            for bicim in ["bitisik", "dagitik"]:
                                fa = []
                                for _ in range(200):
                                    if bicim == "bitisik":
                                        b = rng.integers(0, len(sh) - n + 1)
                                        idx = np.arange(b, b + n)
                                    else:
                                        idx = rng.choice(len(sh), n, replace=False)
                                    fa.append((st > esik_conformal(sh[idx])).mean())
                                fa = np.array(fa)
                                yeniden.append(dict(det=sinif.ad, n=n, bicim=bicim, hedef=hedef, fa_ort=float(fa.mean()),
                                                    fa_medyan=float(np.median(fa)), asan=float((fa > 2 * ALFA).mean())))
                        # karışık bölme: kalibrasyon ve test aynı zaman aralığından (kayma etkisini ayırmak için)
                        if n <= len(tum) // 2:
                            fa = []
                            for _ in range(200):
                                sira = rng.permutation(len(tum))
                                fa.append((tum[sira[len(tum) // 2:]] > esik_conformal(tum[sira[:n]])).mean())
                            fa = np.array(fa)
                            karisik.append(dict(det=sinif.ad, n=n, hedef=hedef, fa_ort=float(fa.mean()),
                                                fa_medyan=float(np.median(fa)), asan=float((fa > 2 * ALFA).mean())))
                    t1 = esik_conformal(sh)
                    for (ortam, tur), w in saldiri.items():
                        if ortam == hedef and len(w):
                            s = d.skor(w)
                            yakalama.append(dict(det=sinif.ad, tur=tur, tasinan=float((s > t0).mean()), yeniden=float((s > t1).mean())))
                    kirli = [saldiri[k] for k in saldiri if k[0] == hedef and k[1] == "AWGN" and len(saldiri[k])]
                    if kirli:
                        js = d.skor(kirli[0])
                        nk = min(500, len(sh))
                        for oran in [0.0, 0.01, 0.05, 0.10, 0.20]:
                            m = int(round(nk * oran))
                            fa, yk = [], []
                            for _ in range(100):
                                t = esik_conformal(np.r_[rng.choice(sh, nk - m, replace=False), rng.choice(js, m)])
                                fa.append((st > t).mean())
                                yk.append((js > t).mean())
                            kirlenme.append(dict(det=sinif.ad, oran=oran, fa=float(np.median(fa)), yakalama=float(np.median(yk))))
                st = d.skor(test[kaynak])
                for (ortam, tur), w in saldiri.items():
                    if ortam == kaynak and len(w):
                        aucler.append(dict(det=sinif.ad, ortam=ortam, tur=tur, auc=auc(st, d.skor(w))))
                s = d.skor(temiz[kaynak])
                r = np.argsort(np.argsort(s)).astype(float)
                r -= r.mean()
                bagimlilik.append(dict(det=sinif.ad, ortam=kaynak,
                                       **{f"gecikme_{g}": float((r[g:] * r[:-g]).mean() / r.var()) for g in [1, 10, 50]}))
            print("bitti:", sinif.ad, "tohum", tohum, flush=True)

    json.dump(dict(alfa=ALFA, parca=c, temiz={k: len(v) for k, v in temiz.items()},
                   saldiri={"|".join(k): len(v) for k, v in saldiri.items()}, aktarim=aktarim, yeniden=yeniden,
                   karisik=karisik, yakalama=yakalama, kirlenme=kirlenme, bagimlilik=bagimlilik, auc=aucler),
              open(CIKTI / f"iridium_sonuc_{c}.json", "w", encoding="utf8"))

    pd.set_option("display.width", 200)
    a = pd.DataFrame(aktarim)
    for det, g in a.groupby("det", sort=False):
        print(f"\n=== {det}: yanlış alarm (satır: eşiğin seçildiği ortam, sütun: denendiği ortam; hedef {ALFA}) ===")
        print(g.pivot_table(index="kaynak", columns="hedef", values="fa").round(3).to_string())
        x = g[g.kaynak != g.hedef].groupby(["kaynak", "hedef"]).fa.mean()
        y = g[g.kaynak == g.hedef].groupby("kaynak").fa.mean()
        print(f"aynı ortam ort {y.mean():.3f} ({y.min():.3f}-{y.max():.3f}) | başka ortam: >2xhedef {(x > 2 * ALFA).sum()}/{len(x)}, <hedef/5 {(x < ALFA / 5).sum()}/{len(x)}")
    print("\n=== Aynı ortamda yakalama gücü (AUC; 0,5 = şans) ===")
    print(pd.DataFrame(aucler).pivot_table(index="det", columns="tur", values="auc").round(3).to_string())
    print("\n=== Yeniden kalibrasyon, zaman sırasıyla (tüm ortam çiftleri ortalaması) ===")
    print(pd.DataFrame(yeniden).groupby(["det", "n", "bicim"])[["fa_ort", "fa_medyan", "asan"]].mean().round(3).to_string())
    print("\n=== Yeniden kalibrasyon, karışık bölme (zaman kayması yok sayılırsa) ===")
    print(pd.DataFrame(karisik).groupby(["det", "n"])[["fa_ort", "fa_medyan", "asan"]].mean().round(3).to_string())
    print("\n=== Yakalama: başka ortamdan taşınan eşik / yeniden kalibre ===")
    print(pd.DataFrame(yakalama).groupby(["det", "tur"])[["tasinan", "yeniden"]].mean().round(3).to_string())
    print("\n=== Kirlenme ===")
    print(pd.DataFrame(kirlenme).groupby(["det", "oran"])[["fa", "yakalama"]].mean().round(3).to_string())
    print("\n=== Skorların zaman bağımlılığı (sıra korelasyonu) ===")
    print(pd.DataFrame(bagimlilik).groupby(["det", "ortam"])[["gecikme_1", "gecikme_10", "gecikme_50"]].mean().round(2).to_string(), flush=True)


if __name__ == "__main__":
    torch.set_num_threads(4)
    for c in [200, 1000]:
        deney(c)
