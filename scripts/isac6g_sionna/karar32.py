"""Deney 32 (OLCUTLER32.md) karar betiği: taze sahneler (veri32): E1/E2 (deney 24 ile aynı kurallar), yanlış alarm eğrisi (deney 30 B), hayalet Δ (deney 31).

  python -X utf8 karar32.py kapi    : yeniden üretim kapısı (cikti/d32_kapi ile cikti/d24/skor_{kal,test}.pkl'nin ilk 50 sahnesi birebir aynı mı)
  python -X utf8 karar32.py          : tam karar (cikti/d32 -> karar.md/json, karar32.md/json)
  python -X utf8 karar32.py duman    : hata arama (cikti/d32_duman, küçük B; sayılar kullanılmaz)
"""
import json
import os
import pathlib
import pickle
import sys

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent / "cikti"
MOD = sys.argv[1] if len(sys.argv) > 1 else "tam"
DIZIN = KOK / ("d32_duman" if MOD == "duman" else "d32")
ANA = ["test", "genis_bant", "kismi_bant", "ton"]
TUM = ANA
DUMAN = MOD == "duman"
if DUMAN:                                   # hata arama: yalnız var olan koşullar, küçük B
    ANA = [c for c in ANA if (DIZIN / f"skor_{c}.pkl").exists()]
    TUM = [c for c in TUM if (DIZIN / f"skor_{c}.pkl").exists()]
B = int(os.environ.get("B", 20 if DUMAN else 1000))
TOHUM_BS = 32032
FA = 0.01


def esik(t, secilen, fa):
    y = np.concatenate([t[i][0] for i in secilen])
    m = min(int(round(fa * len(secilen))), len(y) - 1)
    return -np.partition(-y, m)[m]


def pd_(t, secilen, e):
    hs = np.concatenate([t[i][1] for i in secilen])
    return float((hs > e).mean())


def yt(t, secilen, e):
    return float(sum((t[i][0] > e).sum() for i in secilen) / len(secilen))


def yukle(ad):
    return pickle.load(open(DIZIN / f"skor_{ad}.pkl", "rb"))


def sinif(r, sag):
    return "destekleniyor" if sag else (">=5 puan üstünlük reddedildi" if r["ust95"] < 5 else "belirsiz")


