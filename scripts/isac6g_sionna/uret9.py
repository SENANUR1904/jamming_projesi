"""Yoğun kentsel sahne (Munich) verisi (ölçütler: OLCUTLER9.md), 28 GHz, 16 anten. Cadde sahnesiyle aynı göreli yerleşim.

Sionna RT kurulu ortamın Python'uyla:  python -X utf8 uret9.py        (kaldığı yerden devam eder; DUMAN=1: yalnız birer parça)
Çıktı: cikti/veri9/M1/f28/ (egitim_000 = gürültü ayarı, jammer, kal, test) ve cikti/veri9/M1.bitti
"""
import json
import os
import pathlib
import time

import mitsuba as mi
import numpy as np
import sionna.rt as rt

import uret as u
import uret2 as u2

KOK = pathlib.Path(__file__).resolve().parent
ARABA_DIZINI = pathlib.Path(rt.__file__).resolve().parent / "scenes" / "simple_street_canyon_with_cars" / "meshes"
ORIJIN, YON = np.array([354.97468872070306, 110.2594177246093]), np.deg2rad(165.0)    # munich_yer.py: en kapalı koridor
E1, E2 = np.array([np.cos(YON), np.sin(YON)]), np.array([-np.sin(YON), np.cos(YON)])
ADET = dict(egitim=50, kal=1000, test=1000)
AILE_NO = dict(genis_bant=1, kismi_bant=2, ton=4)          # pilot.AILELER sırasındaki numaralar (uret7 ile aynı)
YENI = 20261208
DUMAN = bool(os.environ.get("DUMAN"))
CIKTI = KOK / "cikti" / ("veri9_duman" if DUMAN else "veri9") / "M1" / "f28"


def kuresel(x, y, z):
    return [float(ORIJIN[0] + x * E1[0] + y * E2[0]), float(ORIJIN[1] + x * E1[1] + y * E2[1]), float(z)]


def sahne_kur():
    s = rt.load_scene(rt.scene.munich)
    s.frequency = u.FC
    s.bandwidth = u.N * u.DF
    metal = rt.ITURadioMaterial(name="arac", itu_type="metal", thickness=0.01, scattering_coefficient=0.3, color=(0.45, 0.5, 0.58))
    arabalar = [f"car_{i}" for i in range(1, 9)]
    s.edit(add=[rt.SceneObject(fname=str(ARABA_DIZINI / f"{a}.ply"), name=a, radio_material=metal) for a in arabalar])
    for m in s.radio_materials.values():
        m.scattering_coefficient = 0.3
    s.tx_array = rt.PlanarArray(num_rows=1, num_cols=1, pattern="tr38901", polarization="V")
    s.rx_array = rt.PlanarArray(num_rows=1, num_cols=u.A, vertical_spacing=0.5, horizontal_spacing=0.5,
                                pattern="tr38901", polarization="V")
    bs, bak = kuresel(-60, 0, 10), kuresel(0, 0, 1)
    s.add(rt.Transmitter("tx", position=bs, look_at=bak))
    s.add(rt.Receiver("rx", position=kuresel(-60, 0.3, 10), look_at=kuresel(0, 0.3, 1)))
    return s, arabalar, np.array(bs)


def arabalari_yerlestir(s, arabalar, rng, bs):
    """uret.arabalari_yerlestir ile aynı sayılar/dağılımlar; koridor eksenlerinde."""
    k = int(rng.integers(0, 4))
    sira = rng.permutation(len(arabalar))
    konum = []
    for _ in arabalar:
        for _ in range(100):
            x = rng.uniform(-40, 95)
            y = rng.choice([5.6, -4.9]) + rng.uniform(-0.5, 0.5)
            if all(abs(x - px) > 6 or abs(y - py) > 3 for px, py in konum):
                break
        konum.append((x, y))
    hedefler = []
    for j, i in enumerate(sira):
        x, y = konum[i]
        o = s.get(arabalar[i])
        p = np.array(kuresel(x, y, 0.8))
        o.position = mi.Point3f(*[float(q) for q in p])
        o.orientation = mi.Point3f(float(YON), 0.0, 0.0)
        v = rng.choice([-1, 1]) * rng.uniform(5, 18) if j < k else 0.0
        hiz = np.array([v * E1[0], v * E1[1], 0.0])
        o.velocity = mi.Vector3f(*[float(q) for q in hiz])
        if j < k:
            d = p - bs
            R = float(np.linalg.norm(d))
            vr_uzak = float(hiz @ d) / R
            fd = -2 * vr_uzak / u.LAM
            hedefler.append([int(round(2 * R / u.C * u.N * u.DF)) % u.N, int(round(fd * u.M * u.TS)) % u.M, R, vr_uzak])
    return hedefler


