"""Dört ek deney (ölçütler: OLCUTLER8.md): cadde sahnesi, kayıtlı ağlar, klasik havuz (+ uyarlanabilir).

Normal Python, OMP_NUM_THREADS=1 ile:
  python -X utf8 deney8.py temel            veri3 (esas cadde verisi): 9'lu havuz, 8 tohum  (Ek-B, Ek-C; G için de)
  python -X utf8 deney8.py d1|s01|s06       veri8/<ad>: 6'lı havuz, tohum 1-3                (Ek-A, Ek-D)
DUMAN=1 : 1 parça, yalnız hata arama (sayılar kullanılmaz).
Çıktı: cikti/d8/<ad>.json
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
import adaptif as ad  # noqa: E402

DUMAN = bool(os.environ.get("DUMAN"))
BANT, A = "f28", 16
TOHUM_RT = 9                                   # deney3 ile aynı gürültü / dalga biçimi çekimi
PARCA_SAYISI = 1 if DUMAN else 20
FA = d3.FA
AILE = ["test", "ton"] if DUMAN else d3.AILE      # test (saldırısız) + altı karıştırma
ANA = ["test", "genis_bant", "kismi_bant", "ton"]
KLASIK6 = list(g.YONTEM)
VERI_YOLU = dict(temel="veri3", d1="veri8/d1", s01="veri8/s01", s06="veri8/s06")


def yol(veri, ad_, c):
    return KOK / "cikti" / veri / BANT / f"{ad_}_{c:03d}.npz"


def jammer_yolu(c_kanal):
    return KOK / "cikti" / "veri3" / BANT / f"jammer_{c_kanal:03d}.npz"      # karıştırıcı kanalları her zaman veri3'ten


def isle8(is_):
    veri, sigma2, kume, c, aile, adaptif, pencere, koruma = is_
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
    adlar = KLASIK6 + (ad.ADLAR if adaptif else [])
    istat = [np.empty((n, p.N, p.M), np.float32) for _ in adlar]
    for i in range(n):
        rng = np.random.default_rng([TOHUM_RT, d1.KUME_NO[kume], c, d1.AILE_NO.get(aile, 0), i])
        RD = d.sahne_rd(rng, H[i], None if jam is None else jam[i], aile, A, sigma2)
        q[i] = k.onisle(RD)[0]                              # ag_genel girdisi (genel beyazlatma)
        S = list(g.istatistikler(RD))
        if adaptif:
            S += ad.istatistikler(RD, pencere, koruma)
        for j, m in enumerate(S):
            istat[j][i] = m
    return q, hed, [d3.sahne_basi(S, hed) for S in istat]


def tepe_snr_db(veri, sigma2):
    """Hedef tepe gücünün gürültüye oranı (4 antende ortanca, dB): sahne değişkenlerinin hedef yankısını karşılaştırmak için."""
    N, M = p.N, p.M
    W = np.outer(np.hanning(N), np.hanning(M))
    W /= np.sqrt((W ** 2).mean())
    z = np.load(yol(veri, "kal", 0))
    tepe = []
    for H, h in zip(z["yanki"], z["hedefler"]):
        D = H[:4] - H[:4].mean(2, keepdims=True)
        P = (np.abs(np.fft.ifft(np.fft.fft(D * W[None], axis=2), axis=1) * np.sqrt(N / M)) ** 2).sum(0)
        for r, dd, _, _ in json.loads(str(h)):
            tepe.append(P[np.ix_([(r + a) % N for a in (-1, 0, 1)], [(dd + b) % M for b in (-1, 0, 1)])].max())
    return float(10 * np.log10(np.median(tepe) / (4 * sigma2)))


def main(ad_):
    import torch

    torch.set_num_threads(6)
    t0 = time.time()
    veri = VERI_YOLU[ad_]
    temel = ad_ == "temel"
    tohumlar = list(range(1, 9)) if temel else [1, 2, 3]
    if temel and not DUMAN:
        tohumlar = [t for t in tohumlar if (d.CIKTI / f"{BANT}_{A}_{t}_ag_genel.pt").exists()]
        assert len(tohumlar) == 8, tohumlar
    elif DUMAN:
        tohumlar = [1, 2, 3]
    pencere = koruma = None
    if temel:
        pc = json.load(open(KOK / "cikti" / "d8" / "pencere.json")) if not DUMAN else dict(pencere=9, koruma=5)
        pencere, koruma = pc["pencere"], pc["koruma"]
    adlar = KLASIK6 + (ad.ADLAR if temel else [])
    sigma2 = d.gurultu_gucu(BANT)
    aglar = {}
    for t in tohumlar:
        m = k.ag_kur()
        m.load_state_dict(torch.load(d.CIKTI / f"{BANT}_{A}_{t}_ag_genel.pt", map_location="cpu", weights_only=True))
        m.eval()
        aglar[("ag_genel", t)] = m
    print(f"{ad_} | veri {veri} | pencere {pencere}/{koruma} | {len(aglar)} ağ | havuz {len(adlar)} | gürültü gücü {sigma2:.3e}",
          flush=True)

    def skorla(h, kume, aile):
        parca = list(h.map(isle8, [(veri, sigma2, kume, c, aile, temel, pencere, koruma) for c in range(PARCA_SAYISI)]))
        q = np.concatenate([x[0] for x in parca])
        hed = sum((x[1] for x in parca), [])
        skor = {(det, 0): sum((x[2][j] for x in parca), []) for j, det in enumerate(adlar)}
        for anahtar, m in aglar.items():
            skor[anahtar] = d3.sahne_basi(d.ag_haritasi(m, q, "cpu"), hed)
        return skor, len(hed), sum(len(x) for x in hed)

    def en_iyi(skor, n, fa, havuz):
        hepsi = np.arange(n)
        return 100 * max(d3.yakalama(skor[(x, 0)], hepsi, d3.esikli(skor[(x, 0)], hepsi, fa)) for x in havuz)

    satir = []
    with cf.ProcessPoolExecutor(8) as h:
        skor, n, hedef_sayisi = skorla(h, "kal", None)
        hepsi = np.arange(n)
        esik = {a: d3.esikli(t, hepsi, 0.01) for a, t in skor.items()}
        havuzlar = dict(h6=KLASIK6, **(dict(h9=adlar) if temel else {}))
        ozet = dict(kosul="kal", det="OZET", hedef=hedef_sayisi, tepe_snr_db=tepe_snr_db(veri, sigma2))
        for hv, havuz in havuzlar.items():
            e = {fa: en_iyi(skor, n, fa, havuz) for fa in FA}
            ozet[f"G_{hv}"] = float(e[0.1] - e[0.01])
            ozet[f"klasik_{hv}"] = {str(fa): float(e[fa]) for fa in FA}
        ozet["adaptif_tek"] = ({det: {str(fa): 100 * d3.yakalama(skor[(det, 0)], hepsi, d3.esikli(skor[(det, 0)], hepsi, fa))
                                      for fa in FA} for det in ad.ADLAR} if temel else None)
        ozet["ag"] = {str(t): {str(fa): 100 * d3.yakalama(skor[("ag_genel", t)], hepsi, d3.esikli(skor[("ag_genel", t)], hepsi, fa))
                               for fa in FA} for t in tohumlar}
        satir.append(ozet)
        print(f"eşik sahneleri: G6 {ozet['G_h6']:.1f}" + (f" G9 {ozet['G_h9']:.1f}" if temel else "")
              + f" | tepe SNR {ozet['tepe_snr_db']:.1f} dB ({time.time() - t0:.0f} sn)", flush=True)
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
            for hv, havuz in havuzlar.items():
                refs = {}
                for olcu, fa in [("fa0.01", 0.01), ("fa0.03", 0.03), ("fa0.1", 0.1), ("kal", None)]:
                    adaylar = list(havuz)
                    if fa is None:
                        adaylar = [x for x in adaylar if deger[(x, 0)]["yt_kal"] <= 0.02] or list(havuz)
                    refs[olcu] = max(adaylar, key=lambda x: deger[(x, 0)]["pd_kal" if fa is None else f"pd_fa{fa}"])
                for kume_adi, alt_kume in (("s3", [1, 2, 3]), ("s8", tohumlar)):
                    if kume_adi == "s8" and not temel:
                        continue
                    for olcu, fa in [("fa0.03", 0.03), ("fa0.1", 0.1), ("kal", None)]:     # nokta tahmini (aralıksız)
                        pd_ag = 100 * np.mean([deger[("ag_genel", t)]["pd_kal" if fa is None else f"pd_fa{fa}"] for t in alt_kume])
                        pd_ref = 100 * deger[(refs[olcu], 0)]["pd_kal" if fa is None else f"pd_fa{fa}"]
                        satir.append(dict(kosul=kosul, det="FARK", havuz=hv, tohumlar=kume_adi, olcu=olcu, ref=refs[olcu],
                                          fark=float(pd_ag - pd_ref), pd_ref=float(pd_ref), pd_ag=float(pd_ag)))
                # 0,01 noktası: yeniden örnekleme aralığı (karar ölçütü)
                rng = np.random.default_rng(12345)
                ornek = [hepsi] + [rng.integers(0, n, n) for _ in range(20 if DUMAN else 1000)]
                ref = refs["fa0.01"]
                aci = {t: [] for t in tohumlar}
                a_ref = []
                for sec in ornek:
                    a_ref.append(100 * d3.yakalama(skor[(ref, 0)], sec, d3.esikli(skor[(ref, 0)], sec, 0.01)))
                    for t in tohumlar:
                        aci[t].append(100 * d3.yakalama(skor[("ag_genel", t)], sec, d3.esikli(skor[("ag_genel", t)], sec, 0.01)))
                for kume_adi, alt_kume in (("s3", [1, 2, 3]), ("s8", tohumlar)):
                    if kume_adi == "s8" and not temel:
                        continue
                    fark = np.mean([aci[t] for t in alt_kume], 0) - np.array(a_ref)
                    alt, ust = np.percentile(fark[1:], [2.5, 97.5])
                    satir.append(dict(kosul=kosul, det="FARK", havuz=hv, tohumlar=kume_adi, olcu="fa0.01", ref=ref,
                                      fark=float(fark[0]), alt=float(alt), ust=float(ust), pd_ref=float(a_ref[0]),
                                      pd_ag=float(np.mean([aci[t][0] for t in alt_kume])), hedef=hedef_sayisi))
                    print(f"  {kosul:14s} {hv} {kume_adi} fa0.01 {ref:20s} {a_ref[0]:5.1f} ag {np.mean([aci[t][0] for t in alt_kume]):5.1f}"
                          f" fark {fark[0]:+6.1f} [{alt:+.1f}, {ust:+.1f}]", flush=True)
            print(f"değerlendirildi: {kosul} ({time.time() - t0:.0f} sn)", flush=True)
    cikti = KOK / "cikti" / ("d8_duman" if DUMAN else "d8")
    cikti.mkdir(parents=True, exist_ok=True)
    json.dump(satir, open(cikti / f"{ad_}.json", "w", encoding="utf8"))
    print(f"bitti ({time.time() - t0:.0f} sn)", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
