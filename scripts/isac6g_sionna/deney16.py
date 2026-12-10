"""Ortam genellemesi (OLCUTLER16.md): cadde sahnesinde eğitilmiş ağlar + cadde sahnelerinde ayarlanmış dedektörler, HİÇ GÖRÜLMEMİŞ ortamlarda.

Normal Python, OMP_NUM_THREADS=1 ile:
    python -X utf8 deney16.py esik                 # cadde (eğitim) ortamı eşikleri: cikti/d16/sokak_esik.json (önbellekten, ucuz)
    python -X utf8 deney16.py ENV [sokak|kendi]    # ENV = M1 | E1 | F1 | A1 | K1 ...  (veri klasörleri: ORTAM sözlüğü)
Havuz h14 = 6 eski klasik + 4 ayarlı uyarlanabilir (cikti/d11/ayar_secilen.json) + 4 ayarlı klasik (cikti/d14/ayar_secilen.json);
ayarlar HİÇ değiştirilmedi, ağlar yeniden eğitilmedi (8 tohum, f28_16_t_ag_genel.pt). deney14.py akışının aynısı; fark: veri klasörü,
gürültü modu ve cadde eşikleriyle sabit-eşik ölçüsü ('sokak' alanları).
Gürültü modu: sokak = cadde gürültü gücü (d.gurultu_gucu: donanım sabit; asıl ölçü); kendi = ortamın kendi 50 ayar sahnesinden aynı 14 dB kuralıyla
(SNR eşlemeli; ikincil ölçü, deney9.gurultu_gucu ile aynı kural).
DUMAN=1 : 1 parça, yalnız hata arama / hız ölçümü (sayılar kullanılmaz).  NPARCA=k : 50'lik parça sayısı (varsayılan 20 = 1000 sahne).
Çıktı: cikti/d16/ENV_MOD.json ; parça önbelleği cikti/d16/ENV_MOD/tmp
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
import deney14 as e14  # noqa: E402

DUMAN = bool(os.environ.get("DUMAN"))
BANT, A = "f28", 16
TOHUM_RT = 16                                   # bu deneyin gürültü / dalga biçimi çekimi (cadde: 9, Munich eski deney: 17)
PARCA_SAYISI = 1 if DUMAN else int(os.environ.get("NPARCA", 20))
FA = d3.FA
ANA = ["test", "genis_bant", "kismi_bant", "ton"]
AILE = ["test", "ton"] if DUMAN else ANA
KLASIK6 = list(g.YONTEM)
AYLAR = ["ay_amf", "ay_kelly", "ay_ace", "ay_mah"]
KLAYAR = ["ay_ca", "ay_go", "ay_so", "ay_os"]
ADLAR = KLASIK6 + AYLAR + KLAYAR
ORTAM = {"M1": KOK / "cikti" / "veri9" / "M1" / "f28"}                       # Munich: eski veri (uret9.py, ayni uretici)
for _e in ("E1", "E2", "F1", "F2", "A1", "K1", "K2"):                          # uret16.py ciktilari
    ORTAM[_e] = KOK / "cikti" / "veri16" / _e / "f28"
CIKTI = KOK / "cikti" / ("d16_duman" if DUMAN else "d16")
TMP = CIKTI                                                                    # ENV_MOD/tmp alt klasorune yazilir


def ortam_yolu(env, ad_, c):
    return ORTAM[env] / f"{ad_}_{c:03d}.npz"


def kendi_gurultu(env):
    """deney9.gurultu_gucu ile aynı kural: ortamın 50 ayar sahnesinden 4 antende ortanca hedef tepe SNR'ı 14 dB."""
    N, M = p.N, p.M
    W = np.outer(np.hanning(N), np.hanning(M))
    W /= np.sqrt((W ** 2).mean())
    z = np.load(ortam_yolu(env, "egitim", 0))
    tepe = []
    for H, h in zip(z["yanki"], z["hedefler"]):
        D = H[:4] - H[:4].mean(2, keepdims=True)
        P = (np.abs(np.fft.ifft(np.fft.fft(D * W[None], axis=2), axis=1) * np.sqrt(N / M)) ** 2).sum(0)
        for r, dd, _, _ in json.loads(str(h)):
            tepe.append(P[np.ix_([(r + a) % N for a in (-1, 0, 1)], [(dd + b) % M for b in (-1, 0, 1)])].max())
    return float(np.median(tepe) / (4 * 10 ** 1.4))


