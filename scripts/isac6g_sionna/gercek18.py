"""Gerçek ölçülmüş radar verisinde (JKU 77 GHz FMCW, Zenodo 21933926) hat doğrulaması (OLCUTLER18.md).

Alt komutlar (normal Python, OMP_NUM_THREADS=1 ile):
  python -X utf8 gercek18.py prep   <ölçüm>...   : ham ADC -> menzil-Doppler-anten küpleri (cikti/d18/rd/*.npy), 10 çerçevelik parçalar
  python -X utf8 gercek18.py coz    <ölçüm>...   : küplerden dedektör haritaları/tepe skorları (cikti/d18/tmp/*.pkl), kesilirse sürer
  python -X utf8 gercek18.py rapor               : eşikler, yanlış alarm ve (varsa) yakalama tabloları -> cikti/d18/sonuc.json
Ağ ve dedektör ayarları dondurulmuştur; gerçek veride hiçbir şey eğitilmez ya da ayarlanmaz.
"""
import concurrent.futures as cf
import hashlib
import json
import os
import pathlib
import pickle
import sys
import time

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent
VERI = pathlib.Path(r"C:\Users\Nurhat\veri_jku")
CIKTI = KOK / "cikti" / "d18"
RD_KLASOR = CIKTI / "rd"
TMP = CIKTI / "tmp"
A = 16
N_MENZIL, N_DOPPLER = 256, 64
OLCUMLER = {"ref": "meas_0_ref", "ref_kose": "meas_1_ref_corner", "A": "meas_2_int_A", "D": "meas_6_int_D",
            "yaya": "meas_3_int_A_pedestrian"}
PARCA_CERCEVE = 10


# ----------------------------------------------------------------------------- veri hazırlama
def rd_kupleri(x):
    """x: (512 örnek, 128 çırpı, 16 anten) gerçek ADC -> (2, 256, 64, 16) karmaşık (iki çırpı yarısı)."""
    from scipy.signal import lfilter

    x = lfilter([1.0, -1.0], [1.0], x, axis=0)                       # yüksek geçiren (belgedeki gibi)
    pencere = np.hanning(512)
    z = np.fft.fft(x * pencere[:, None, None], axis=0)[:N_MENZIL]    # tek yan bant (gerçek alıcı)
    cikti = []
    for y in (0, 1):
        k = z[:, 64 * y:64 * (y + 1), :]
        k = k - k.mean(1, keepdims=True)                             # durağan yankı bastırma (benzetimdeki D - D.mean(1))
        k = np.fft.fft(k * np.hanning(N_DOPPLER)[None, :, None], axis=1)
        cikti.append(k)
    return np.stack(cikti).astype(np.complex64)


