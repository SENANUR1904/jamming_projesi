"""Yoğun kentsel sahne (Munich, Sionna'nın hazır sahnesi) için yol koridoru seçimi: yalnız geometri, hiçbir dedektör yok.

Kural (OLCUTLER9.md'de önceden yazıldı): cadde sahnesiyle aynı göreli yerleşim istenir: koridor ekseni boyunca x in [-98, 102] m
ve |y| <= 7 m açık zemin olsun (araba şeritleri ve karıştırıcı konumu için); koridorun iki yanında 8-30 m yanal uzaklıkta
bina (zeminden yüksek) örnek oranı en büyük olan koridor seçilir (en kapalı kanyon). Tarama: 3 derece aralıklı yönelim,
10 m aralıklı başlangıç noktası, 2 m aralıklı örnek.
Sionna RT ortamının Python'uyla:  python -X utf8 munich_yer.py
Çıktı: cikti/d9/munich_yer.json (orijin, yönelim, skor, ilk 5 aday)
"""
import json
import pathlib

import mitsuba as mi
import numpy as np
import sionna.rt as rt

KOK = pathlib.Path(__file__).resolve().parent
ADIM = 2.0
X0, X1 = -98.0, 102.0
YARI = 7.0
YAN = (8.0, 30.0)


def acik_mi(sahne, xy):
    """Zemin düzeyinde mi? (yukarıdan aşağı ışın; ilk vuruş z < 1 m ise açık)."""
    o = np.concatenate([xy, np.full((len(xy), 1), 200.0)], 1)
    ray = mi.Ray3f(mi.Point3f(o[:, 0], o[:, 1], o[:, 2]), mi.Vector3f(0.0, 0.0, -1.0))
    si = sahne.ray_intersect(ray)
    z = 200.0 - np.array(si.t)
    return (np.array(si.is_valid())) & (z < 1.0)


def main():
    s = rt.load_scene(rt.scene.munich, merge_shapes=True)
    ms = s.mi_scene
    bb = ms.bbox()
    print("bbox", bb.min, bb.max, flush=True)
    sonuc = []
    xs = np.arange(X0, X1 + 1e-6, ADIM)
    ys_orta = np.arange(-YARI, YARI + 1e-6, 2.0)
    ys_yan = np.concatenate([np.arange(YAN[0], YAN[1] + 1e-6, 2.0), -np.arange(YAN[0], YAN[1] + 1e-6, 2.0)])
    sinir = 0.9
    for aci in np.deg2rad(np.arange(0, 180, 3)):
        e1 = np.array([np.cos(aci), np.sin(aci)])
        e2 = np.array([-np.sin(aci), np.cos(aci)])
        # orijin adayları: BS'nin yeri (koridorun x=0, y=0 noktası)
        for ox in np.arange(bb.min[0] * sinir, bb.max[0] * sinir, 10.0):
            oys = np.arange(bb.min[1] * sinir, bb.max[1] * sinir, 10.0)
            orijin = np.stack([np.full_like(oys, ox), oys], 1)
            # önce yalnız merkez çizgisi: hepsi açık mı?
            merkez = (orijin[:, None, :] + xs[None, :, None] * e1[None, None, :]).reshape(-1, 2)
            ok = acik_mi(ms, merkez).reshape(len(oys), len(xs)).all(1)
            for oy, orj in zip(oys[ok], orijin[ok]):
                sol = np.array([orj + x * e1 + y * e2 for x in xs[::2] for y in ys_orta])
                if not acik_mi(ms, sol).all():
                    continue
                yan = np.array([orj + x * e1 + y * e2 for x in xs for y in ys_yan])
                bina = float((~acik_mi(ms, yan)).mean())
                sonuc.append((bina, float(orj[0]), float(orj[1]), float(np.rad2deg(aci))))
        print(f"yönelim {np.rad2deg(aci):.0f} bitti | aday {len(sonuc)}", flush=True)
    sonuc.sort(reverse=True)
    cikti = KOK / "cikti" / "d9"
    cikti.mkdir(parents=True, exist_ok=True)
    json.dump(dict(adaylar=sonuc[:20], toplam=len(sonuc)), open(cikti / "munich_yer.json", "w"))
    for r in sonuc[:5]:
        print("bina oranı %.3f orijin (%.0f, %.0f) yönelim %.0f" % r)


if __name__ == "__main__":
    main()
