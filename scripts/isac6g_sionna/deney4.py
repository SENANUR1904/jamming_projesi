"""Yeni ortam sınaması (ölçütler: OLCUTLER4.md): cadde sahnesinde eğitilen kayıtlı ağlar, kampüs sahnesi, 28 GHz.

Normal Python, OMP_NUM_THREADS=1 ile:  python -X utf8 deney4.py
DUMAN=1 : 1 parça ile yalnız hata arama.
Çıktı: cikti/d4/f28.json ve cikti/d4/karar.txt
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
_tanim.loader.exec_module(d3)
d, d1, p, k, g = d3.d, d3.d1, d3.p, d3.k, d3.g

DUMAN = bool(os.environ.get("DUMAN"))
BANT, A = "f28", 16
PARCA_SAYISI = 1 if DUMAN else 20
TOHUM_KAMPUS, TOHUM_CADDE = 11, 9          # gürültü / dalga biçimi çekimi; 9: deney3'ün cadde eşiklerini aynen üretir
FA, AILE = d3.FA, d3.AILE
DORT = ["test", "genis_bant", "kismi_bant", "ton"]


def yol(veri, ad, c):
    return KOK / "cikti" / veri / BANT / f"{ad}_{c:03d}.npz"


def isle(is_):
    """deney3.isle ile aynı; veri klasörü ve rastgele tohum parametredir."""
    veri, rt_tohum, sigma2, kume, c, aile = is_
    p.A = A
    g.A = A
    z = np.load(yol(veri, kume, c))
    H = z["yanki"][:, :A]
    hed = [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in z["hedefler"]]
    n = len(H)
    jam = None
    if aile is not None:
        sira = d1.AILE_NO[aile] - 1
        jam = np.load(yol(veri, "jammer", (1000 + 1000 * sira) // 50 + c))["kanal"][:, :A]
        jam = jam / np.sqrt((np.abs(jam) ** 2).mean((1, 2), keepdims=True))
    q = np.empty((n, 2, p.N, p.M), np.float32)
    istat = [np.empty((n, p.N, p.M), np.float32) for _ in g.YONTEM]
    for i in range(n):
        rng = np.random.default_rng([rt_tohum, d1.KUME_NO[kume], c, d1.AILE_NO.get(aile, 0), i])
        RD = d.sahne_rd(rng, H[i], None if aile is None else jam[i], aile, A, sigma2)
        q[i, 0], q[i, 1] = k.onisle(RD)
        for j, S in enumerate(g.istatistikler(RD)):
            istat[j][i] = S
    return q, hed, [d3.sahne_basi(S, hed) for S in istat]


def main():
    import torch

    torch.set_num_threads(6)
    t0 = time.time()
    sigma2 = d.gurultu_gucu(BANT)
    aglar = {}
    for tohum in (1, 2, 3):
        for sira, ad in enumerate(d.AGLAR):
            m = k.ag_kur()
            m.load_state_dict(torch.load(d.CIKTI / f"{BANT}_{A}_{tohum}_{ad}.pt", map_location="cpu"))
            m.eval()
            aglar[(ad, tohum)] = (m, sira)
    print(f"gürültü gücü {sigma2:.3e} | {len(aglar)} ağ yüklendi", flush=True)

    def skorla(h, veri, rt_tohum, kume, aile):
        parca = list(h.map(isle, [(veri, rt_tohum, sigma2, kume, c, aile) for c in range(PARCA_SAYISI)]))
        q = np.concatenate([x[0] for x in parca])
        hed = sum((x[1] for x in parca), [])
        skor = {(det, 0): sum((x[2][j] for x in parca), []) for j, det in enumerate(g.YONTEM)}
        for anahtar, (m, sira) in aglar.items():
            skor[anahtar] = d3.sahne_basi(d.ag_haritasi(m, q[:, sira], "cpu"), hed)
        return skor, len(hed), sum(len(x) for x in hed)

    satir, karar = [], {}
    with cf.ProcessPoolExecutor(6) as h:
        esikler = {}
        for ad, veri, tohum in [("cadde", "veri3", TOHUM_CADDE), ("kampus", "veri4", TOHUM_KAMPUS)]:
            skor, n, _ = skorla(h, veri, tohum, "kal", None)
            esikler[ad] = {a: d3.esikli(t, np.arange(n), 0.01) for a, t in skor.items()}
            print(f"{ad} eşikleri hazır ({time.time() - t0:.0f} sn)", flush=True)
        for ad in AILE:
            aile = None if ad == "test" else ad
            skor, n, hedef_sayisi = skorla(h, "veri4", TOHUM_KAMPUS, "test", aile)
            hepsi = np.arange(n)
            deger = {}
            for anahtar, t in skor.items():
                s = dict(kosul=ad, det=anahtar[0], tohum=anahtar[1])
                for fa in FA:
                    s[f"pd_fa{fa}"] = d3.yakalama(t, hepsi, d3.esikli(t, hepsi, fa))
                for kaynak, ek in (("kampus", "kal"), ("cadde", "sokak")):
                    e = esikler[kaynak][anahtar]
                    s[f"pd_{ek}"] = d3.yakalama(t, hepsi, e)
                    s[f"yt_{ek}"] = float(sum((y > e).sum() for y, _ in t) / n)
                satir.append(s)
                deger[anahtar] = s
            ag = d3.SECIM[BANT][ad][1]
            rng = np.random.default_rng(12345)
            ornek = [hepsi] + [rng.integers(0, n, n) for _ in range(20 if DUMAN else 1000)]
            for olcu, fa, ek in [("fa0.01", 0.01, None), ("fa0.03", 0.03, None), ("fa0.1", 0.1, None),
                                 ("kal", None, "kal"), ("sokak", None, "sokak")]:
                adaylar = list(g.YONTEM)
                if ek is not None:
                    adaylar = [x for x in adaylar if deger[(x, 0)][f"yt_{ek}"] <= 0.02] or [d3.SECIM[BANT][ad][0]]
                kd = max(adaylar, key=lambda x: deger[(x, 0)][f"pd_{ek or f'fa{fa}'}"])
                fark = []
                for sec in ornek:
                    pd = []
                    for anahtar in [(kd, 0)] + [(ag, t) for t in (1, 2, 3)]:
                        e = d3.esikli(skor[anahtar], sec, fa) if ek is None else esikler["kampus" if ek == "kal" else "cadde"][anahtar]
                        pd.append(d3.yakalama(skor[anahtar], sec, e))
                    fark.append((100 * (np.mean(pd[1:]) - pd[0]), 100 * pd[0], 100 * np.mean(pd[1:])))
                alt, ust = np.percentile([x[0] for x in fark[1:]], [2.5, 97.5])
                yt_ag = float(np.mean([deger[(ag, t)][f"yt_{ek}"] for t in (1, 2, 3)])) if ek else None
                s = dict(kosul=ad, det="FARK", olcu=olcu, klasik=kd, ag=ag, fark=float(fark[0][0]), alt=float(alt),
                         ust=float(ust), pd_klasik=float(fark[0][1]), pd_ag=float(fark[0][2]), yt_ag=yt_ag,
                         yt_klasik=deger[(kd, 0)][f"yt_{ek}"] if ek else None, hedef=hedef_sayisi)
                satir.append(s)
                karar[(ad, olcu)] = s
                ekler = f" | yt ağ {yt_ag:.3f}" if ek else ""
                print(f"  {ad:15s} {olcu:7s} klasik {s['pd_klasik']:5.1f} ag {s['pd_ag']:5.1f} fark {s['fark']:+6.1f}  "
                      f"[{alt:+.1f}, {ust:+.1f}]{ekler}", flush=True)
            print(f"değerlendirildi: {ad} ({time.time() - t0:.0f} sn)", flush=True)

    cikti = KOK / "cikti" / "d4"
    cikti.mkdir(parents=True, exist_ok=True)
    ek = "_duman" if DUMAN else ""
    json.dump(satir, open(cikti / f"{BANT}{ek}.json", "w", encoding="utf8"))
    metin = []
    for ad, olcu in [("K1", "fa0.01"), ("K2", "fa0.03"), ("K3", "kal")]:
        gecen = [a for a in DORT if karar[(a, olcu)]["fark"] >= 5 and karar[(a, olcu)]["alt"] > 0
                 and (olcu != "kal" or karar[(a, olcu)]["yt_ag"] <= 0.02)]
        metin.append(f"{ad} ({olcu}): {len(gecen)}/4 koşul {gecen} -> {'GEÇTİ' if len(gecen) >= 3 else 'KALDI'}")
    pozitif = sum(karar[(a, "fa0.01")]["alt"] > 0 and karar[(a, "fa0.01")]["fark"] > 0 for a in DORT)
    k1 = metin[0].endswith("GEÇTİ")
    metin.append("Karar: " + ("üstünlük yeni ortamda korundu" if k1 else "zayıfladı" if pozitif >= 3 else "korunmadı"))
    (cikti / f"karar{ek}.txt").write_text("\n".join(metin) + "\n", encoding="utf8")
    print("\n".join(metin))
    print(f"bitti ({time.time() - t0:.0f} sn)", flush=True)


if __name__ == "__main__":
    sys.exit(main())
