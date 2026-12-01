"""Sionna RT verisiyle dedektör karşılaştırması. Ölçütler: OLCUTLER.md. Önce uret.py ile veri üretilmiş olmalı.

Sahne = Sionna'dan gelen yankı (hedef arabalar + durağan çevre) + bu dosyada eklenen gürültü, komşu girişim ve jammer
(jammer->baz kanalı Sionna'dan, dalga biçimi bu dosyadan). Dedektörler isac6g_yz ile aynı koddur.

Çalıştırma (normal Python; OMP_NUM_THREADS=1 ile):
  python -X utf8 deney.py g0        hızlı yapılabilirlik denetimi (az sahne)
  python -X utf8 deney.py 1         tam deney, 1. tohum (2, 3 ayrı)
  python -X utf8 deney.py ozet      tablolar ve ölçütler
"""
import concurrent.futures as cf
import json
import pathlib
import sys
import time

import numpy as np

KLASOR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(KLASOR.parent / "isac6g_yz"))
import guclu_klasik as g  # noqa: E402
import ikinci as k  # noqa: E402
import pilot as p  # noqa: E402

VERI = KLASOR / "cikti" / "veri"
CIKTI = KLASOR / "cikti"
N, M, A = p.N, p.M, p.A
SIGMA2 = 1.3e-11          # gürültü gücü: ortanca hedef tepe SNR'ı ~14 dB olacak biçimde, dedektörlere bakmadan seçildi
KUME_NO = dict(egitim=1, kal=2, test=3)
AILE_NO = {a: i + 1 for i, a in enumerate(p.AILELER)}
KLASIK = g.YONTEM          # tek_*, komsu_*, ikikat_* x {genel, satir_sutun}
AGLAR = ["ag_genel", "ag_satir_sutun", "ust_sinir"]


def yukle(kume, c):
    d = np.load(VERI / f"{kume}_{c:03d}.npz")
    return d["yanki"], [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in d["hedefler"]]


def maske(rng, aile, guc):
    m = np.zeros((N, M))
    if aile == "genis_bant":
        m[:] = 1
    elif aile == "kismi_bant":
        w = int(N * rng.uniform(0.1, 0.4)); b = rng.integers(0, N - w); m[b:b + w] = 1
    elif aile == "darbeli":
        kk = max(1, int(M * rng.uniform(0.1, 0.3))); b = rng.integers(0, M); m[:, (b + np.arange(kk)) % M] = 1
    elif aile == "ton":
        m[rng.choice(N, rng.integers(1, 4), replace=False)] = 1
    return m * guc / m.mean()


def sahne_rd(rng, H, G, aile):
    """Karmaşık menzil-Doppler haritası (N, M, A). H: (A, N, M) yankı; G: (A, N) jammer->baz kanalı ya da None."""
    gur = SIGMA2 * 10 ** (rng.uniform(-3, 3) / 10)
    D = np.transpose(H, (1, 2, 0)).astype(np.complex128) + np.sqrt(gur) * p.cn(rng, N, M, A)
    if rng.random() < 0.3:
        ig = gur * 10 ** (rng.uniform(-10, 3) / 10)
        D += np.sqrt(ig) * p.cn(rng, N, M)[:, :, None] * p.dizi(rng.uniform(-1.2, 1.2))
    if aile is not None:
        Gt = G.T[:, None, :]
        if aile == "menzil_seridi":
            r = rng.uniform(3, N - 4)
            iz = np.exp(-2j * np.pi * np.arange(N) * r / N)[:, None] * np.exp(2j * np.pi * rng.random(M))[None, :]
            D += np.sqrt(gur * 10 ** (rng.uniform(-15, 0) / 10)) * iz[:, :, None] * Gt
        elif aile == "doppler_seridi":
            d = rng.uniform(3, M / 2 - 1) * rng.choice([-1, 1])
            iz = np.exp(2j * np.pi * np.arange(M) * d / M)[None, :] * np.exp(2j * np.pi * rng.random(N))[:, None]
            D += np.sqrt(gur * 10 ** (rng.uniform(-15, 0) / 10)) * iz[:, :, None] * Gt
        else:
            mu = maske(rng, aile, gur * 10 ** (rng.uniform(0, 15) / 10))
            D += np.sqrt(mu)[:, :, None] * p.cn(rng, N, M)[:, :, None] * Gt
    D = D - D.mean(1, keepdims=True)
    return np.fft.ifft(np.fft.fft(D * p.W, axis=1), axis=0) * np.sqrt(N / M)


