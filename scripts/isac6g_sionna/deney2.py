"""İkinci Sionna deneyi (ölçütler: OLCUTLER2.md): anten sayısı ve bant. Veri: uret2.py.

Normal Python, OMP_NUM_THREADS=1 ile:
  python -X utf8 deney2.py BANT ANTEN TOHUM      örn. deney2.py f28 16 1
Çıktı: cikti/d2/BANT_ANTEN_TOHUM.json (dedektör x koşul: yakalama, yanlış tespit, tespit eğrisi noktaları, JNR taraması)
"""
import concurrent.futures as cf
import importlib.util
import json
import os
import pathlib
import sys
import time

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent

# 'deney' adında eski bir dosya daha var (scripts/isac6g/); alt süreçlerde yanlış dosya yüklenmesin diye yoluyla yüklenir.
_tanim = importlib.util.spec_from_file_location("deney_sionna", KOK / "deney.py")
d1 = importlib.util.module_from_spec(_tanim)      # isac6g_yz modüllerinin yolunu da ekler
_tanim.loader.exec_module(d1)

import guclu_klasik as g  # noqa: E402
import ikinci as k  # noqa: E402
import pilot as p  # noqa: E402

CIKTI = KOK / "cikti" / "d2"
DUMAN = bool(os.environ.get("DUMAN"))      # yalnız hata aramak için küçük koşu; sonuçları kullanılmaz
N, M = p.N, p.M
FA = [0.01, 0.03, 0.1, 0.3, 1.0]        # tespit eğrisi: harita başına yanlış tespit
JNR = [-5, 0, 5, 10, 15, 20]
JNR_AILE = ["genis_bant", "kismi_bant"]
KLASIK = g.YONTEM
AGLAR = ["ag_genel", "ag_satir_sutun"]


def veri_yolu(bant, ad, c):
    return KOK / "cikti" / "veri2" / bant / f"{ad}_{c:03d}.npz"


def gurultu_gucu(bant):
    """4 antende ortanca hedef tepe SNR'ı 14 dB olacak gürültü gücü; yalnız yankı gücünden (dedektörlerden bağımsız)."""
    W = np.outer(np.hanning(N), np.hanning(M))
    W /= np.sqrt((W ** 2).mean())
    tepe = []
    for c in range(3):
        z = np.load(veri_yolu(bant, "egitim", c))
        for H, h in zip(z["yanki"], z["hedefler"]):
            D = H[:4] - H[:4].mean(2, keepdims=True)
            P = (np.abs(np.fft.ifft(np.fft.fft(D * W[None], axis=2), axis=1) * np.sqrt(N / M)) ** 2).sum(0)
            for r, dd, _, _ in json.loads(h):
                tepe.append(P[np.ix_([(r + a) % N for a in (-1, 0, 1)], [(dd + b) % M for b in (-1, 0, 1)])].max())
    return float(np.median(tepe) / (4 * 10 ** 1.4))


def dizi(A, aci):
    return np.exp(1j * np.pi * np.arange(A) * np.sin(aci))


def sahne_rd(rng, H, G, aile, A, sigma2, jnr=None):
    gur = sigma2 * 10 ** (rng.uniform(-3, 3) / 10)
    D = np.transpose(H, (1, 2, 0)).astype(np.complex128) + np.sqrt(gur) * p.cn(rng, N, M, A)
    if rng.random() < 0.3:
        ig = gur * 10 ** (rng.uniform(-10, 3) / 10)
        D += np.sqrt(ig) * p.cn(rng, N, M)[:, :, None] * dizi(A, rng.uniform(-1.2, 1.2))
    if aile is not None:
        Gt = G.T[:, None, :]
        if aile == "menzil_seridi":
            r = rng.uniform(3, N - 4)
            iz = np.exp(-2j * np.pi * np.arange(N) * r / N)[:, None] * np.exp(2j * np.pi * rng.random(M))[None, :]
            D += np.sqrt(gur * 10 ** (rng.uniform(-15, 0) / 10)) * iz[:, :, None] * Gt
        elif aile == "doppler_seridi":
            dd = rng.uniform(3, M / 2 - 1) * rng.choice([-1, 1])
            iz = np.exp(2j * np.pi * np.arange(M) * dd / M)[None, :] * np.exp(2j * np.pi * rng.random(N))[:, None]
            D += np.sqrt(gur * 10 ** (rng.uniform(-15, 0) / 10)) * iz[:, :, None] * Gt
        else:
            oran = rng.uniform(0, 15) if jnr is None else jnr
            mu = d1.maske(rng, aile, gur * 10 ** (oran / 10))
            D += np.sqrt(mu)[:, :, None] * p.cn(rng, N, M)[:, :, None] * Gt
    D = D - D.mean(1, keepdims=True)
    return np.fft.ifft(np.fft.fft(D * p.W, axis=1), axis=0) * np.sqrt(N / M)


