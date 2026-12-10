"""Yerinde eğitim sınaması (ölçütler: OLCUTLER5.md): kampüste ve caddede eğitilen ağlar, yeni kampüs test sahneleri.

Normal Python, OMP_NUM_THREADS=1 ile:  python -X utf8 deney5.py
DUMAN=1 : 1 parça (veri4) ve cikti/d5_duman ağlarıyla yalnız hata arama.
Çıktı: cikti/d5/f28.json ve cikti/d5/karar.txt
"""
import concurrent.futures as cf
import importlib.util
import json
import os
import pathlib
import time

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent
_tanim = importlib.util.spec_from_file_location("deney4_sionna", KOK / "deney4.py")
d4 = importlib.util.module_from_spec(_tanim)
_tanim.loader.exec_module(d4)
d3, d, p, k, g = d4.d3, d4.d, d4.p, d4.k, d4.g

DUMAN = bool(os.environ.get("DUMAN"))
BANT, A = "f28", 16
VERI = "veri4" if DUMAN else "veri5"
CIKTI = KOK / "cikti" / ("d5_duman" if DUMAN else "d5")
PARCA_SAYISI = 1 if DUMAN else 20
TOHUM = 13                                   # eşik/test gürültüsü ve karıştırma dalga biçimi çekimi
FA, AILE, DORT = d3.FA, d3.AILE, d4.DORT


def isle(is_):
    return d4.isle(is_)


