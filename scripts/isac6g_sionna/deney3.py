"""Doğrulama deneyi (ölçütler: OLCUTLER3.md): kayıtlı ağlar, yeni sahneler, 16 anten.

Normal Python, OMP_NUM_THREADS=1 ile:  python -X utf8 deney3.py f28 | f7
DUMAN=1 : eski veriden 1 parça ile yalnız hata arama.
Çıktı: cikti/d3/BANT.json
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
# 'deney2' adında eski bir dosya daha var (scripts/isac6g/); doğrusu yoluyla yüklenir (alt süreçler de bu satırları çalıştırır).
_tanim = importlib.util.spec_from_file_location("deney2_sionna", KOK / "deney2.py")
d = importlib.util.module_from_spec(_tanim)
_tanim.loader.exec_module(d)
d1, p, k, g = d.d1, d.p, d.k, d.g

DUMAN = bool(os.environ.get("DUMAN"))
A = 16
YENI_TOHUM = 9                       # gürültü ve karıştırma dalga biçimi çekimi (eskide 1, 2, 3)
PARCA_SAYISI = 1 if DUMAN else 20
FA = [0.01, 0.03, 0.1]
AILE = ["test", "genis_bant", "kismi_bant", "ton", "darbeli", "menzil_seridi", "doppler_seridi"]
KS, AG_G, AG_S = "komsu_satir_sutun", "ag_genel", "ag_satir_sutun"
SECIM = {  # (klasik, ağ), eski veriden; OLCUTLER3.md
    "f28": dict(test=(KS, AG_G), genis_bant=("komsu_genel", AG_G), kismi_bant=("komsu_genel", AG_G), ton=(KS, AG_G),
                darbeli=(KS, AG_S), menzil_seridi=(KS, AG_S), doppler_seridi=(KS, AG_S)),
    "f7": dict(test=(KS, AG_G), genis_bant=("komsu_genel", AG_G), kismi_bant=("komsu_genel", AG_G),
               ton=("komsu_genel", AG_G), darbeli=(KS, AG_S), menzil_seridi=(KS, AG_S), doppler_seridi=(KS, AG_S)),
}


def yeni_yol(bant, ad, c):
    return KOK / "cikti" / ("veri2" if DUMAN else "veri3") / bant / f"{ad}_{c:03d}.npz"


def sahne_basi(S, hed):
    """Her sahne için ayrı (yanlış tepe skorları, hedef skorları): yeniden örnekleme için.

    Yanlış tepelerin yalnız en büyük 400'ü saklanır: eşik en çok 0,1/harita (1000 haritada 101. en büyük) gerektirir.
    """
    cikti = []
    for i in range(len(S)):
        y, hs, _ = p.tepeler(S[i:i + 1], hed[i:i + 1])
        cikti.append((-np.sort(-y)[:400], hs))
    return cikti


def isle(is_):
    """Bir parça: (q haritaları, hedefler, her klasik yöntem için sahne başı tepeler)."""
    bant, sigma2, kume, c, aile = is_
    p.A = A
    g.A = A
    z = np.load(yeni_yol(bant, kume, c))
    H = z["yanki"][:, :A]
    hed = [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in z["hedefler"]]
    n = len(H)
    jam = None
    if aile is not None:
        sira = d1.AILE_NO[aile] - 1
        jam = np.load(yeni_yol(bant, "jammer", (1000 + 1000 * sira) // 50 + c))["kanal"][:, :A]
        jam = jam / np.sqrt((np.abs(jam) ** 2).mean((1, 2), keepdims=True))
    q = np.empty((n, 2, p.N, p.M), np.float32)
    istat = [np.empty((n, p.N, p.M), np.float32) for _ in g.YONTEM]
    for i in range(n):
        rng = np.random.default_rng([YENI_TOHUM, d1.KUME_NO[kume], c, d1.AILE_NO.get(aile, 0), i])
        RD = d.sahne_rd(rng, H[i], None if aile is None else jam[i], aile, A, sigma2)
        q[i, 0], q[i, 1] = k.onisle(RD)
        for j, S in enumerate(g.istatistikler(RD)):
            istat[j][i] = S
    return q, hed, [sahne_basi(S, hed) for S in istat]


def esikli(tepeler, secilen, fa):
    """Seçilen sahnelerde, kendi etiketleriyle fa yanlış tespit/harita veren eşik (eski 'eşit yanlış tespit')."""
    y = np.concatenate([tepeler[i][0] for i in secilen])
    m = min(int(round(fa * len(secilen))), len(y) - 1)
    return -np.partition(-y, m)[m]


def yakalama(tepeler, secilen, esik):
    hs = np.concatenate([tepeler[i][1] for i in secilen])
    return float((hs > esik).mean())


def calistir(bant):
    import torch

    torch.set_num_threads(6)
    t0 = time.time()
    sigma2 = d.gurultu_gucu(bant)          # eski eğitim verisinden, eski deneyle aynı değer
    aglar = {}
    for tohum in (1, 2, 3):
        for sira, ad in enumerate(d.AGLAR):
            m = k.ag_kur()
            m.load_state_dict(torch.load(d.CIKTI / f"{bant}_{A}_{tohum}_{ad}.pt", map_location="cpu"))
            m.eval()
            aglar[(ad, tohum)] = (m, sira)
    print(f"{bant} | gürültü gücü {sigma2:.3e} | {len(aglar)} ağ yüklendi", flush=True)
    satir, kal_esik = [], {}
    with cf.ProcessPoolExecutor(6) as h:
        for ad in ["kal"] + AILE:
            kume = "kal" if ad == "kal" else "test"
            aile = None if ad in ("kal", "test") else ad
            parca = list(h.map(isle, [(bant, sigma2, kume, c, aile) for c in range(PARCA_SAYISI)]))
            q = np.concatenate([x[0] for x in parca])
            hed = sum((x[1] for x in parca), [])
            skor = {(det, 0): sum((x[2][j] for x in parca), []) for j, det in enumerate(g.YONTEM)}
            for anahtar, (m, sira) in aglar.items():
                skor[anahtar] = sahne_basi(d.ag_haritasi(m, q[:, sira], "cpu"), hed)
            n = len(hed)
            hepsi = np.arange(n)
            if ad == "kal":
                kal_esik = {a: esikli(t, hepsi, 0.01) for a, t in skor.items()}
                print(f"eşikler hazır ({time.time() - t0:.0f} sn)", flush=True)
                continue
            for (det, tohum), t in skor.items():
                s = dict(bant=bant, kosul=ad, det=det, tohum=tohum)
                for fa in FA:
                    s[f"pd_fa{fa}"] = yakalama(t, hepsi, esikli(t, hepsi, fa))
                s["pd_kal"] = yakalama(t, hepsi, kal_esik[(det, tohum)])
                s["yt_kal"] = float(sum((y > kal_esik[(det, tohum)]).sum() for y, _ in t) / n)
                satir.append(s)
            # seçilmiş sürümler için fark ve %95 yeniden örnekleme aralığı
            kd, ag = SECIM[bant][ad]
            rng = np.random.default_rng(12345)
            ornek = [hepsi] + [rng.integers(0, n, n) for _ in range(20 if DUMAN else 1000)]
            for olcu, fa in [("fa0.01", 0.01), ("fa0.03", 0.03), ("fa0.1", 0.1), ("kal", None)]:
                fark = []
                for sec in ornek:
                    pd = []
                    for anahtar in [(kd, 0)] + [(ag, t) for t in (1, 2, 3)]:
                        e = kal_esik[anahtar] if fa is None else esikli(skor[anahtar], sec, fa)
                        pd.append(yakalama(skor[anahtar], sec, e))
                    fark.append(100 * (np.mean(pd[1:]) - pd[0]))
                alt, ust = np.percentile(fark[1:], [2.5, 97.5])
                satir.append(dict(bant=bant, kosul=ad, det="FARK", olcu=olcu, klasik=kd, ag=ag, fark=float(fark[0]),
                                  alt=float(alt), ust=float(ust)))
                print(f"  {ad:15s} {olcu:7s} fark {fark[0]:+6.1f}  [{alt:+.1f}, {ust:+.1f}]", flush=True)
            print(f"değerlendirildi: {ad} ({time.time() - t0:.0f} sn)", flush=True)
    cikti = KOK / "cikti" / "d3"
    cikti.mkdir(parents=True, exist_ok=True)
    json.dump(satir, open(cikti / f"{bant}{'_duman' if DUMAN else ''}.json", "w", encoding="utf8"))
    print(f"bitti ({time.time() - t0:.0f} sn)", flush=True)


if __name__ == "__main__":
    calistir(sys.argv[1])
