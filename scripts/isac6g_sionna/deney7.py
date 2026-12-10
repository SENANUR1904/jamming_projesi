"""Tek baz istasyonlu kampüs (ölçütler: OLCUTLER7.md): kayıtlı cadde ağları (ag_genel) ve altı klasik dedektör.

Normal Python, OMP_NUM_THREADS=1 ile:  python -X utf8 deney7.py YOL      (R1 .. R5; bütün yolların verisi hazır olmalı)
DUMAN=1 : 1 parça, yalnız hata arama.
Çıktı: cikti/d7/<yol>.json
"""
import concurrent.futures as cf
import importlib.util
import json
import os
import pathlib
import sys
import time

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent
_tanim = importlib.util.spec_from_file_location("deney4_sionna", KOK / "deney4.py")
d4 = importlib.util.module_from_spec(_tanim)
_tanim.loader.exec_module(d4)
d3, d, k, g, p = d4.d3, d4.d, d4.k, d4.g, d4.p

DUMAN = bool(os.environ.get("DUMAN"))
BANT, A = "f28", 16
PARCA_SAYISI = 1 if DUMAN else 20
TOHUM = 17                                   # gürültü ve karıştırma dalga biçimi çekimi
FA, DORT = d3.FA, d4.DORT
VERI = "veri7_duman" if DUMAN else "veri7"
CIKTI = KOK / "cikti" / ("d7_duman" if DUMAN else "d7")
YOLLAR = ["R1"] if DUMAN else ["R1", "R2", "R3", "R4", "R5"]


def isle(is_):
    return d4.isle(is_)


def gurultu_gucu():
    """deney2.gurultu_gucu ile aynı kural, bu senaryonun ayrı çekilen sahnelerinden (beş yol birlikte)."""
    N, M = p.N, p.M
    W = np.outer(np.hanning(N), np.hanning(M))
    W /= np.sqrt((W ** 2).mean())
    tepe = []
    for yol in YOLLAR:
        z = np.load(KOK / "cikti" / VERI / yol / BANT / "egitim_000.npz")
        for H, h in zip(z["yanki"], z["hedefler"]):
            D = H[:4] - H[:4].mean(2, keepdims=True)
            P = (np.abs(np.fft.ifft(np.fft.fft(D * W[None], axis=2), axis=1) * np.sqrt(N / M)) ** 2).sum(0)
            for r, dd, _, _ in json.loads(str(h)):
                tepe.append(P[np.ix_([(r + a) % N for a in (-1, 0, 1)], [(dd + b) % M for b in (-1, 0, 1)])].max())
    return float(np.median(tepe) / (4 * 10 ** 1.4))