def yanki(s, coz, tohum):
    """uret7.yanki ile aynı: yalnız hareketli (Doppler != 0) yollar (durağanlar ortalama çıkarmada tam silinir)."""
    paths = coz(s, max_depth=3, samples_per_src=u2.YOL_ORNEGI, los=False, specular_reflection=True,
                diffuse_reflection=True, refraction=False, synthetic_array=True, seed=tohum)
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


def jammer_kanali(s, coz, rng, tohum, bs):
    konum = kuresel(rng.uniform(-95, 100), rng.uniform(-6, 6), rng.uniform(1.5, 8.0))
    tx = s.get("tx")
    tx.position = mi.Point3f(*konum)
    paths = coz(s, max_depth=3, samples_per_src=100_000, los=True, specular_reflection=True, diffuse_reflection=False,
                refraction=False, synthetic_array=True, seed=tohum)
    tx.position = mi.Point3f(*[float(q) for q in bs])
    a, tau = paths.cir(normalize_delays=False, out_type="numpy")
    a, tau = a[0, :, 0, 0, :, 0], np.array(tau)[0, 0]
    ok = tau > 0
    if not ok.any():
        return None, konum
    a, tau = a[:, ok], tau[ok]
    G = np.stack([(np.exp(-2j * np.pi * np.outer(u.FREKANS, tau)) * a[i]).sum(1) for i in range(u.A)]).astype(np.complex64)
    return (G / np.sqrt((np.abs(G) ** 2).mean())).astype(np.complex64), konum


def main():
    u2.ayarla("f28")
    CIKTI.mkdir(parents=True, exist_ok=True)
    s, arabalar, bs = sahne_kur()
    coz = rt.PathSolver()
    t0 = time.time()
    for sira, (kume, n) in enumerate(ADET.items()):                       # önce ayar sahneleri, sonra eşik/test
        for p0 in range(0, u.PARCA if DUMAN else n, u.PARCA):
            dosya = CIKTI / f"{kume}_{p0 // u.PARCA:03d}.npz"
            if dosya.exists():
                continue
            rng = np.random.default_rng([YENI, sira, p0])
            H, hed, say = [], [], []
            for i in range(u.PARCA):
                h = arabalari_yerlestir(s, arabalar, rng, bs)
                Y, adet = yanki(s, coz, 100_000 * (sira + 1) + p0 + i)
                H.append(Y)
                say.append(adet)
                hed.append(json.dumps(h))
            gecici = dosya.with_name("_" + dosya.name)
            np.savez(gecici, yanki=np.stack(H), hedefler=np.array(hed), yol_sayisi=np.array(say))
            gecici.rename(dosya)
            print(f"{kume} {p0 + u.PARCA}/{n} | {time.time() - t0:.0f} sn | ortalama hareketli yol {np.mean(say):.0f}", flush=True)
    red = 0
    for no in AILE_NO.values():
        for c in range(1 if DUMAN else 20):
            p0 = 1000 + 1000 * (no - 1) + c * u.PARCA
            dosya = CIKTI / f"jammer_{p0 // u.PARCA:03d}.npz"
            if dosya.exists():
                continue
            rng = np.random.default_rng([YENI, 9, p0])
            G, K, i = [], [], 0
            while len(G) < u.PARCA:
                g, konum = jammer_kanali(s, coz, rng, p0 * 7 + i, bs)
                i += 1
                assert i < 60 * u.PARCA, "karıştırıcıdan yol bulunamıyor"
                if g is not None:
                    G.append(g)
                    K.append(konum)
            red += i - u.PARCA
            np.savez(dosya, kanal=np.stack(G), konum=np.array(K))
    print(f"jammer bitti | yolu olmadığı için yeniden çekilen {red} | {time.time() - t0:.0f} sn", flush=True)
    (CIKTI.parent.parent / "M1.bitti").write_text("tamam")
    print(f"bitti | {time.time() - t0:.0f} sn", flush=True)


if __name__ == "__main__":
    main()
