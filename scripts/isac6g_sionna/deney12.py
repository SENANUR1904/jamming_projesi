"""OLCUTLER12.md: zayıf noktayı azaltma (A: karıştırmalı eğitim, B: satır-sütun girdi) - değerlendirme. en çok 3 iş parçacığı.

Normal Python, OMP_NUM_THREADS=3 ile:
  python -X utf8 deney12.py onbellek       veri3/f28 sahneleri (kal + 7 koşul): iki ön işlem haritası + klasik istatistikler -> cikti/d12/onbellek
  python -X utf8 deney12.py degerlendir    ağları (temel 1-3, B 1-3, A 1-3, varsa A2 1-3) önbellekteki sahnelerde skorlar -> cikti/d12/sonuc.json
DUMAN=1 : 1 parça, yalnız hata arama (sonuç değildir; cikti/d12_duman'a yazar).
"""
import concurrent.futures as cf
import importlib.util
import json
import os
import pathlib
import pickle
import sys
import time

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent
_tanim = importlib.util.spec_from_file_location("deney3_sionna", KOK / "deney3.py")
d3 = importlib.util.module_from_spec(_tanim)
sys.modules["deney3_sionna"] = d3
_tanim.loader.exec_module(d3)
d, d1, p, k, g = d3.d, d3.d1, d3.p, d3.k, d3.g

DUMAN = bool(os.environ.get("DUMAN"))
BANT, A = "f28", 16
TOHUM_RT = 9                                   # deney3/deney8 ile aynı gürültü / dalga biçimi çekimi
PARCA_SAYISI = 1 if DUMAN else 20
FA = d3.FA
AILE = ["test", "genis_bant", "kismi_bant", "ton", "darbeli", "menzil_seridi", "doppler_seridi"]
ANA = ["test", "genis_bant", "kismi_bant", "ton"]
ZAYIF = ["darbeli", "menzil_seridi", "doppler_seridi"]
KLASIK6 = list(g.YONTEM)
CIK = KOK / "cikti" / ("d12_duman" if DUMAN else "d12")
ONB = CIK / "onbellek"
VERI = "veri2" if DUMAN else "veri3"


def yol(ad_, c):
    return KOK / "cikti" / VERI / BANT / f"{ad_}_{c:03d}.npz"


def jammer_yolu(c_kanal):
    return KOK / "cikti" / VERI / BANT / f"jammer_{c_kanal:03d}.npz"          # karıştırıcı kanalları değerlendirmede veri3'ten


