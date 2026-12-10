"""Yeni bozucu türleriyle zero-shot dayanıklılık testi (OLCUTLER17.md). deney14.py akışı; ağ ve dedektör ayarları SABİT.

Normal Python, OMP_NUM_THREADS=1 ile:  python -X utf8 deney17.py
SMOKE=1 : yeni koşullarda yalnız 1 parça (50 sahne), hata arama (sayılar kullanılmaz; çıktı cikti/d17_smoke/).
En fazla 4 işçi + ana süreçte 3 torch iş parçacığı. Parça sonuçları cikti/d17/deney_tmp/ içinde saklanır (kesilirse sürer).
Çıktı: cikti/d17/temel.json
"""
import concurrent.futures as cf
import hashlib
import importlib.util
import json
import os
import pathlib
import pickle
import sys
import time

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(KOK))
_tanim = importlib.util.spec_from_file_location("deney3_sionna", KOK / "deney3.py")
d3 = importlib.util.module_from_spec(_tanim)
sys.modules["deney3_sionna"] = d3
_tanim.loader.exec_module(d3)
d, d1, p, k, g = d3.d, d3.d1, d3.p, d3.k, d3.g
import adaptif2 as a2  # noqa: E402
import cfar14 as c14  # noqa: E402
import deney11 as e11  # noqa: E402
import deney14 as e14  # noqa: E402
import uret17 as u17  # noqa: E402

SMOKE = bool(os.environ.get("SMOKE"))
BANT, A = "f28", 16
TOHUM_RT = 9
PARCA_SAYISI = 20
FA = d3.FA
ESKI = ["test", "genis_bant", "kismi_bant", "ton"]
YENI = u17.YENI
KLASIK6 = list(g.YONTEM)
AYLAR = ["ay_amf", "ay_kelly", "ay_ace", "ay_mah"]
KLAYAR = ["ay_ca", "ay_go", "ay_so", "ay_os"]
ADLAR = KLASIK6 + AYLAR + KLAYAR
HAVUZLAR = dict(h6=KLASIK6, h10=KLASIK6 + AYLAR, h14=ADLAR)
CIKTI = KOK / "cikti" / ("d17_smoke" if SMOKE else "d17")
TMP = CIKTI / "deney_tmp"


def yol(ad_, c):
    return KOK / "cikti" / "veri3" / BANT / f"{ad_}_{c:03d}.npz"


def isle17(is_):
    """Yeni tür koşulu için bir 50'lik parça: (q (n,N,M), hedefler, 14 dedektör için sahne_basi)."""
    sigma2, kume, c, aile, ayarlar, kl = is_
    ad = TMP / f"{kume}_{aile}_{c}_{hashlib.md5(json.dumps([ayarlar, kl], sort_keys=True).encode()).hexdigest()[:8]}.pkl"
    if ad.exists():
        return pickle.load(open(ad, "rb"))
    p.A = g.A = A
    z = np.load(yol(kume, c))
    H = z["yanki"][:, :A]
    hed = [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in z["hedefler"]]
    n = len(H)
    sira = u17.JAM_SIRA[aile]
    jam = np.load(KOK / "cikti" / "veri3" / BANT / f"jammer_{(1000 + 1000 * sira) // 50 + c:03d}.npz")["kanal"][:, :A]
    jam = jam / np.sqrt((np.abs(jam) ** 2).mean((1, 2), keepdims=True))
    q = np.empty((n, p.N, p.M), np.float32)
    istat = [np.empty((n, p.N, p.M), np.float32) for _ in ADLAR]
    gr = {}
    for j, a in enumerate(ayarlar):
        gr.setdefault((a["on"], a["pencere"], a["koruma"], a["aci"]), []).append((j, a))
    for i in range(n):
        rng = np.random.default_rng([TOHUM_RT, d1.KUME_NO[kume], c, u17.NO[aile], i])
        RD = u17.sahne_rd17(rng, H[i], jam[i], aile, A, sigma2, d, p)
        q[i] = k.onisle(RD)[0]
        S = list(g.istatistikler(RD))
        ay = [None] * len(ayarlar)
        for (on, pe, ko, aci), liste in gr.items():
            hm = a2.haritalar(RD, on, pe, ko, sorted({a["yukleme"] for _, a in liste}), aci,
                              sorted({a["topla"] for _, a in liste if a["topla"]}) or ["max"], sorted({a["son"] for _, a in liste}),
                              sorted({a["dedektor"] for _, a in liste}))
            for j, a in liste:
                ay[j] = hm[(a["dedektor"], a["yukleme"], a["topla"], a["son"])]
        hk = c14.haritalar(RD, [tuple(x) for x in kl], g)
        for j, m in enumerate(S + ay + [hk[tuple(x)] for x in kl]):
            istat[j][i] = m
    sonuc = (q, hed, [d3.sahne_basi(S, hed) for S in istat])
    TMP.mkdir(parents=True, exist_ok=True)
    pickle.dump(sonuc, open(ad, "wb"))
    return sonuc


