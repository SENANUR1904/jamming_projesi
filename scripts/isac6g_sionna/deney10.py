"""Hayalet yankı / hedef gücü ayrıştırması (ölçütler: OLCUTLER10.md). deney8.py'den türetildi; deney8.py DEĞİŞTİRİLMEDİ.

Normal Python, OMP_NUM_THREADS=1 ile (ana süreçte torch 3 iş parçacığı, havuz 3 işçi):
  python -X utf8 deney10.py A   veri8/d1, gürültü gücü Δ dB düşürülmüş (hedef tepe SNR'ı veri3 düzeyine)
  python -X utf8 deney10.py B   veri3,   gürültü gücü Δ dB artırılmış (hedef tepe SNR'ı d1 düzeyine)
DUMAN=1 : 1 parça, yalnız hata arama (sayılar kullanılmaz). Çıktı: cikti/d10/<ad>.json (DUMAN: cikti/d10/duman/).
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
_tanim = importlib.util.spec_from_file_location("deney3_sionna", KOK / "deney3.py")
d3 = importlib.util.module_from_spec(_tanim)
sys.modules["deney3_sionna"] = d3
_tanim.loader.exec_module(d3)
d, d1, p, k, g = d3.d, d3.d1, d3.p, d3.k, d3.g

DUMAN = bool(os.environ.get("DUMAN"))
ISCI = 3
BANT, A = "f28", 16
TOHUM_RT = 9                                   # deney8 / deney3 ile aynı gürültü / dalga biçimi çekimi
PARCA_SAYISI = 1 if DUMAN else 20
FA = d3.FA
ANA = ["test", "genis_bant", "kismi_bant", "ton"]
AILE = ["test", "ton"] if DUMAN else ANA
KLASIK6 = list(g.YONTEM)
VERI = dict(A="veri8/d1", B="veri3")
KAYITLI_DELTA = 11.283977683109235 - 0.41204683753518423      # d8/temel.json ve d8/d1.json; çalışma anında yeniden hesaplanır
KAYITLI_DELTA2 = 4.863                                         # kal'ın 20 parçasının ortancaları farkı (11,557 - 6,693; OLCUTLER10 Ek-1)


def yol(veri, ad_, c):
    return KOK / "cikti" / veri / BANT / f"{ad_}_{c:03d}.npz"


def jammer_yolu(c_kanal):
    return KOK / "cikti" / "veri3" / BANT / f"jammer_{c_kanal:03d}.npz"      # karıştırıcı kanalları her zaman veri3'ten


def isle10(is_):
    """deney8.isle8 ile aynı (uyarlanabilir dedektör yok); sigma2 dışarıdan verilir."""
    veri, sigma2, kume, c, aile = is_
    p.A = g.A = A
    z = np.load(yol(veri, kume, c))
    H = z["yanki"][:, :A]
    hed = [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in z["hedefler"]]
    n = len(H)
    jam = None
    if aile is not None:
        sira = d1.AILE_NO[aile] - 1
        jam = np.load(jammer_yolu((1000 + 1000 * sira) // 50 + c))["kanal"][:, :A]
        jam = jam / np.sqrt((np.abs(jam) ** 2).mean((1, 2), keepdims=True))
    q = np.empty((n, p.N, p.M), np.float32)
    istat = [np.empty((n, p.N, p.M), np.float32) for _ in KLASIK6]
    for i in range(n):
        rng = np.random.default_rng([TOHUM_RT, d1.KUME_NO[kume], c, d1.AILE_NO.get(aile, 0), i])
        RD = d.sahne_rd(rng, H[i], None if jam is None else jam[i], aile, A, sigma2)
        q[i] = k.onisle(RD)[0]
        for j, m in enumerate(g.istatistikler(RD)):
            istat[j][i] = m
    return q, hed, [d3.sahne_basi(S, hed) for S in istat]


def tepe_listesi(veri, parcalar):
    """Hedef başına tepe gücü (4 anten toplamı, 3x3 komşulukta en büyük); gürültü gücüne bölünmeden."""
    N, M = p.N, p.M
    W = np.outer(np.hanning(N), np.hanning(M))
    W /= np.sqrt((W ** 2).mean())
    tepe = []
    for c in parcalar:
        z = np.load(yol(veri, "kal", c))
        for H, h in zip(z["yanki"], z["hedefler"]):
            D = H[:4] - H[:4].mean(2, keepdims=True)
            P = (np.abs(np.fft.ifft(np.fft.fft(D * W[None], axis=2), axis=1) * np.sqrt(N / M)) ** 2).sum(0)
            for r, dd, _, _ in json.loads(str(h)):
                tepe.append(P[np.ix_([(r + a) % N for a in (-1, 0, 1)], [(dd + b) % M for b in (-1, 0, 1)])].max())
    return np.array(tepe)


def tepe_snr_db(veri, sigma2, parcalar=(0,)):
    """deney8.tepe_snr_db ile aynı (parcalar=(0,) iken birebir)."""
    return float(10 * np.log10(np.median(tepe_listesi(veri, parcalar)) / (4 * sigma2)))


def main(ad_):
    import torch

    torch.set_num_threads(3)
    t0 = time.time()
    veri = VERI[ad_[0]]
    s0 = d.gurultu_gucu(BANT)
    duyarlilik = ad_.endswith("2")                 # A2/B2: ortanca kal'ın 20 parçasının tümünden (OLCUTLER10 Ek-1)
    parcalar = tuple(range(20)) if duyarlilik else (0,)
    snr3, snr1 = tepe_snr_db("veri3", s0, parcalar), tepe_snr_db("veri8/d1", s0, parcalar)
    delta = snr3 - snr1
    assert abs(delta - (KAYITLI_DELTA2 if duyarlilik else KAYITLI_DELTA)) < 0.05, (snr3, snr1, delta)
    sigma2 = s0 / 10 ** (delta / 10) if ad_[0] == "A" else s0 * 10 ** (delta / 10)
    snr_yeni = tepe_snr_db(veri, sigma2, parcalar)
    parc5 = range(5)
    dagilim = {}
    for ad2, v2, s2 in (("veri8/d1", "veri8/d1", s0), ("veri3", "veri3", s0), (ad_, veri, sigma2)):
        t = 10 * np.log10(np.maximum(tepe_listesi(v2, parc5), 1e-300) / (4 * s2))
        dagilim[ad2 if ad2 in ("veri8/d1", "veri3") else "kosul_" + ad_] = dict(
            yuzdelik={str(q_): float(np.percentile(t, q_)) for q_ in (10, 25, 50, 75, 90)}, hedef=int(len(t)),
            pay_altinda_60db=float((t < -60).mean()))
    tohumlar = [1, 2, 3]
    aglar = {}
    for t in tohumlar:
        m = k.ag_kur()
        m.load_state_dict(torch.load(d.CIKTI / f"{BANT}_{A}_{t}_ag_genel.pt", map_location="cpu", weights_only=True))
        m.eval()
        aglar[("ag_genel", t)] = m
    print(f"{ad_} | veri {veri} | delta {delta:.3f} dB | gürültü gücü {s0:.3e} -> {sigma2:.3e} | tepe SNR (kal_000) {snr_yeni:.2f} dB "
          f"| {len(aglar)} ağ | {ISCI} işçi", flush=True)
    print("tepe SNR yüzdelikleri (kal_000-004):", json.dumps(dagilim), flush=True)

    def skorla(h, kume, aile):
        parca = list(h.map(isle10, [(veri, sigma2, kume, c, aile) for c in range(PARCA_SAYISI)]))
        q = np.concatenate([x[0] for x in parca])
        hed = sum((x[1] for x in parca), [])
        skor = {(det, 0): sum((x[2][j] for x in parca), []) for j, det in enumerate(KLASIK6)}
        for anahtar, m in aglar.items():
            skor[anahtar] = d3.sahne_basi(d.ag_haritasi(m, q, "cpu"), hed)
        return skor, len(hed), sum(len(x) for x in hed)

    def en_iyi(skor, secilen, fa):
        return 100 * max(d3.yakalama(skor[(x, 0)], secilen, d3.esikli(skor[(x, 0)], secilen, fa)) for x in KLASIK6)

    satir = []
    with cf.ProcessPoolExecutor(ISCI) as h:
        skor, n, hedef_sayisi = skorla(h, "kal", None)
        hepsi = np.arange(n)
        esik = {a: d3.esikli(t, hepsi, 0.01) for a, t in skor.items()}
        ozet = dict(kosul="kal", det="OZET", ad=ad_, veri=veri, delta_db=delta, hedef=hedef_sayisi, tepe_snr_db=snr_yeni,
                    sigma2=sigma2, sigma2_taban=s0, dagilim=dagilim)
        e = {fa: en_iyi(skor, hepsi, fa) for fa in FA}
        ozet["G_h6"] = float(e[0.1] - e[0.01])
        ozet["klasik_h6"] = {str(fa): float(e[fa]) for fa in FA}
        ozet["klasik_tek"] = {det: {str(fa): 100 * d3.yakalama(skor[(det, 0)], hepsi, d3.esikli(skor[(det, 0)], hepsi, fa)) for fa in FA}
                              for det in KLASIK6}
        ozet["ag"] = {str(t): {str(fa): 100 * d3.yakalama(skor[("ag_genel", t)], hepsi, d3.esikli(skor[("ag_genel", t)], hepsi, fa))
                               for fa in FA} for t in tohumlar}
        # G için yeniden örnekleme aralığı (eşik sahneleri; her örnekte en iyi klasik yeniden seçilir)
        rng = np.random.default_rng(777)
        gs = []
        for _ in range(20 if DUMAN else 1000):
            sec = rng.integers(0, n, n)
            gs.append(en_iyi(skor, sec, 0.1) - en_iyi(skor, sec, 0.01))
        ozet["G_alt"], ozet["G_ust"] = (float(x) for x in np.percentile(gs, [2.5, 97.5]))
        satir.append(ozet)
        print(f"eşik sahneleri: G6 {ozet['G_h6']:.1f} [{ozet['G_alt']:.1f}, {ozet['G_ust']:.1f}] | klasik 0,01 {e[0.01]:.1f} 0,1 {e[0.1]:.1f} "
              f"| tepe SNR {snr_yeni:.1f} dB ({time.time() - t0:.0f} sn)", flush=True)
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
            for olcu, fa in [("fa0.03", 0.03), ("fa0.1", 0.1), ("kal", None)]:
                pd_ag = 100 * np.mean([deger[("ag_genel", t)]["pd_kal" if fa is None else f"pd_fa{fa}"] for t in tohumlar])
                pd_ref = 100 * deger[(refs[olcu], 0)]["pd_kal" if fa is None else f"pd_fa{fa}"]
                satir.append(dict(kosul=kosul, det="FARK", havuz="h6", tohumlar="s3", olcu=olcu, ref=refs[olcu],
                                  fark=float(pd_ag - pd_ref), pd_ref=float(pd_ref), pd_ag=float(pd_ag)))
            rng = np.random.default_rng(12345)
            ornek = [hepsi] + [rng.integers(0, n, n) for _ in range(20 if DUMAN else 1000)]
            ref = refs["fa0.01"]
            aci = {t: [] for t in tohumlar}
            a_ref = []
            for sec in ornek:
                a_ref.append(100 * d3.yakalama(skor[(ref, 0)], sec, d3.esikli(skor[(ref, 0)], sec, 0.01)))
                for t in tohumlar:
                    aci[t].append(100 * d3.yakalama(skor[("ag_genel", t)], sec, d3.esikli(skor[("ag_genel", t)], sec, 0.01)))
            fark = np.mean([aci[t] for t in tohumlar], 0) - np.array(a_ref)
            alt, ust = np.percentile(fark[1:], [2.5, 97.5])
            satir.append(dict(kosul=kosul, det="FARK", havuz="h6", tohumlar="s3", olcu="fa0.01", ref=ref, fark=float(fark[0]),
                              alt=float(alt), ust=float(ust), pd_ref=float(a_ref[0]),
                              pd_ag=float(np.mean([aci[t][0] for t in tohumlar])), hedef=hedef_sayisi))
            print(f"  {kosul:14s} fa0.01 {ref:20s} {a_ref[0]:5.1f} ag {np.mean([aci[t][0] for t in tohumlar]):5.1f}"
                  f" fark {fark[0]:+6.1f} [{alt:+.1f}, {ust:+.1f}]", flush=True)
            print(f"değerlendirildi: {kosul} ({time.time() - t0:.0f} sn)", flush=True)
    cikti = KOK / "cikti" / "d10" / ("duman" if DUMAN else "")
    cikti.mkdir(parents=True, exist_ok=True)
    json.dump(satir, open(cikti / f"{ad_}.json", "w", encoding="utf8"))
    print(f"bitti ({time.time() - t0:.0f} sn)", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
