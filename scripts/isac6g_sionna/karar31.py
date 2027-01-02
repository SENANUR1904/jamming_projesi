"""Deney 31 (OLCUTLER31.md) karar betiği: hayalet tanımı eşik taraması (veri24) ve veri3 yinelemesi.

  python -X utf8 karar31.py [duman]        (B ortam değişkeni; varsayılan 1000; çıktı cikti/d31/karar31.md/json)

Girdi: cikti/d31_veri24/skor31_test.pkl ve cikti/d31_veri3/skor31_test.pkl (deney31.py).
Yöntem, deney 28 parça F ile AYNI (oracle eşit yanlış tespit 0,01/harita, eşik için sahne başına en çok 16 yanlış tepe, referans her çekimde yeniden seçilir,
sahne yeniden örnekleme); fark: yanlış tepe sınıfı, kaydedilen sürekli özelliklerden (tm, ev) her ızgara hücresi için yeniden kurulur.
"""
import json
import os
import pathlib
import pickle
import sys

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent / "cikti"
DUMAN = len(sys.argv) > 1 and sys.argv[1] == "duman"
CIKTI = KOK / ("d31_duman" if DUMAN else "d31")
B = int(os.environ.get("B", 20 if DUMAN else 1000))
FA, TOHUM = 0.01, 31031
G0S = [-6.0, -3.0, 0.0, 3.0, 6.0]
RS = [4, 6, 8]
BIRINCIL = (0.0, 6)                       # deney 28'de kullanılan tanım
KES = 1e-6


def esik(Y, idx, K=16):
    y = Y[idx][:, :K].ravel()
    m = min(int(round(FA * len(idx))), len(y) - 1)
    return -np.partition(-y, m)[m]


def pd_(H, nh, idx, e):
    return float((H[idx] > e).sum() / nh[idx].sum())


def sinif(tm, ev, g0, r):
    """deney28.py ile aynı kural, parametreli: 1 = 2 < tm <= r (hedef yakını); 2 = tm > r ve ev >= g0 (hayalet); 0 = diğer."""
    cl = np.zeros(tm.shape, np.int8)
    cl[(tm > 2) & (tm <= r)] = 1
    cl[(tm > r) & (ev >= g0)] = 2
    return cl


def yukle(yol):
    z = pickle.load(open(yol, "rb"))
    sk, n, adlar, tohumlar = z["skor"], z["n"], z["adlar"], z["tohumlar"]
    agk = [("ag_genel", t) for t in tohumlar]
    anah = [(a, 0) for a in adlar] + agk
    K = 200
    V = {}
    for a in anah:
        y = np.full((n, K), -np.inf, np.float32)
        tm = np.full((n, K), 99, np.int16)
        ev = np.full((n, K), -999, np.float32)
        kh = max(len(x[3]) for x in sk[a])
        h = np.full((n, kh), np.nan, np.float32)
        for i, x in enumerate(sk[a]):
            y[i, :len(x[0])] = x[0]
            tm[i, :len(x[1])] = x[1]
            ev[i, :len(x[2])] = x[2]
            h[i, :len(x[3])] = x[3]
        V[a] = (y, tm, ev, h)
    return sk, n, adlar, tohumlar, agk, anah, V


def uretim_denetimi(sk, anah, ref_yol):
    z = pickle.load(open(ref_yol, "rb"))["skor"]
    esit = {a: float(np.mean([np.array_equal(x[0], y[0][:len(x[0])]) for x, y in zip(sk[a], z[a])])) for a in anah}
    return min(esit.values()), float(np.mean(list(esit.values())))


def hucreler():
    """Değerlendirilecek etiketleme hücreleri: (ad, g0, r)."""
    h = [("tum", None, None)]
    h += [("hayalet_yok", g, r) for g in G0S for r in RS]
    h += [("deterministik_yok", g, None) for g in G0S]
    return h


