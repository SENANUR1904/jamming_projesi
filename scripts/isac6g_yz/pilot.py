"""Jamming altında yapay zekâlı hedef tespiti pilotu. Ölçütler: OLCUTLER.md.

Algılama sahnesi ../isac6g/sim.py ile aynı fizik: 256 alt taşıyıcı x 64 sembol, 4 anten, durağan yansıma ortalama
çıkarılarak bastırılır. Hedefler zayıf seçilir (eleman başına SNR -40..-22 dB) ki tespit önemsiz olmasın.

Çalıştırma: python -X utf8 pilot.py
"""
import concurrent.futures as cf
import json
import pathlib
import sys
import time

import numpy as np
from scipy.ndimage import maximum_filter, percentile_filter, uniform_filter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "isac6g"))
from sim import A, DF, M, N, T, QPSK, cn, dizi, jammer, yol  # noqa: E402

CIKTI = pathlib.Path(__file__).resolve().parent / "cikti"
AILELER = ["genis_bant", "kismi_bant", "darbeli", "ton", "menzil_seridi", "doppler_seridi"]
HEDEF_YT = 0.1  # harita başına yanlış tespit
ADET = dict(egitim=6000, kal=2000, test=2000, saldiri=1000)
W = (np.hanning(N)[:, None] * np.hanning(M)[None, :])[:, :, None]
W = W / np.sqrt((W ** 2).mean())


def sahne(rng, aile=None, tam=False):
    """Döndürür: (güç haritası (N, M) float32, hedef hücreleri listesi, klasik saldırı istatistikleri).
    tam=True ise (antenli karmaşık menzil-Doppler (N, M, A), hedef hücreleri)."""
    gurultu = 10 ** (rng.uniform(-3, 3) / 10)
    S = QPSK[rng.integers(0, 4, (N, M))]
    E = np.sqrt(gurultu) * cn(rng, N, M, A)
    hedefler = []
    for _ in range(rng.integers(0, 4)):
        r = rng.uniform(3, N - 4)
        d = rng.uniform(3, M / 2 - 1) * rng.choice([-1, 1])
        g = gurultu * 10 ** (rng.uniform(-40, -22) / 10)
        faz = np.exp(2j * np.pi * rng.random())
        E += np.sqrt(g) * faz * S[:, :, None] * yol(r / (N * DF), d / (M * T), rng.uniform(-1, 1))
        hedefler.append((int(round(r)) % N, int(round(d)) % M))
    for _ in range(6):
        g = gurultu * 10 ** (rng.uniform(-15, 5) / 10)
        E += np.sqrt(g) * S[:, :, None] * yol(rng.uniform(10, 300) * 2 / 3e8, rng.normal(0, 30), rng.uniform(-1.2, 1.2))
    if rng.random() < 0.3:
        ig = gurultu * 10 ** (rng.uniform(-10, 3) / 10)
        E += np.sqrt(ig) * cn(rng, N, M)[:, :, None] * dizi(rng.uniform(-1.2, 1.2))
    if aile in ("menzil_seridi", "doppler_seridi"):
        g = gurultu * 10 ** (rng.uniform(-15, 0) / 10)
        aci = rng.uniform(-1.2, 1.2)
        if aile == "menzil_seridi":   # sabit gecikme, sembolden sembole rastgele faz -> tüm Doppler'e yayılır
            r = rng.uniform(3, N - 4)
            iz = yol(r / (N * DF), 0, aci) * np.exp(2j * np.pi * rng.random(M))[None, :, None]
        else:                         # sabit Doppler, alt taşıyıcıdan alt taşıyıcıya rastgele faz -> tüm menzile yayılır
            d = rng.uniform(3, M / 2 - 1) * rng.choice([-1, 1])
            iz = yol(0, d / (M * T), aci) * np.exp(2j * np.pi * rng.random(N))[:, None, None]
        E += np.sqrt(g) * S[:, :, None] * iz
    elif aile is not None:
        E += jammer(rng, aile, gurultu * 10 ** (rng.uniform(0, 15) / 10))

    D = E * np.conj(S)[:, :, None]
    D = D - D.mean(1, keepdims=True)
    RD = np.fft.ifft(np.fft.fft(D * W, axis=1), axis=0) * np.sqrt(N / M)
    if tam:
        return RD, hedefler
    P = (np.abs(RD) ** 2).sum(2).astype(np.float32)

    # klasik saldırı istatistikleri
    taban = np.median(P)
    c = RD[P < 3 * taban]
    R = c.T @ np.conj(c) / len(c)
    kosegen = np.diag(R).real
    had = -(np.linalg.slogdet(R)[1] - np.log(kosegen).sum())
    ham = (np.abs(E) ** 2).mean(2)
    mp, dp = np.median(P, axis=1), np.median(P, axis=0)
    ist = [np.log(taban), had, np.log(mp.max() / np.median(mp)), np.log(dp.max() / np.median(dp)),
           np.log(ham.mean(0).max() / np.median(ham.mean(0))), np.log(ham.mean(1).max() / np.median(ham.mean(1))),
           np.log(ham.mean())]
    return P, hedefler, ist


