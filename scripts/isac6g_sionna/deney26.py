"""Deney 26 (OLCUTLER26.md) parça P: darbeli karıştırıcı yapısı taraması. Ağ, ayarlı dedektörler ve klasikler DONMUŞ (deney 24 ile aynı).

Normal Python, OMP_NUM_THREADS=1 ile:  python -X utf8 deney26.py      (veri24 test sahnelerinin ilk 6 parçası = 300 sahne / koşul)
Eşik sahneleri (kal, karıştırıcısız) deney 24'ten yeniden kullanılır (cikti/d24/skor_kal.pkl): aynı hat, aynı donmuş ağlar/ayarlar.
DUMAN=1 : eski veri3'te 1 parça, yalnız hata arama (sayılar kullanılmaz).
Çıktı: cikti/d26/skor_<koşul>.pkl (karar26.py okur)
"""
import concurrent.futures as cf
import hashlib
import importlib.util
import json
import os
import pathlib
import pickle
import sys
import time

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent
_tanim = importlib.util.spec_from_file_location("deney3_sionna", KOK / "deney3.py")
d3 = importlib.util.module_from_spec(_tanim)
sys.modules["deney3_sionna"] = d3
_tanim.loader.exec_module(d3)
d, d1, p, k, g = d3.d, d3.d1, d3.p, d3.k, d3.g
import adaptif2 as a2  # noqa: E402

DUMAN = bool(os.environ.get("DUMAN"))
BANT, A = "f28", 16
TOHUM_RT = 26
PARCA_SAYISI = 1 if DUMAN else 6
AILE = ["darbeli_eski", "blok_0.10", "blok_0.20", "blok_0.30", "kapi_0.10", "kapi_0.20", "kapi_0.25", "kapi_0.30", "kapi_0.50"]
if DUMAN:
    AILE = ["darbeli_eski", "kapi_0.25"]
KOSUL_NO = {a: 100 + i for i, a in enumerate(AILE)}
KLASIK6 = list(g.YONTEM)
AYLAR = ["ay_amf", "ay_kelly", "ay_ace", "ay_mah"]
CIKTI = KOK / "cikti" / ("d26_duman" if DUMAN else "d26")
TMP = CIKTI / "deney_tmp"
VERI = "veri3" if DUMAN else "veri24"


def yol(ad_, c):
    return KOK / "cikti" / VERI / BANT / f"{ad_}_{c:03d}.npz"


def secilen_ayar():
    s = json.load(open(KOK / "cikti" / "d22" / "ayar_son.json", encoding="utf8"))["secilen"]      # donmuş ayarlar
    return [s[a.split("_")[1]] for a in AYLAR]


def maske26(rng, tur, duty, guc, N, M):
    """Karıştırıcı gücünün (N, M) ızgarasındaki dağılımı; ızgara ortalaması `guc`'a eşitlenir (deney 2 ile aynı tanım)."""
    m = np.zeros((N, M))
    if tur == "blok":                                   # tek, bitişik sembol bloğu (eski 'darbeli' ile aynı yapı, sabit görev oranı)
        kk = max(1, int(round(M * duty)))
        b = rng.integers(0, M)
        m[:, (b + np.arange(kk)) % M] = 1
    else:                                               # periyodik kapı (deney 17 darbe_25/darbe_50 ile aynı yapı): periyot U(6,10) sembol
        P = rng.uniform(6, 10)
        ph = rng.uniform(0, P)
        acik = (((np.arange(M) + ph) / P) % 1.0) < duty
        if not acik.any():
            acik[rng.integers(0, M)] = True
        m[:, acik] = 1
    return m * guc / m.mean()


