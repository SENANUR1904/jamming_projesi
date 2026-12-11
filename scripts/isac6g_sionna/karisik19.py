"""OLCUTLER19.md: tam karışık eğitim (T) ve bir-aile-dışarıda (L_*) sınaması; temel ağ GPU'da (B).

GPU'lu ortam:  C:/Users/Nurhat/torch-gpu-venv/Scripts/python.exe -X utf8 karisik19.py KOMUT ...
  veri ARM            eğitim verisini üretir (12000 sahne; en çok 4 işçi) -> cikti/d19/egitim_ARM.npz (+ .done)
  egit ARM TOHUM      bir ağ eğitir (deney2.egit tarifi, 12 tur, CUDA)    -> cikti/d19/ARM_TOHUM.pt   (veri .done olana dek bekler)
  kosul               12 koşulun sahnelerini/klasik dedektör skorlarını hazırlar (önbellek; en çok 4 işçi)
  degerlendir         ağları değerlendirir -> cikti/d19/sonuc.json, cikti/d19/karar.md
ARM: B (saldırısız), T (11 aile), L_darbeli, L_doppler, L_chirp (T'den bir aile çıkarılmış).
SMOKE19=1 : yalnız hata arama (küçük, cikti/d19_smoke; sayılar kullanılmaz).
"""
import concurrent.futures as cf
import json
import os
import pickle
import sys
import time

import numpy as np

import deney17 as e17  # noqa: E402  (deney3/deney2/deney11/deney14/uret17 yollarını kurar)

d, d1, d3, p, k, g, u17 = e17.d, e17.d1, e17.d3, e17.p, e17.k, e17.g, e17.u17
e14, e11 = e17.e14, e17.e11
KOK, BANT, A = e17.KOK, e17.BANT, e17.A
SMOKE = bool(os.environ.get("SMOKE19"))
CIKTI = KOK / "cikti" / ("d19_smoke" if SMOKE else "d19")
TMP = KOK / "cikti" / "d19" / "deney_tmp"          # zayıf üç koşulun parça önbelleği (smoke'ta da aynı: hesap aynı)
KOSUL_TMP = CIKTI / "kosul_onbellek"
NPARCA = 2 if SMOKE else 60
NTEKRAR = 1 if SMOKE else 4
TUR = 1 if SMOKE else 12
TOHUMLAR = [1, 2, 3]

ESKI_ALTI = ["genis_bant", "kismi_bant", "ton", "darbeli", "menzil_seridi", "doppler_seridi"]
YENI = u17.YENI
TUM11 = ESKI_ALTI + YENI
ARM_AILE = dict(B=[], T=TUM11,
                L_darbeli=[a for a in TUM11 if a != "darbeli"],
                L_doppler=[a for a in TUM11 if a != "doppler_seridi"],
                L_chirp=[a for a in TUM11 if a != "chirp_hizli"])
ARM_NO = {a: i for i, a in enumerate(ARM_AILE)}
CIKARILAN = dict(L_darbeli="darbeli", L_doppler="doppler_seridi", L_chirp="chirp_hizli")
ARMLAR = list(ARM_AILE)

# koşullar: (ad, tür, aile) ; tür: ana (e14 önbelleği), zayif (yeni hesap), yeni (e17 önbelleği)
KOSULLAR = ([("saldirisiz", "ana", None), ("genis_bant", "ana", "genis_bant"), ("kismi_bant", "ana", "kismi_bant"), ("ton", "ana", "ton")]
            + [("darbeli", "zayif", "darbeli"), ("menzil_seridi", "zayif", "menzil_seridi"), ("doppler_seridi", "zayif", "doppler_seridi")]
            + [(a, "yeni", a) for a in YENI])
ANA4 = ["saldirisiz", "genis_bant", "kismi_bant", "ton"]
ZAYIF3 = ["darbeli", "menzil_seridi", "doppler_seridi"]
SAGLIKLI = (0.005, 0.02)


