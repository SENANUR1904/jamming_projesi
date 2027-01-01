"""Deney 28 (OLCUTLER28.md) parça F: yanlış tepelerin konumlu kaydı (hayalet / yan kulak / diğer sınıfı) — veri24, donmuş ağlar ve ayarlar.

Normal Python, OMP_NUM_THREADS=1 ile:  python -X utf8 deney28.py
Sahne üretimi, gürültü çekimi (TOHUM_RT = 24), dedektörler ve ağlar deney24.py ile AYNIDIR; tek fark: her yanlış tepeye sınıf (0 diğer, 1 hedef yakını, 2 hayalet) eklenir.
Koşullar: test (karıştırıcısız), genis_bant.  DUMAN=1: 1 parça, eski veri3, hata arama (sayılar kullanılmaz).
En fazla 3 işçi + ana süreçte 3 torch iş parçacığı. Parça sonuçları cikti/d28/deney_tmp/ içinde saklanır (kesilirse sürer).
Çıktı: cikti/d28/skor28_<koşul>.pkl   ({(det, tohum): [sahne başı (yanlış tepe skorları azalan en çok 200, sınıf, hedef skorları)]}).
"""
import concurrent.futures as cf
import hashlib
import json
import os
import pickle
import sys
import time

import numpy as np
from scipy.ndimage import maximum_filter

import deney24 as m

d3, d, d1, p, k, g, a2 = m.d3, m.d, m.d1, m.p, m.k, m.g, m.a2
KOK, BANT, A, TOHUM_RT, DUMAN = m.KOK, m.BANT, m.A, m.TOHUM_RT, m.DUMAN
KOSULLAR = ["test"] if DUMAN else ["test", "genis_bant"]
CIKTI = KOK / "cikti" / ("d28_duman" if DUMAN else "d28")
TMP = CIKTI / "deney_tmp"
K_TEPE = 200
N, M = p.N, p.M


def temiz_emax(H):
    """Gürültüsüz, hedef dışı deterministik yankı haritası: nominal gürültüye göre SNR (dB), 3x3 yerel maksimum (sarmalı).
    H: (A, N, M). Gürültü gücü olarak nominal sigma2 kullanılır (sahne gürültü çekimine bağlı değildir)."""
    Dm = H - H.mean(2, keepdims=True)
    RD = np.fft.ifft(np.fft.fft(Dm * p.W[:, :, 0][None], axis=2), axis=1) * np.sqrt(N / M)
    P = (np.abs(RD) ** 2).sum(0) / (A * SIGMA2[0])
    return maximum_filter((10 * np.log10(P + 1e-30)).astype(np.float32), 3, mode="wrap")


SIGMA2 = [None]


def tepe28(S, hed, EM):
    """deney3.sahne_basi ile AYNI tepe tanımı (3x3 yerel maksimum, hedef = ±2 hücre); ek olarak her yanlış tepeye sınıf."""
    cikti = []
    for s, h, em in zip(S, hed, EM):
        r, dd = np.nonzero(s == maximum_filter(s, 3, mode="wrap"))
        v = s[r, dd]
        tmin = np.full(len(v), 99)
        uyan = np.zeros(len(v), bool)
        hs = []
        for hr, hd in h:
            t = np.maximum(np.minimum((r - hr) % N, (hr - r) % N), np.minimum((dd - hd) % M, (hd - dd) % M))
            tmin = np.minimum(tmin, t)
            yakin = t <= 2
            uyan |= yakin
            hs.append(v[yakin].max() if yakin.any() else -np.inf)
        yk = ~uyan
        tm, ev = tmin[yk], em[r[yk], dd[yk]]
        cls = np.zeros(yk.sum(), np.int8)
        cls[(tm > 2) & (tm <= 6)] = 1
        cls[(tm > 6) & (ev >= 0)] = 2
        o = np.argsort(-v[yk])[:K_TEPE]
        cikti.append((v[yk][o].astype(np.float32), cls[o], np.array(hs, np.float32)))
    return cikti


