"""Deney 25 (OLCUTLER25.md): deney 24 ham skorlarından yöntem başına tek sabit yapılandırma + oracle/sabit eşik tabloları.

  python -X utf8 karar25.py [klasör]      (varsayılan cikti/d24; çıktı cikti/d25/)
Keşifsel yeniden çözümleme; yeni sahne/ağ/dedektör çalıştırılmaz.
"""
import json
import pathlib
import pickle
import sys

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent / "cikti"
GIRDI = KOK / (sys.argv[1] if len(sys.argv) > 1 else "d24")
CIKTI = KOK / "d25"
ANA = ["test", "genis_bant", "kismi_bant", "ton"]
TUM = ANA + ["darbeli", "menzil_seridi", "doppler_seridi"]
AILELER = ["tek", "komsu", "ikikat"]
import os
B, FA, TOHUM, SINIR = int(os.environ.get("B", 1000)), 0.01, 25025, 0.02


def doldur(t):
    """Sahne başı (yanlış tepe skorları en çok 400, hedef skorları) -> dolgulu dizi (yanlış tepe dolgusu -inf, hedef dolgusu NaN)."""
    n = len(t)
    Y = np.full((n, 400), -np.inf, np.float32)
    H = np.full((n, max(len(x[1]) for x in t)), np.nan, np.float32)   # NaN = dolgu; -inf = kaçırılan hedef (sayılır)
    for i, (y, hs) in enumerate(t):
        Y[i, :len(y)] = y
        H[i, :len(hs)] = hs
    return Y, H


def esik(Y, sec):
    y = Y[sec].ravel()
    m = min(int(round(FA * len(sec))), len(y) - 1)
    return np.partition(-y, m)[m] * -1