# ------------------------------------------------------------------ eğitim verisi
def isle_egit19(is_):
    """Bir eğitim parçası (50 sahne): q (n,N,M), hedefler, tür etiketleri."""
    sigma2, arm, c, t = is_
    p.A = g.A = A
    fam = ARM_AILE[arm]
    z = np.load(d.veri_yolu(BANT, "egitim", c))
    H = z["yanki"][:, :A]
    hed = [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in z["hedefler"]]
    n = len(H)
    q = np.empty((n, p.N, p.M), np.float32)
    tur = []
    onbellek = {}

    def kanal(dosya):
        if dosya not in onbellek:
            jm = np.load(d.veri_yolu(BANT, "jammer", dosya))["kanal"][:, :A]
            onbellek[dosya] = jm / np.sqrt((np.abs(jm) ** 2).mean((1, 2), keepdims=True))
        return onbellek[dosya]

    for i in range(n):
        rng = np.random.default_rng([19, ARM_NO[arm], c, t, i])
        aile = None if (not fam or rng.random() < 0.5) else fam[int(rng.integers(len(fam)))]
        tur.append(aile or "saldirisiz")
        if aile is None:
            RD = d.sahne_rd(rng, H[i], None, None, A, sigma2)
        elif aile in YENI:
            sira = u17.JAM_SIRA[aile]
            RD = u17.sahne_rd17(rng, H[i], kanal((1000 + 1000 * sira) // 50 + (c % 20))[i], aile, A, sigma2, d, p)
        else:
            RD = d.sahne_rd(rng, H[i], kanal(c % 20)[i], aile, A, sigma2)
        q[i] = k.onisle(RD)[0]
    return q, hed, tur


def veri(arm):
    t0 = time.time()
    sigma2 = d.gurultu_gucu(BANT)
    with cf.ProcessPoolExecutor(4) as h:
        parca = list(h.map(isle_egit19, [(sigma2, arm, c, t) for t in range(NTEKRAR) for c in range(NPARCA)]))
    q = np.concatenate([x[0] for x in parca])
    hed = sum((x[1] for x in parca), [])
    tur = sum((x[2] for x in parca), [])
    CIKTI.mkdir(parents=True, exist_ok=True)
    np.savez(CIKTI / f"egitim_{arm}.npz", q=q, hed=np.array(json.dumps(hed)), tur=np.array(tur))
    sayim = {a: tur.count(a) for a in ["saldirisiz"] + TUM11}
    (CIKTI / f"egitim_{arm}.done").write_text(json.dumps(sayim))
    print(f"{arm}: eğitim verisi hazır, {len(q)} sahne | {sayim} | {time.time() - t0:.0f} sn", flush=True)


def saglik(m, q, hed, aygit, n=200):
    """Eğitim sahnelerinde hedef merkezi logit - sahne ortancası (SONUC13'teki sağlık ölçüsü; ölü ağda ~0 ya da negatif)."""
    S = d.ag_haritasi(m, q[:n], aygit)
    fark = [S[i][r, dd] - np.median(S[i]) for i in range(n) for r, dd in hed[i]]
    return float(np.mean(fark)), float(S.std())


def egit(arm, tohum, deneme0=0):
    """deneme0=1: eğitim tohumu tohum+30 ile başlar (ölü çıkan ağın yeniden eğitimi; 'ONKAYIT SAPMASI', SONUC19'da yazılır)."""
    import torch

    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    hedef = CIKTI / f"{arm}_{tohum}.pt"
    if hedef.exists():
        print(f"{arm} tohum {tohum}: var, atlandı", flush=True)
        return
    while not (CIKTI / f"egitim_{arm}.done").exists():
        time.sleep(30)
    aygit = "cuda" if torch.cuda.is_available() else "cpu"
    z = np.load(CIKTI / f"egitim_{arm}.npz")
    q, hed = z["q"], [[tuple(x) for x in h] for h in json.loads(str(z["hed"]))]
    t0 = time.time()
    for deneme in range(deneme0, 2):
        m = d.egit(q, hed, tohum + 30 * deneme, aygit, tur=TUR)
        if float(d.ag_haritasi(m, q[:20], aygit).std()) > 1e-4:
            break
        print("  UYARI: ağ sabit çıktı veriyor, yeniden eğitiliyor", flush=True)
    fark, sd = saglik(m, q, hed, aygit)
    torch.save(m.cpu().state_dict(), hedef)
    print(f"{arm} tohum {tohum}: bitti, deneme {deneme}, eğitim tohumu {tohum + 30 * deneme}, aygıt {aygit} | hedef-ortanca logit {fark:+.2f}, çıktı sd {sd:.2f} "
          f"({time.time() - t0:.0f} sn)", flush=True)


# ------------------------------------------------------------------ koşul sahneleri (zayıf üç koşul için h14 hesabı)
def isle19w(is_):
    """Zayıf koşul parçası (deney14.isle14 ile aynı sahneler/tohumlar; 14 dedektörün hepsi): (q, hedefler, 14 sahne_basi)."""
    import hashlib
    import pickle as pk

    import torch

    sigma2, kume, c, aile, ayarlar, kl = is_
    ad = TMP / f"{kume}_{aile}_{c}_{hashlib.md5(json.dumps([ayarlar, kl], sort_keys=True).encode()).hexdigest()[:8]}.pkl"
    if ad.exists():
        return pk.load(open(ad, "rb"))
    torch.set_num_threads(1)
    p.A = g.A = A
    z = np.load(e17.yol(kume, c))
    H = z["yanki"][:, :A]
    hed = [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in z["hedefler"]]
    n = len(H)
    sira = d1.AILE_NO[aile] - 1
    jam = np.load(KOK / "cikti" / "veri3" / BANT / f"jammer_{(1000 + 1000 * sira) // 50 + c:03d}.npz")["kanal"][:, :A]
    jam = jam / np.sqrt((np.abs(jam) ** 2).mean((1, 2), keepdims=True))
    q = np.empty((n, p.N, p.M), np.float32)
    istat = [np.empty((n, p.N, p.M), np.float32) for _ in e17.ADLAR]
    gr = {}
    for j, a in enumerate(ayarlar):
        gr.setdefault((a["on"], a["pencere"], a["koruma"], a["aci"]), []).append((j, a))
    for i in range(n):
        rng = np.random.default_rng([e17.TOHUM_RT, d1.KUME_NO[kume], c, d1.AILE_NO[aile], i])
        RD = d.sahne_rd(rng, H[i], jam[i], aile, A, sigma2)
        q[i] = k.onisle(RD)[0]
        S = list(g.istatistikler(RD))
        ay = [None] * len(ayarlar)
        for (on, pe, ko, aci), liste in gr.items():
            hm = e17.a2.haritalar(RD, on, pe, ko, sorted({a["yukleme"] for _, a in liste}), aci,
                                  sorted({a["topla"] for _, a in liste if a["topla"]}) or ["max"], sorted({a["son"] for _, a in liste}),
                                  sorted({a["dedektor"] for _, a in liste}))
            for j, a in liste:
                ay[j] = hm[(a["dedektor"], a["yukleme"], a["topla"], a["son"])]
        hk = e17.c14.haritalar(RD, [tuple(x) for x in kl], g)
        for j, m in enumerate(S + ay + [hk[tuple(x)] for x in kl]):
            istat[j][i] = m
    sonuc = (q, hed, [d3.sahne_basi(S, hed) for S in istat])
    TMP.mkdir(parents=True, exist_ok=True)
    pk.dump(sonuc, open(ad, "wb"))
    return sonuc


def kosul_hazirla(h, ad, tur, aile, kume, ayarlar, kl, sigma2):
    """(q, hedefler, {det: sahne_basi}) ; önbellek cikti/d19/kosul_onbellek."""
    KOSUL_TMP.mkdir(parents=True, exist_ok=True)
    yol = KOSUL_TMP / f"{kume}_{ad}.pkl"
    if yol.exists():
        return pickle.load(open(yol, "rb"))
    npar = 1 if SMOKE else e17.PARCA_SAYISI
    gorev = [(sigma2, kume, c, aile, ayarlar, kl) for c in range(npar)]
    fn = {"ana": e14.isle14, "yeni": e17.isle17, "zayif": isle19w}[tur]
    parca = list(h.map(fn, gorev))
    q = np.concatenate([x[0] for x in parca])
    hed = sum((x[1] for x in parca), [])
    skor = {det: sum((x[2][j] for x in parca), []) for j, det in enumerate(e17.ADLAR)}
    sonuc = (q, hed, skor)
    pickle.dump(sonuc, open(yol, "wb"))
    return sonuc


def kosul_komut():
    t0 = time.time()
    ayarlar, kl = e11.secilen_ayar(), e14.secilen_klasik()
    sigma2 = d.gurultu_gucu(BANT)
    with cf.ProcessPoolExecutor(4) as h:
        kosul_hazirla(h, "kal", "ana", None, "kal", ayarlar, kl, sigma2)
        print(f"eşik sahneleri hazır ({time.time() - t0:.0f} sn)", flush=True)
        for ad, tur, aile in KOSULLAR:
            kosul_hazirla(h, ad, tur, aile, "test", ayarlar, kl, sigma2)
            print(f"koşul hazır: {ad} ({time.time() - t0:.0f} sn)", flush=True)


# ------------------------------------------------------------------ değerlendirme
def ag_yukle(ad, t):
    import torch

    m = k.ag_kur()
    yol = d.CIKTI / f"{BANT}_{A}_{t}_ag_genel.pt" if ad == "B_cpu" else CIKTI / f"{ad}_{t}.pt"
    m.load_state_dict(torch.load(yol, map_location="cpu", weights_only=True))
    return m.eval()


def havuz_ref(skor, havuz, n, fa, kal_esik=None):
    hepsi = np.arange(n)
    adaylar = list(havuz)
    puan = {x: d3.yakalama(skor[x], hepsi, d3.esikli(skor[x], hepsi, fa)) for x in adaylar}
    return max(adaylar, key=lambda x: puan[x]), puan


def pd_ornek(t, ornek, fa=0.01):
    return np.array([100 * d3.yakalama(t, s, d3.esikli(t, s, fa)) for s in ornek])


def degerlendir():
    import torch

    torch.set_num_threads(3)
    aygit = "cuda" if torch.cuda.is_available() else "cpu"
    armlar = ["B_cpu"] + ARMLAR
    aglar = {(a, t): ag_yukle(a, t).to(aygit) for a in armlar for t in TOHUMLAR}
    print(f"{len(aglar)} ağ yüklendi, aygıt {aygit}", flush=True)
    t0 = time.time()
    # eşik sahnelerinde ağ skorları ve eşikler
    qk, hk, skor_k = pickle.load(open(KOSUL_TMP / "kal_kal.pkl", "rb"))
    nk = len(hk)
    hepsi_k = np.arange(nk)
    esik = {}
    for a, m in aglar.items():
        esik[a] = d3.esikli(d3.sahne_basi(d.ag_haritasi(m, qk, aygit), hk), hepsi_k, 0.01)
    esik_dedektor = {x: d3.esikli(skor_k[x], hepsi_k, 0.01) for x in e17.ADLAR}
    print(f"eşikler hazır ({time.time() - t0:.0f} sn)", flush=True)
    sonuc = {}
    for ad, tur, aile in KOSULLAR:
        q, hed, skor = pickle.load(open(KOSUL_TMP / f"test_{ad}.pkl", "rb"))
        n = len(hed)
        hepsi = np.arange(n)
        ag_skor = {a: d3.sahne_basi(d.ag_haritasi(m, q, aygit), hed) for a, m in aglar.items()}
        rng = np.random.default_rng(12345)
        ornek = [hepsi] + [rng.integers(0, n, n) for _ in range(30 if SMOKE else 1000)]
        s = {}
        # klasik dedektörler: nokta değerleri
        for hv, havuz in dict(h14=e17.ADLAR, h6=e17.KLASIK6).items():
            ref01, p01 = havuz_ref(skor, havuz, n, 0.01)
            ref03, p03 = havuz_ref(skor, havuz, n, 0.03)
            ref10, p10 = havuz_ref(skor, havuz, n, 0.1)
            a_ref = pd_ornek(skor[ref01], ornek)
            yt_ref = float(sum((y > esik_dedektor[ref01]).sum() for y, _ in skor[ref01]) / n)
            s[hv] = dict(ref=ref01, pd_ref=float(a_ref[0]), yt_kal_ref=yt_ref,
                         pd_ref03=100 * p03[ref03], pd_ref10=100 * p10[ref10],
                         G_havuz=100 * (p10[ref10] - p01[ref01]))
            s[hv]["_a_ref"] = a_ref
        # ağlar
        pdagi, ytag = {}, {}
        for a in armlar:
            pdagi[a] = np.array([pd_ornek(ag_skor[(a, t)], ornek) for t in TOHUMLAR]).mean(0)      # (1001,)
            ytag[a] = [float(sum((y > esik[(a, t)]).sum() for y, _ in ag_skor[(a, t)]) / n) for t in TOHUMLAR]
        sat = {}
        for a in armlar:
            r = dict(pd_ag=float(pdagi[a][0]), yt_kal_ag=float(np.mean(ytag[a])), yt_kal_min=float(min(ytag[a])), yt_kal_max=float(max(ytag[a])),
                     pd03=100 * float(np.mean([d3.yakalama(ag_skor[(a, t)], hepsi, d3.esikli(ag_skor[(a, t)], hepsi, 0.03)) for t in TOHUMLAR])),
                     pd10=100 * float(np.mean([d3.yakalama(ag_skor[(a, t)], hepsi, d3.esikli(ag_skor[(a, t)], hepsi, 0.1)) for t in TOHUMLAR])),
                     pd_tohum=[100 * float(d3.yakalama(ag_skor[(a, t)], hepsi, d3.esikli(ag_skor[(a, t)], hepsi, 0.01))) for t in TOHUMLAR])
            r["G_ag"] = r["pd10"] - r["pd_ag"]
            for hv in ("h14", "h6"):
                fark = pdagi[a] - s[hv]["_a_ref"]
                alt, ust = np.percentile(fark[1:], [2.5, 97.5])
                kk = pdagi[a] - pdagi["B"]
                kalt, kust = np.percentile(kk[1:], [2.5, 97.5])
                etiket = "ag_onde" if (fark[0] >= 5 and alt > 0) else ("ag_geride" if ust < 0 else "basa_bas")
                saglikli = SAGLIKLI[0] <= r["yt_kal_ag"] <= SAGLIKLI[1]
                K = float(kk[0])
                kapanis = "kapandi" if (fark[0] >= 0 and saglikli) else ("kismen" if (K >= 10 and saglikli) else "kapanmadi")
                r[hv] = dict(D=float(fark[0]), alt=float(alt), ust=float(ust), etiket=etiket, K=K, K_alt=float(kalt), K_ust=float(kust),
                             saglikli=bool(saglikli), kapanis=kapanis,
                             D03=r["pd03"] - s[hv]["pd_ref03"], D10=r["pd10"] - s[hv]["pd_ref10"])
            sat[a] = r
        for hv in ("h14", "h6"):
            s[hv].pop("_a_ref")
        sonuc[ad] = dict(tur=tur, n=n, hedef=sum(len(x) for x in hed), havuz=s, ag=sat)
        print(f"{ad:15s} h14 ref {s['h14']['ref']:10s} {s['h14']['pd_ref']:5.1f} | " + " ".join(
            f"{a}: D {sat[a]['h14']['D']:+6.1f} yt {sat[a]['yt_kal_ag']:.3f}" for a in armlar) + f" ({time.time() - t0:.0f} sn)", flush=True)
    CIKTI.mkdir(parents=True, exist_ok=True)
    json.dump(sonuc, open(CIKTI / "sonuc.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
    karar(sonuc)


def karar(sonuc=None, hv="h14"):
    if sonuc is None:
        sonuc = json.load(open(CIKTI / "sonuc.json", encoding="utf8"))
    ks = [a for a, _, _ in KOSULLAR]
    ana_yeni = ANA4 + e17.YENI
    satir = []
    satir.append(f"# Deney 19 karar özeti (havuz {hv}; zayıf üç koşulda h14 hesaplanabildiyse; aksi halde h6 yazılır)\n")
    # tutarlılık
    fark = [abs(sonuc[c]["ag"]["B"][hv]["D"] - sonuc[c]["ag"]["B_cpu"][hv]["D"]) for c in ana_yeni]
    tutarli = float(np.mean(fark)) <= 3 and max(fark) <= 6
    satir.append(f"## Tutarlılık (B GPU - B CPU, ana dört + yeni beş koşul)\n\nort |dD| = {np.mean(fark):.2f}, en büyük = {max(fark):.2f} -> "
                 f"{'donanım farkı yok sayılır' if tutarli else 'B donanım etkisiyle değişen temel (karar yine B ye göre)'}\n")
    # tablo
    satir.append("## D(0,01) (puan; 3 tohum ort.) ve ağ yanlış tespit/harita (kal eşiği); etiket: K=ap D, kapanış durumu\n")
    baslik = "| Koşul | havuz en iyi (yak %) | " + " | ".join(ARMLAR) + " |"
    satir.append(baslik)
    satir.append("|" + "---|" * (2 + len(ARMLAR)))
    for c in ks:
        r = sonuc[c]
        cells = []
        for a in ARMLAR:
            x = r["ag"][a][hv]
            cells.append(f"{x['D']:+.1f} [{x['alt']:+.1f};{x['ust']:+.1f}] yt {r['ag'][a]['yt_kal_ag']:.3f} K {x['K']:+.1f} {x['kapanis']}")
        satir.append(f"| {c} | {r['havuz'][hv]['ref']} ({r['havuz'][hv]['pd_ref']:.1f}) | " + " | ".join(cells) + " |")
    # P1
    p1 = [c for c in ZAYIF3 if sonuc[c]["ag"]["T"][hv]["kapanis"] == "kapandi"]
    satir.append(f"\n## P1 (T, zayıf üç koşul): kapandı sayısı c = {len(p1)}  {p1}")
    satir.append("   " + ("c=3: tüm aileler görülünce zayıflık kapanıyor" if len(p1) == 3 else
                          "c=1-2: kısmen" if len(p1) else "c=0: karışık eğitim yeterli değil (eğitimde görülse bile)"))
    # P2
    kler = [sonuc[c]["ag"]["T"][hv]["K"] for c in ANA4]
    maliyet_yok = float(np.mean(kler)) >= -3 and min(kler) >= -6
    satir.append(f"\n## P2 (T, ana dört): K = " + ", ".join(f"{x:+.1f}" for x in kler) + f" (ort {np.mean(kler):+.1f}) -> {'maliyet yok' if maliyet_yok else 'maliyetli'}")
    # P3
    satir.append("\n## P3 (bir-aile-dışarıda): çıkarılan ailenin durumu")
    g_say = 0
    for arm, aile in CIKARILAN.items():
        x = sonuc[aile]["ag"][arm][hv]
        satir.append(f"- {arm} / {aile}: D {x['D']:+.1f} [{x['alt']:+.1f};{x['ust']:+.1f}], K {x['K']:+.1f}, yt {sonuc[aile]['ag'][arm]['yt_kal_ag']:.3f} "
                     f"(min {sonuc[aile]['ag'][arm]['yt_kal_min']:.3f}, maks {sonuc[aile]['ag'][arm]['yt_kal_max']:.3f}) -> {x['kapanis']}; "
                     f"T'de aynı koşul: {sonuc[aile]['ag']['T'][hv]['kapanis']} (D {sonuc[aile]['ag']['T'][hv]['D']:+.1f})")
        g_say += x["kapanis"] == "kapandi"
    satir.append(f"\ng = {g_say}/3 -> " + ("çok aileli eğitim görülmemiş aileye de genelliyor" if g_say >= 2 else
                                           "aileye bağlı" if g_say == 1 else "genelleme yok, kapanma yalnız görülen ailelerde"))
    (CIKTI / "karar.md").write_text("\n".join(satir), encoding="utf8")
    print("\n".join(satir), flush=True)


if __name__ == "__main__":
    komut = sys.argv[1]
    if komut == "veri":
        veri(sys.argv[2])
    elif komut == "egit":
        egit(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 0)
    elif komut == "saglik":                 # mevcut bir ağın sağlık ölçüsü: saglik ARM TOHUM [dosya_soneki]
        import torch
        aygit = "cuda" if torch.cuda.is_available() else "cpu"
        z = np.load(CIKTI / f"egitim_{sys.argv[2]}.npz")
        hed = [[tuple(x) for x in h] for h in json.loads(str(z["hed"]))]
        m = k.ag_kur()
        m.load_state_dict(torch.load(CIKTI / f"{sys.argv[2]}_{sys.argv[3]}{sys.argv[4] if len(sys.argv) > 4 else ''}.pt", map_location="cpu", weights_only=True))
        print(sys.argv[2:], saglik(m.eval().to(aygit), z["q"], hed, aygit), flush=True)
    elif komut == "kosul":
        kosul_komut()
    elif komut == "degerlendir":
        degerlendir()
    elif komut == "karar":
        karar()
    else:
        raise SystemExit(__doc__)