def analiz(ad, yol, satir, sonuc, rng_tohum):
    sk, n, adlar, tohumlar, agk, anah, V = yukle(yol)
    satir.append(f"\n## {ad}: {n} test sahnesi, {len(tohumlar)} ağ tohumu, havuz {len(adlar)} dedektör\n")
    if not DUMAN:
        ref = KOK / ("d24" if ad == "veri24" else "d22") / "skor_test.pkl"
        en, ort = uretim_denetimi(sk, anah, ref)
        satir.append(f"Yeniden üretim denetimi ({ref.parent.name}/skor_test.pkl ile, ilk 200 yanlış tepe skoru birebir aynı olan sahne oranı): en küçük {en:.4f}, ortalama {ort:.4f}\n")
        sonuc[f"{ad}_uretim"] = dict(en_kucuk=en, ort=ort)
    cells = hucreler()
    Yv = {}
    for hc in cells:
        nm, g0, r = hc
        for a in anah:
            y, tm, ev, _h = V[a]
            if nm == "tum":
                keep = np.ones(y.shape, bool)
            elif nm == "hayalet_yok":
                keep = sinif(tm, ev, g0, r) != 2
            else:
                keep = ev < g0
            t = np.where(keep, y, -np.inf)
            Yv[(hc, a)] = -np.sort(-t, axis=1)[:, :16]
    nh = {a: (~np.isnan(V[a][3])).sum(1) for a in anah}
    hp = dict(h10=list(adlar), h6=[x for x in adlar if not x.startswith("ay_")])

    def degerlendir(idx):
        cikti = {}
        for hc in cells:
            e = {a: esik(Yv[(hc, a)], idx) for a in anah}
            pdx = {a: pd_(V[a][3], nh[a], idx, e[a]) for a in anah}
            agm = 100 * np.mean([pdx[a] for a in agk])
            for hv, h in hp.items():
                r_ = max(h, key=lambda x: pdx[(x, 0)])
                cikti[(hv, hc)] = (agm - 100 * pdx[(r_, 0)], r_, agm, 100 * pdx[(r_, 0)])
        return cikti

    # --- ızgara hücrelerinde etiketlenen yanlış tepe sayısı (betimleyici): ağ 8 tohum toplamı, ağın kendi oracle eşiğinde (tüm yanlış tepeler sayılırken)
    tum = np.arange(n)
    nokta = degerlendir(tum)
    rng = np.random.default_rng(rng_tohum)
    drw = {kk: [] for kk in nokta}
    for _ in range(B):
        cik = degerlendir(rng.integers(0, n, n))
        for kk, vv in cik.items():
            drw[kk].append(vv[0])
    sonuc[f"{ad}_nokta"] = {}
    for hv in hp:
        satir.append(f"\n### {ad} | {hv}: D (puan) ve Δ = D(tüm) − D(etiketleme); [%95 aralık]; referans her çekimde yeniden seçilir\n")
        d_tum = nokta[(hv, cells[0])][0]
        satir.append(f"D(tüm) = {d_tum:+.1f} [{np.percentile(drw[(hv, cells[0])], 2.5):+.1f}, {np.percentile(drw[(hv, cells[0])], 97.5):+.1f}] "
                     f"(ref {nokta[(hv, cells[0])][1]}, ref % {nokta[(hv, cells[0])][3]:.1f}, ağ % {nokta[(hv, cells[0])][2]:.1f})\n")
        satir.append("| etiketleme | ref. hayalet eşiği (dB) | hedef yakını dış sınırı R | D | D %95 | Δ | Δ %95 | ref % | ağ % |")
        satir.append("|---|---|---|---|---|---|---|---|---|")
        for hc in cells[1:]:
            Dn, r_, agm, rp = nokta[(hv, hc)]
            dv = np.array(drw[(hv, hc)])
            delta = np.array(drw[(hv, cells[0])]) - dv
            lo, hi = np.percentile(dv, [2.5, 97.5])
            dl, dh = np.percentile(delta, [2.5, 97.5])
            dn = d_tum - Dn
            satir.append(f"| {hc[0]} | {hc[1]:+.0f} | {hc[2] if hc[2] is not None else '-'} | {Dn:+.1f} | [{lo:+.1f}, {hi:+.1f}] | **{dn:+.1f}** | [{dl:+.1f}, {dh:+.1f}] | {rp:.1f} | {agm:.1f} |")
            sonuc[f"{ad}_{hv}_{hc[0]}_{hc[1]}_{hc[2]}"] = dict(ref=r_, D=Dn, alt95=float(lo), ust95=float(hi), delta=dn, delta_alt95=float(dl), delta_ust95=float(dh))
        sonuc[f"{ad}_{hv}_tum"] = dict(D=d_tum, ref=nokta[(hv, cells[0])][1])
    return sk, V, anah, n


