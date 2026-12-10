"""0,01 ölçütüyle ayarlı klasik CFAR'larla değerlendirme (OLCUTLER15.md): deney14.py akışı.

Normal Python, OMP_NUM_THREADS=1 ile:  python -X utf8 deney15.py
Dedektörler: 6 eski klasik + 4 ayarlı uyarlanabilir (d11) + 4 ayarlı klasik E (d14, ölçüt 0,03) + 4 Y (d15, ölçüt 0,01, 600 sahne) + 4 Y0 (d15, ölçüt 0,01, d14 protokolü).
d14'ün sahne parçaları (cikti/d14/deney_tmp, 14 dedektör) yeniden kullanılır; yalnız E'de olmayan Y/Y0 ayarları yeni hesaplanır.
DUMAN15=1 : 1 parça, 2 koşul, 20 yeniden örnekleme, Y/Y0 yerine d14 seçimi (yalnız hata arama; sayılar kullanılmaz). En fazla 3 işçi + ana süreçte 3 torch iş parçacığı.
Çıktı: cikti/d15/temel.json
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
import cfar14 as c14  # noqa: E402
import deney11 as e11  # noqa: E402
import deney14 as e14  # noqa: E402

DUMAN = bool(os.environ.get("DUMAN15"))
BANT, A = "f28", 16
TOHUM_RT = 9
PARCA_SAYISI = 1 if DUMAN else 20
FA = d3.FA
ANA = ["test", "genis_bant", "kismi_bant", "ton"]
AILE = ["test", "ton"] if DUMAN else ANA
AILELER = ["ca", "go", "so", "os"]
KLASIK6 = list(g.YONTEM)
AYLAR = ["ay_amf", "ay_kelly", "ay_ace", "ay_mah"]
KLE = [f"ay_{a}" for a in AILELER]            # E: d14 (0,03)
KLY = [f"y_{a}" for a in AILELER]             # Y: d15 birincil
KLY0 = [f"y0_{a}" for a in AILELER]           # Y0: d15, yalnız ölçüt değişti
CIKTI = KOK / "cikti" / ("d15_duman" if DUMAN else "d15")
TMP = CIKTI / "deney_tmp"


def yukle(ad):
    s = json.load(open(ad, encoding="utf8"))
    return [(s[x]["on"], s[x]["pencere"], s[x]["koruma"], s[x]["tip"], s[x]["komsu"]) for x in AILELER]


def ayar_kumeleri():
    e = e14.secilen_klasik()
    if DUMAN:
        return e, [("ham", 11, 5, "CA", False), ("ham", 11, 5, "GO", False), ("genel", 15, 7, "SO", True), ("ham", 15, 7, "OS50", False)], list(e)
    return e, yukle(KOK / "cikti" / "d15" / "ayar_secilen.json"), yukle(KOK / "cikti" / "d15" / "ayar_secilen_y0.json")


def isle15(is_):
    sigma2, kume, c, aile, ayarlar, kl_e, yeni_ayar = is_
    q, hed_, skor14 = e14.isle14((sigma2, kume, c, aile, ayarlar, [list(x) for x in kl_e]))      # d11 + d14 önbellekleri: 14 dedektör (6 eski + 4 ay + 4 E)
    if not yeni_ayar:
        return (q, hed_, skor14)
    ad = TMP / f"{kume}_{aile}_{c}_{hashlib.md5(json.dumps(yeni_ayar, sort_keys=True).encode()).hexdigest()[:8]}.pkl"
    if ad.exists():
        yeni = pickle.load(open(ad, "rb"))
    else:
        import torch

        torch.set_num_threads(1)
        p.A = g.A = A
        z = np.load(e14.yol(kume, c))
        H = z["yanki"][:, :A]
        hed = [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in z["hedefler"]]
        n = len(H)
        jam = None
        if aile is not None:
            sira = d1.AILE_NO[aile] - 1
            jam = np.load(KOK / "cikti" / "veri3" / BANT / f"jammer_{(1000 + 1000 * sira) // 50 + c:03d}.npz")["kanal"][:, :A]
            jam = jam / np.sqrt((np.abs(jam) ** 2).mean((1, 2), keepdims=True))
        istat = [np.empty((n, p.N, p.M), np.float32) for _ in yeni_ayar]
        for i in range(n):
            rng = np.random.default_rng([TOHUM_RT, d1.KUME_NO[kume], c, d1.AILE_NO.get(aile, 0), i])
            RD = d.sahne_rd(rng, H[i], None if jam is None else jam[i], aile, A, sigma2)
            hm = c14.haritalar(RD, [tuple(x) for x in yeni_ayar], g)
            for j, x in enumerate(yeni_ayar):
                istat[j][i] = hm[tuple(x)]
        yeni = [d3.sahne_basi(S, hed) for S in istat]
        TMP.mkdir(parents=True, exist_ok=True)
        pickle.dump(yeni, open(ad, "wb"))
    return (q, hed_, skor14 + yeni)


def main():
    import torch

    torch.set_num_threads(3)
    t0 = time.time()
    tohumlar = [1, 2, 3] if DUMAN else list(range(1, 9))
    ayarlar = e11.secilen_ayar()                  # d14 önbellek anahtarı için aynı ayarlar
    assert all((d.CIKTI / f"{BANT}_{A}_{t}_ag_genel.pt").exists() for t in tohumlar)
    kl_e, kl_y, kl_y0 = ayar_kumeleri()
    yeni_ayar = []
    for s in kl_y + kl_y0:
        if s not in kl_e and list(s) not in yeni_ayar:
            yeni_ayar.append(list(s))
    sira_yeni = {tuple(x): j for j, x in enumerate(yeni_ayar)}

    adlar = KLASIK6 + AYLAR + KLE
    yer = {a: j for j, a in enumerate(adlar)}
    for kume_ad, kl in (("y", kl_y), ("y0", kl_y0)):
        for f, s in zip(AILELER, kl):
            ad = f"{kume_ad}_{f}"
            adlar.append(ad)
            yer[ad] = 10 + kl_e.index(s) if s in kl_e else 14 + sira_yeni[tuple(s)]
    sigma2 = d.gurultu_gucu(BANT)
    aglar = {}
    for t in tohumlar:
        m = k.ag_kur()
        m.load_state_dict(torch.load(d.CIKTI / f"{BANT}_{A}_{t}_ag_genel.pt", map_location="cpu", weights_only=True))
        m.eval()
        aglar[("ag_genel", t)] = m
    print(f"temel15 | {len(aglar)} ağ | dedektör {len(adlar)} | E {kl_e}\n  Y {kl_y}\n  Y0 {kl_y0}\n  yeni hesaplanacak {len(yeni_ayar)} ayar | gürültü gücü {sigma2:.3e}", flush=True)

    def skorla(h, kume, aile):
        parca = list(h.map(isle15, [(sigma2, kume, c, aile, ayarlar, kl_e, yeni_ayar) for c in range(PARCA_SAYISI)]))
        q = np.concatenate([x[0] for x in parca])
        hed = sum((x[1] for x in parca), [])
        skor = {(det, 0): sum((x[2][yer[det]] for x in parca), []) for det in adlar}
        for anahtar, m in aglar.items():
            skor[anahtar] = d3.sahne_basi(d.ag_haritasi(m, q, "cpu"), hed)
        return skor, len(hed), sum(len(x) for x in hed)

    def en_iyi(skor, n, fa, havuz):
        hepsi = np.arange(n)
        return 100 * max(d3.yakalama(skor[(x, 0)], hepsi, d3.esikli(skor[(x, 0)], hepsi, fa)) for x in havuz)

    h6, h10 = KLASIK6, KLASIK6 + AYLAR
    havuzlar = dict(h6=h6, h10=h10, h14=h10 + KLE, h15=h10 + KLY, h15s=h10 + KLY0, hepsi=h10 + KLE + KLY + KLY0)
    satir = []
    with cf.ProcessPoolExecutor(3) as h:
        skor, n, hedef_sayisi = skorla(h, "kal", None)
        hepsi = np.arange(n)
        esik = {a: d3.esikli(t, hepsi, 0.01) for a, t in skor.items()}
        ozet = dict(kosul="kal", det="OZET", hedef=hedef_sayisi, tepe_snr_db=e14.tepe_snr_db(sigma2), ayarlar=ayarlar,
                    klasik_ayar_E=kl_e, klasik_ayar_Y=kl_y, klasik_ayar_Y0=kl_y0)
        for hv, havuz in havuzlar.items():
            e = {fa: en_iyi(skor, n, fa, havuz) for fa in FA}
            ozet[f"G_{hv}"] = float(e[0.1] - e[0.01])
            ozet[f"klasik_{hv}"] = {str(fa): float(e[fa]) for fa in FA}
        ozet["tek"] = {det: {str(fa): 100 * d3.yakalama(skor[(det, 0)], hepsi, d3.esikli(skor[(det, 0)], hepsi, fa)) for fa in FA}
                       for det in adlar}
        ozet["ag"] = {str(t): {str(fa): 100 * d3.yakalama(skor[("ag_genel", t)], hepsi, d3.esikli(skor[("ag_genel", t)], hepsi, fa))
                               for fa in FA} for t in tohumlar}
        satir.append(ozet)
        print("eşik sahneleri: " + " ".join(f"G_{hv} {ozet[f'G_{hv}']:.1f}" for hv in havuzlar) + f" | tepe SNR {ozet['tepe_snr_db']:.1f} dB ({time.time() - t0:.0f} sn)", flush=True)
        print("  eşik sahnelerinde tek dedektör 0,01 / 0,1: " + "; ".join(f"{a} {ozet['tek'][a]['0.01']:.1f}/{ozet['tek'][a]['0.1']:.1f}" for a in KLE + KLY + KLY0), flush=True)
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
            # yeniden örnekleme: ağ bir kez, referans dedektörler adıyla önbellekte (d14 ile aynı tohum ve örnekler)
            rng = np.random.default_rng(12345)
            ornek = [hepsi] + [rng.integers(0, n, n) for _ in range(20 if DUMAN else 1000)]
            aci = {t: [100 * d3.yakalama(skor[("ag_genel", t)], sec, d3.esikli(skor[("ag_genel", t)], sec, 0.01)) for sec in ornek] for t in tohumlar}
            a_ref_onb = {}

            def a_ref_(ref):
                if ref not in a_ref_onb:
                    a_ref_onb[ref] = [100 * d3.yakalama(skor[(ref, 0)], sec, d3.esikli(skor[(ref, 0)], sec, 0.01)) for sec in ornek]
                return a_ref_onb[ref]

            for hv, havuz in havuzlar.items():
                refs = {}
                for olcu, fa in [("fa0.01", 0.01), ("fa0.03", 0.03), ("fa0.1", 0.1), ("kal", None)]:
                    adaylar = list(havuz)
                    if fa is None:
                        adaylar = [x for x in adaylar if deger[(x, 0)]["yt_kal"] <= 0.02] or list(havuz)
                    refs[olcu] = max(adaylar, key=lambda x: deger[(x, 0)]["pd_kal" if fa is None else f"pd_fa{fa}"])
                for kume_adi, alt_kume in (("s3", [1, 2, 3]), ("s8", tohumlar)):
                    for olcu, fa in [("fa0.03", 0.03), ("fa0.1", 0.1), ("kal", None)]:
                        pd_ag = 100 * np.mean([deger[("ag_genel", t)]["pd_kal" if fa is None else f"pd_fa{fa}"] for t in alt_kume])
                        pd_ref = 100 * deger[(refs[olcu], 0)]["pd_kal" if fa is None else f"pd_fa{fa}"]
                        satir.append(dict(kosul=kosul, det="FARK", havuz=hv, tohumlar=kume_adi, olcu=olcu, ref=refs[olcu],
                                          fark=float(pd_ag - pd_ref), pd_ref=float(pd_ref), pd_ag=float(pd_ag)))
                ref = refs["fa0.01"]
                a_ref = a_ref_(ref)
                for kume_adi, alt_kume in (("s3", [1, 2, 3]), ("s8", tohumlar)):
                    fark = np.mean([aci[t] for t in alt_kume], 0) - np.array(a_ref)
                    alt, ust = np.percentile(fark[1:], [2.5, 97.5])
                    satir.append(dict(kosul=kosul, det="FARK", havuz=hv, tohumlar=kume_adi, olcu="fa0.01", ref=ref,
                                      fark=float(fark[0]), alt=float(alt), ust=float(ust), pd_ref=float(a_ref[0]),
                                      pd_ag=float(np.mean([aci[t][0] for t in alt_kume])), hedef=hedef_sayisi))
                    print(f"  {kosul:14s} {hv:5s} {kume_adi} fa0.01 {ref:20s} {a_ref[0]:5.1f} ag {np.mean([aci[t][0] for t in alt_kume]):5.1f}"
                          f" fark {fark[0]:+6.1f} [{alt:+.1f}, {ust:+.1f}]", flush=True)
            print(f"değerlendirildi: {kosul} ({time.time() - t0:.0f} sn)", flush=True)
    CIKTI.mkdir(parents=True, exist_ok=True)
    json.dump(satir, open(CIKTI / "temel.json", "w", encoding="utf8"))
    print(f"bitti ({time.time() - t0:.0f} sn)", flush=True)


if __name__ == "__main__":
    main()
