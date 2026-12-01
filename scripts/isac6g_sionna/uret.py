"""Sionna RT ile sahne üretici: baz istasyonunun kendi yankısı (hedef arabalar + durağan çevre) ve jammer->baz kanalı.

Sionna RT kurulu ayrı bir ortamın Python'uyla çalıştırılır:  <sionna-ortami>\\Scripts\\python.exe -X utf8 uret.py [dene]
Çıktı (cikti/veri/): her 50 sahnelik parça için npz: yanki (50, A, N, M) karmaşık, hedefler (r, d hücreleri), jammer kanalı.
Kaldığı yerden devam eder. Yalnız FİZİKSEL kanal üretilir; gürültü, jammer dalga biçimi ve dedektörler deney.py'dedir.
"""
import json
import pathlib
import sys
import time

import mitsuba as mi
import numpy as np
import sionna.rt as rt

N, DF, M, A, FC = 256, 120e3, 64, 4, 28e9
TS = 8 * 1.07 / DF            # algılama sembolleri 8 sembolde bir (hız çözünürlüğü için)
C = 3e8
LAM = C / FC
BS = np.array([-60.0, 0.0, 10.0])
CIKTI = pathlib.Path(__file__).resolve().parent / "cikti" / "veri"
FREKANS = ((np.arange(N) - N / 2) * DF).astype(np.float32)
PARCA = 50
KUMELER = dict(egitim=3000, kal=1000, test=1000)   # yankı geometrisi sayısı
SALDIRI = dict(adet=7000, aile=6)                   # jammer kanalı çekimi: 0-999 eğitim karışımı, 1000+f*1000... test aileleri


def sahne_kur():
    s = rt.load_scene(rt.scene.simple_street_canyon_with_cars, merge_shapes=False)
    s.frequency = FC
    s.bandwidth = N * DF
    for m in s.radio_materials.values():
        m.scattering_coefficient = 0.3
    s.tx_array = rt.PlanarArray(num_rows=1, num_cols=1, pattern="tr38901", polarization="V")
    s.rx_array = rt.PlanarArray(num_rows=1, num_cols=A, vertical_spacing=0.5, horizontal_spacing=0.5,
                                pattern="tr38901", polarization="V")
    s.add(rt.Transmitter("tx", position=BS.tolist(), look_at=[0.0, 0.0, 1.0]))
    s.add(rt.Receiver("rx", position=[float(BS[0]), float(BS[1] + 0.3), float(BS[2])], look_at=[0.0, 0.3, 1.0]))
    arabalar = [a for a in s.objects if a.startswith("car")]
    return s, arabalar


def arabalari_yerlestir(s, arabalar, rng):
    """Her araba rastgele şeritte; 0-3 tanesi hareketli (hedef). Hedef bilgisi (r, d hücreleri) döndürülür."""
    k = int(rng.integers(0, 4))
    sira = rng.permutation(len(arabalar))
    konum = []
    for ad in arabalar:
        for _ in range(100):
            x = rng.uniform(-40, 95)
            y = rng.choice([5.6, -4.9]) + rng.uniform(-0.5, 0.5)
            if all(abs(x - px) > 6 or abs(y - py) > 3 for px, py in konum):
                break
        konum.append((x, y))
    hedefler = []
    for j, i in enumerate(sira):
        ad = arabalar[i]
        x, y = konum[i]
        o = s.get(ad)
        o.position = mi.Point3f(float(x), float(y), 0.8)
        hareketli = j < k
        v = rng.choice([-1, 1]) * rng.uniform(5, 18) if hareketli else 0.0
        o.velocity = mi.Vector3f(float(v), 0.0, 0.0)
        if hareketli:
            p = np.array([x, y, 0.8]) - BS
            R = float(np.linalg.norm(p))
            vr_uzak = v * p[0] / R                      # BS'den uzaklaşan hız
            fd = -2 * vr_uzak / LAM                     # Sionna işareti: uzaklaşan -> negatif Doppler
            hedefler.append([int(round(2 * R / C * N * DF)) % N, int(round(fd * M * TS)) % M, R, vr_uzak])
    return hedefler