def prep(ad):
    import scipy.io as sio

    RD_KLASOR.mkdir(parents=True, exist_ok=True)
    dosya = VERI / (OLCUMLER[ad] + ".mat")
    m = sio.loadmat(str(dosya))
    for ist in (1, 2):
        veri = m[f"data_station_{ist}"]
        for c in range(100 // PARCA_CERCEVE):
            hedef = RD_KLASOR / f"{ad}_s{ist}_{c:02d}.npy"
            if hedef.exists():
                continue
            kupler = [rd_kupleri(veri[:, :, :, f]) for f in range(PARCA_CERCEVE * c, PARCA_CERCEVE * (c + 1))]
            np.save(hedef, np.concatenate(kupler))                    # (20, 256, 64, 16): çerçeve-büyük, yarı-küçük
        print("hazır", ad, ist, flush=True)


# ----------------------------------------------------------------------------- dedektörler (dondurulmuş)
def yukle_modul():
    sys.path.insert(0, str(KOK))
    import cfar14 as c14
    import deney11 as e11

    return e11, c14


def ayarlar():
    e11, _ = yukle_modul()
    ay = e11.secilen_ayar()
    s = json.load(open(KOK / "cikti" / "d14" / "ayar_secilen.json", encoding="utf8"))
    kl = [(s[x]["on"], s[x]["pencere"], s[x]["koruma"], s[x]["tip"], s[x]["komsu"]) for x in ["ca", "go", "so", "os"]]
    return ay, kl


def isle(is_):
    """Bir 20 haritalık parça: (q (20,256,64), [14 dedektör için sahne_basi listeleri], etiketler)."""
    ad, ist, c = is_
    hedef_dosya = TMP / f"{ad}_s{ist}_{c:02d}.pkl"
    if hedef_dosya.exists():
        return pickle.load(open(hedef_dosya, "rb"))
    e11, c14 = yukle_modul()
    d3, p, k, g, a2 = e11.d3, e11.p, e11.k, e11.g, e11.a2
    p.A = g.A = A
    ay, kl = ayarlar()
    K = np.load(RD_KLASOR / f"{ad}_s{ist}_{c:02d}.npy")
    etik = {}
    ef = CIKTI / "etiket" / f"{ad}_s{ist}.json"
    if ef.exists():
        etik = json.load(open(ef, encoding="utf8"))                   # "çerçeve*2+yarı" -> [[r, d], ...]
    n = len(K)
    q = np.empty((n, N_MENZIL, N_DOPPLER), np.float32)
    adlar_n = len(g.YONTEM) + len(ay) + len(kl)
    istat = [np.empty((n, N_MENZIL, N_DOPPLER), np.float32) for _ in range(adlar_n)]
    gr = {}
    for j, a in enumerate(ay):
        gr.setdefault((a["on"], a["pencere"], a["koruma"], a["aci"]), []).append((j, a))
    for i in range(n):
        RD = K[i].astype(np.complex128)
        q[i] = k.onisle(RD)[0]
        S = list(g.istatistikler(RD))
        ayh = [None] * len(ay)
        for (on, pe, ko, aci), liste in gr.items():
            hm = a2.haritalar(RD, on, pe, ko, sorted({a["yukleme"] for _, a in liste}), aci,
                              sorted({a["topla"] for _, a in liste if a["topla"]}) or ["max"], sorted({a["son"] for _, a in liste}),
                              sorted({a["dedektor"] for _, a in liste}))
            for j, a in liste:
                ayh[j] = hm[(a["dedektor"], a["yukleme"], a["topla"], a["son"])]
        hk = c14.haritalar(RD, [tuple(x) for x in kl], g)
        tum = S + ayh + [hk[tuple(x)] for x in kl]
        for j, m in enumerate(tum):
            istat[j][i] = m
    hed = []
    for i in range(n):
        cerceve, yari = c * PARCA_CERCEVE + i // 2, i % 2
        hed.append([(int(r), int(d)) for r, d in etik.get(f"{cerceve * 2 + yari}", [])])
    sonuc = (q, hed, [d3.sahne_basi(S, hed) for S in istat])
    TMP.mkdir(parents=True, exist_ok=True)
    pickle.dump(sonuc, open(hedef_dosya, "wb"))
    return sonuc


def coz(adlar):
    t0 = time.time()
    isler = [(ad, ist, c) for ad in adlar for ist in (1, 2) for c in range(100 // PARCA_CERCEVE)]
    with cf.ProcessPoolExecutor(int(os.environ.get("ISCI", "10"))) as h:
        for i, _ in enumerate(h.map(isle, isler)):
            print(f"{i + 1}/{len(isler)} ({time.time() - t0:.0f} sn)", flush=True)


# ----------------------------------------------------------------------------- sözde etiket (yalnız yaya ölçümü; dedektörlerden bağımsız)
ETIKET_SNR_DB = 15.0          # yerel ortancanın üstünde en az bu kadar dB
SABIT_ORAN = 0.30             # çerçevelerin >= %30'unda aynı yerde (+-2) görülen tepe: girişim/sabit iz, etiket değil
SIFIR_DOPPLER = 2             # |Doppler bin (128'lik)| <= 2 dışlanır
YAKIN_MENZIL = 25             # ilk 25 menzil bini dışlanır
MENZIL_SICRAMA = 8            # bitişik etiketli çerçeveler arasında en çok bin farkı (süreklilik)


def kirpilmis_rd(y):
    """Girişim izlerini kırpan (örnek bazında sıfırlayan) tam 128 çırpılık menzil-Doppler gücü (anten ortalaması); yalnız etiket için."""
    from scipy.ndimage import binary_dilation

    P = (y ** 2).sum(-1)
    b = np.median(P, axis=1, keepdims=True)
    y = y.copy()
    y[binary_dilation(P > 6 * b, structure=np.ones((5, 1)))] = 0
    z = np.fft.fft(y * np.hanning(512)[:, None, None], axis=0)[:256]
    z = z - z.mean(1, keepdims=True)
    z = np.fft.fftshift(np.fft.fft(z * np.hanning(128)[None, :, None], axis=1), axes=1)
    return (np.abs(z) ** 2).mean(-1)


def etiket(ad):
    import scipy.io as sio
    from scipy.signal import lfilter

    (CIKTI / "etiket").mkdir(parents=True, exist_ok=True)
    m = sio.loadmat(str(VERI / (OLCUMLER[ad] + ".mat")))
    for ist in (1, 2):
        aday = []
        for f in range(100):
            y = lfilter([1.0, -1.0], [1.0], m[f"data_station_{ist}"][:, :, :, f], axis=0)
            P = kirpilmis_rd(y)
            med = np.median(P[40:200])
            Pm = P.copy()
            Pm[:, 64 - SIFIR_DOPPLER:64 + SIFIR_DOPPLER + 1] = 0
            Pm[:YAKIN_MENZIL] = 0
            i = int(np.argmax(Pm))
            aday.append((i // 128, i % 128 - 64, float(10 * np.log10(Pm.flat[i] / med))))
        # sabit/girişim izleri: çerçevelerin >= SABIT_ORAN'ında aynı yerde (+-2 bin) görülen en güçlü tepe
        sabit = []
        for r, d, _ in aday:
            sayi = sum(1 for r2, d2, _ in aday if abs(r2 - r) <= 2 and abs(d2 - d) <= 2)
            if sayi >= SABIT_ORAN * len(aday) and not any(abs(r - r3) <= 2 and abs(d - d3) <= 2 for r3, d3 in sabit):
                sabit.append((r, d))
        ok = [(f, r, d, s) for f, (r, d, s) in enumerate(aday)
              if s >= ETIKET_SNR_DB and not any(abs(r - r3) <= 2 and abs(d - d3) <= 2 for r3, d3 in sabit)]
        # süreklilik: en az bir komşu etiketli çerçeveyle (+-3 çerçeve) <= MENZIL_SICRAMA bin fark
        tutarli = [t for t in ok if any(0 < abs(t[0] - u[0]) <= 3 and abs(t[1] - u[1]) <= MENZIL_SICRAMA for u in ok)]
        sonuc = {}
        for f, r, d, s in tutarli:
            for yari in (0, 1):
                sonuc[str(f * 2 + yari)] = [[r, int(round(d / 2)) % N_DOPPLER]]      # 128'lik Doppler -> 64'lük, sıfır Doppler = 0
        json.dump(sonuc, open(CIKTI / "etiket" / f"{ad}_s{ist}.json", "w", encoding="utf8"))
        json.dump(dict(aday=aday, sabit=sabit, etiketli_cerceve=[t[0] for t in tutarli]),
                  open(CIKTI / "etiket" / f"{ad}_s{ist}_bilgi.json", "w", encoding="utf8"))
        print(f"{ad} istasyon {ist}: sabit iz {sabit}, etiketli çerçeve {len(tutarli)} {[t[0] for t in tutarli]}", flush=True)


# ----------------------------------------------------------------------------- rapor
def yukle(ad, ist):
    """Bir ölçüm/istasyon: q (200,256,64), hed (200), skor[dedektör] -> 200 sahne_basi girdisi (harita sırası: çerçeve*2+yarı)."""
    parcalar = [pickle.load(open(TMP / f"{ad}_s{ist}_{c:02d}.pkl", "rb")) for c in range(100 // PARCA_CERCEVE)]
    q = np.concatenate([x[0] for x in parcalar])
    hed = sum((x[1] for x in parcalar), [])
    skor = [sum((x[2][j] for x in parcalar), []) for j in range(len(parcalar[0][2]))]
    return q, hed, skor


def rapor(kume_adlari=("ref", "ref_kose", "A", "D", "yaya")):
    import torch

    e11, _ = yukle_modul()
    d, d3, g = e11.d, e11.d3, e11.g
    torch.set_num_threads(8)
    adlar = list(g.YONTEM) + e11.AYLAR + ["ay_ca", "ay_go", "ay_so", "ay_os"]
    aglar = []
    for t in range(1, 9):
        m = e11.k.ag_kur()
        m.load_state_dict(torch.load(d.CIKTI / f"{e11.BANT}_{A}_{t}_ag_genel.pt", map_location="cpu", weights_only=True))
        m.eval()
        aglar.append(m)
    veri = {}
    for ad in kume_adlari:
        if not all((TMP / f"{ad}_s{i}_{c:02d}.pkl").exists() for i in (1, 2) for c in range(10)):
            continue
        for ist in (1, 2):
            q, hed, skor = yukle(ad, ist)
            ag = [d3.sahne_basi(d.ag_haritasi(m, q, "cpu"), hed) for m in aglar]
            veri[(ad, ist)] = dict(hed=hed, skor={**{x: skor[j] for j, x in enumerate(adlar)}, **{f"ag{t + 1}": ag[t] for t in range(8)}})
    det = adlar + [f"ag{t + 1}" for t in range(8)]
    out = dict(adlar=adlar)

    # --- Bölüm 1: referans eşiği (girişimsiz, hedefsiz) -> diğer ölçümlerde harita başına yanlış tespit
    ref_kume = [(("ref", i)) for i in (1, 2)]
    assert all(k in veri for k in ref_kume), "ref hazır değil"
    esik = {}
    for x in det:
        tum = sum((veri[k]["skor"][x] for k in ref_kume), [])
        esik[x] = d3.esikli(tum, np.arange(len(tum)), 0.01)
    out["esik"] = {x: float(v) for x, v in esik.items()}

    def yt(ad, ist, x):
        s = veri[(ad, ist)]["skor"][x]
        return float(sum((y > esik[x]).sum() for y, _ in s) / len(s))

    out["yt"] = {f"{ad}_s{ist}": {x: yt(ad, ist, x) for x in det} for (ad, ist) in veri}
    ag_ort = lambda f: float(np.mean([f(f"ag{t + 1}") for t in range(8)]))  # noqa: E731
    print("\nBölüm 1: referans eşiğiyle harita başına yanlış tespit (hedef 0,01); ağ = 8 tohum ortalaması [min-maks]")
    for (ad, ist) in veri:
        if ad == "yaya":
            continue
        v = {x: yt(ad, ist, x) for x in det}
        ag = [v[f"ag{t + 1}"] for t in range(8)]
        havuz = {x: v[x] for x in adlar}
        en_iyi = min(havuz, key=havuz.get)
        print(f"  {ad:9s} istasyon {ist}: ağ {np.mean(ag):.3f} [{min(ag):.3f}-{max(ag):.3f}] | havuz ortanca {np.median(list(havuz.values())):.3f}, "
              f"en az {havuz[en_iyi]:.3f} ({en_iyi}), AMF {v['ay_amf']:.3f}, komsu_satir_sutun {v['komsu_satir_sutun']:.3f}")

    # --- Bölüm 2: yaya (sözde etiket); belirsiz çerçeveler dışarıda; blok yeniden örnekleme (10 çerçeve)
    if ("yaya", 1) in veri:
        rng = np.random.default_rng(18)
        out["yaya"] = {}
        for ist in (1, 2):
            v = veri[("yaya", ist)]
            hed = v["hed"]
            et = [i for i in range(200) if hed[i]]
            ilk, son = min(et) // 2, max(et) // 2
            uygun = [i for i in range(200) if hed[i] or not (ilk <= i // 2 <= son)]      # belirsiz = etiketsiz ama aralık içinde
            etli = [i for i in uygun if hed[i]]
            print(f"\nBölüm 2 yaya istasyon {ist}: etiketli çerçeve {len(etli) // 2}, hedefli harita {len(etli)}, kullanılan harita {len(uygun)}")
            skor = {x: [v["skor"][x][i] for i in uygun] for x in det}
            hepsi = np.arange(len(uygun))
            etli_i = np.array([j for j, i in enumerate(uygun) if hed[i]])
            blok = np.array([uygun[j] // 20 for j in range(len(uygun))])          # 10 çerçeve = 20 harita
            bloklar = sorted(set(blok))
            sonuc = {}
            for x in det:
                e = d3.esikli(skor[x], hepsi, 0.01)                                # yaya ölçümü kendi etiketli olmayan tepeleriyle eşit yanlış tespit
                sonuc[x] = dict(pd_fa={str(fa): d3.yakalama(skor[x], etli_i, d3.esikli(skor[x], hepsi, fa)) for fa in (0.03, 0.1, 0.2)},
                                pd_esit=d3.yakalama(skor[x], etli_i, e),
                                pd_ref=d3.yakalama(skor[x], etli_i, esik[x]),
                                yt_ref=float(sum((y > esik[x]).sum() for y, _ in skor[x]) / len(uygun)))
            ag_pd = float(np.mean([sonuc[f"ag{t + 1}"]["pd_esit"] for t in range(8)]))
            ag_pr = float(np.mean([sonuc[f"ag{t + 1}"]["pd_ref"] for t in range(8)]))
            ag_yt = float(np.mean([sonuc[f"ag{t + 1}"]["yt_ref"] for t in range(8)]))
            for fa in ("0.03", "0.1", "0.2"):                                  # ek (sonradan eklenen, betimleyici): daha gevşek eşit yanlış tespit
                ag_f = 100 * np.mean([sonuc[f"ag{t + 1}"]["pd_fa"][fa] for t in range(8)])
                hv = {x: 100 * sonuc[x]["pd_fa"][fa] for x in adlar}
                eb = max(hv, key=hv.get)
                print(f"  [ek] eşit yt {fa}: ağ {ag_f:.1f}% | havuz en iyisi {eb} {hv[eb]:.1f}% | havuz ortanca {np.median(list(hv.values())):.1f}%")
            en_iyi = max(adlar, key=lambda x: sonuc[x]["pd_esit"])
            print(f"  eşit yanlış tespit 0,01 (ölçümün kendi eşiği): ağ {100 * ag_pd:.1f}% | havuz en iyisi {en_iyi} {100 * sonuc[en_iyi]['pd_esit']:.1f}%")
            print(f"  referans eşiğiyle: ağ yakalama {100 * ag_pr:.1f}% yanlış tespit/harita {ag_yt:.3f} | AMF {100 * sonuc['ay_amf']['pd_ref']:.1f}% / {sonuc['ay_amf']['yt_ref']:.3f}"
                  f" | komsu_satir_sutun {100 * sonuc['komsu_satir_sutun']['pd_ref']:.1f}% / {sonuc['komsu_satir_sutun']['yt_ref']:.3f}")
            for x in adlar:
                print(f"    {x:20s} eşit-yt Pd {100 * sonuc[x]['pd_esit']:5.1f}%  ref-eşik Pd {100 * sonuc[x]['pd_ref']:5.1f}% yt {sonuc[x]['yt_ref']:.3f}")
            farklar = []
            for _ in range(1000):
                sec = rng.choice(bloklar, len(bloklar))
                idx = np.concatenate([np.flatnonzero(blok == b) for b in sec])
                idx_et = np.array([j for j in idx if j in set(etli_i)])
                if len(idx_et) == 0:
                    continue
                pd_ag = np.mean([d3.yakalama(skor[f"ag{t + 1}"], idx_et, d3.esikli(skor[f"ag{t + 1}"], idx, 0.01)) for t in range(8)])
                pd_ref = d3.yakalama(skor[en_iyi], idx_et, d3.esikli(skor[en_iyi], idx, 0.01))
                farklar.append(100 * (pd_ag - pd_ref))
            alt, ust = np.percentile(farklar, [2.5, 97.5])
            print(f"  D (ağ - {en_iyi}) = {100 * (ag_pd - sonuc[en_iyi]['pd_esit']):+.1f} [{alt:+.1f}, {ust:+.1f}] puan (blok yeniden örnekleme)")
            out["yaya"][f"s{ist}"] = dict(sonuc=sonuc, ag_pd_esit=ag_pd, en_iyi=en_iyi, D=float(100 * (ag_pd - sonuc[en_iyi]["pd_esit"])),
                                          alt=float(alt), ust=float(ust), ag_pd_ref=ag_pr, ag_yt_ref=ag_yt, etiketli_harita=len(etli_i), harita=len(uygun))
    json.dump(out, open(CIKTI / "sonuc.json", "w", encoding="utf8"), indent=1)


if __name__ == "__main__":
    komut = sys.argv[1]
    if komut == "rapor":
        rapor()
    if komut == "etiket":
        for ad in sys.argv[2:]:
            etiket(ad)
    if komut == "prep":
        for ad in sys.argv[2:]:
            prep(ad)
    elif komut == "coz":
        coz(sys.argv[2:])