def sahne_rd26(rng, H, G, kosul, A, sigma2, notch_dd=None, notch_yaricap=2):
    """deney2.sahne_rd ile aynı akış (gürültü, komşu girişim, jammer->baz kanalı, ortalama çıkarma, pencere, 2B FFT).
    kosul: None | 'darbeli_eski' | 'blok_<görev>' | 'kapi_<görev>' | 'doppler_seridi'. notch_dd: verilirse RD'de o Doppler hücresi +-yarıçap gürültü düzeyinde rastgele değerlerle değiştirilir. Döner (RD, meta)."""
    N, M = p.N, p.M
    gur = sigma2 * 10 ** (rng.uniform(-3, 3) / 10)
    D = np.transpose(H, (1, 2, 0)).astype(np.complex128) + np.sqrt(gur) * p.cn(rng, N, M, A)
    if rng.random() < 0.3:
        ig = gur * 10 ** (rng.uniform(-10, 3) / 10)
        D += np.sqrt(ig) * p.cn(rng, N, M)[:, :, None] * d.dizi(A, rng.uniform(-1.2, 1.2))
    meta = {}
    if kosul is not None:
        Gt = G.T[:, None, :]
        if kosul == "doppler_seridi":
            dd = rng.uniform(3, M / 2 - 1) * rng.choice([-1, 1])
            iz = np.exp(2j * np.pi * np.arange(M) * dd / M)[None, :] * np.exp(2j * np.pi * rng.random(N))[:, None]
            D += np.sqrt(gur * 10 ** (rng.uniform(-15, 0) / 10)) * iz[:, :, None] * Gt
            meta["dd"] = float(dd)
        elif kosul == "darbeli_eski":
            mu = d1.maske(rng, "darbeli", gur * 10 ** (rng.uniform(0, 15) / 10))
            D += np.sqrt(mu)[:, :, None] * p.cn(rng, N, M)[:, :, None] * Gt
        else:
            tur, duty = kosul.split("_")
            mu = maske26(rng, tur, float(duty), gur * 10 ** (rng.uniform(0, 15) / 10), N, M)
            D += np.sqrt(mu)[:, :, None] * p.cn(rng, N, M)[:, :, None] * Gt
    D = D - D.mean(1, keepdims=True)
    RD = np.fft.ifft(np.fft.fft(D * p.W, axis=1), axis=0) * np.sqrt(N / M)
    if notch_dd is not None:
        # oyuk: şerit hücresi +-yarıçap, şeritten uzak sütunların gürültü düzeyinde (ortanca/ln2) rastgele karmaşık gürültüyle doldurulur
        # (sıfırla doldurmak ağda kendi başına çok yanlış alarm üretti; smoke koşusunda görüldü)
        b0 = int(round(notch_dd))
        oyuk = (b0 + np.arange(-notch_yaricap, notch_yaricap + 1)) % M
        uzak = np.array([j for j in range(M) if min((j - b0) % M, (b0 - j) % M) > notch_yaricap + 2])
        guc = np.median(np.abs(RD[:, uzak, :]) ** 2) / np.log(2)
        RD[:, oyuk, :] = np.sqrt(guc / 2) * (rng.standard_normal((N, len(oyuk), RD.shape[2])) + 1j * rng.standard_normal((N, len(oyuk), RD.shape[2])))
    return RD, meta


