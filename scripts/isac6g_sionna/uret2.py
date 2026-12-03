"""16 antenli sahne üretimi, iki bant: f28 (28 GHz) ve f7 (7,8 GHz, 6G için konuşulan üst orta bant).

4 ve 8 antenli sonuçlar bu verinin ilk 4 / 8 elemanı alınarak elde edilir. Sahne, araba yerleşimi ve tohumlar uret.py ile
aynıdır; iki bantta aynı geometriler kullanılır (eşli karşılaştırma). Kaldığı yerden devam eder.

Sionna RT kurulu ortamın Python'uyla:  python -X utf8 uret2.py f28 [dene]     /    python -X utf8 uret2.py f7
"""
import json
import pathlib
import sys
import time

import numpy as np

import uret as u

BANTLAR = dict(f28=dict(fc=28e9, sembol_arasi=8), f7=dict(fc=7.8e9, sembol_arasi=29))  # hız çözünürlüğü ~1,2 m/s
YOL_ORNEGI = 200_000


def ayarla(bant):
    b = BANTLAR[bant]
    u.A, u.FC, u.LAM = 16, b["fc"], u.C / b["fc"]
    u.TS = b["sembol_arasi"] * 1.07 / u.DF
    u.CIKTI = pathlib.Path(__file__).resolve().parent / "cikti" / "veri2" / bant


def yanki(s, coz, tohum):
    paths = coz(s, max_depth=3, samples_per_src=YOL_ORNEGI, los=False, specular_reflection=True, diffuse_reflection=True,
                refraction=False, synthetic_array=True, seed=tohum)
    a, tau = paths.cir(normalize_delays=False, out_type="numpy")
    a, tau, fd = a[0, :, 0, 0, :, 0], np.array(tau)[0, 0], np.array(paths.doppler)[0, 0]
    ok = tau > 0
    a, tau, fd = a[:, ok].astype(np.complex64), tau[ok], fd[ok]
    E = np.exp(-2j * np.pi * np.outer(u.FREKANS, tau)).astype(np.complex64)                 # (N, yol)
    D = np.exp(2j * np.pi * np.outer(np.arange(u.M) * u.TS, fd)).astype(np.complex64).T     # (yol, M)
    cikti = np.empty((u.A, u.N, u.M), np.complex64)
    for i in range(0, u.A, 4):                                                              # bellek için 4'erli
        sol = (a[i:i + 4, None, :] * E[None]).reshape(-1, E.shape[1])
        cikti[i:i + 4] = (sol @ D).reshape(-1, u.N, u.M)
    return cikti, int(ok.sum())


def calistir(bant, dene):
    ayarla(bant)
    u.CIKTI.mkdir(parents=True, exist_ok=True)
    s, arabalar = u.sahne_kur()
    coz = u.rt.PathSolver()
    t0 = time.time()
    for kume, n in u.KUMELER.items():
        for p0 in range(0, n, u.PARCA):
            dosya = u.CIKTI / f"{kume}_{p0 // u.PARCA:03d}.npz"
            if dosya.exists() or (dene and p0 > 0):
                continue
            rng = np.random.default_rng(sum(map(ord, kume)) * 1000 + p0)
            H, hed = [], []
            for i in range(min(u.PARCA, n - p0)):
                h = u.arabalari_yerlestir(s, arabalar, rng)
                H.append(yanki(s, coz, p0 + i)[0])
                hed.append(json.dumps(h))
            np.savez(dosya, yanki=np.stack(H), hedefler=np.array(hed))
            print(f"{bant} {kume} {p0 + u.PARCA}/{n} | {time.time() - t0:.0f} sn", flush=True)
            if dene:
                return
    for p0 in range(0, u.SALDIRI["adet"], u.PARCA):
        dosya = u.CIKTI / f"jammer_{p0 // u.PARCA:03d}.npz"
        if dosya.exists():
            continue
        rng = np.random.default_rng(777000 + p0)
        G, K, i = [], [], 0
        while len(G) < u.PARCA:
            g, k = u.jammer_kanali(s, coz, rng, p0 * 7 + i)
            i += 1
            if g is not None:
                G.append(g)
                K.append(k)
        np.savez(dosya, kanal=np.stack(G), konum=np.array(K))
        if p0 % 1000 == 0:
            print(f"{bant} jammer {p0}/{u.SALDIRI['adet']} | {time.time() - t0:.0f} sn", flush=True)


if __name__ == "__main__":
    calistir(sys.argv[1], len(sys.argv) > 2 and sys.argv[2] == "dene")
