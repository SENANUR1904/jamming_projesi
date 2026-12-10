"""Tek baz istasyonlu kampüs verisi (ölçütler: OLCUTLER7.md), 28 GHz, 16 anten.

Sahne kodu docs/taslak/dergi/kampus_tek.py'dedir (yalnız yerel; kampüs modeli depoda değildir).
Sionna RT kurulu ortamın Python'uyla:  python -X utf8 uret7.py            (R1-R5 sırayla; kaldığı yerden devam eder)
DUMAN=1 : yalnız R1'den birer parça.
Çıktı: cikti/veri7/<yol>/f28/ (egitim_000 = gürültü ayarı, jammer, kal, test) ve cikti/veri7/<yol>.bitti
"""
import json
import os
import pathlib
import sys
import time

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(KOK.parents[1] / "docs" / "taslak" / "dergi"))
import uret4 as u4  # noqa: E402
from uret4 import ks, u, u2  # noqa: E402
import kampus_tek as kt  # noqa: E402

DUMAN = bool(os.environ.get("DUMAN"))
YOLLAR = ["R1"] if DUMAN else kt.YOLLAR
ADET = dict(egitim=50, kal=1000, test=1000)
AILE_NO = dict(genis_bant=1, kismi_bant=2, ton=4)          # pilot.AILELER sırasındaki numaralar
YENI = 20261207
ISIN = 16_000_000
VERI = "veri7_duman" if DUMAN else "veri7"


def yanki(s, coz, tohum):
    """uret2.yanki ile aynı; yalnız hareketli (Doppler != 0) yollar. Durağan yollar ortalama çıkarmada silinir."""
    paths = coz(s, max_depth=3, samples_per_src=ISIN, los=False, specular_reflection=True, diffuse_reflection=True,
                refraction=False, synthetic_array=True, seed=tohum)
    a, tau = paths.cir(normalize_delays=False, out_type="numpy")
    a, tau, fd = a[0, :, 0, 0, :, 0], np.array(tau)[0, 0], np.array(paths.doppler)[0, 0]
    ok = (tau > 0) & (np.abs(fd) > 1e-3)
    cikti = np.zeros((u.A, u.N, u.M), np.complex64)
    if ok.any():
        a, tau, fd = a[:, ok].astype(np.complex64), tau[ok], fd[ok]
        E = np.exp(-2j * np.pi * np.outer(u.FREKANS, tau)).astype(np.complex64)
        D = np.exp(2j * np.pi * np.outer(np.arange(u.M) * u.TS, fd)).astype(np.complex64).T
        for i in range(0, u.A, 4):
            sol = (a[i:i + 4, None, :] * E[None]).reshape(-1, E.shape[1])
            cikti[i:i + 4] = (sol @ D).reshape(-1, u.N, u.M)
    return cikti, int(ok.sum())


def sahneler(yol_no, ad, k, s, arabalar, coz, cikti, sira, kume, n, t0):
    for p0 in range(0, u.PARCA if DUMAN else n, u.PARCA):
        dosya = cikti / f"{kume}_{p0 // u.PARCA:03d}.npz"
        if dosya.exists():
            continue
        rng = np.random.default_rng([YENI, yol_no, sira, p0])
        H, hed, say = [], [], []
        for i in range(u.PARCA):
            h = ks.arabalari_yerlestir(k, s, arabalar, rng)
            Y, adet = yanki(s, coz, yol_no * 1_000_000 + 100_000 * (sira + 1) + p0 + i)
            H.append(Y)
            say.append(adet)
            hed.append(json.dumps(h))
        gecici = dosya.with_name("_" + dosya.name)
        np.savez(gecici, yanki=np.stack(H), hedefler=np.array(hed), yol_sayisi=np.array(say))
        gecici.rename(dosya)
        print(f"{ad} {kume} {p0 + u.PARCA}/{n} | {time.time() - t0:.0f} sn", flush=True)


def uret(yol_no, ad, yalniz_egitim):
    """yalniz_egitim: gürültü ayarı sahneleri (değerlendirme için bütün yollarınki önceden gerekir)."""
    k = kt.tek_kampus(ad)
    s, arabalar = ks.sahne_kur(k)
    coz = ks.rt.PathSolver()
    cikti = KOK / "cikti" / VERI / ad / "f28"
    cikti.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    if yalniz_egitim:
        sahneler(yol_no, ad, k, s, arabalar, coz, cikti, 0, "egitim", ADET["egitim"], t0)
        return
    red = 0
    for no in AILE_NO.values():
        for c in range(1 if DUMAN else 20):
            p0 = 1000 + 1000 * (no - 1) + c * u.PARCA
            dosya = cikti / f"jammer_{p0 // u.PARCA:03d}.npz"
            if dosya.exists():
                continue
            rng = np.random.default_rng([YENI, yol_no, 9, p0])
            G, K, i = [], [], 0
            while len(G) < u.PARCA:
                g, konum = u4.jammer_kanali(k, s, coz, rng, yol_no * 1_000_000 + p0 * 7 + i)
                i += 1
                assert i < 60 * u.PARCA, "karıştırıcıdan yol bulunamıyor"
                if g is not None:
                    G.append(g)
                    K.append(konum)
            red += i - u.PARCA
            np.savez(dosya, kanal=np.stack(G), konum=np.array(K))
    print(f"{ad} jammer bitti | yolu olmadığı için yeniden çekilen {red} | {time.time() - t0:.0f} sn", flush=True)
    for sira, (kume, n) in enumerate(ADET.items()):
        if kume != "egitim":
            sahneler(yol_no, ad, k, s, arabalar, coz, cikti, sira, kume, n, t0)
    (KOK / "cikti" / VERI / f"{ad}.bitti").write_text("tamam")
    print(f"{ad} bitti | {time.time() - t0:.0f} sn", flush=True)


if __name__ == "__main__":
    import subprocess

    if len(sys.argv) > 2:                                  # alt süreç: yol adı ve "egitim" / "hepsi"
        u2.ayarla("f28")
        uret(kt.YOLLAR.index(sys.argv[1]) + 1, sys.argv[1], sys.argv[2] == "egitim")
    else:                                                  # her yol ayrı süreçte (sahne dosyaları karışmasın)
        for asama in ("egitim", "hepsi"):
            for ad in YOLLAR:
                if asama == "egitim" or not (KOK / "cikti" / VERI / f"{ad}.bitti").exists():
                    subprocess.run([sys.executable, "-X", "utf8", __file__, ad, asama], check=True)