def skorla(h, kume, aile, ayarlar, kl, sigma2, nparca=PARCA_SAYISI):
    """(q, hedefler, {(dedektör, 0): sahne_basi}) ; eski koşullar (aile None ya da ESKI) d11/d14 önbelleğinden gelir, yeni türler hesaplanır."""
    if aile in YENI:
        parca = list(h.map(isle17, [(sigma2, kume, c, aile, ayarlar, kl) for c in range(nparca)]))
    else:
        parca = list(h.map(e14.isle14, [(sigma2, kume, c, aile, ayarlar, kl) for c in range(PARCA_SAYISI)]))
    q = np.concatenate([x[0] for x in parca])
    hed = sum((x[1] for x in parca), [])
    skor = {(det, 0): sum((x[2][j] for x in parca), []) for j, det in enumerate(ADLAR)}
    return q, hed, skor


def ag_skor(aglar, q, hed):
    return {anahtar: d3.sahne_basi(d.ag_haritasi(m, q, "cpu"), hed) for anahtar, m in aglar.items()}


def degerlendir(kosul, skor, n, hedef_sayisi, esik, ag_ad, tohumlar, kume_adlari, fa_kal_max=0.02):
    """Bir koşulun satırları. skor: {(ad, tohum): sahne_basi}; esik: {(ad,tohum): saldırısız eşik}. ag_ad: ağ anahtarı adı.
    kume_adlari: [(ad, tohum listesi)]. Döndürür satır listesi."""
    satir = []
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
    for hv, havuz in HAVUZLAR.items():
        refs = {}
        for olcu, fa in [("fa0.01", 0.01), ("fa0.03", 0.03), ("fa0.1", 0.1), ("kal", None)]:
            adaylar = list(havuz)
            if fa is None:
                adaylar = [x for x in adaylar if deger[(x, 0)]["yt_kal"] <= fa_kal_max] or list(havuz)
            refs[olcu] = max(adaylar, key=lambda x: deger[(x, 0)]["pd_kal" if fa is None else f"pd_fa{fa}"])
        for kn, alt_kume in kume_adlari:
            for olcu, fa in [("fa0.03", 0.03), ("fa0.1", 0.1), ("kal", None)]:
                pd_ag = 100 * np.mean([deger[(ag_ad, t)]["pd_kal" if fa is None else f"pd_fa{fa}"] for t in alt_kume])
                pd_ref = 100 * deger[(refs[olcu], 0)]["pd_kal" if fa is None else f"pd_fa{fa}"]
                satir.append(dict(kosul=kosul, det="FARK", havuz=hv, tohumlar=kn, olcu=olcu, ref=refs[olcu],
                                  fark=float(pd_ag - pd_ref), pd_ref=float(pd_ref), pd_ag=float(pd_ag)))
        rng = np.random.default_rng(12345)
        ornek = [hepsi] + [rng.integers(0, n, n) for _ in range(30 if SMOKE else 1000)]
        ref = refs["fa0.01"]
        aci = {t: [] for t in tohumlar}
        a_ref = []
        for sec in ornek:
            a_ref.append(100 * d3.yakalama(skor[(ref, 0)], sec, d3.esikli(skor[(ref, 0)], sec, 0.01)))
            for t in tohumlar:
                aci[t].append(100 * d3.yakalama(skor[(ag_ad, t)], sec, d3.esikli(skor[(ag_ad, t)], sec, 0.01)))
        for kn, alt_kume in kume_adlari:
            fark = np.mean([aci[t] for t in alt_kume], 0) - np.array(a_ref)
            alt, ust = np.percentile(fark[1:], [2.5, 97.5])
            etiket = "ag_onde" if (fark[0] >= 5 and alt > 0) else ("ag_geride" if ust < 0 else "basa_bas")
            yt_ag = [deger[(ag_ad, t)]["yt_kal"] for t in alt_kume]
            satir.append(dict(kosul=kosul, det="FARK", havuz=hv, tohumlar=kn, olcu="fa0.01", ref=ref, fark=float(fark[0]), alt=float(alt),
                              ust=float(ust), pd_ref=float(a_ref[0]), pd_ag=float(np.mean([aci[t][0] for t in alt_kume])),
                              hedef=hedef_sayisi, etiket=etiket, yt_kal_ag=float(np.mean(yt_ag)), yt_kal_ag_min=float(min(yt_ag)),
                              yt_kal_ag_max=float(max(yt_ag)), yt_kal_ref=deger[(ref, 0)]["yt_kal"],
                              pd_kal_ag=float(100 * np.mean([deger[(ag_ad, t)]["pd_kal"] for t in alt_kume])),
                              pd_kal_ref=float(100 * deger[(ref, 0)]["pd_kal"]),
                              G_havuz=float(100 * (max(deger[(x, 0)]["pd_fa0.1"] for x in havuz) - max(deger[(x, 0)]["pd_fa0.01"] for x in havuz))),
                              G_ag=float(100 * np.mean([deger[(ag_ad, t)]["pd_fa0.1"] - deger[(ag_ad, t)]["pd_fa0.01"] for t in alt_kume]))))
            print(f"  {kosul:14s} {hv} {kn} fa0.01 {ref:20s} {a_ref[0]:5.1f} ag {np.mean([aci[t][0] for t in alt_kume]):5.1f}"
                  f" fark {fark[0]:+6.1f} [{alt:+.1f}, {ust:+.1f}] {etiket} | yt_kal ag {np.mean(yt_ag):.3f} ref {deger[(ref, 0)]['yt_kal']:.3f}",
                  flush=True)
    return satir


