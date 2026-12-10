"""Kampüs sahnesi verisi (ölçütler: OLCUTLER4.md), 28 GHz, 16 anten. Fizik uret2.py ile aynı, çevre kampüs modeli.

Sahne kurulumu docs/taslak/dergi/kampus_sahne.py'dedir (yalnız yerel; kampüs modeli depoda değildir).
Sionna RT kurulu ortamın Python'uyla:  python -X utf8 uret4.py
Çıktı: cikti/veri4/f28/ (jammer_020-139, kal_000-019, test_000-019). Kaldığı yerden devam eder.
"""
import json
import pathlib
import sys
import time

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(KOK.parents[1] / "docs" / "taslak" / "dergi"))
import kampus_sahne as ks  # noqa: E402
import uret as u  # noqa: E402
import uret2 as u2  # noqa: E402

ADET = dict(kal=1000, test=1000)
YENI = 20261204


def jammer_kanali(k, s, coz, rng, tohum):
    """uret.jammer_kanali ile aynı; konum kampüs yoluna göre çekilir."""
    konum = ks.jammer_konumu(k, rng)
    tx = s.get("tx")
    tx.position = u.mi.Point3f(*konum)
    paths = coz(s, max_depth=3, samples_per_src=100_000, los=True, specular_reflection=True, diffuse_reflection=False,
                refraction=False, synthetic_array=True, seed=tohum)
    tx.position = u.mi.Point3f(*[float(q) for q in k.bs])
    a, tau = paths.cir(normalize_delays=False, out_type="numpy")
    a, tau = a[0, :, 0, 0, :, 0], np.array(tau)[0, 0]
    ok = tau > 0
    if not ok.any():
        return None, konum
    a, tau = a[:, ok], tau[ok]
    G = np.stack([(np.exp(-2j * np.pi * np.outer(u.FREKANS, tau)) * a[i]).sum(1) for i in range(u.A)]).astype(np.complex64)
    return (G / np.sqrt((np.abs(G) ** 2).mean())).astype(np.complex64), konum


def calistir():
    u2.ayarla("f28")
    cikti = KOK / "cikti" / "veri4" / "f28"
    cikti.mkdir(parents=True, exist_ok=True)
    k = ks.Kampus()
    s, arabalar = ks.sahne_kur(k)
    coz = ks.rt.PathSolver()
    t0 = time.time()
    red = 0
    for p0 in range(1000, u.SALDIRI["adet"], u.PARCA):
        dosya = cikti / f"jammer_{p0 // u.PARCA:03d}.npz"
        if dosya.exists():
            continue
        rng = np.random.default_rng([YENI, 9, p0])
        G, K, i = [], [], 0
        while len(G) < u.PARCA:
            g, konum = jammer_kanali(k, s, coz, rng, 500_000 + p0 * 7 + i)
            i += 1
            if g is not None:
                G.append(g)
                K.append(konum)
        red += i - u.PARCA
        np.savez(dosya, kanal=np.stack(G), konum=np.array(K))
    print(f"jammer bitti | yolu olmadığı için yeniden çekilen {red} | {time.time() - t0:.0f} sn", flush=True)
    for sira, (kume, n) in enumerate(ADET.items()):
        for p0 in range(0, n, u.PARCA):
            dosya = cikti / f"{kume}_{p0 // u.PARCA:03d}.npz"
            if dosya.exists():
                continue
            rng = np.random.default_rng([YENI, sira, p0])
            H, hed = [], []
            for i in range(u.PARCA):
                h = ks.arabalari_yerlestir(k, s, arabalar, rng)
                H.append(u2.yanki(s, coz, 100_000 * (sira + 1) + p0 + i)[0])
                hed.append(json.dumps(h))
            gecici = dosya.with_name("_" + dosya.name)
            np.savez(gecici, yanki=np.stack(H), hedefler=np.array(hed))
            gecici.rename(dosya)
            print(f"{kume} {p0 + u.PARCA}/{n} | {time.time() - t0:.0f} sn", flush=True)
    print(f"bitti | {time.time() - t0:.0f} sn", flush=True)


if __name__ == "__main__":
    calistir()