def yanki(s, coz, tohum):
    paths = coz(s, max_depth=3, samples_per_src=500_000, los=False, specular_reflection=True, diffuse_reflection=True,
                refraction=False, synthetic_array=True, seed=tohum)
    a, tau = paths.cir(normalize_delays=False, out_type="numpy")
    a, tau, fd = a[0, :, 0, 0, :, 0], np.array(tau)[0, 0], np.array(paths.doppler)[0, 0]
    ok = tau > 0
    a, tau, fd = a[:, ok], tau[ok], fd[ok]
    E = np.exp(-2j * np.pi * np.outer(FREKANS, tau)).astype(np.complex64)
    D = np.exp(2j * np.pi * np.outer(np.arange(M) * TS, fd)).astype(np.complex64)
    return np.stack([(E * a[i]) @ D.T for i in range(A)]).astype(np.complex64), int(ok.sum())


def jammer_kanali(s, coz, rng, tohum):
    """Rastgele bir yerden baz istasyonu dizisine kanal: (A, N) karmaşık, ortalama güç 1'e normalleştirilmiş."""
    konum = [rng.uniform(-95, 100), rng.uniform(-6, 6), rng.uniform(1.5, 8.0)]
    tx = s.get("tx")
    eski = tx.position
    tx.position = mi.Point3f(*[float(q) for q in konum])
    paths = coz(s, max_depth=3, samples_per_src=100_000, los=True, specular_reflection=True, diffuse_reflection=False,
                refraction=False, synthetic_array=True, seed=tohum)
    tx.position = eski
    a, tau = paths.cir(normalize_delays=False, out_type="numpy")
    a, tau = a[0, :, 0, 0, :, 0], np.array(tau)[0, 0]
    ok = tau > 0
    if not ok.any():
        return None, konum
    a, tau = a[:, ok], tau[ok]
    G = np.stack([(np.exp(-2j * np.pi * np.outer(FREKANS, tau)) * a[i]).sum(1) for i in range(A)]).astype(np.complex64)
    return (G / np.sqrt((np.abs(G) ** 2).mean())).astype(np.complex64), konum


def calistir(dene=False):
    CIKTI.mkdir(parents=True, exist_ok=True)
    s, arabalar = sahne_kur()
    coz = rt.PathSolver()
    isler = [(ad, n) for ad, n in KUMELER.items()]
    t0 = time.time()
    for kume, n in isler:
        for p0 in range(0, n, PARCA):
            dosya = CIKTI / f"{kume}_{p0 // PARCA:03d}.npz"
            if dosya.exists():
                continue
            if dene and p0 > 0:
                break
            rng = np.random.default_rng(sum(map(ord, kume)) * 1000 + p0)
            H, hed, yol = [], [], []
            for i in range(min(PARCA, n - p0)):
                h = arabalari_yerlestir(s, arabalar, rng)
                X, ny = yanki(s, coz, p0 + i)
                H.append(X)
                hed.append(json.dumps(h))
                yol.append(ny)
            np.savez(dosya, yanki=np.stack(H), hedefler=np.array(hed), yol=np.array(yol))
            print(f"{kume} {p0 + PARCA}/{n} | {time.time() - t0:.0f} sn | ortalama yol {np.mean(yol):.0f}", flush=True)
            if dene:
                break
    # jammer kanalları
    for p0 in range(0, SALDIRI["adet"], PARCA):
        dosya = CIKTI / f"jammer_{p0 // PARCA:03d}.npz"
        if dosya.exists() or (dene and p0 > 0):
            continue
        rng = np.random.default_rng(777000 + p0)
        G, K = [], []
        i = 0
        while len(G) < min(PARCA, SALDIRI["adet"] - p0):
            g, k = jammer_kanali(s, coz, rng, p0 * 7 + i)
            i += 1
            if g is not None:
                G.append(g)
                K.append(k)
        np.savez(dosya, kanal=np.stack(G), konum=np.array(K))
        print(f"jammer {p0 + PARCA}/{SALDIRI['adet']} | {time.time() - t0:.0f} sn", flush=True)
        if dene:
            break


if __name__ == "__main__":
    calistir(dene=len(sys.argv) > 1 and sys.argv[1] == "dene")