def isle26(is_):
    sigma2, kume, c, kosul, ayarlar = is_
    ad = TMP / f"{kume}_{kosul}_{c}_{hashlib.md5(json.dumps(ayarlar, sort_keys=True).encode()).hexdigest()[:8]}.pkl"
    if ad.exists():
        return pickle.load(open(ad, "rb"))
    import torch

    torch.set_num_threads(1)
    p.A = g.A = A
    z = np.load(yol(kume, c))
    H = z["yanki"][:, :A]
    hed = [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in z["hedefler"]]
    n = len(H)
    sira = d1.AILE_NO["darbeli"] - 1                   # aynı jammer->baz kanal dosyaları (deney 24 'darbeli' koşulunun kanalları)
    jam = np.load(KOK / "cikti" / VERI / BANT / f"jammer_{(1000 + 1000 * sira) // 50 + c:03d}.npz")["kanal"][:, :A]
    jam = jam / np.sqrt((np.abs(jam) ** 2).mean((1, 2), keepdims=True))
    q = np.empty((n, p.N, p.M), np.float32)
    adlar = KLASIK6 + AYLAR
    istat = [np.empty((n, p.N, p.M), np.float32) for _ in adlar]
    gr = {}
    for j, a in enumerate(ayarlar):
        gr.setdefault((a["on"], a["pencere"], a["koruma"], a["aci"]), []).append((j, a))
    for i in range(n):
        rng = np.random.default_rng([TOHUM_RT, d1.KUME_NO[kume], c, KOSUL_NO.get(kosul, 0), i])
        RD, _ = sahne_rd26(rng, H[i], jam[i], None if kosul == "test" else kosul, A, sigma2)
        q[i] = k.onisle(RD)[0]
        S = list(g.istatistikler(RD))
        ay = [None] * len(ayarlar)
        for (on, pe, ko, aci), liste in gr.items():
            hm = a2.haritalar(RD, on, pe, ko, sorted({a["yukleme"] for _, a in liste}), aci,
                              sorted({a["topla"] for _, a in liste if a["topla"]}) or ["max"], sorted({a["son"] for _, a in liste}),
                              sorted({a["dedektor"] for _, a in liste}))
            for j, a in liste:
                ay[j] = hm[(a["dedektor"], a["yukleme"], a["topla"], a["son"])]
        for j, m in enumerate(S + ay):
            istat[j][i] = m
    sonuc = (q, hed, [d3.sahne_basi(S, hed) for S in istat])
    TMP.mkdir(parents=True, exist_ok=True)
    pickle.dump(sonuc, open(ad, "wb"))
    return sonuc


def main():
    import torch

    torch.set_num_threads(3)
    t0 = time.time()
    tohumlar = list(range(1, 9)) if not DUMAN else [1, 2, 3]
    ayarlar = secilen_ayar() if not DUMAN else [dict(dedektor="mah", on="ham", pencere=9, koruma=5, yukleme=1e-2, aci=32, topla=None, son="k3"),
                                                  dict(dedektor="amf", on="genel", pencere=9, koruma=5, yukleme=1e-2, aci=16, topla="max", son="yok"),
                                                  dict(dedektor="kelly", on="ham", pencere=9, koruma=5, yukleme=1e-2, aci=32, topla="ort", son="k3c"),
                                                  dict(dedektor="ace", on="satir_sutun", pencere=9, koruma=5, yukleme=1e-1, aci=32, topla="max", son="yok")]
    adlar = KLASIK6 + AYLAR
    sigma2 = d.gurultu_gucu(BANT)
    aglar = {}
    for t in tohumlar:
        m = k.ag_kur()
        m.load_state_dict(torch.load(d.CIKTI / f"{BANT}_{A}_{t}_ag_genel.pt", map_location="cpu", weights_only=True))
        m.eval()
        aglar[("ag_genel", t)] = m
    print(f"temel26 | {len(aglar)} ağ | havuz {len(adlar)} | gürültü gücü {sigma2:.3e} | koşullar {AILE}", flush=True)
    CIKTI.mkdir(parents=True, exist_ok=True)
    with cf.ProcessPoolExecutor(3) as h:
        for kosul in AILE:
            parca = list(h.map(isle26, [(sigma2, "test", c, kosul, ayarlar) for c in range(PARCA_SAYISI)]))
            q = np.concatenate([x[0] for x in parca])
            hed = sum((x[1] for x in parca), [])
            skor = {(det, 0): sum((x[2][j] for x in parca), []) for j, det in enumerate(adlar)}
            for anahtar, m in aglar.items():
                skor[anahtar] = d3.sahne_basi(d.ag_haritasi(m, q, "cpu"), hed)
            pickle.dump(dict(skor=skor, n=len(hed), adlar=adlar, tohumlar=tohumlar), open(CIKTI / f"skor_{kosul}.pkl", "wb"))
            print(f"değerlendirildi: {kosul} ({time.time() - t0:.0f} sn)", flush=True)
    print(f"bitti ({time.time() - t0:.0f} sn)", flush=True)


if __name__ == "__main__":
    main()