def tepe_snr_db(env, sigma2):
    """Ortamın 'kal' sahnelerinde, verilen gürültü gücüyle, 4 antende ortanca hedef tepe SNR'ı (dB)."""
    N, M = p.N, p.M
    W = np.outer(np.hanning(N), np.hanning(M))
    W /= np.sqrt((W ** 2).mean())
    z = np.load(ortam_yolu(env, "kal", 0))
    tepe = []
    for H, h in zip(z["yanki"], z["hedefler"]):
        D = H[:4] - H[:4].mean(2, keepdims=True)
        P = (np.abs(np.fft.ifft(np.fft.fft(D * W[None], axis=2), axis=1) * np.sqrt(N / M)) ** 2).sum(0)
        for r, dd, _, _ in json.loads(str(h)):
            tepe.append(P[np.ix_([(r + a) % N for a in (-1, 0, 1)], [(dd + b) % M for b in (-1, 0, 1)])].max())
    return float(10 * np.log10(np.median(tepe) / (4 * sigma2)))


def isle16(is_):
    env, mod, sigma2, kume, c, aile, ayarlar, kl = is_
    TMPD = CIKTI / f"{env}_{mod}" / "tmp"
    ad = TMPD / f"{kume}_{aile}_{c}.pkl"
    if ad.exists():
        return pickle.load(open(ad, "rb"))
    import torch

    torch.set_num_threads(1)
    p.A = g.A = A
    z = np.load(ortam_yolu(env, kume, c))
    H = z["yanki"][:, :A]
    hed = [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in z["hedefler"]]
    n = len(H)
    jam = None
    if aile is not None:
        sira = d1.AILE_NO[aile] - 1
        jam = np.load(ortam_yolu(env, "jammer", (1000 + 1000 * sira) // 50 + c))["kanal"][:, :A]
        jam = jam / np.sqrt((np.abs(jam) ** 2).mean((1, 2), keepdims=True))
    q = np.empty((n, p.N, p.M), np.float32)
    istat = [np.empty((n, p.N, p.M), np.float32) for _ in ADLAR]
    gr = {}
    for j, a in enumerate(ayarlar):
        gr.setdefault((a["on"], a["pencere"], a["koruma"], a["aci"]), []).append((j, a))
    for i in range(n):
        rng = np.random.default_rng([TOHUM_RT, d1.KUME_NO[kume], c, d1.AILE_NO.get(aile, 0), i])
        RD = d.sahne_rd(rng, H[i], None if jam is None else jam[i], aile, A, sigma2)
        q[i] = k.onisle(RD)[0]                              # ag_genel girdisi (genel beyazlatma)
        S = list(g.istatistikler(RD))
        ay = [None] * len(ayarlar)
        for (on, pe, ko, aci), liste in gr.items():
            hm = a2.haritalar(RD, on, pe, ko, sorted({a["yukleme"] for _, a in liste}), aci,
                              sorted({a["topla"] for _, a in liste if a["topla"]}) or ["max"], sorted({a["son"] for _, a in liste}),
                              sorted({a["dedektor"] for _, a in liste}))
            for j, a in liste:
                ay[j] = hm[(a["dedektor"], a["yukleme"], a["topla"], a["son"])]
        hm = c14.haritalar(RD, [tuple(x) for x in kl], g)
        kla = [hm[tuple(x)] for x in kl]
        for j, m in enumerate(S + ay + kla):
            istat[j][i] = m
    sonuc = (q, hed, [d3.sahne_basi(S, hed) for S in istat])
    TMPD.mkdir(parents=True, exist_ok=True)
    pickle.dump(sonuc, open(ad, "wb"))
    return sonuc


def aglari_yukle(tohumlar):
    import torch

    aglar = {}
    for t in tohumlar:
        m = k.ag_kur()
        m.load_state_dict(torch.load(d.CIKTI / f"{BANT}_{A}_{t}_ag_genel.pt", map_location="cpu", weights_only=True))
        m.eval()
        aglar[("ag_genel", t)] = m
    return aglar


def sokak_esik():
    """Cadde (eğitim ortamı) 'kal' sahnelerinden her dedektör ve her ağ tohumu için eşikler (0,01 / 0,03 / 0,1 yanlış tespit/harita).

    deney14'ün önbelleğindeki cadde parçaları yeniden kullanılır (yeniden hesaplama yok); bu eşikler hedef ortama AYNEN taşınır.
    """
    import torch

    torch.set_num_threads(3)
    ayarlar, kl = e11.secilen_ayar(), e14.secilen_klasik()
    sigma2 = d.gurultu_gucu(BANT)
    aglar = aglari_yukle(range(1, 9))
    parca = [e14.isle14((sigma2, "kal", c, None, ayarlar, kl)) for c in range(20)]        # önbellekten
    q = np.concatenate([x[0] for x in parca])
    hed = sum((x[1] for x in parca), [])
    skor = {(det, 0): sum((x[2][j] for x in parca), []) for j, det in enumerate(ADLAR)}
    for anahtar, m in aglar.items():
        skor[anahtar] = d3.sahne_basi(d.ag_haritasi(m, q, "cpu"), hed)
    n = len(hed)
    hepsi = np.arange(n)
    cikti = {f"{a[0]}|{a[1]}": {str(fa): float(d3.esikli(t, hepsi, fa)) for fa in FA} for a, t in skor.items()}
    # cadde testinde (aynı eşik) gerçekleşen yanlış tespit/harita: kontrol (d14 temel.json'daki yt_kal ile örtüşmeli)
    json.dump(dict(esik=cikti, harita=n, sigma2=sigma2), open(KOK / "cikti" / "d16" / "sokak_esik.json", "w"))
    print("cadde eşikleri yazıldı:", len(cikti), "kayıt;", n, "harita", flush=True)


def main(env, mod):
    import torch

    torch.set_num_threads(3)
    t0 = time.time()
    tohumlar = list(range(1, 9)) if not DUMAN else [1, 2, 3]
    ayarlar, kl = e11.secilen_ayar(), e14.secilen_klasik()
    sigma2_sokak = d.gurultu_gucu(BANT)
    sigma2 = sigma2_sokak if mod == "sokak" else kendi_gurultu(env)
    se = json.load(open(KOK / "cikti" / "d16" / "sokak_esik.json", encoding="utf8"))["esik"]
    aglar = aglari_yukle(tohumlar)
    print(f"deney16 {env}/{mod} | {len(aglar)} ağ | havuz {len(ADLAR)} | gürültü gücü {sigma2:.3e} (cadde {sigma2_sokak:.3e}, "
          f"fark {10 * np.log10(sigma2_sokak / sigma2):+.1f} dB) | parça {PARCA_SAYISI}", flush=True)

    def skorla(h, kume, aile):
        parca = list(h.map(isle16, [(env, mod, sigma2, kume, c, aile, ayarlar, kl) for c in range(PARCA_SAYISI)]))
        q = np.concatenate([x[0] for x in parca])
        hed = sum((x[1] for x in parca), [])
        skor = {(det, 0): sum((x[2][j] for x in parca), []) for j, det in enumerate(ADLAR)}
        for anahtar, m in aglar.items():
            skor[anahtar] = d3.sahne_basi(d.ag_haritasi(m, q, "cpu"), hed)
        return skor, len(hed), sum(len(x) for x in hed)

    def en_iyi(skor, n, fa, havuz):
        hepsi = np.arange(n)
        return 100 * max(d3.yakalama(skor[(x, 0)], hepsi, d3.esikli(skor[(x, 0)], hepsi, fa)) for x in havuz)

    satir = []
    with cf.ProcessPoolExecutor(int(os.environ.get("ISCI", 3))) as h:
        skor, n, hedef_sayisi = skorla(h, "kal", None)
        hepsi = np.arange(n)
        esik = {a: d3.esikli(t, hepsi, 0.01) for a, t in skor.items()}
        havuzlar = dict(h6=KLASIK6, h10=KLASIK6 + AYLAR, h14=ADLAR)
        ozet = dict(kosul="kal", det="OZET", env=env, mod=mod, hedef=hedef_sayisi, tepe_snr_db=tepe_snr_db(env, sigma2),
                    tepe_snr_db_sokak_gurultusu=tepe_snr_db(env, sigma2_sokak), sigma2=sigma2, sigma2_sokak=sigma2_sokak)
        for hv, havuz in havuzlar.items():
            e = {fa: en_iyi(skor, n, fa, havuz) for fa in FA}
            ozet[f"G_{hv}"] = float(e[0.1] - e[0.01])
            ozet[f"klasik_{hv}"] = {str(fa): float(e[fa]) for fa in FA}
        ozet["tek"] = {det: {str(fa): 100 * d3.yakalama(skor[(det, 0)], hepsi, d3.esikli(skor[(det, 0)], hepsi, fa)) for fa in FA}
                       for det in ADLAR}
        ozet["ag"] = {str(t): {str(fa): 100 * d3.yakalama(skor[("ag_genel", t)], hepsi, d3.esikli(skor[("ag_genel", t)], hepsi, fa))
                               for fa in FA} for t in tohumlar}
        # cadde eşikleri hedef ortamın kal sahnelerinde: yanlış tespit/harita (kalibrasyon kayması), 0,01 hedef
        ozet["kal_sokak_esikli_yt"] = {f"{a[0]}|{a[1]}": float(sum((y > se[f"{a[0]}|{a[1]}"]["0.01"]).sum() for y, _ in t) / n)
                                       for a, t in skor.items()}
        satir.append(ozet)
        print(f"eşik sahneleri: G6 {ozet['G_h6']:.1f} G10 {ozet['G_h10']:.1f} G14 {ozet['G_h14']:.1f} | tepe SNR {ozet['tepe_snr_db']:.1f} dB "
              f"(cadde gürültüsüyle {ozet['tepe_snr_db_sokak_gurultusu']:.1f}) ({time.time() - t0:.0f} sn)", flush=True)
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
                es = se[f"{anahtar[0]}|{anahtar[1]}"]
                for fa in FA:                                   # CADDE eşikleri hedef ortamda
                    s[f"pd_sokak{fa}"] = d3.yakalama(t, hepsi, es[str(fa)])
                    s[f"yt_sokak{fa}"] = float(sum((y > es[str(fa)]).sum() for y, _ in t) / n)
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
            yt_ag = np.mean([deger[("ag_genel", t)]["yt_sokak0.01"] for t in tohumlar])
            print(f"   cadde eşiğiyle ağ yanlış tespit/harita {yt_ag:.4f} (hedef 0,01), yakalama "
                  f"{100 * np.mean([deger[('ag_genel', t)]['pd_sokak0.01'] for t in tohumlar]):.1f}", flush=True)
            print(f"değerlendirildi: {kosul} ({time.time() - t0:.0f} sn)", flush=True)
    CIKTI.mkdir(parents=True, exist_ok=True)
    json.dump(satir, open(CIKTI / f"{env}_{mod}.json", "w", encoding="utf8"))
    print(f"bitti ({time.time() - t0:.0f} sn)", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "esik":
        sokak_esik()
    else:
        main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "sokak")