def isle28(is_):
    sigma2, kume, c, aile, ayarlar = is_
    ad = TMP / f"{kume}_{aile}_{c}_{hashlib.md5(json.dumps(ayarlar, sort_keys=True).encode()).hexdigest()[:8]}.pkl"
    if ad.exists():
        return pickle.load(open(ad, "rb"))
    import torch

    torch.set_num_threads(1)
    SIGMA2[0] = sigma2
    p.A = g.A = A
    z = np.load(m.yol(kume, c))
    H = z["yanki"][:, :A]
    hed = [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in z["hedefler"]]
    n = len(H)
    jam = None
    if aile is not None:
        sira = d1.AILE_NO[aile] - 1
        jam = np.load(KOK / "cikti" / m.VERI / BANT / f"jammer_{(1000 + 1000 * sira) // 50 + c:03d}.npz")["kanal"][:, :A]
        jam = jam / np.sqrt((np.abs(jam) ** 2).mean((1, 2), keepdims=True))
    q = np.empty((n, N, M), np.float32)
    EM = np.empty((n, N, M), np.float32)
    adlar = m.KLASIK6 + m.AYLAR
    istat = [np.empty((n, N, M), np.float32) for _ in adlar]
    gr = {}
    for j, a in enumerate(ayarlar):
        gr.setdefault((a["on"], a["pencere"], a["koruma"], a["aci"]), []).append((j, a))
    for i in range(n):
        rng = np.random.default_rng([TOHUM_RT, d1.KUME_NO[kume], c, d1.AILE_NO.get(aile, 0), i])
        RD = d.sahne_rd(rng, H[i], None if jam is None else jam[i], aile, A, sigma2)
        q[i] = k.onisle(RD)[0]
        EM[i] = temiz_emax(H[i])
        S = list(g.istatistikler(RD))
        ay = [None] * len(ayarlar)
        for (on, pe, ko, aci), liste in gr.items():
            hm = a2.haritalar(RD, on, pe, ko, sorted({a["yukleme"] for _, a in liste}), aci,
                              sorted({a["topla"] for _, a in liste if a["topla"]}) or ["max"], sorted({a["son"] for _, a in liste}),
                              sorted({a["dedektor"] for _, a in liste}))
            for j, a in liste:
                ay[j] = hm[(a["dedektor"], a["yukleme"], a["topla"], a["son"])]
        for j, mm in enumerate(S + ay):
            istat[j][i] = mm
    sonuc = (q, hed, EM, [tepe28(S, hed, EM) for S in istat])
    TMP.mkdir(parents=True, exist_ok=True)
    pickle.dump(sonuc, open(ad, "wb"))
    return sonuc


def main():
    import torch

    torch.set_num_threads(3)
    t0 = time.time()
    tohumlar = list(range(1, 9)) if not DUMAN else [1, 2, 3]
    if not DUMAN:
        assert all((d.CIKTI / f"{BANT}_{A}_{t}_ag_genel.pt").exists() for t in tohumlar)
    ayarlar = m.secilen_ayar() if not DUMAN else [dict(dedektor="mah", on="ham", pencere=9, koruma=5, yukleme=1e-2, aci=32, topla=None, son="k3"),
                                                    dict(dedektor="amf", on="genel", pencere=9, koruma=5, yukleme=1e-2, aci=16, topla="max", son="yok"),
                                                    dict(dedektor="kelly", on="ham", pencere=9, koruma=5, yukleme=1e-2, aci=32, topla="ort", son="k3c"),
                                                    dict(dedektor="ace", on="satir_sutun", pencere=9, koruma=5, yukleme=1e-1, aci=32, topla="max", son="yok")]
    adlar = m.KLASIK6 + m.AYLAR
    sigma2 = d.gurultu_gucu(BANT)
    SIGMA2[0] = sigma2
    aglar = {}
    for t in tohumlar:
        net = k.ag_kur()
        net.load_state_dict(torch.load(d.CIKTI / f"{BANT}_{A}_{t}_ag_genel.pt", map_location="cpu", weights_only=True))
        net.eval()
        aglar[("ag_genel", t)] = net
    print(f"temel28 | {len(aglar)} ağ | havuz {len(adlar)} | gürültü gücü {sigma2:.3e}", flush=True)
    CIKTI.mkdir(parents=True, exist_ok=True)
    with cf.ProcessPoolExecutor(3) as h:
        for kosul in KOSULLAR:
            aile = None if kosul == "test" else kosul
            parca = list(h.map(isle28, [(sigma2, "test", c, aile, ayarlar) for c in range(m.PARCA_SAYISI)]))
            q = np.concatenate([x[0] for x in parca])
            hed = sum((x[1] for x in parca), [])
            EM = np.concatenate([x[2] for x in parca])
            skor = {(det, 0): sum((x[3][j] for x in parca), []) for j, det in enumerate(adlar)}
            for anahtar, net in aglar.items():
                skor[anahtar] = tepe28(d.ag_haritasi(net, q, "cpu"), hed, EM)
            pickle.dump(dict(skor=skor, n=len(hed), adlar=adlar, tohumlar=tohumlar), open(CIKTI / f"skor28_{kosul}.pkl", "wb"))
            print(f"değerlendirildi: {kosul} ({time.time() - t0:.0f} sn)", flush=True)
    print(f"bitti ({time.time() - t0:.0f} sn)", flush=True)


if __name__ == "__main__":
    main()
