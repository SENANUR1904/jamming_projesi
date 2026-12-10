"""Ayarlı klasik CFAR'larla değerlendirme (OLCUTLER14.md): deney11.py akışı; havuz h14 = 6 eski + 4 ayarlı uyarlanabilir + 4 ayarlı klasik.

Normal Python, OMP_NUM_THREADS=1 ile:  python -X utf8 deney14.py
d11'in sahne parçaları (cikti/d11/deney_tmp, aynı tohum ve sahneler) yeniden kullanılır; yalnız 4 ayarlı klasik dedektör eklenir.
DUMAN=1 : 1 parça, yalnız hata arama (sayılar kullanılmaz). En fazla 3 işçi + ana süreçte 3 torch iş parçacığı.
Çıktı: cikti/d14/temel.json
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
_tanim = importlib.util.spec_from_file_location("deney3_sionna", KOK / "deney3.py")
d3 = importlib.util.module_from_spec(_tanim)
sys.modules["deney3_sionna"] = d3
_tanim.loader.exec_module(d3)
d, d1, p, k, g = d3.d, d3.d1, d3.p, d3.k, d3.g
import adaptif2 as a2  # noqa: E402
import cfar14 as c14  # noqa: E402
import deney11 as e11  # noqa: E402

DUMAN = bool(os.environ.get("DUMAN"))
BANT, A = "f28", 16
TOHUM_RT = 9                                   # deney3/deney8 ile aynı gürültü / dalga biçimi çekimi
PARCA_SAYISI = 1 if DUMAN else 20
FA = d3.FA
ANA = ["test", "genis_bant", "kismi_bant", "ton"]
AILE = ANA + (["darbeli", "menzil_seridi", "doppler_seridi"] if os.environ.get("DESC") else [])
if DUMAN:
    AILE = ["test", "ton"]
KLASIK6 = list(g.YONTEM)
AYLAR = ["ay_amf", "ay_kelly", "ay_ace", "ay_mah"]
KLAYAR = ["ay_ca", "ay_go", "ay_so", "ay_os"]
CIKTI = KOK / "cikti" / ("d14_duman" if DUMAN else "d14")
TMP = CIKTI / "deney_tmp"


def yol(ad_, c):
    return KOK / "cikti" / "veri3" / BANT / f"{ad_}_{c:03d}.npz"


def secilen_klasik():
    s = json.load(open(KOK / "cikti" / "d14" / "ayar_secilen.json", encoding="utf8"))
    return [(s[x]["on"], s[x]["pencere"], s[x]["koruma"], s[x]["tip"], s[x]["komsu"]) for x in ["ca", "go", "so", "os"]]


def isle14(is_):
    sigma2, kume, c, aile, ayarlar, kl = is_
    ad = TMP / f"{kume}_{aile}_{c}_{hashlib.md5(json.dumps([ayarlar, kl], sort_keys=True).encode()).hexdigest()[:8]}.pkl"
    eski = e11.TMP / f"{kume}_{aile}_{c}_{hashlib.md5(json.dumps(ayarlar, sort_keys=True).encode()).hexdigest()[:8]}.pkl"
    if ad.exists():
        yeni = pickle.load(open(ad, "rb"))
    else:
        import torch

        torch.set_num_threads(1)
        p.A = g.A = A
        z = np.load(yol(kume, c))
        H = z["yanki"][:, :A]
        hed = [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in z["hedefler"]]
        n = len(H)
        jam = None
        if aile is not None:
            sira = d1.AILE_NO[aile] - 1
            jam = np.load(KOK / "cikti" / "veri3" / BANT / f"jammer_{(1000 + 1000 * sira) // 50 + c:03d}.npz")["kanal"][:, :A]
            jam = jam / np.sqrt((np.abs(jam) ** 2).mean((1, 2), keepdims=True))
        istat = [np.empty((n, p.N, p.M), np.float32) for _ in kl]
        for i in range(n):
            rng = np.random.default_rng([TOHUM_RT, d1.KUME_NO[kume], c, d1.AILE_NO.get(aile, 0), i])
            RD = d.sahne_rd(rng, H[i], None if jam is None else jam[i], aile, A, sigma2)
            hm = c14.haritalar(RD, [tuple(x) for x in kl], g)
            for j, x in enumerate(kl):
                istat[j][i] = hm[tuple(x)]
        yeni = [d3.sahne_basi(S, hed) for S in istat]
        TMP.mkdir(parents=True, exist_ok=True)
        pickle.dump(yeni, open(ad, "wb"))
    q, hed_, eski_skor = pickle.load(open(eski, "rb"))
    return (q, hed_, eski_skor + yeni)


def tepe_snr_db(sigma2):
    N, M = p.N, p.M
    W = np.outer(np.hanning(N), np.hanning(M))
    W /= np.sqrt((W ** 2).mean())
    z = np.load(yol("kal", 0))
    tepe = []
    for H, h in zip(z["yanki"], z["hedefler"]):
        D = H[:4] - H[:4].mean(2, keepdims=True)
        P = (np.abs(np.fft.ifft(np.fft.fft(D * W[None], axis=2), axis=1) * np.sqrt(N / M)) ** 2).sum(0)
        for r, dd, _, _ in json.loads(str(h)):
            tepe.append(P[np.ix_([(r + a) % N for a in (-1, 0, 1)], [(dd + b) % M for b in (-1, 0, 1)])].max())
    return float(10 * np.log10(np.median(tepe) / (4 * sigma2)))


def main():
    import torch

    torch.set_num_threads(3)
    t0 = time.time()
    tohumlar = list(range(1, 9)) if not DUMAN else [1, 2, 3]
    if not DUMAN:
        assert all((d.CIKTI / f"{BANT}_{A}_{t}_ag_genel.pt").exists() for t in tohumlar)
    ayarlar = e11.secilen_ayar() if not DUMAN else [dict(dedektor="mah", on="ham", pencere=9, koruma=5, yukleme=1e-2, aci=32, topla=None, son="k3"),
                                                  dict(dedektor="amf", on="genel", pencere=9, koruma=5, yukleme=1e-2, aci=16, topla="max", son="yok"),
                                                  dict(dedektor="kelly", on="ham", pencere=9, koruma=5, yukleme=1e-2, aci=32, topla="ort", son="k3c"),
                                                  dict(dedektor="ace", on="satir_sutun", pencere=9, koruma=5, yukleme=1e-1, aci=32, topla="max", son="yok")]
    kl = secilen_klasik()
    adlar = KLASIK6 + AYLAR + KLAYAR
    sigma2 = d.gurultu_gucu(BANT)
    aglar = {}
    for t in tohumlar:
        m = k.ag_kur()
        m.load_state_dict(torch.load(d.CIKTI / f"{BANT}_{A}_{t}_ag_genel.pt", map_location="cpu", weights_only=True))
        m.eval()
        aglar[("ag_genel", t)] = m
    print(f"temel14 | {len(aglar)} ağ | havuz {len(adlar)} | ayarlar {ayarlar} | gürültü gücü {sigma2:.3e}", flush=True)

    def skorla(h, kume, aile):
        parca = list(h.map(isle14, [(sigma2, kume, c, aile, ayarlar, kl) for c in range(PARCA_SAYISI)]))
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
    with cf.ProcessPoolExecutor(3) as h:
        skor, n, hedef_sayisi = skorla(h, "kal", None)
        hepsi = np.arange(n)
        esik = {a: d3.esikli(t, hepsi, 0.01) for a, t in skor.items()}
        havuzlar = dict(h6=KLASIK6, h10=KLASIK6 + AYLAR, h14=adlar)
        ozet = dict(kosul="kal", det="OZET", hedef=hedef_sayisi, tepe_snr_db=tepe_snr_db(sigma2), ayarlar=ayarlar, klasik_ayar=kl)
        for hv, havuz in havuzlar.items():
            e = {fa: en_iyi(skor, n, fa, havuz) for fa in FA}
            ozet[f"G_{hv}"] = float(e[0.1] - e[0.01])
            ozet[f"klasik_{hv}"] = {str(fa): float(e[fa]) for fa in FA}
        ozet["tek"] = {det: {str(fa): 100 * d3.yakalama(skor[(det, 0)], hepsi, d3.esikli(skor[(det, 0)], hepsi, fa)) for fa in FA}
                       for det in adlar}
        ozet["ag"] = {str(t): {str(fa): 100 * d3.yakalama(skor[("ag_genel", t)], hepsi, d3.esikli(skor[("ag_genel", t)], hepsi, fa))
                               for fa in FA} for t in tohumlar}
        satir.append(ozet)
        print(f"eşik sahneleri: G6 {ozet['G_h6']:.1f} G10 {ozet['G_h10']:.1f} | tepe SNR {ozet['tepe_snr_db']:.1f} dB ({time.time() - t0:.0f} sn)",
              flush=True)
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
                    fark = np.mean([aci[t] for t in alt_kume], 0) - np.array(a_ref)
                    alt, ust = np.percentile(fark[1:], [2.5, 97.5])
                    satir.append(dict(kosul=kosul, det="FARK", havuz=hv, tohumlar=kume_adi, olcu="fa0.01", ref=ref,
                                      fark=float(fark[0]), alt=float(alt), ust=float(ust), pd_ref=float(a_ref[0]),
                                      pd_ag=float(np.mean([aci[t][0] for t in alt_kume])), hedef=hedef_sayisi))
                    print(f"  {kosul:14s} {hv} {kume_adi} fa0.01 {ref:20s} {a_ref[0]:5.1f} ag {np.mean([aci[t][0] for t in alt_kume]):5.1f}"
                          f" fark {fark[0]:+6.1f} [{alt:+.1f}, {ust:+.1f}]", flush=True)
            print(f"değerlendirildi: {kosul} ({time.time() - t0:.0f} sn)", flush=True)
    CIKTI.mkdir(parents=True, exist_ok=True)
    json.dump(satir, open(CIKTI / "temel.json", "w", encoding="utf8"))
    print(f"bitti ({time.time() - t0:.0f} sn)", flush=True)


if __name__ == "__main__":
    main()
