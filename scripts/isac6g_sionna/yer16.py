"""Ortam genellemesi (OLCUTLER16.md): hazır Sionna sahnelerinde yol koridoru adayları; yalnız geometri, hiçbir dedektör yok.

munich_yer.py ile AYNI tarama: koridor ekseni boyunca x in [-98, 102] m ve |y| <= 7 m açık zemin; iki yanda 8-30 m yanal
uzaklıkta bina örnek oranı ('bina oranı') hesaplanır. 3 derece yönelim aralığı, 10 m başlangıç aralığı, 2 m örnek aralığı.
Tüm adaylar kaydedilir (seçim kuralı OLCUTLER16.md'de yazılıdır).
Sionna RT ortamının Python'uyla:  python -X utf8 yer16.py etoile | florence
Çıktı: cikti/d16/yer_<sahne>.json
"""
import json
import pathlib
import sys

import numpy as np
import sionna.rt as rt

import munich_yer as my

KOK = pathlib.Path(__file__).resolve().parent


def main(ad):
    s = rt.load_scene(getattr(rt.scene, ad), merge_shapes=True)
    ms = s.mi_scene
    bb = ms.bbox()
    print(ad, "bbox", bb.min, bb.max, flush=True)
    sonuc = []
    xs = np.arange(my.X0, my.X1 + 1e-6, my.ADIM)
    ys_orta = np.arange(-my.YARI, my.YARI + 1e-6, 2.0)
    ys_yan = np.concatenate([np.arange(my.YAN[0], my.YAN[1] + 1e-6, 2.0), -np.arange(my.YAN[0], my.YAN[1] + 1e-6, 2.0)])
    sinir = 0.9
    for aci in np.deg2rad(np.arange(0, 180, 3)):
        e1 = np.array([np.cos(aci), np.sin(aci)])
        e2 = np.array([-np.sin(aci), np.cos(aci)])
        for ox in np.arange(bb.min[0] * sinir, bb.max[0] * sinir, 10.0):
            oys = np.arange(bb.min[1] * sinir, bb.max[1] * sinir, 10.0)
            orijin = np.stack([np.full_like(oys, ox), oys], 1)
            merkez = (orijin[:, None, :] + xs[None, :, None] * e1[None, None, :]).reshape(-1, 2)
            ok = my.acik_mi(ms, merkez).reshape(len(oys), len(xs)).all(1)
            for orj in orijin[ok]:
                sol = np.array([orj + x * e1 + y * e2 for x in xs[::2] for y in ys_orta])
                if not my.acik_mi(ms, sol).all():
                    continue
                yan = np.array([orj + x * e1 + y * e2 for x in xs for y in ys_yan])
                sonuc.append((float((~my.acik_mi(ms, yan)).mean()), float(orj[0]), float(orj[1]), float(np.rad2deg(aci))))
        print(f"yönelim {np.rad2deg(aci):.0f} bitti | aday {len(sonuc)}", flush=True)
    sonuc.sort(reverse=True)
    json.dump(dict(adaylar=sonuc, toplam=len(sonuc)), open(KOK / "cikti" / "d16" / f"yer_{ad}.json", "w"))
    if sonuc:
        b = np.array([x[0] for x in sonuc])
        print("bina oranı yüzdelikleri (0,10,50,90,100):", np.percentile(b, [0, 10, 50, 90, 100]).round(3))
        for r in sonuc[:3] + sonuc[-3:]:
            print("bina oranı %.3f orijin (%.0f, %.0f) yönelim %.0f" % r)


if __name__ == "__main__":
    main(sys.argv[1])
