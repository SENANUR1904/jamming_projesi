"""Ortam genellemesi verisi (OLCUTLER16.md): uret9.py (Munich) ile AYNI üretici; yalnız sahne ve koridor (orijin, yönelim) değişir.

Sabit tutulanlar (uret9.py'den aynen): 28 GHz, 16 anten, 120 kHz x 256 alt taşıyıcı, 64 sembol, yankı fiziği (derinlik 3, 200 000 ışın, saçılma 0,3 her yüzeyde),
8 araba (aynı mesh), şeritler y = +5,6 / -4,9 (+-0,5), x in [-40, 95], 0-3 hareketli (5-18 m/s), baz istasyonu yerel (-60, 0, 10), karıştırıcı
x in [-95, 100], |y| <= 6, z in [1,5; 8] (yol bulunamazsa yeniden çekilir), jammer kanal ve sahne sayıları (50 ayar, 1000 kal, 1000 test, jammer 3 x 20 parça).
Değişenler: sahne dosyası (hazır Sionna sahnesi ya da cikti/d16/sahne/*.xml) ve koridorun küresel yeri/yönelimi (ORTAMLAR).
Sionna RT kurulu ortamın Python'uyla:  python -X utf8 uret16.py ENV     (kaldığı yerden devam eder; DUMAN=1: yalnız birer parça)
Çıktı: cikti/veri16/ENV/f28/ ve cikti/veri16/ENV.bitti
"""
import json
import os
import pathlib
import sys
import time

import mitsuba as mi
import numpy as np
import sionna.rt as rt

import uret as u
import uret2 as u2
import uret9 as u9

KOK = pathlib.Path(__file__).resolve().parent
ADET = dict(egitim=50, kal=1000, test=1000)
ADET_EK = int(os.environ.get("EKGET", 0))          # ince ayar için ek 'ince' sahne sayısı (varsa)
YENI = 20261216
DUMAN = bool(os.environ.get("DUMAN"))
ORTAMLAR = json.load(open(KOK / "cikti" / "d16" / "ortamlar.json", encoding="utf8"))     # {ENV: {sahne, orijin, yon_derece, ...}}


def kur(env):
    o = ORTAMLAR[env]
    u9.ORIJIN = np.array(o["orijin"], float)
    u9.YON = np.deg2rad(o["yon_derece"])
    u9.E1, u9.E2 = np.array([np.cos(u9.YON), np.sin(u9.YON)]), np.array([-np.sin(u9.YON), np.cos(u9.YON)])
    if o["sahne"].endswith(".xml"):
        yol = str(KOK / "cikti" / "d16" / "sahne" / o["sahne"])
        orijinal = rt.load_scene
        rt.load_scene = lambda *a, **k: orijinal(yol, **k)           # u9.sahne_kur 'rt.scene.munich' yerine bu sahneyi yükler
    else:
        orijinal = rt.load_scene
        rt.load_scene = lambda *a, **k: orijinal(getattr(rt.scene, o["sahne"]), **k)


def main(env):
    kur(env)
    cikti = KOK / "cikti" / ("veri16_duman" if DUMAN else "veri16") / env / "f28"
    cikti.mkdir(parents=True, exist_ok=True)
    u2.ayarla("f28")
    s, arabalar, bs = u9.sahne_kur()
    coz = rt.PathSolver()
    t0 = time.time()
    adet = dict(ADET)
    if ADET_EK:
        adet["ince"] = ADET_EK
    for sira, (kume, n) in enumerate(adet.items()):
        for p0 in range(0, u.PARCA if DUMAN else n, u.PARCA):
            dosya = cikti / f"{kume}_{p0 // u.PARCA:03d}.npz"
            if dosya.exists():
                continue
            rng = np.random.default_rng([YENI, sira, p0])
            H, hed, say = [], [], []
            for i in range(u.PARCA):
                h = u9.arabalari_yerlestir(s, arabalar, rng, bs)
                Y, ad = u9.yanki(s, coz, 100_000 * (sira + 1) + p0 + i)
                H.append(Y)
                say.append(ad)
                hed.append(json.dumps(h))
            gecici = dosya.with_name("_" + dosya.name)
            np.savez(gecici, yanki=np.stack(H), hedefler=np.array(hed), yol_sayisi=np.array(say))
            gecici.rename(dosya)
            print(f"{env} {kume} {p0 + u.PARCA}/{n} | {time.time() - t0:.0f} sn | ortalama hareketli yol {np.mean(say):.0f}", flush=True)
    red = 0
    for no in u9.AILE_NO.values():
        for c in range(1 if DUMAN else 20):
            p0 = 1000 + 1000 * (no - 1) + c * u.PARCA
            dosya = cikti / f"jammer_{p0 // u.PARCA:03d}.npz"
            if dosya.exists():
                continue
            rng = np.random.default_rng([YENI, 9, p0])
            G, K, i = [], [], 0
            while len(G) < u.PARCA:
                g, konum = u9.jammer_kanali(s, coz, rng, p0 * 7 + i, bs)
                i += 1
                assert i < 60 * u.PARCA, "karıştırıcıdan yol bulunamıyor"
                if g is not None:
                    G.append(g)
                    K.append(konum)
            red += i - u.PARCA
            np.savez(dosya, kanal=np.stack(G), konum=np.array(K))
    # ince ayar için karıştırıcı havuzu (eğitim karışımı: egit8/egit12 ile aynı yapı, 'egitim' jammer_000-019 = ilk 1000 kanal)
    for c in range(0 if not os.environ.get("FT") else (1 if DUMAN else 20)):
        p0 = c * u.PARCA
        dosya = cikti / f"jammer_{p0 // u.PARCA:03d}.npz"
        if dosya.exists():
            continue
        rng = np.random.default_rng([YENI, 9, p0])
        G, K, i = [], [], 0
        while len(G) < u.PARCA:
            g, konum = u9.jammer_kanali(s, coz, rng, p0 * 7 + i, bs)
            i += 1
            assert i < 60 * u.PARCA, "karıştırıcıdan yol bulunamıyor"
            if g is not None:
                G.append(g)
                K.append(konum)
        np.savez(dosya, kanal=np.stack(G), konum=np.array(K))
    print(f"jammer bitti | yolu olmadığı için yeniden çekilen {red} | {time.time() - t0:.0f} sn", flush=True)
    if not DUMAN:
        (cikti.parent.parent / f"{env}.bitti").write_text("tamam")
    print(f"bitti | {time.time() - t0:.0f} sn", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
