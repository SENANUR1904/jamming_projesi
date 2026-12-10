"""İkincil analiz (OLCUTLER17.md): yeni bozucu türlerini de içeren karışık eğitim. Ana sonuç değildir.

Normal Python, OMP_NUM_THREADS=1 ile:
  python -X utf8 karisik17.py veri            eğitim verisini üretir (6000 sahne: ~yarısı saldırısız, ~yarısı beş yeni türden eşit olasılıkla), en çok 4 işçi
  python -X utf8 karisik17.py egit TOHUM      bir ağ eğitir (deney2.egit tarifi, 12 tur, 1 iş parçacığı)  -> cikti/d17/karisik_<tohum>.pt
  python -X utf8 karisik17.py degerlendir     karışık ağı (3 tohum) ve temel ağı (tohum 1-3) aynı sahnelerde ölçer -> cikti/d17/karisik.json
SMOKE=1 : yalnız hata arama (küçük).
"""
import concurrent.futures as cf
import json
import os
import pickle
import sys
import time

import numpy as np

import deney17 as e17  # noqa: E402

d, d1, d3, p, k, g, u17 = e17.d, e17.d1, e17.d3, e17.p, e17.k, e17.g, e17.u17
KOK, BANT, A = e17.KOK, e17.BANT, e17.A
CIKTI = KOK / "cikti" / ("d17_smoke" if e17.SMOKE else "d17")
VERI = CIKTI / "karisik_egitim.npz"
NPARCA = 2 if e17.SMOKE else 60
TUR = 1 if e17.SMOKE else 12


def isle_egit(is_):
    """Eğitim parçası (50 sahne): q (n,N,M) saldırısız ya da yeni tür; etiketler. Eğitim sahneleri veri2 'egitim', jammer kanalları veri2 'jammer'."""
    sigma2, c, t = is_
    p.A = g.A = A
    z = np.load(d.veri_yolu(BANT, "egitim", c))
    H = z["yanki"][:, :A]
    hed = [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in z["hedefler"]]
    n = len(H)
    q = np.empty((n, p.N, p.M), np.float32)
    tur = []
    jamdos = {}
    for i in range(n):
        rng = np.random.default_rng([17, 777, c, t, i])
        aile = None if rng.random() < 0.5 else YENI[int(rng.integers(len(YENI)))]
        tur.append(aile or "saldirisiz")
        G = None
        if aile is not None:
            sira = u17.JAM_SIRA[aile]
            if sira not in jamdos:
                jm = np.load(d.veri_yolu(BANT, "jammer", (1000 + 1000 * sira) // 50 + (c % 20)))["kanal"][:, :A]
                jamdos[sira] = jm / np.sqrt((np.abs(jm) ** 2).mean((1, 2), keepdims=True))
            G = jamdos[sira][i]
        RD = u17.sahne_rd17(rng, H[i], G, aile, A, sigma2, d, p)
        q[i] = k.onisle(RD)[0]
    return q, hed, tur


YENI = u17.YENI


def veri():
    t0 = time.time()
    sigma2 = d.gurultu_gucu(BANT)
    with cf.ProcessPoolExecutor(4) as h:
        parca = list(h.map(isle_egit, [(sigma2, c, t) for t in (0, 1) for c in range(NPARCA)]))
    q = np.concatenate([x[0] for x in parca])
    hed = sum((x[1] for x in parca), [])
    tur = sum((x[2] for x in parca), [])
    CIKTI.mkdir(parents=True, exist_ok=True)
    np.savez(VERI, q=q, hed=np.array(json.dumps(hed)), tur=np.array(tur))
    sayim = {a: tur.count(a) for a in ["saldirisiz"] + YENI}
    print(f"eğitim verisi hazır: {len(q)} sahne | {sayim} | {time.time() - t0:.0f} sn", flush=True)


def egit(tohum):
    import torch

    torch.set_num_threads(1)
    hedef = CIKTI / f"karisik_{tohum}.pt"
    if hedef.exists():
        print(f"tohum {tohum}: var, atlandı", flush=True)
        return
    z = np.load(VERI)
    q, hed = z["q"], [[tuple(x) for x in h] for h in json.loads(str(z["hed"]))]
    t0 = time.time()
    for deneme in range(2):
        m = d.egit(q, hed, tohum + 30 * deneme, "cpu", tur=TUR)
        if float(d.ag_haritasi(m, q[:20], "cpu").std()) > 1e-4:
            break
        print("  UYARI: ağ sabit çıktı veriyor, yeniden eğitiliyor", flush=True)
    torch.save(m.state_dict(), hedef)
    print(f"tohum {tohum}: bitti, deneme {deneme} ({time.time() - t0:.0f} sn)", flush=True)


def degerlendir():
    import torch

    torch.set_num_threads(3)
    t0 = time.time()
    tohumlar = [1, 2, 3]
    ayarlar = e17.e11.secilen_ayar()
    kl = e17.e14.secilen_klasik()
    sigma2 = d.gurultu_gucu(BANT)
    aglar = {}
    for t in tohumlar:
        for ad, dosya in [("ag_genel", d.CIKTI / f"{BANT}_{A}_{t}_ag_genel.pt"), ("ag_karisik", CIKTI / f"karisik_{t}.pt")]:
            m = k.ag_kur()
            m.load_state_dict(torch.load(dosya, map_location="cpu", weights_only=True))
            m.eval()
            aglar[(ad, t)] = m
    satir = []
    with cf.ProcessPoolExecutor(4) as h:
        q, hed, skor = e17.skorla(h, "kal", None, ayarlar, kl, sigma2)
        n = len(hed)
        skor.update(e17.ag_skor(aglar, q, hed))
        esik = {a: d3.esikli(t, np.arange(n), 0.01) for a, t in skor.items()}
        print(f"eşik sahneleri hazır ({time.time() - t0:.0f} sn)", flush=True)
        for kosul in YENI + e17.ESKI:
            if kosul in YENI:
                q, hed, skor = e17.skorla(h, "test", kosul, ayarlar, kl, sigma2, 1 if e17.SMOKE else e17.PARCA_SAYISI)
            else:
                q, hed, skor = e17.skorla(h, "test", None if kosul == "test" else kosul, ayarlar, kl, sigma2)
            skor.update(e17.ag_skor(aglar, q, hed))
            n, hedef_sayisi = len(hed), sum(len(x) for x in hed)
            for ag_ad in ("ag_karisik", "ag_genel"):
                s = e17.degerlendir(kosul, skor, n, hedef_sayisi, esik, ag_ad, tohumlar, [("s3", tohumlar)])
                for x in s:
                    x["ag_ad"] = ag_ad
                satir += [x for x in s if x["det"] == "FARK" or x["det"] == ag_ad]
            print(f"değerlendirildi: {kosul} ({time.time() - t0:.0f} sn)", flush=True)
            CIKTI.mkdir(parents=True, exist_ok=True)
            json.dump(satir, open(CIKTI / "karisik.json", "w", encoding="utf8"))
    print(f"bitti ({time.time() - t0:.0f} sn)", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "veri":
        veri()
    elif sys.argv[1] == "egit":
        egit(int(sys.argv[2]))
    else:
        degerlendir()