def isle(is_):
    """Bir 50'lik parça: (q haritaları (n,2,N,M), hedefler, klasik dedektör tepe istatistikleri ya da None)."""
    kume, c, aile, tohum, tekrar, klasik_mi = is_
    H, hed = yukle(kume, c)
    n = len(H)
    jam = None
    if aile is not None:
        if kume == "egitim":
            jam = np.load(VERI / f"jammer_{c % 20:03d}.npz")["kanal"]               # havuz 0-999 (eğitim karışımı)
        else:
            jam = np.load(VERI / f"jammer_{(1000 + 1000 * (AILE_NO[aile] - 1)) // 50 + c:03d}.npz")["kanal"]
    q = np.empty((n, 2, N, M), np.float32)
    istat = [np.empty((n, N, M), np.float32) for _ in KLASIK] if klasik_mi else None
    for i in range(n):
        rng = np.random.default_rng([tohum, KUME_NO[kume], c, AILE_NO.get(aile, 0) if aile != "karisik" else 9, i, tekrar])
        a = aile
        if aile == "karisik":
            a = None if rng.random() < 0.5 else p.AILELER[rng.integers(len(p.AILELER))]
        RD = sahne_rd(rng, H[i], None if a is None else jam[i], a)
        q[i, 0], q[i, 1] = k.onisle(RD)
        if klasik_mi:
            for j, S in enumerate(g.istatistikler(RD)):
                istat[j][i] = S
    tepe = [p.tepeler(S, hed) for S in istat] if klasik_mi else None
    return q, hed, tepe


def topla(parcalar):
    parcalar = list(parcalar)
    q = np.concatenate([x[0] for x in parcalar])
    hed = [h for x in parcalar for h in x[1]]
    tepe = None
    if parcalar[0][2] is not None:
        tepe = [(np.concatenate([x[2][j][0] for x in parcalar]), np.concatenate([x[2][j][1] for x in parcalar]),
                 sum(x[2][j][2] for x in parcalar)) for j in range(len(KLASIK))]
    return q, hed, tepe


def olcut(y, h, n, esik):
    return dict(yt=float((y > esik).sum() / n), pd=float((h > esik).mean()), pd_esit_yt=float((h > p.esik_sec(y, n)).mean()))


def g0():
    """Hızlı denetim: birkaç parçayla klasik dedektörler karıştırmasız sahnede anlamlı yakalama veriyor mu?"""
    with cf.ProcessPoolExecutor(6) as h:
        kal = topla(h.map(isle, [("egitim", c, None, 1, 0, True) for c in range(3)]))
        ev = topla(h.map(isle, [(kume, c, None, 2, 0, True) for kume in ("kal", "test") for c in range(1)]))
    print("kalibrasyon sahne:", len(kal[1]), "| sınama sahne:", len(ev[1]), "| sınama hedef:", sum(len(x) for x in ev[1]))
    for j, ad in enumerate(KLASIK):
        esik = p.esik_sec(kal[2][j][0], kal[2][j][2])
        o = olcut(*ev[2][j][:3], esik)
        print(f"{ad:20s} yakalama {o['pd']:.3f} | eşit y.t. {o['pd_esit_yt']:.3f} | yanlış tespit/harita {o['yt']:.3f}")


