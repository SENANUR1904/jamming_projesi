"""OLCUTLER13.md: cadde sahnesinde (veri3/f28, 16 anten) üç mimari yan yana: temel, artık, U-Net; 3 tohum, 6'lı klasik havuz.

Değerlendirme akışı deney8.py'ninkiyle aynıdır (aynı sahne üretimi `deney8.isle8`, aynı eşikler, aynı gürültü, 1000 yeniden örnekleme).
Klasik istatistikler ve ağ girdileri bir kez hesaplanıp cikti/d13/onbellek/ altında saklanır.

  OMP_NUM_THREADS=1 python -X utf8 deney13.py        (3 işçi + 3 iş parçacığı; egit13.py bittikten sonra)
DUMAN=1 : 1 parça, yalnız hata arama (sayılar kullanılmaz). Çıktı: cikti/d13/sokak.json
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
import concurrent.futures as cf  # noqa: E402
import importlib.util  # noqa: E402
import json  # noqa: E402
import pathlib  # noqa: E402
import pickle  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402

KOK = pathlib.Path(__file__).resolve().parent
_tanim = importlib.util.spec_from_file_location("deney8_sionna", KOK / "deney8.py")
d8 = importlib.util.module_from_spec(_tanim)
sys.modules["deney8_sionna"] = d8
_tanim.loader.exec_module(d8)
d3, d, d1, p, g = d8.d3, d8.d, d8.d1, d8.p, d8.g
sys.path.insert(0, str(KOK))
import mimari13 as mm  # noqa: E402

DUMAN = bool(os.environ.get("DUMAN"))
BANT, A = d8.BANT, d8.A
CIKTI = KOK / "cikti" / ("d13_duman" if DUMAN else "d13")
ONBELLEK = CIKTI / "onbellek"
AILE = ["test", "ton"] if DUMAN else d8.AILE
KLASIK6 = d8.KLASIK6
FA = d8.FA
PARCA = 1 if DUMAN else 20
MIMARI = ["temel", "artik", "unet"]
TOHUMLAR = [1, 2, 3]
ISCI = 3


def ag_yolu(mim, t):
    if mim == "temel":
        return d.CIKTI / f"{BANT}_{A}_{t}_ag_genel.pt"
    return KOK / "cikti" / "d13" / f"{BANT}_{A}_{t}_{mim}.pt"      # duman koşusunda da gerçek ağlar kullanılır (yalnız hata arama)


def onbellek(h, kume, aile, sigma2):
    """(q, hedefler, her klasik için sahne_basi listesi) deney8.isle8 ile; varsa diskten."""
    yol = ONBELLEK / f"{'test_' + aile if aile else kume}.pkl"
    if yol.exists():
        return pickle.load(open(yol, "rb"))
    parca = list(h.map(d8.isle8, [("veri3", sigma2, kume, c, aile, False, None, None) for c in range(PARCA)]))
    q = np.concatenate([x[0] for x in parca])
    hed = sum((x[1] for x in parca), [])
    skor = {det: sum((x[2][j] for x in parca), []) for j, det in enumerate(KLASIK6)}
    sonuc = (q, hed, skor)
    ONBELLEK.mkdir(parents=True, exist_ok=True)
    pickle.dump(sonuc, open(yol, "wb"), protocol=4)
    return sonuc


def main():
    import torch

    torch.set_num_threads(3)
    t0 = time.time()
    CIKTI.mkdir(parents=True, exist_ok=True)
    sigma2 = d.gurultu_gucu(BANT)
    aglar = {}
    for mim in MIMARI:
        for t in TOHUMLAR:
            m = mm.kur(mim)
            m.load_state_dict(torch.load(ag_yolu(mim, t), map_location="cpu", weights_only=True))
            m.eval()
            aglar[(mim, t)] = m
    print(f"sokak | {len(aglar)} ağ | parametre " + str({mim: mm.parametre(aglar[(mim, 1)]) for mim in MIMARI})
          + f" | gürültü gücü {sigma2:.3e}", flush=True)

    def skorla(h, kume, aile):
        q, hed, skor = onbellek(h, kume, aile, sigma2)
        skor = {(det, 0): s for det, s in skor.items()}
        for anahtar, m in aglar.items():
            skor[anahtar] = d3.sahne_basi(d.ag_haritasi(m, q, "cpu"), hed)
        return skor, len(hed), sum(len(x) for x in hed)

    def en_iyi(skor, n, fa):
        hepsi = np.arange(n)
        return 100 * max(d3.yakalama(skor[(x, 0)], hepsi, d3.esikli(skor[(x, 0)], hepsi, fa)) for x in KLASIK6)

    satir = []
    with cf.ProcessPoolExecutor(ISCI) as h:
        skor, n, hedef_sayisi = skorla(h, "kal", None)
        hepsi = np.arange(n)
        esik = {a: d3.esikli(t, hepsi, 0.01) for a, t in skor.items()}
        e = {fa: en_iyi(skor, n, fa) for fa in FA}
        ozet = dict(kosul="kal", det="OZET", hedef=hedef_sayisi, G_h6=float(e[0.1] - e[0.01]),
                    klasik_h6={str(fa): float(e[fa]) for fa in FA},
                    ag={f"{mim}/{t}": {str(fa): 100 * d3.yakalama(skor[(mim, t)], hepsi, d3.esikli(skor[(mim, t)], hepsi, fa))
                                       for fa in FA} for mim, t in aglar})
        satir.append(ozet)
        print(f"eşik sahneleri: G6 {ozet['G_h6']:.1f} ({time.time() - t0:.0f} sn)", flush=True)
        for kosul in AILE:
            skor, n, hedef_sayisi = skorla(h, "test", None if kosul == "test" else kosul)
            hepsi = np.arange(n)
            deger = {}
            for anahtar, t in skor.items():
                s = dict(kosul=kosul, det=anahtar[0], tohum=anahtar[1])
                for fa in FA:
                    s[f"pd_fa{fa}"] = d3.yakalama(t, hepsi, d3.esikli(t, hepsi, fa))
                s["pd_kal"] = d3.yakalama(t, hepsi, esik[anahtar])
                s["yt_kal"] = float(sum((y > esik[anahtar]).sum() for y, _ in t) / n)
                satir.append(s)
                deger[anahtar] = s
            refs = {}
            for olcu, fa in [("fa0.01", 0.01), ("fa0.03", 0.03), ("fa0.1", 0.1), ("kal", None)]:
                adaylar = list(KLASIK6)
                if fa is None:
                    adaylar = [x for x in adaylar if deger[(x, 0)]["yt_kal"] <= 0.02] or list(KLASIK6)
                refs[olcu] = max(adaylar, key=lambda x: deger[(x, 0)]["pd_kal" if fa is None else f"pd_fa{fa}"])
            for mim in MIMARI:
                for olcu, fa in [("fa0.03", 0.03), ("fa0.1", 0.1), ("kal", None)]:     # nokta tahmini (aralıksız)
                    pd_ag = 100 * np.mean([deger[(mim, t)]["pd_kal" if fa is None else f"pd_fa{fa}"] for t in TOHUMLAR])
                    pd_ref = 100 * deger[(refs[olcu], 0)]["pd_kal" if fa is None else f"pd_fa{fa}"]
                    yt_ag = float(np.mean([deger[(mim, t)]["yt_kal"] for t in TOHUMLAR]))
                    satir.append(dict(kosul=kosul, det="FARK", havuz="h6", mimari=mim, tohumlar="s3", olcu=olcu, ref=refs[olcu],
                                      fark=float(pd_ag - pd_ref), pd_ref=float(pd_ref), pd_ag=float(pd_ag), yt_ag=yt_ag))
            # 0,01 noktası: yeniden örnekleme aralığı (karar ölçütü), deney8 ile aynı tohum/dizi
            rng = np.random.default_rng(12345)
            ornek = [hepsi] + [rng.integers(0, n, n) for _ in range(20 if DUMAN else 1000)]
            ref = refs["fa0.01"]
            aci = {k: [] for k in aglar}
            a_ref = []
            for sec in ornek:
                a_ref.append(100 * d3.yakalama(skor[(ref, 0)], sec, d3.esikli(skor[(ref, 0)], sec, 0.01)))
                for k in aglar:
                    aci[k].append(100 * d3.yakalama(skor[k], sec, d3.esikli(skor[k], sec, 0.01)))
            for mim in MIMARI:
                fark = np.mean([aci[(mim, t)] for t in TOHUMLAR], 0) - np.array(a_ref)
                alt, ust = np.percentile(fark[1:], [2.5, 97.5])
                satir.append(dict(kosul=kosul, det="FARK", havuz="h6", mimari=mim, tohumlar="s3", olcu="fa0.01", ref=ref,
                                  fark=float(fark[0]), alt=float(alt), ust=float(ust), pd_ref=float(a_ref[0]),
                                  pd_ag=float(np.mean([aci[(mim, t)][0] for t in TOHUMLAR])), hedef=hedef_sayisi))
                print(f"  {kosul:14s} {mim:6s} fa0.01 {ref:20s} {a_ref[0]:5.1f} ag {np.mean([aci[(mim, t)][0] for t in TOHUMLAR]):5.1f}"
                      f" fark {fark[0]:+6.1f} [{alt:+.1f}, {ust:+.1f}]", flush=True)
            print(f"değerlendirildi: {kosul} ({time.time() - t0:.0f} sn)", flush=True)
    json.dump(satir, open(CIKTI / "sokak.json", "w", encoding="utf8"))
    print(f"bitti ({time.time() - t0:.0f} sn)", flush=True)


if __name__ == "__main__":
    main()