def uret(is_):
    tohum, aile, n = is_
    rng = np.random.default_rng(tohum)
    P = np.empty((n, N, M), np.float32)
    hedefler, ist = [], []
    for i in range(n):
        P[i], h, s = sahne(rng, aile)
        hedefler.append(h)
        ist.append(s)
    return P, hedefler, np.array(ist, np.float32)


def veri_uret(tohum, havuz):
    isler = [("egitim", None), ("kal", None), ("test", None)] + [("s", a) for a in AILELER]
    parca = []
    for j, (ad, aile) in enumerate(isler):
        n = ADET["saldiri" if ad == "s" else ad]
        parca += [(aile or ad, (tohum * 10000 + 100 * j + k, aile, n // 4)) for k in range(4)]
    sonuc = list(havuz.map(uret, [p[1] for p in parca]))
    d = {}
    for (ad, _), (P, h, s) in zip(parca, sonuc):
        x = d.setdefault(ad, [[], [], []])
        x[0].append(P)
        x[1] += h
        x[2].append(s)
    return {k: (np.concatenate(v[0]), v[1], np.concatenate(v[2])) for k, v in d.items()}


# ---------------------------------------------------------------- dedektörler: hepsi (n, N, M) istatistik haritası verir
def ca_cfar(P):
    cikti = np.empty_like(P)
    for i, p in enumerate(P):
        buyuk = uniform_filter(p, 11, mode="wrap") * 121
        koruma = uniform_filter(p, 5, mode="wrap") * 25
        cikti[i] = p / ((buyuk - koruma) / 96)
    return cikti


AYAK = np.ones((11, 11), bool)
AYAK[3:8, 3:8] = False


def os_cfar(P):
    return np.stack([p / percentile_filter(p, 75, footprint=AYAK, mode="wrap") for p in P])


def girdi(P, normalize, sabit_olcek):
    x = np.log(P + 1e-12)
    if normalize:
        return x - np.median(x, axis=(1, 2), keepdims=True)
    return x - sabit_olcek


def ag_kur():
    import torch.nn as nn

    class Ag(nn.Module):
        def __init__(self):
            super().__init__()
            k = 16
            self.govde = nn.Sequential(
                nn.Conv2d(1, k, 5, padding=2, padding_mode="circular"), nn.ReLU(),
                nn.Conv2d(k, k, 5, padding=2, padding_mode="circular"), nn.ReLU(),
                nn.Conv2d(k, k, 5, padding=2, padding_mode="circular"), nn.ReLU(),
                nn.Conv2d(k, k, 3, padding=1, padding_mode="circular"), nn.ReLU())
            self.bas = nn.Conv2d(k, 1, 1)

        def forward(self, x):
            return self.bas(self.govde(x))

    return Ag()


def egit(P, hedefler, normalize, tohum, tur=10):
    import torch

    torch.manual_seed(tohum)
    rng = np.random.default_rng(tohum)
    olcek = float(np.median(np.log(P + 1e-12)))
    X = girdi(P, normalize, olcek).astype(np.float32)
    Y = np.zeros_like(X)
    for i, h in enumerate(hedefler):
        for r, d in h:
            Y[i][np.ix_([(r + a) % N for a in (-1, 0, 1)], [(d + b) % M for b in (-1, 0, 1)])] = 0.3
            Y[i][r, d] = 1
    m = ag_kur()
    opt = torch.optim.Adam(m.parameters(), 3e-3)
    plan = torch.optim.lr_scheduler.CosineAnnealingLR(opt, tur * (len(X) // 64))
    kayip = torch.nn.BCEWithLogitsLoss(pos_weight=torch.tensor(20.0))
    H = 64  # eğitim kırpması (menzil ekseninde); yarısı bir hedefin çevresinden
    t0 = time.time()
    for t in range(tur):
        sira = rng.permutation(len(X))
        toplam = 0.0
        for b in range(len(X) // 64):
            xs, ys = [], []
            for i in sira[b * 64:(b + 1) * 64]:
                if hedefler[i] and rng.random() < 0.7:
                    r0 = (hedefler[i][rng.integers(len(hedefler[i]))][0] - rng.integers(8, H - 8)) % N
                else:
                    r0 = rng.integers(N)
                idx = (r0 + np.arange(H)) % N
                xs.append(X[i][idx])
                ys.append(Y[i][idx])
            x = torch.from_numpy(np.stack(xs))[:, None]
            y = torch.from_numpy(np.stack(ys))[:, None]
            opt.zero_grad()
            l = kayip(m(x), y)
            l.backward()
            opt.step()
            plan.step()
            toplam += l.item()
        print(f"    tur {t + 1}/{tur} kayip {toplam / (len(X) // 64):.4f} ({time.time() - t0:.0f} sn)", flush=True)
    m.eval()
    return m, olcek


def ag_calistir(m, olcek, P, normalize):
    """(istatistik haritası = logit, havuzlanmış iç öznitelikler)."""
    import torch

    X = girdi(P, normalize, olcek).astype(np.float32)
    harita = np.empty_like(P)
    oz = []
    with torch.no_grad():
        for i in range(0, len(X), 64):
            f = m.govde(torch.from_numpy(X[i:i + 64])[:, None])
            harita[i:i + 64] = m.bas(f)[:, 0].numpy()
            oz.append(torch.cat([f.mean((2, 3)), f.amax((2, 3))], 1).numpy())
    return harita, np.concatenate(oz)


# ---------------------------------------------------------------- değerlendirme
def tepeler(S, hedefler):
    """Her yerel tepe için (skor, hedefe uyuyor mu) ve her hedefin en yüksek uyan tepe skoru."""
    yanlis, hedef_skoru = [], []
    for s, h in zip(S, hedefler):
        r, d = np.nonzero(s == maximum_filter(s, 3, mode="wrap"))
        v = s[r, d]
        uyan = np.zeros(len(v), bool)
        for hr, hd in h:
            yakin = (np.minimum((r - hr) % N, (hr - r) % N) <= 2) & (np.minimum((d - hd) % M, (hd - d) % M) <= 2)
            uyan |= yakin
            hedef_skoru.append(v[yakin].max() if yakin.any() else -np.inf)
        yanlis.append(v[~uyan])
    return np.concatenate(yanlis), np.array(hedef_skoru), len(S)


def esik_sec(yanlis, harita_sayisi):
    k = int(round(HEDEF_YT * harita_sayisi))
    return np.sort(yanlis)[::-1][k]


def p_deger(kal, x):
    k = np.sort(kal)
    ust = (len(k) - np.searchsorted(k, x, side="left") + 1) / (len(k) + 1)
    alt = (np.searchsorted(k, x, side="right") + 1) / (len(k) + 1)
    return np.minimum(1, 2 * np.minimum(ust, alt))


def alarm(kal, x):
    k = int(np.ceil((len(kal) + 1) * 0.95))
    return float((x > np.sort(kal)[k - 1]).mean())


def main():
    import torch

    torch.set_num_threads(8)
    CIKTI.mkdir(exist_ok=True)
    satir, uyari = [], []
    for tohum in [1, 2, 3]:
        with cf.ProcessPoolExecutor(6) as havuz:
            v = veri_uret(tohum, havuz)
        print(f"tohum {tohum}: veri hazır", flush=True)
        aglar = {}
        for ad, normalize in [("ag", True), ("ag_ham", False)]:
            print(f"  eğitim: {ad}", flush=True)
            aglar[ad] = (*egit(v["egitim"][0], v["egitim"][1], normalize, tohum), normalize)

        kumeler = ["kal", "test"] + AILELER
        skorlar, oznitelik = {}, {}
        for k in kumeler:
            P = v[k][0]
            skorlar[("ca_cfar", k)] = tepeler(ca_cfar(P), v[k][1])
            skorlar[("os_cfar", k)] = tepeler(os_cfar(P), v[k][1])
            for ad, (m, olcek, normalize) in aglar.items():
                harita, f = ag_calistir(m, olcek, P, normalize)
                skorlar[(ad, k)] = tepeler(harita, v[k][1])
                oznitelik[(ad, k)] = f
            print("  değerlendirildi:", k, flush=True)

        for det in ["ca_cfar", "os_cfar", "ag", "ag_ham"]:
            yk, _, nk = skorlar[(det, "kal")]
            t = esik_sec(yk, nk)
            for k in ["test"] + AILELER:
                y, h, n = skorlar[(det, k)]
                t_aile = esik_sec(y, n)
                satir.append(dict(tohum=tohum, det=det, kosul=k, yt=float((y > t).sum() / n), pd=float((h > t).mean()),
                                  pd_esit_yt=float((h > t_aile).mean())))

        # saldırı uyarısı: klasik testler (p-değeri bankası) ve ağ iç özniteliklerinde Mahalanobis
        kal_ist = v["kal"][2]
        banka = lambda s: -np.min([p_deger(kal_ist[:, j], s[:, j]) for j in range(s.shape[1])], axis=0)
        m, olcek, normalize = aglar["ag"]
        egitim_oz = ag_calistir(m, olcek, v["egitim"][0][:2000], normalize)[1]
        mu = egitim_oz.mean(0)
        Ci = np.linalg.pinv(np.cov(egitim_oz, rowvar=False) + 1e-6 * np.eye(egitim_oz.shape[1]))
        mah = lambda f: np.einsum("ij,jk,ik->i", f - mu, Ci, f - mu)
        for k in ["test"] + AILELER:
            uyari.append(dict(tohum=tohum, kosul=k, klasik=alarm(banka(kal_ist), banka(v[k][2])),
                              ag=alarm(mah(oznitelik[("ag", "kal")]), mah(oznitelik[("ag", k)]))))
        json.dump(dict(tespit=satir, uyari=uyari), open(CIKTI / "pilot.json", "w", encoding="utf8"))
        print(f"tohum {tohum} bitti", flush=True)
    yazdir(satir, uyari)


def yazdir(satir, uyari):
    import pandas as pd

    pd.set_option("display.width", 200)
    t = pd.DataFrame(satir).groupby(["kosul", "det"])[["yt", "pd", "pd_esit_yt"]].mean()
    sira = ["test"] + AILELER
    for sutun, baslik in [("yt", "Yanlış tespit / harita (eşik normal veriden; hedef 0.1)"),
                          ("pd", "Hedef yakalama (aynı eşik)"), ("pd_esit_yt", "Hedef yakalama (eşit yanlış tespit)")]:
        print(f"\n=== {baslik} ===")
        print(t[sutun].unstack().reindex(sira).round(3).to_string())
    u = pd.DataFrame(uyari).groupby("kosul")[["klasik", "ag"]].mean().reindex(sira)
    print("\n=== Saldırı uyarısı (test satırı = yanlış alarm; hedef 0.05) ===")
    print(u.round(3).to_string())

    yt, pdd, es = t.yt.unstack(), t["pd"].unstack(), t.pd_esit_yt.unstack()
    print("\n=== Ölçütler ===")
    print(f"S0 | saldırısız yakalama: ağ {pdd.loc['test', 'ag']:.3f}, CA-CFAR {pdd.loc['test', 'ca_cfar']:.3f} -> geçerli: {bool(pdd.loc['test', 'ag'] >= pdd.loc['test', 'ca_cfar'] - .05)}")
    p1 = {a: round(float(yt.loc[a, "ag"]), 3) for a in AILELER if yt.loc[a, "ag"] > 2 * HEDEF_YT}
    print("P1 | ağın yanlış tespiti > 0.2 olan aileler:", p1 or "YOK")
    p2 = {a: round(float(es.loc[a, "ag"] - es.loc[a, ["ca_cfar", "os_cfar"]].max()), 3) for a in AILELER}
    print("P2 | eşit yanlış tespitte ağ - en iyi CFAR:", p2, "| >= 0.05 var mı:", any(x >= .05 for x in p2.values()))
    p3 = {a: round(float(u.loc[a, "ag"] - u.loc[a, "klasik"]), 3) for a in AILELER}
    print("P3 | ağ uyarısı - klasik:", p3, "| >= 0.10 var mı:", any(x >= .10 for x in p3.values()))


if __name__ == "__main__":
    main()