def main():
    import torch

    torch.set_num_threads(6)
    t0 = time.time()
    sigma2 = d.gurultu_gucu(BANT)
    aglar = {}
    for tohum in (1, 2, 3):
        for sira, ad in enumerate(d.AGLAR):
            for on, dosya in [("", CIKTI / f"kampus_{tohum}_{ad}.pt"), ("cadde_", d.CIKTI / f"{BANT}_{A}_{tohum}_{ad}.pt")]:
                m = k.ag_kur()
                m.load_state_dict(torch.load(dosya, map_location="cpu", weights_only=True))
                m.eval()
                aglar[(on + ad, tohum)] = (m, sira)
    print(f"gürültü gücü {sigma2:.3e} | {len(aglar)} ağ yüklendi", flush=True)

    def skorla(h, kume, aile):
        parca = list(h.map(isle, [(VERI, TOHUM, sigma2, kume, c, aile) for c in range(PARCA_SAYISI)]))
        q = np.concatenate([x[0] for x in parca])
        hed = sum((x[1] for x in parca), [])
        skor = {(det, 0): sum((x[2][j] for x in parca), []) for j, det in enumerate(g.YONTEM)}
        for anahtar, (m, sira) in aglar.items():
            skor[anahtar] = d3.sahne_basi(d.ag_haritasi(m, q[:, sira], "cpu"), hed)
        return skor, len(hed), sum(len(x) for x in hed)

    satir, karar = [], {}
    with cf.ProcessPoolExecutor(6) as h:
        skor, n, _ = skorla(h, "kal", None)
        esik = {a: d3.esikli(t, np.arange(n), 0.01) for a, t in skor.items()}
        print(f"eşikler hazır ({time.time() - t0:.0f} sn)", flush=True)
        for ad in AILE:
            skor, n, hedef_sayisi = skorla(h, "test", None if ad == "test" else ad)
            hepsi = np.arange(n)
            deger = {}
            for anahtar, t in skor.items():
                s = dict(kosul=ad, det=anahtar[0], tohum=anahtar[1])
                for fa in FA:
                    s[f"pd_fa{fa}"] = d3.yakalama(t, hepsi, d3.esikli(t, hepsi, fa))
                s["pd_kal"] = d3.yakalama(t, hepsi, esik[anahtar])
                s["yt_kal"] = float(sum((y > esik[anahtar]).sum() for y, _ in t) / n)
                satir.append(s)
                deger[anahtar] = s
            ag = d3.SECIM[BANT][ad][1]
            rng = np.random.default_rng(12345)
            ornek = [hepsi] + [rng.integers(0, n, n) for _ in range(20 if DUMAN else 1000)]
            for olcu, fa, karsi in [("fa0.01", 0.01, "klasik"), ("fa0.03", 0.03, "klasik"), ("fa0.1", 0.1, "klasik"),
                                    ("kal", None, "klasik"), ("fa0.01_cadde_agina", 0.01, "cadde_ag")]:
                if karsi == "klasik":
                    adaylar = list(g.YONTEM)
                    if fa is None:
                        adaylar = [x for x in adaylar if deger[(x, 0)]["yt_kal"] <= 0.02] or [d3.SECIM[BANT][ad][0]]
                    ref = max(adaylar, key=lambda x: deger[(x, 0)]["pd_kal" if fa is None else f"pd_fa{fa}"])
                    ref_anahtar = [(ref, 0)]
                else:
                    ref = "cadde_" + ag
                    ref_anahtar = [(ref, t) for t in (1, 2, 3)]
                ag_anahtar = [(ag, t) for t in (1, 2, 3)]
                fark = []
                for sec in ornek:
                    def pd(anahtar):
                        e = esik[anahtar] if fa is None else d3.esikli(skor[anahtar], sec, fa)
                        return d3.yakalama(skor[anahtar], sec, e)
                    a_ref = 100 * np.mean([pd(x) for x in ref_anahtar])
                    a_ag = 100 * np.mean([pd(x) for x in ag_anahtar])
                    fark.append((a_ag - a_ref, a_ref, a_ag))
                alt, ust = np.percentile([x[0] for x in fark[1:]], [2.5, 97.5])
                s = dict(kosul=ad, det="FARK", olcu=olcu, ref=ref, ag=ag, fark=float(fark[0][0]), alt=float(alt),
                         ust=float(ust), pd_ref=float(fark[0][1]), pd_ag=float(fark[0][2]), hedef=hedef_sayisi,
                         yt_ag=float(np.mean([deger[x]["yt_kal"] for x in ag_anahtar])) if fa is None else None,
                         yt_ref=deger[ref_anahtar[0]]["yt_kal"] if fa is None else None)
                satir.append(s)
                karar[(ad, olcu)] = s
                ekler = f" | yt ağ {s['yt_ag']:.3f}" if fa is None else ""
                print(f"  {ad:15s} {olcu:18s} {ref:20s} {s['pd_ref']:5.1f} ag {s['pd_ag']:5.1f} fark {s['fark']:+6.1f}  "
                      f"[{alt:+.1f}, {ust:+.1f}]{ekler}", flush=True)
            print(f"değerlendirildi: {ad} ({time.time() - t0:.0f} sn)", flush=True)

    json.dump(satir, open(CIKTI / f"{BANT}.json", "w", encoding="utf8"))
    metin, gecti = [], {}
    for ad, olcu in [("Y1", "fa0.01"), ("Y2", "fa0.03"), ("Y3", "kal"), ("Y4", "fa0.01_cadde_agina")]:
        esik_puan = 0 if ad == "Y4" else 5
        gecen = [a for a in DORT if karar[(a, olcu)]["fark"] >= esik_puan and karar[(a, olcu)]["fark"] > 0
                 and karar[(a, olcu)]["alt"] > 0 and (olcu != "kal" or karar[(a, olcu)]["yt_ag"] <= 0.02)]
        gecti[ad] = len(gecen) >= 3
        metin.append(f"{ad} ({olcu}): {len(gecen)}/4 koşul {gecen} -> {'GEÇTİ' if gecti[ad] else 'KALDI'}")
    kucuk = sum(karar[(a, "fa0.01")]["fark"] > 0 and karar[(a, "fa0.01")]["alt"] > 0 for a in DORT) >= 3
    metin.append("Karar: " + ("yerinde eğitimle üstünlük geri geliyor" if gecti["Y1"] else
                              "yerinde eğitimle küçük bir üstünlük (5 puandan az) var" if kucuk else
                              "yerinde eğitim ağı iyileştiriyor ama klasiği geçirmiyor" if gecti["Y4"] else
                              "yerinde eğitim sorunu çözmüyor"))
    (CIKTI / "karar.txt").write_text("\n".join(metin) + "\n", encoding="utf8")
    print("\n".join(metin))
    print(f"bitti ({time.time() - t0:.0f} sn)", flush=True)


if __name__ == "__main__":
    main()