def e1e2():
    kal = yukle("kal")
    skor_k, nk, adlar, tohumlar = kal["skor"], kal["n"], kal["adlar"], kal["tohumlar"]
    havuzlar = dict(h10=list(adlar), h6=[a for a in adlar if not a.startswith("ay_")])
    agk = [("ag_genel", t) for t in tohumlar]
    rng = np.random.default_rng(TOHUM_BS)
    cikti = {}
    tum_k = np.arange(nk)
    for kosul in TUM:
        z = yukle(kosul)
        skor_t, nt = z["skor"], z["n"]
        tum_t = np.arange(nt)
        # --- nokta tahminleri
        e_ap = {det: esik(skor_t[(det, 0)], tum_t, FA) for det in adlar}          # eşit FA: test etiketli eşik
        pd_eq = {det: pd_(skor_t[(det, 0)], tum_t, e_ap[det]) for det in adlar}
        e_ag = {a: esik(skor_t[a], tum_t, FA) for a in agk}
        ag_eq = np.mean([pd_(skor_t[a], tum_t, e_ag[a]) for a in agk])
        e_kal = {det: esik(skor_k[(det, 0)], tum_k, FA) for det in adlar}
        e_kal_ag = {a: esik(skor_k[a], tum_k, FA) for a in agk}
        yt_kal = {det: yt(skor_t[(det, 0)], tum_t, e_kal[det]) for det in adlar}
        ag_kal_pd = np.mean([pd_(skor_t[a], tum_t, e_kal_ag[a]) for a in agk])
        ag_kal_yt = float(np.mean([yt(skor_t[a], tum_t, e_kal_ag[a]) for a in agk]))
        cikti[kosul] = dict(n_test=nt, hedef=int(sum(len(x[1]) for x in skor_t[(adlar[0], 0)])))
        for hv, havuz in havuzlar.items():
            ref1 = max(havuz, key=lambda x: pd_eq[x])
            adaylar = [x for x in havuz if yt_kal[x] <= 0.02] or list(havuz)
            ref2 = max(adaylar, key=lambda x: pd_(skor_t[(x, 0)], tum_t, e_kal[x]))
            # --- E1 bootstrap: test sahneleri
            d1 = []
            for _ in range(B):
                sec = rng.integers(0, nt, nt)
                r = pd_(skor_t[(ref1, 0)], sec, esik(skor_t[(ref1, 0)], sec, FA))
                a = np.mean([pd_(skor_t[x], sec, esik(skor_t[x], sec, FA)) for x in agk])
                d1.append(100 * (a - r))
            d1 = np.array(d1)
            D1 = 100 * (ag_eq - pd_eq[ref1])
            # --- E2 bootstrap: kal + test sahneleri + ağ tohumları (tam hat)
            d2, f2 = [], []
            for _ in range(B):
                sk = rng.integers(0, nk, nk)
                st = rng.integers(0, nt, nt)
                ts = rng.integers(0, len(agk), len(agk))
                r = pd_(skor_t[(ref2, 0)], st, esik(skor_k[(ref2, 0)], sk, FA))
                pa, fa_ = [], []
                for j in range(len(agk)):
                    a = agk[j]
                    e = esik(skor_k[a], sk, FA)
                    pa.append(pd_(skor_t[a], st, e))
                    fa_.append(yt(skor_t[a], st, e))
                d2.append(100 * (np.mean([pa[j] for j in ts]) - r))
                f2.append(np.mean([fa_[j] for j in ts]))
            d2, f2 = np.array(d2), np.array(f2)
            D2 = 100 * (ag_kal_pd - pd_(skor_t[(ref2, 0)], tum_t, e_kal[ref2]))
            cikti[kosul][hv] = dict(
                E1=dict(ref=ref1, pd_ref=100 * pd_eq[ref1], pd_ag=100 * ag_eq, D=D1,
                        alt95=float(np.percentile(d1, 2.5)), alt975=float(np.percentile(d1, 1.25)), ust95=float(np.percentile(d1, 97.5))),
                E2=dict(ref=ref2, pd_ref=100 * pd_(skor_t[(ref2, 0)], tum_t, e_kal[ref2]), pd_ag=100 * ag_kal_pd, D=D2,
                        alt95=float(np.percentile(d2, 2.5)), alt975=float(np.percentile(d2, 1.25)), ust95=float(np.percentile(d2, 97.5)),
                        yt_ag=ag_kal_yt, yt_ag_ust=float(np.percentile(f2, 97.5)), yt_ref=yt_kal[ref2]))
        print(f"{kosul:14s} tamam", flush=True)

    satir = []
    sonuc = {}
    for hv in ("h10", "h6"):
        for uc in ("E1", "E2"):
            def sag(kosul):
                r = cikti[kosul][hv][uc]
                ok = r["D"] >= 5 and r["alt975"] > 0
                if uc == "E2":
                    ok = ok and r["yt_ag"] <= 0.02
                return ok
            s4 = int(sum(sag(c) for c in ANA))
            s7 = int(sum(sag(c) for c in TUM))
            sonuc[f"{hv}_{uc}"] = dict(S4=s4, S7=s7)
            satir.append(f"\n### {hv} | {uc}  (S4 = {s4}/4, S7 = {s7}/7)\n")
            satir.append("| koşul | referans | ref % | ağ % | D | %95 aralık | alt sınır 1,25 | sağlandı | sınıf |" + (" ağ yanlış tespit/harita |" if uc == "E2" else ""))
            satir.append("|---|---|---|---|---|---|---|---|---|" + ("---|" if uc == "E2" else ""))
            for c in TUM:
                r = cikti[c][hv][uc]
                ek = f" {r['yt_ag']:.2f} |" if uc == "E2" else ""
                satir.append(f"| {c} | {r['ref']} | {r['pd_ref']:.1f} | {r['pd_ag']:.1f} | {r['D']:+.1f} | [{r['alt95']:+.1f}, {r['ust95']:+.1f}] | {r['alt975']:+.1f} | {'evet' if sag(c) else 'hayır'} | {sinif(r, sag(c))} |{ek}")
    metin = "\n".join(satir)
    json.dump(dict(sonuc=sonuc, ayrinti=cikti), open(DIZIN / "karar.json", "w", encoding="utf8"), ensure_ascii=False, indent=1, default=float)
    (DIZIN / "karar.md").write_text(metin, encoding="utf8")
    return satir, sonuc, cikti


# ------------------------------------------------------------------ kapı, eğri, hayalet, karar
def kapi():
    """cikti/d32_kapi (KAPI=1 deney32.py) ile deney 24 skorlarının ilk 50 sahnesi: yanlış tepe skorları (en çok 400) ve hedef skorları birebir aynı olmalı."""
    sonuc = {}
    for c in ("kal", "test"):
        a = pickle.load(open(KOK / "d32_kapi" / f"skor_{c}.pkl", "rb"))["skor"]
        b = pickle.load(open(KOK / "d24" / f"skor_{c}.pkl", "rb"))["skor"]
        assert set(a) == set(b), "anahtar kümeleri farklı"
        esit = [np.array_equal(x[0], y[0]) and np.array_equal(x[1], y[1]) for key in a for x, y in zip(a[key], b[key][:len(a[key])])]
        sonuc[c] = float(np.mean(esit))
        print(f"kapı {c}: ilk {len(next(iter(a.values())))} sahne, {len(a)} yöntem, birebir aynı oran {sonuc[c]:.6f}")
    return sonuc


def hayalet(satir, sonuc):
    import karar31 as k31

    k31.DUMAN = True          # karar31'in kendi yeniden üretim denetimi (d24/d22) bu veriye uygulanmaz; kapı ayrıdır
    k31.B = B
    k31.G0S, k31.RS = k31.G0S, k31.RS
    yol = DIZIN / "ozellik32_test.pkl"
    ilk = len(satir)
    k31.analiz("veri32", yol, satir, sonuc, TOHUM_BS + 2)
    return satir[ilk:]