def main():
    import torch

    torch.set_num_threads(3)
    t0 = time.time()
    tohumlar = list(range(1, 9))
    assert all((d.CIKTI / f"{BANT}_{A}_{t}_ag_genel.pt").exists() for t in tohumlar)
    ayarlar = e11.secilen_ayar()
    kl = e14.secilen_klasik()
    sigma2 = d.gurultu_gucu(BANT)
    aglar = {}
    for t in tohumlar:
        m = k.ag_kur()
        m.load_state_dict(torch.load(d.CIKTI / f"{BANT}_{A}_{t}_ag_genel.pt", map_location="cpu", weights_only=True))
        m.eval()
        aglar[("ag_genel", t)] = m
    print(f"d17 | {len(aglar)} ağ (sabit) | havuz {len(ADLAR)} | gürültü gücü {sigma2:.3e} | smoke {SMOKE}", flush=True)
    nparca_yeni = 1 if SMOKE else PARCA_SAYISI
    satir = []
    kume_adlari = [("s3", [1, 2, 3]), ("s8", tohumlar)]
    with cf.ProcessPoolExecutor(4) as h:
        q, hed, skor = skorla(h, "kal", None, ayarlar, kl, sigma2)
        n = len(hed)
        skor.update(ag_skor(aglar, q, hed))
        hepsi = np.arange(n)
        esik = {a: d3.esikli(t, hepsi, 0.01) for a, t in skor.items()}
        print(f"eşik sahneleri hazır ({time.time() - t0:.0f} sn)", flush=True)
        CIKTI.mkdir(parents=True, exist_ok=True)
        pickle.dump(esik, open(CIKTI / "esik.pkl", "wb"))
        for kosul in YENI:
            if SMOKE:
                q, hed, skor = skorla(h, "test", kosul, ayarlar, kl, sigma2, nparca_yeni)
            else:
                q, hed, skor = skorla(h, "test", kosul, ayarlar, kl, sigma2)
            skor.update(ag_skor(aglar, q, hed))
            n, hedef_sayisi = len(hed), sum(len(x) for x in hed)
            satir += degerlendir(kosul, skor, n, hedef_sayisi, esik, "ag_genel", tohumlar, kume_adlari)
            print(f"değerlendirildi: {kosul} ({time.time() - t0:.0f} sn)", flush=True)
            json.dump(satir, open(CIKTI / "temel.json", "w", encoding="utf8"))
    json.dump(satir, open(CIKTI / "temel.json", "w", encoding="utf8"))
    print(f"bitti ({time.time() - t0:.0f} sn)", flush=True)


if __name__ == "__main__":
    main()