def isle(is_):
    """Bir parça (50 sahne): (q haritaları (n,2,N,M) ya da None, hedefler, klasik tepe istatistikleri ya da None)."""
    bant, A, sigma2, kume, c, aile, tohum, tekrar, klasik_mi, jnr = is_
    p.A = A                      # beyazlatma işlevleri anten sayısını bu değişkenlerden okur
    g.A = A
    z = np.load(veri_yolu(bant, kume, c))
    H = z["yanki"][:, :A]
    hed = [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in z["hedefler"]]
    n = len(H)
    jam = None
    if aile is not None:
        sira = d1.AILE_NO[aile] - 1
        jam = np.load(veri_yolu(bant, "jammer", (1000 + 1000 * sira) // 50 + c))["kanal"][:, :A]
        jam = jam / np.sqrt((np.abs(jam) ** 2).mean((1, 2), keepdims=True))
    q = np.empty((n, 2, N, M), np.float32)
    istat = [np.empty((n, N, M), np.float32) for _ in KLASIK] if klasik_mi else None
    for i in range(n):
        rng = np.random.default_rng([tohum, d1.KUME_NO[kume], c, d1.AILE_NO.get(aile, 0), i, tekrar,
                                     0 if jnr is None else 100 + jnr])
        RD = sahne_rd(rng, H[i], None if aile is None else jam[i], aile, A, sigma2, jnr)
        q[i, 0], q[i, 1] = k.onisle(RD)
        if klasik_mi:
            for j, S in enumerate(g.istatistikler(RD)):
                istat[j][i] = S
    tepe = [p.tepeler(S, hed) for S in istat] if klasik_mi else None
    return q, hed, tepe


def egit(P, hedefler, tohum, aygit, tur=12):
    """pilot.egit ile aynı eğitim; ekran kartı varsa orada çalışır."""
    import torch

    torch.manual_seed(tohum)
    rng = np.random.default_rng(tohum)
    X = p.girdi(P, True, 0.0).astype(np.float32)
    Y = np.zeros_like(X)
    for i, h in enumerate(hedefler):
        for r, dd in h:
            Y[i][np.ix_([(r + a) % N for a in (-1, 0, 1)], [(dd + b) % M for b in (-1, 0, 1)])] = 0.3
            Y[i][r, dd] = 1
    m = k.ag_kur().to(aygit)
    opt = torch.optim.Adam(m.parameters(), 3e-3)
    plan = torch.optim.lr_scheduler.CosineAnnealingLR(opt, tur * (len(X) // 64))
    kayip = torch.nn.BCEWithLogitsLoss(pos_weight=torch.tensor(20.0).to(aygit))
    H, t0 = 64, time.time()
    for t in range(tur):
        sira = rng.permutation(len(X))
        l = None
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
            opt.zero_grad()
            l = kayip(m(torch.from_numpy(np.stack(xs))[:, None].to(aygit)), torch.from_numpy(np.stack(ys))[:, None].to(aygit))
            l.backward()
            opt.step()
            plan.step()
        print(f"    tur {t + 1}/{tur} kayip {float(l.item()) if l is not None else float('nan'):.4f} ({time.time() - t0:.0f} sn)", flush=True)
    m.eval()
    return m


def ag_haritasi(m, P, aygit):
    import torch

    X = p.girdi(P, True, 0.0).astype(np.float32)
    cikti = np.empty_like(P)
    with torch.no_grad():
        for i in range(0, len(X), 64):
            cikti[i:i + 64] = m(torch.from_numpy(X[i:i + 64])[:, None].to(aygit))[:, 0].cpu().numpy()
    return cikti


def calistir(bant, A, tohum):
    import torch

    torch.set_num_threads(6)
    aygit = "cuda" if torch.cuda.is_available() else "cpu"
    CIKTI.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    sigma2 = gurultu_gucu(bant)
    print(f"{bant} A={A} tohum={tohum} | aygıt {aygit} | gürültü gücü {sigma2:.3e}", flush=True)
    temel = (bant, A, sigma2)
    with cf.ProcessPoolExecutor(8) as h:
        def topla(isler):
            parca = list(h.map(isle, isler))
            return d1.topla(parca)

        egitim = topla([(*temel, "egitim", c, None, tohum, t, False, None) for t in (0, 1) for c in range(3 if DUMAN else 60)])
        print(f"eğitim verisi hazır ({time.time() - t0:.0f} sn)", flush=True)
        aglar = {}
        for sira, ad in enumerate(AGLAR):
            for deneme in range(2):
                print("eğitim:", ad, "deneme", deneme, flush=True)
                m = egit(egitim[0][:, sira], egitim[1], tohum + 30 * deneme, aygit, tur=1 if DUMAN else 12)
                if DUMAN or float(ag_haritasi(m, egitim[0][:20, sira], aygit).std()) > 1e-4:
                    break
                print("  UYARI: ağ sabit çıktı veriyor, yeniden eğitiliyor", flush=True)
            aglar[ad] = (m, sira)
            torch.save(m.state_dict(), CIKTI / f"{bant}_{A}_{tohum}_{ad}.pt")
        del egitim

        # koşullar: (ad, küme, aile, parça sayısı, jnr)
        kosullar = [("kal", "kal", None, 20, None), ("test", "test", None, 20, None)]
        kosullar += [(a, "test", a, 20, None) for a in p.AILELER]
        if (tohum == 1 or DUMAN) and bant == "f28" and A in (4, 16):          # tarama yalnız betimleyici (OLCUTLER2.md)
            kosullar += [(f"{a}@{j}", "test", a, 10, j) for a in JNR_AILE for j in JNR]
        satir, esik = [], {}
        for ad, kume, aile, nc, jnr in kosullar:
            q, hed, tepe = topla([(*temel, kume, c, aile, tohum, 0, True, jnr) for c in range(1 if DUMAN else nc)])
            skor = {det: tepe[j] for j, det in enumerate(KLASIK)}
            for det, (m, sira) in aglar.items():
                skor[det] = p.tepeler(ag_haritasi(m, q[:, sira], aygit), hed)
            for det, (y, hs, n) in skor.items():
                if ad == "kal":
                    esik[det] = p.esik_sec(y, n)
                    continue
                sirali = np.sort(y)[::-1]
                egri = {f"pd_fa{f}": float((hs > sirali[min(int(round(f * n)), len(sirali) - 1)]).mean()) for f in FA}
                satir.append(dict(bant=bant, anten=A, tohum=tohum, det=det, kosul=ad, yt=float((y > esik[det]).sum() / n),
                                  pd=float((hs > esik[det]).mean()), pd_esit_yt=egri["pd_fa0.1"], **egri))
            print("değerlendirildi:", ad, f"({time.time() - t0:.0f} sn)", flush=True)
    json.dump(satir, open(CIKTI / f"{bant}_{A}_{tohum}.json", "w", encoding="utf8"))
    print(f"bitti ({time.time() - t0:.0f} sn)", flush=True)


if __name__ == "__main__":
    calistir(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