def karar(sonuc, satir):
    satir.append("\n# Ön kayıtlı kararlar (OLCUTLER31 §3)\n")

    def gecer(x, esikd):
        return x["delta"] >= esikd and x["delta_alt95"] > 0

    r1 = [gecer(sonuc[f"veri24_h10_hayalet_yok_{g}_{r}"], 4) for g in G0S for r in RS]
    k1 = "DAYANIKLI" if sum(r1) >= 10 else "EŞİK DUYARLI"
    satir.append(f"R1 (veri24, h10, hayalet_yok, 15 hücre; Δ ≥ 4 ve alt sınır > 0 olan hücre: {sum(r1)}/15; gerekli ≥ 10) → **{k1}**")
    r2 = [gecer(sonuc[f"veri24_h10_deterministik_yok_{g}_None"], 4) for g in G0S]
    k2 = "DAYANIKLI" if sum(r2) >= 4 else "EŞİK DUYARLI"
    satir.append(f"\nR2 (veri24, h10, deterministik_yok, 5 hücre; olan hücre: {sum(r2)}/5; gerekli ≥ 4) → **{k2}**")
    x = sonuc[f"veri3_h10_hayalet_yok_{BIRINCIL[0]}_{BIRINCIL[1]}"]
    yon = x["delta"] > 0 and x["delta_alt95"] > 0
    buy = yon and x["delta"] >= 4
    k3 = "YÖNÜ VE BÜYÜKLÜĞÜ DOĞRULUYOR" if buy else ("YÖNÜ DOĞRULUYOR (büyüklük < 4)" if yon else "YİNELENMEDİ")
    satir.append(f"\nR3 (veri3, h10, hayalet_yok, birincil hücre 0 dB / R=6; Δ = {x['delta']:+.1f} [{x['delta_alt95']:+.1f}, {x['delta_ust95']:+.1f}]) → **{k3}**")
    r4 = [sonuc[f"veri3_h10_hayalet_yok_{g}_{r}"] for g in G0S for r in RS]
    s4 = sum(1 for z in r4 if z["delta"] > 0 and z["delta_alt95"] > 0)
    satir.append(f"\nR4 (betimleyici, veri3, h10, hayalet_yok 15 hücre; Δ > 0 ve alt sınır > 0 olan hücre: {s4}/15)")
    if k1 == "DAYANIKLI" and k3.startswith("YÖNÜ"):
        b = "hayalet bastırma açıklaması tanım eşiklerine ve ikinci veri kümesine karşı dayanıklı (yön ve büyüklük ayrı yazılır)"
    elif k1 == "DAYANIKLI":
        b = "açıklama yalnız veri24'te dayanıklı; veri3'te yinelenmedi"
    else:
        b = "hayalet açıklaması tanım eşiğine duyarlı; makalede kesin ifade kurulmaz"
    satir.append(f"\nBirleşik yorum kuralı → {b}")
    sonuc["kararlar"] = dict(R1=k1, R1_sayi=int(sum(r1)), R2=k2, R2_sayi=int(sum(r2)), R3=k3, R4_sayi=int(s4), birlesik=b)


def main():
    satir, sonuc = [f"# Deney 31 (B = {B}, tohum {TOHUM}; FA {FA}/harita; eşikler için en çok 16 yanlış tepe / sahne)\n"], {}
    if DUMAN:
        analiz("veri3", KOK / "d31_veri24_duman" / "skor31_test.pkl", satir, sonuc, TOHUM)
    else:
        sk, V, anah, n = analiz("veri24", KOK / "d31_veri24" / "skor31_test.pkl", satir, sonuc, TOHUM)
        # --- deney 28 ile tutarlılık: (0 dB, R=6) sınıfları skor28_test.pkl ile birebir; D ve Δ noktaları karar28.json ile aynı
        z28 = pickle.load(open(KOK / "d28" / "skor28_test.pkl", "rb"))["skor"]
        esit = []
        for a in anah:
            y, tm, ev, _h = V[a]
            cl = sinif(tm, ev.astype(np.float32), 0.0, 6)
            for i, x in enumerate(z28[a]):
                esit.append(np.array_equal(cl[i, :len(x[1])], x[1]))
        oran = float(np.mean(esit))
        satir.append(f"\nDeney 28 ile sınıf tutarlılığı ((0 dB, R=6) sınıfı, skor28_test.pkl ile): birebir aynı sahne oranı {oran:.6f}")
        k28 = json.load(open(KOK / "d28" / "karar28.json", encoding="utf8"))
        fark1 = abs(sonuc["veri24_h10_tum"]["D"] - k28["F_test_h10_tum"]["D"])
        fark2 = abs(sonuc["veri24_h10_hayalet_yok_0.0_6"]["D"] - k28["F_test_h10_hayalet_yok"]["D"])
        fark3 = abs(sonuc["veri24_h10_hayalet_yok_0.0_6"]["delta"] - k28["F_test_h10_hayalet_yok"]["delta"])
        satir.append(f"Deney 28 F (test, h10) ile nokta farkları: D(tüm) {fark1:.2e}, D(hayalet_yok) {fark2:.2e}, Δ {fark3:.2e} (eşik {KES:.0e})")
        sonuc["tutarlilik28"] = dict(sinif_orani=oran, fark_Dtum=fark1, fark_Dhy=fark2, fark_delta=fark3)
        assert oran == 1.0 and max(fark1, fark2, fark3) < KES, "deney 28 ile tutarsız (kod hatası olabilir)"
        analiz("veri3", KOK / "d31_veri3" / "skor31_test.pkl", satir, sonuc, TOHUM + 1)
        karar(sonuc, satir)
    metin = "\n".join(satir)
    CIKTI.mkdir(parents=True, exist_ok=True)
    (CIKTI / "karar31.md").write_text(metin, encoding="utf8")
    json.dump(sonuc, open(CIKTI / "karar31.json", "w", encoding="utf8"), ensure_ascii=False, indent=1, default=float)
    sys.stdout.reconfigure(encoding="utf8")
    print(metin)


if __name__ == "__main__":
    main()