def main():
    kal = pickle.load(open(GIRDI / "skor_kal.pkl", "rb"))
    adlar, tohumlar, nk = kal["adlar"], kal["tohumlar"], kal["n"]
    anah = [(a, 0) for a in adlar] + [("ag_genel", t) for t in tohumlar]
    Yk = {a: doldur(kal["skor"][a])[0] for a in anah}
    Hk = {a: doldur(kal["skor"][a])[1] for a in anah}
    Yt, Ht, nt = {}, {}, {}
    for c in TUM:
        z = pickle.load(open(GIRDI / f"skor_{c}.pkl", "rb"))
        nt[c] = z["n"]
        for a in anah:
            Yt[(c, a)], Ht[(c, a)] = doldur(z["skor"][a])
    tum = np.arange(nk)
    # --- seçim: yalnız kal sahnelerinde, örnek içi
    e_tam = {a: esik(Yk[a], tum) for a in anah}
    pd_kal = {a: float((Hk[a] > e_tam[a]).sum() / (~np.isnan(Hk[a])).sum()) for a in anah}
    aile_sec = {}
    for f in AILELER:
        aday = [f"{f}_genel", f"{f}_satir_sutun"]
        aile_sec[f] = max(aday, key=lambda x: pd_kal[(x, 0)])
    h6 = [a for a in adlar if not a.startswith("ay_")]
    ref = dict(h6=max(h6, key=lambda x: pd_kal[(x, 0)]), h10=max(adlar, key=lambda x: pd_kal[(x, 0)]))
    print("kal yakalaması:", {a[0]: round(100 * v, 1) for a, v in pd_kal.items() if a[1] == 0})
    print("aile seçimi:", aile_sec, "| referans:", ref, flush=True)

    rng = np.random.default_rng(TOHUM)
    nd = len(tohumlar)
    # nokta tahmini (B=0) + B çekim
    sonuc_pd = {c: {a: [] for a in anah} for c in TUM}
    sonuc_yt = {c: {a: [] for a in anah} for c in TUM}
    ts_list = []
    for b in range(B + 1):
        sk = tum if b == 0 else rng.integers(0, nk, nk)
        st = {c: (np.arange(nt[c]) if b == 0 else rng.integers(0, nt[c], nt[c])) for c in TUM}
        ts_list.append(np.arange(nd) if b == 0 else rng.integers(0, nd, nd))
        e = {a: esik(Yk[a], sk) for a in anah}
        for c in TUM:
            for a in anah:
                Y, H = Yt[(c, a)], Ht[(c, a)]
                cy = (Y > e[a]).sum(1)
                ch = (H > e[a]).sum(1)
                nh = (~np.isnan(H)).sum(1)
                s = st[c]
                sonuc_pd[c][a].append(ch[s].sum() / nh[s].sum())
                sonuc_yt[c][a].append(cy[s].sum() / len(s))
        if b % 100 == 0:
            print(f"çekim {b}/{B}", flush=True)
    ts = np.array(ts_list)                                   # (B+1, nd)
    agk = [("ag_genel", t) for t in tohumlar]
    P, Yt_ = {}, {}
    for c in TUM:
        for a in anah:
            P[(c, a)] = 100 * np.array(sonuc_pd[c][a])
            Yt_[(c, a)] = np.array(sonuc_yt[c][a])
        agP = np.stack([P[(c, a)] for a in agk], 1)          # (B+1, nd)
        agY = np.stack([Yt_[(c, a)] for a in agk], 1)
        P[(c, "ag")] = np.take_along_axis(agP, ts, 1).mean(1)
        Yt_[(c, "ag")] = np.take_along_axis(agY, ts, 1).mean(1)

    def ozet(v):
        return float(v[0]), float(np.percentile(v[1:], 2.5)), float(np.percentile(v[1:], 97.5)), float(np.percentile(v[1:], 1.25))

    metin = []
    metin.append("## Seçimler (yalnız kal sahnelerinde, karıştırıcısız, 0,01 noktası)\n")
    metin.append("| yöntem | kal yakalaması % |\n|---|---|")
    for a in adlar:
        metin.append(f"| {a} | {100 * pd_kal[(a, 0)]:.1f} |")
    metin.append(f"| ag_genel (8 tohum ortalaması) | {100 * np.mean([pd_kal[x] for x in agk]):.1f} |")
    metin.append("\nAile içi tek yapılandırma: " + ", ".join(f"{f} → **{v}**" for f, v in aile_sec.items()))
    metin.append(f"\nTek referans: h6 → **{ref['h6']}**, h10 → **{ref['h10']}**\n")

    metin.append("## Tablo A — sabit eşikte (kal'dan 0,01/harita) yakalama % [%95 aralık] / yanlış tespit/harita\n")
    metin.append("| yöntem | " + " | ".join(TUM) + " |")
    metin.append("|---|" + "---|" * len(TUM))
    for a in adlar + ["ag"]:
        hücre = []
        for c in TUM:
            k = (c, (a, 0)) if a != "ag" else (c, "ag")
            p, lo, hi, _ = ozet(P[k])
            y = Yt_[k][0]
            hücre.append(f"{p:.1f} [{lo:.1f}, {hi:.1f}] / {y:.2f}" + (" ⚠" if y > SINIR else ""))
        metin.append(f"| {a if a != 'ag' else 'ag_genel (8 tohum)'} | " + " | ".join(hücre) + " |")
    metin.append("\n⚠ = yanlış tespit > 0,02/harita (o hücredeki yakalama çalışma noktasının dışında; karşılaştırmada geçersiz).\n")

    cikti = dict(aile_sec=aile_sec, ref=ref, pd_kal={a[0] if a[1] == 0 else f"ag{a[1]}": v for a, v in pd_kal.items()}, B={})
    for hv in ("h6", "h10"):
        r = ref[hv]
        metin.append(f"## Tablo B — {hv}: ağ − tek referans ({r}), sabit eşik, tam hat aralığı\n")
        metin.append("| koşul | ref % | ağ % | D | %95 aralık | alt sınır (1,25) | ağ yanlış tespit | ref yanlış tespit | durum |")
        metin.append("|---|---|---|---|---|---|---|---|---|")
        say = 0
        for c in TUM:
            d = P[(c, "ag")] - P[(c, (r, 0))]
            D, lo, hi, lo2 = ozet(d)
            ya, yr = Yt_[(c, "ag")][0], Yt_[(c, (r, 0))][0]
            gecerli = ya <= SINIR and yr <= SINIR
            sag = gecerli and D >= 5 and lo2 > 0
            durum = "sağlandı" if sag else ("geçersiz (yanlış tespit > 0,02)" if not gecerli else "sağlanmadı")
            if c in ANA:
                say += int(sag)
            metin.append(f"| {c} | {P[(c, (r, 0))][0]:.1f} | {P[(c, 'ag')][0]:.1f} | {D:+.1f} | [{lo:+.1f}, {hi:+.1f}] | {lo2:+.1f} | {ya:.2f} | {yr:.2f} | {durum} |")
            cikti["B"][f"{hv}_{c}"] = dict(ref=r, D=D, alt95=lo, ust95=hi, alt975=lo2, ag_yt=ya, ref_yt=yr, durum=durum,
                                           pd_ref=float(P[(c, (r, 0))][0]), pd_ag=float(P[(c, "ag")][0]))
        metin.append(f"\nAna 4 koşulda sağlanan: **{say}/4**\n")
        cikti[f"S4_{hv}"] = say

    # Tablo C — d24 karar.json ile yan yana
    kj = json.load(open(GIRDI / "karar.json", encoding="utf8"))["ayrinti"]
    metin.append("## Tablo C — D (puan) üç kuruluma göre: oracle eşit-FA (her koşul için en iyi ref) | sabit eşik (her koşul için en iyi ref) | sabit eşik (kal'da seçilmiş tek ref)\n")
    metin.append("| koşul | h10 E1 | h10 E2 | h10 tek ref (B) | h6 E1 | h6 E2 | h6 tek ref (B) |")
    metin.append("|---|---|---|---|---|---|---|")
    for c in TUM:
        g = lambda hv, u: f"{kj[c][hv][u]['D']:+.1f}"
        metin.append(f"| {c} | {g('h10', 'E1')} | {g('h10', 'E2')} | {cikti['B'][f'h10_{c}']['D']:+.1f} | {g('h6', 'E1')} | {g('h6', 'E2')} | {cikti['B'][f'h6_{c}']['D']:+.1f} |")
    CIKTI.mkdir(parents=True, exist_ok=True)
    (CIKTI / "karar25.md").write_text("\n".join(metin), encoding="utf8")
    json.dump(cikti, open(CIKTI / "karar25.json", "w", encoding="utf8"), ensure_ascii=False, indent=1, default=float)
    print("\n".join(metin))


if __name__ == "__main__":
    main()