def main(yol):
    import torch

    torch.set_num_threads(5)
    t0 = time.time()
    veri = f"{VERI}/{yol}"
    sigma2, sigma2_cadde = gurultu_gucu(), d.gurultu_gucu(BANT)
    print(f"{yol} | gürültü gücü {sigma2:.3e} (cadde {sigma2_cadde:.3e}, fark {10 * np.log10(sigma2_cadde / sigma2):.1f} dB)",
          flush=True)
    aglar = {}
    for tohum in (1, 2, 3):
        m = k.ag_kur()
        m.load_state_dict(torch.load(d.CIKTI / f"{BANT}_{A}_{tohum}_ag_genel.pt", map_location="cpu", weights_only=True))
        m.eval()
        aglar[("ag_genel", tohum)] = m

    def skorla(h, kume, aile, gur=sigma2, ag=True):
        parca = list(h.map(isle, [(veri, TOHUM, gur, kume, c, aile) for c in range(PARCA_SAYISI)]))
        q = np.concatenate([x[0] for x in parca])
        hed = sum((x[1] for x in parca), [])
        skor = {(det, 0): sum((x[2][j] for x in parca), []) for j, det in enumerate(g.YONTEM)}
        for anahtar, m in (aglar.items() if ag else []):
            skor[anahtar] = d3.sahne_basi(d.ag_haritasi(m, q[:, 0], "cpu"), hed)
        return skor, len(hed), sum(len(x) for x in hed)

    def en_iyi_klasik(skor, n, fa):
        hepsi = np.arange(n)
        return 100 * max(d3.yakalama(skor[(x, 0)], hepsi, d3.esikli(skor[(x, 0)], hepsi, fa)) for x in g.YONTEM)

    satir = []
    with cf.ProcessPoolExecutor(5) as h:
        skor, n, hedef_sayisi = skorla(h, "kal", None)
        hepsi = np.arange(n)
        esik = {a: d3.esikli(t, hepsi, 0.01) for a, t in skor.items()}
        en_iyi = {fa: en_iyi_klasik(skor, n, fa) for fa in FA}
        ag_kal = {fa: 100 * np.mean([d3.yakalama(skor[a], hepsi, d3.esikli(skor[a], hepsi, fa)) for a in aglar]) for fa in FA}
        say = np.concatenate([np.load(KOK / "cikti" / veri / BANT / f"test_{c:03d}.npz")["yol_sayisi"]
                              for c in range(PARCA_SAYISI)])
        skor_c, n_c, _ = skorla(h, "test", None, gur=sigma2_cadde, ag=False)
        ozet = dict(kosul="kal", det="OZET", G=float(en_iyi[0.1] - en_iyi[0.01]), hedef=hedef_sayisi,
                    klasik={str(fa): float(en_iyi[fa]) for fa in FA}, ag={str(fa): float(ag_kal[fa]) for fa in FA},
                    yol_ortanca=float(np.median(say)), sigma2=sigma2, fark_db=float(10 * np.log10(sigma2_cadde / sigma2)),
                    cadde_gurultusunde_klasik={str(fa): float(en_iyi_klasik(skor_c, n_c, fa)) for fa in FA})
        satir.append(ozet)
        print(f"{yol} eşik sahneleri: en iyi klasik 0,01/0,03/0,1 = " + " / ".join(f"{en_iyi[fa]:.1f}" for fa in FA)
              + f" | ağ " + " / ".join(f"{ag_kal[fa]:.1f}" for fa in FA) + f" | G {ozet['G']:.1f} | cadde gürültüsünde "
              + "klasik 0,1: " + f"{ozet['cadde_gurultusunde_klasik']['0.1']:.1f} ({time.time() - t0:.0f} sn)", flush=True)
        for ad in DORT:
            skor, n, hedef_sayisi = skorla(h, "test", None if ad == "test" else ad)
            hepsi = np.arange(n)
            deger = {}
            for anahtar, t in skor.items():
                s = dict(kosul=ad, det=anahtar[0], tohum=anahtar[1])
                for fa in FA:
                    s[f"pd_fa{fa}"] = d3.yakalama(t, hepsi, d3.esikli(t, hepsi, fa))
                s["pd_kal"] = d3.yakalama(t, hepsi, esik[anahtar])
                s["yt_kal"] = float(sum((y > esik[anahtar]).sum() for y, _ in t) / n)
                satir.append(s)
                deger[anahtar] = s
            rng = np.random.default_rng(12345)
            ornek = [hepsi] + [rng.integers(0, n, n) for _ in range(20 if DUMAN else 1000)]
            for olcu, fa in [("fa0.01", 0.01), ("fa0.03", 0.03), ("fa0.1", 0.1), ("kal", None)]:
                adaylar = list(g.YONTEM)
                if fa is None:
                    adaylar = [x for x in adaylar if deger[(x, 0)]["yt_kal"] <= 0.02] or list(g.YONTEM)
                ref = max(adaylar, key=lambda x: deger[(x, 0)]["pd_kal" if fa is None else f"pd_fa{fa}"])
                fark = []
                for sec in ornek:
                    def pd(anahtar):
                        e = esik[anahtar] if fa is None else d3.esikli(skor[anahtar], sec, fa)
                        return d3.yakalama(skor[anahtar], sec, e)
                    a_ref = 100 * pd((ref, 0))
                    a_ag = 100 * np.mean([pd(x) for x in aglar])
                    fark.append((a_ag - a_ref, a_ref, a_ag))
                alt, ust = np.percentile([x[0] for x in fark[1:]], [2.5, 97.5])
                s = dict(kosul=ad, det="FARK", olcu=olcu, ref=ref, fark=float(fark[0][0]), alt=float(alt), ust=float(ust),
                         pd_ref=float(fark[0][1]), pd_ag=float(fark[0][2]), hedef=hedef_sayisi,
                         yt_ag=float(np.mean([deger[x]["yt_kal"] for x in aglar])) if fa is None else None)
                satir.append(s)
                ekler = f" | yt ağ {s['yt_ag']:.3f}" if fa is None else ""
                print(f"  {ad:11s} {olcu:7s} {ref:20s} {s['pd_ref']:5.1f} ag {s['pd_ag']:5.1f} fark {s['fark']:+6.1f}  "
                      f"[{alt:+.1f}, {ust:+.1f}]{ekler}", flush=True)
            print(f"değerlendirildi: {ad} ({time.time() - t0:.0f} sn)", flush=True)
    CIKTI.mkdir(parents=True, exist_ok=True)
    json.dump(satir, open(CIKTI / f"{yol}.json", "w", encoding="utf8"))
    print(f"bitti ({time.time() - t0:.0f} sn)", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