def calistir(tohum):
    import torch

    torch.set_num_threads(5)
    p.ag_kur = k.ag_kur
    t0 = time.time()
    with cf.ProcessPoolExecutor(8) as h:
        egitim = topla(h.map(isle, [("egitim", c, None, tohum, t, False) for t in (0, 1) for c in range(60)]))
        karisik = topla(h.map(isle, [("egitim", c, "karisik", tohum, t, False) for t in (0, 1) for c in range(60)]))
        veri = {"kal": topla(h.map(isle, [("kal", c, None, tohum, 0, True) for c in range(20)])),
                "test": topla(h.map(isle, [("test", c, None, tohum, 0, True) for c in range(20)]))}
        for a in p.AILELER:
            veri[a] = topla(h.map(isle, [("test", c, a, tohum, 0, True) for c in range(20)]))
    print(f"veri hazır ({time.time() - t0:.0f} sn) | eğitim sahne {len(egitim[1])}", flush=True)

    aglar = {}
    for ad, (X, hed), sira in [("ag_genel", egitim[:2], 0), ("ag_satir_sutun", egitim[:2], 1), ("ust_sinir", karisik[:2], 1)]:
        for deneme in range(2):
            print("eğitim:", ad, "deneme", deneme, flush=True)
            m, olcek = p.egit(X[:, sira], hed, True, tohum + 30 * deneme, tur=12)
            cikti = p.ag_calistir(m, olcek, veri["kal"][0][:20, sira], True)[0]
            if float(cikti.std()) > 1e-4:          # eğitim çöktüyse (sabit çıktı) farklı başlangıçla yeniden dene
                break
            print("  UYARI: ağ sabit çıktı veriyor, farklı başlangıçla yeniden eğitiliyor", flush=True)
        aglar[ad] = (m, olcek, sira)
    del egitim, karisik

    satir, esik = [], {}
    kosullar = ["kal", "test"] + p.AILELER
    skor = {}
    for kosul in kosullar:
        q, hed, tepe = veri[kosul]
        for j, ad in enumerate(KLASIK):
            skor[(ad, kosul)] = tepe[j]
        for ad, (m, olcek, sira) in aglar.items():
            skor[(ad, kosul)] = p.tepeler(p.ag_calistir(m, olcek, q[:, sira], True)[0], hed)
        print("değerlendirildi:", kosul, flush=True)
    for ad in KLASIK + AGLAR:
        yk, _, nk = skor[(ad, "kal")]
        esik = p.esik_sec(yk, nk)
        for kosul in kosullar[1:]:
            y, hs, n = skor[(ad, kosul)]
            satir.append(dict(tohum=tohum, det=ad, kosul=kosul, **olcut(y, hs, n, esik)))
    json.dump(satir, open(CIKTI / f"deney_{tohum}.json", "w", encoding="utf8"))
    print(f"tohum {tohum} bitti ({time.time() - t0:.0f} sn)", flush=True)


def ozet():
    import pandas as pd

    pd.set_option("display.width", 220)
    t = pd.DataFrame([s for i in [1, 2, 3] for s in json.load(open(CIKTI / f"deney_{i}.json", encoding="utf8"))])
    o = t.groupby(["kosul", "det"])[["yt", "pd", "pd_esit_yt"]].mean()
    sira = ["test"] + p.AILELER
    es, yt = o.pd_esit_yt.unstack().reindex(sira), o.yt.unstack().reindex(sira)
    print("=== Eşit yanlış tespitte hedef yakalama ===\n", es.round(3).to_string())
    print("\n=== Yanlış tespit / harita (normal eşik; hedef 0.1) ===\n", yt.round(3).to_string())
    klasik_iyi, ag_iyi = es[KLASIK].max(axis=1), es[["ag_genel", "ag_satir_sutun"]].max(axis=1)
    print("\n=== Ölçütler ===")
    for ad in ["ag_genel", "ag_satir_sutun"]:
        eslesen = "tek_genel" if ad == "ag_genel" else "tek_satir_sutun"
        print(f"S0 | {ad}: ağ {es.loc['test', ad]:.3f}, CA-CFAR {es.loc['test', eslesen]:.3f} -> geçerli: {bool(es.loc['test', ad] >= es.loc['test', eslesen] - .05)}")
    print(f"G0 | saldırısız en iyi klasik yakalama {klasik_iyi['test']:.3f} (aralık %20-%90)")
    kazanan = []
    for a in p.AILELER:
        kd = es.loc[a, KLASIK].idxmax(); nd = es.loc[a, ["ag_genel", "ag_satir_sutun"]].idxmax()
        fark = es.loc[a, nd] - es.loc[a, kd]
        ok = fark >= .05 and yt.loc[a, nd] <= max(2 * yt.loc[a, kd], .2)
        print(f"K1 | {a:15s}: ağ ({nd}) {es.loc[a, nd]:.3f} - klasik ({kd}) {es.loc[a, kd]:.3f} = {100 * fark:+.1f} puan | yanlış tespit {yt.loc[a, nd]:.2f} / {yt.loc[a, kd]:.2f} -> {ok}")
        if ok:
            kazanan.append(a)
    print("K1 sonucu:", kazanan or "YOK", "->", "öğrenme katkı veriyor" if len(kazanan) >= 2 else "katkı yok")


if __name__ == "__main__":
    {"g0": g0, "ozet": ozet}.get(sys.argv[1], lambda: calistir(int(sys.argv[1])))()