def isle12(is_):
    sigma2, kume, c, aile = is_
    p.A = g.A = A
    z = np.load(yol(kume, c))
    H = z["yanki"][:, :A]
    hed = [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in z["hedefler"]]
    n = len(H)
    jam = None
    if aile is not None:
        sira = d1.AILE_NO[aile] - 1
        jam = np.load(jammer_yolu((1000 + 1000 * sira) // 50 + c))["kanal"][:, :A]
        jam = jam / np.sqrt((np.abs(jam) ** 2).mean((1, 2), keepdims=True))
    q = np.empty((n, 2, p.N, p.M), np.float32)
    istat = [np.empty((n, p.N, p.M), np.float32) for _ in KLASIK6]
    for i in range(n):
        rng = np.random.default_rng([TOHUM_RT, d1.KUME_NO[kume], c, d1.AILE_NO.get(aile, 0), i])
        RD = d.sahne_rd(rng, H[i], None if jam is None else jam[i], aile, A, sigma2)
        q[i, 0], q[i, 1] = k.onisle(RD)
        for j, S in enumerate(g.istatistikler(RD)):
            istat[j][i] = S
    return q, hed, [d3.sahne_basi(S, hed) for S in istat]


def onbellek():
    t0 = time.time()
    sigma2 = d.gurultu_gucu(BANT)
    ONB.mkdir(parents=True, exist_ok=True)
    print(f"önbellek | veri {VERI} | gürültü gücü {sigma2:.3e}", flush=True)
    with cf.ProcessPoolExecutor(3) as h:
        for ad_ in ["kal"] + AILE:
            hedef = ONB / f"{ad_}.pkl"
            if hedef.exists():
                continue
            kume = "kal" if ad_ == "kal" else "test"
            aile = None if ad_ in ("kal", "test") else ad_
            parca = list(h.map(isle12, [(sigma2, kume, c, aile) for c in range(PARCA_SAYISI)]))
            np.save(ONB / f"{ad_}_q.npy", np.concatenate([x[0] for x in parca]))
            hed = sum((x[1] for x in parca), [])
            klasik = {det: sum((x[2][j] for x in parca), []) for j, det in enumerate(KLASIK6)}
            pickle.dump((hed, klasik), open(hedef, "wb"))
            print(f"önbellek: {ad_} ({time.time() - t0:.0f} sn)", flush=True)
    print(f"bitti ({time.time() - t0:.0f} sn)", flush=True)


def ag_yukle(yol_, torch):
    m = k.ag_kur()
    m.load_state_dict(torch.load(yol_, map_location="cpu", weights_only=True))
    m.eval()
    return m


def degerlendir():
    import torch

    torch.set_num_threads(3)
    t0 = time.time()
    d2 = d.CIKTI                                     # cikti/d2 (temel ve B ağları, değiştirilmez)
    d12 = KOK / "cikti" / ("d12_duman" if DUMAN else "d12")
    # grup: ad -> (ağ yolları {tohum: yol}, ön işlem sırası)
    gruplar = dict(
        temel=({t: d2 / f"{BANT}_{A}_{t}_ag_genel.pt" for t in (1, 2, 3)}, 0),
        B=({t: d2 / f"{BANT}_{A}_{t}_ag_satir_sutun.pt" for t in (1, 2, 3)}, 1),
        A=({t: d12 / f"{BANT}_{A}_{t}_A.pt" for t in (1, 2, 3)}, 0),
        A2=({t: d12 / f"{BANT}_{A}_{t}_A2.pt" for t in (1, 2, 3)}, 0),
    )
    gruplar = {a: v for a, v in gruplar.items() if all(y.exists() for y in v[0].values())}
    print("gruplar:", {a: sorted(v[0]) for a, v in gruplar.items()}, flush=True)
    aglar = {(a, t): (ag_yukle(y, torch), v[1]) for a, v in gruplar.items() for t, y in v[0].items()}
    satir = []

    def yukle(ad_):
        hed, klasik = pickle.load(open(ONB / f"{ad_}.pkl", "rb"))
        q = np.load(ONB / f"{ad_}_q.npy")
        skor = {(det, 0): t for det, t in klasik.items()}
        for (a, t), (m, sira) in aglar.items():
            skor[(a, t)] = d3.sahne_basi(d.ag_haritasi(m, q[:, sira], "cpu"), hed)
        return skor, hed

    skor, hed = yukle("kal")
    n = len(hed)
    hepsi = np.arange(n)
    esik = {a: d3.esikli(t, hepsi, 0.01) for a, t in skor.items()}
    print(f"eşikler hazır ({time.time() - t0:.0f} sn)", flush=True)
    for kosul in AILE:
        skor, hed = yukle(kosul)
        n = len(hed)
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
        # referans klasik (deney8 ile aynı seçim)
        refs = {}
        for olcu, fa in [("fa0.01", 0.01), ("fa0.03", 0.03), ("fa0.1", 0.1), ("kal", None)]:
            adaylar = list(KLASIK6)
            if fa is None:
                adaylar = [x for x in adaylar if deger[(x, 0)]["yt_kal"] <= 0.02] or list(KLASIK6)
            refs[olcu] = max(adaylar, key=lambda x: deger[(x, 0)]["pd_kal" if fa is None else f"pd_fa{fa}"])
        satir.append(dict(kosul=kosul, det="REF", refs=refs, hedef=sum(len(x) for x in hed),
                          ref_kal={r: dict(pd_kal=deger[(r, 0)]["pd_kal"], yt_kal=deger[(r, 0)]["yt_kal"]) for r in set(refs.values())},
                          tum_klasik_kal={x: dict(pd_kal=deger[(x, 0)]["pd_kal"], yt_kal=deger[(x, 0)]["yt_kal"],
                                                  pd_fa001=deger[(x, 0)]["pd_fa0.01"]) for x in KLASIK6}))
        # nokta tahminleri (aralıksız)
        for a, v in gruplar.items():
            tohumlar = sorted(v[0])
            for olcu, fa in [("fa0.03", 0.03), ("fa0.1", 0.1), ("kal", None)]:
                pd_ag = 100 * np.mean([deger[(a, t)]["pd_kal" if fa is None else f"pd_fa{fa}"] for t in tohumlar])
                pd_ref = 100 * deger[(refs[olcu], 0)]["pd_kal" if fa is None else f"pd_fa{fa}"]
                satir.append(dict(kosul=kosul, det="FARK", grup=a, olcu=olcu, ref=refs[olcu], fark=float(pd_ag - pd_ref),
                                  pd_ref=float(pd_ref), pd_ag=float(pd_ag),
                                  yt_kal_ag=float(np.mean([deger[(a, t)]["yt_kal"] for t in tohumlar])),
                                  yt_kal_ref=deger[(refs[olcu], 0)]["yt_kal"]))
        # 0,01 noktası: yeniden örnekleme (eşleşik: aynı örnekler tüm gruplara)
        rng = np.random.default_rng(12345)
        ornek = [hepsi] + [rng.integers(0, n, n) for _ in range(20 if DUMAN else 1000)]
        ref = refs["fa0.01"]
        anahtarlar = [(ref, 0)] + [(a, t) for a, v in gruplar.items() for t in sorted(v[0])]
        aci = {x: [] for x in anahtarlar}
        for sec in ornek:
            for x in anahtarlar:
                aci[x].append(100 * d3.yakalama(skor[x], sec, d3.esikli(skor[x], sec, 0.01)))
        a_ref = np.array(aci[(ref, 0)])
        ortalama = {a: np.mean([aci[(a, t)] for t in sorted(v[0])], 0) for a, v in gruplar.items()}
        for a, o in ortalama.items():
            fark = o - a_ref
            alt, ust = np.percentile(fark[1:], [2.5, 97.5])
            kay = dict(kosul=kosul, det="FARK", grup=a, olcu="fa0.01", ref=ref, fark=float(fark[0]), alt=float(alt), ust=float(ust),
                       pd_ref=float(a_ref[0]), pd_ag=float(o[0]), hedef=sum(len(x) for x in hed),
                       yt_kal_ag=float(np.mean([deger[(a, t)]["yt_kal"] for t in sorted(gruplar[a][0])])),
                       yt_kal_ref=deger[(ref, 0)]["yt_kal"], pd_kal_ag=100 * float(np.mean([deger[(a, t)]["pd_kal"] for t in sorted(gruplar[a][0])])),
                       pd_kal_ref=100 * deger[(ref, 0)]["pd_kal"],
                       tohum_pd={str(t): aci[(a, t)][0] for t in sorted(gruplar[a][0])})
            if a != "temel":
                kk = (o - a_ref) - (ortalama["temel"] - a_ref)           # müdahale - temel (eşleşik)
                ka, ku = np.percentile(kk[1:], [2.5, 97.5])
                kay.update(K=float(kk[0]), K_alt=float(ka), K_ust=float(ku))
            satir.append(kay)
            print(f"  {kosul:14s} {a:6s} fa0.01 ref {ref:20s} {a_ref[0]:5.1f} ag {o[0]:5.1f} D {fark[0]:+6.1f} [{alt:+.1f}, {ust:+.1f}]"
                  + (f" K {kay['K']:+.1f} [{kay['K_alt']:+.1f}, {kay['K_ust']:+.1f}]" if "K" in kay else "")
                  + f" | yt_kal ag {kay['yt_kal_ag']:.3f} ref {kay['yt_kal_ref']:.3f}", flush=True)
        print(f"değerlendirildi: {kosul} ({time.time() - t0:.0f} sn)", flush=True)
    CIK.mkdir(parents=True, exist_ok=True)
    json.dump(satir, open(CIK / "sonuc.json", "w", encoding="utf8"))
    print(f"bitti ({time.time() - t0:.0f} sn)", flush=True)


if __name__ == "__main__":
    {"onbellek": onbellek, "degerlendir": degerlendir}[sys.argv[1]]()