def main():
    if MOD == "kapi":
        r = kapi()
        assert min(r.values()) == 1.0, "kapı geçmedi: veri32 hattı deney 24 ile aynı değil"
        print("KAPI GEÇTİ")
        return
    satir, sonuc, cikti = e1e2()
    out = {"e1e2": sonuc}
    hs = []
    # --- yanlış alarm eğrisi (deney 30 parça B'nin kodu; FA 0,01 noktası karar.json E1 ile birebir denetlenir)
    import karar30 as k30

    k30.DUMAN = False
    k30.B = B
    eg = []
    ceg = {}
    k30.parca_b("d32_duman" if DUMAN else "d32", eg, ceg, np.random.default_rng(TOHUM_BS + 1))
    out["egri"] = ceg
    # --- hayalet
    hay = {}
    hs = hayalet([], hay)
    out["hayalet"] = hay
    # --- ön kayıtlı kararlar
    k = []
    for uc in ("E1", "E2"):
        s4 = sonuc[f"h10_{uc}"]["S4"]
        k.append(f"K{1 if uc == 'E1' else 2} ({uc}, h10, D ≥ 5 ve alt sınır 1,25 > 0 olan koşul: {s4}/4; gerekli ≥ 3) → **{'YİNELENDİ' if s4 >= 3 else 'YİNELENMEDİ'}**")
    sinif_say = {"destekleniyor": 0, "reddedildi": 0, "belirsiz": 0}
    for c in ANA:
        r = cikti[c]["h10"]["E1"]
        sg = r["D"] >= 5 and r["alt975"] > 0
        sinif_say["destekleniyor" if sg else ("reddedildi" if r["ust95"] < 5 else "belirsiz")] += 1
    pozitif = sum(1 for c in ANA if cikti[c]["h10"]["E1"]["alt95"] > 0)
    k.append(f"K3 (E1, h10, sınıflar: {sinif_say}; betimleyici: D > 0 ve %95 alt sınır > 0 olan koşul {pozitif}/4)")
    s4 = sonuc["h10_E1"]["S4"]
    if s4 >= 3:
        yorum = "üstünlük yeni sahnelerde de ≥ 5 puan (E1)"
    elif sinif_say["reddedildi"] >= 3:
        yorum = "üstünlük < 5 puan: ≥ 5 puan üstünlük reddedildi (≥ 3 koşulda)"
    else:
        yorum = "belirsiz"
    k.append(f"K3 hükmü → **{yorum}**")
    fa03 = [ceg[f"B_{'d32_duman' if DUMAN else 'd32'}_h10_{c}_0.03"]["D"] for c in ANA]
    k.append(f"K4 (h10, FA 0,03, dört ana koşulda D = {', '.join(f'{x:+.1f}' for x in fa03)}; hepsi < 5) → **{'ÜSTÜNLÜK YOK (0,03)' if all(x < 5 for x in fa03) else 'en az bir koşulda D ≥ 5'}**")
    p = hay.get("veri32_h10_hayalet_yok_0.0_6")
    hucre = [hay[f"veri32_h10_hayalet_yok_{g}_{r}"] for g in k31_G0S() for r in k31_RS()]
    sayi = sum(1 for z in hucre if z["delta"] >= 4 and z["delta_alt95"] > 0)
    k.append(f"K5 (hayalet, test, h10, birincil hücre 0 dB / R=6: Δ = {p['delta']:+.1f} [{p['delta_alt95']:+.1f}, {p['delta_ust95']:+.1f}], D(hayalet_yok) = {p['D']:+.1f}; betimleyici: 15 hücrenin {sayi}'inde Δ ≥ 4 ve alt sınır > 0) → "
             f"**{'YİNELENDİ' if p['delta'] >= 4 and p['delta_alt95'] > 0 else ('YÖNÜ DOĞRULUYOR (Δ < 4)' if p['delta'] > 0 and p['delta_alt95'] > 0 else 'YİNELENMEDİ')}**")
    out["kararlar"] = k
    tum = satir + ["\n# Yanlış alarm eğrisi (deney 30 parça B yöntemi)\n"] + eg + ["\n# Hayalet taraması (deney 31 yöntemi)\n"] + hs + ["\n# Ön kayıtlı kararlar (OLCUTLER32 §3)\n"] + k
    (DIZIN / "karar32.md").write_text("\n".join(tum), encoding="utf8")
    json.dump(out, open(DIZIN / "karar32.json", "w", encoding="utf8"), ensure_ascii=False, indent=1, default=float)
    sys.stdout.reconfigure(encoding="utf8")
    print("\n".join(tum))


def k31_G0S():
    import karar31 as k31
    return k31.G0S


def k31_RS():
    import karar31 as k31
    return k31.RS


if __name__ == "__main__":
    main()
