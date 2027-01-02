"""Deney 29 (OLCUTLER29.md): yanlış tespit izleyen güvenlik kapısı (ağ -> klasik satır-sütun CFAR) ve geçerlilik tablosu.

  OMP_NUM_THREADS=1 python -X utf8 karar29.py [veri ...]     (varsayılan: d24 d22; çıktı cikti/d29/)
  DUMAN=1 python -X utf8 karar29.py                           (hata arama: cikti/d24_duman, B=20; sayılar kullanılmaz)

Mevcut skorların yeniden çözümlemesi: yeni sahne/ağ/dedektör çalıştırılmaz, hiçbir şey yeniden eğitilmez/ayarlanmaz.
Kapı (her ağ tohumu için ayrı), yalnız kal (karıştırıcısız) sahnelerinden kalibre edilir:
  S(harita) = o haritada ağın t_düşük üstündeki tepe sayısı (yanlış tepe + hedefe eşleşen tepe; etiket gerektirmez);
  t_düşük = kal'da 0,1 yanlış tepe/harita veren eşik; K = kal haritalarının en çok %1'inin S'yi aşacağı en küçük tamsayı.
  Haritada S > K ise o harita için yedek dedektör (kal'da 0,01/harita eşikli), değilse ağ (kal'da 0,01/harita eşikli).
Üç yedek kolu (tek/komsu/ikikat satır-sütun CFAR) ayrı ayrı raporlanır.
"""
import json
import os
import pathlib
import pickle
import sys

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent / "cikti"
DUMAN = bool(os.environ.get("DUMAN"))
VERILER = ["d24_duman"] if DUMAN else (sys.argv[1:] or ["d24", "d22"])
CIKTI = KOK / ("d29_duman" if DUMAN else "d29")
ANA = ["test", "genis_bant", "kismi_bant", "ton"]
YAPI = ["darbeli", "menzil_seridi", "doppler_seridi"]
KOLLAR = ["tek_satir_sutun", "komsu_satir_sutun", "ikikat_satir_sutun"]
FA, FA_DUSUK, TETIK = 0.01, 0.1, 0.01          # birincil parametreler (OLCUTLER29.md): tek atış, taranmaz
SINIR, KAYIP = 0.02, 1.0                        # geçerlilik: yanlış tespit/harita; ana koşulda yakalama kaybı (puan)
DUYARLILIK = [(0.03, 0.01), (0.3, 0.01), (0.1, 0.005), (0.1, 0.02)]      # betimleyici, karar vermez
B = int(os.environ.get("B", 20 if DUMAN else 1000))
TOHUM = 29029


def doldur(t):
    """Sahne başı (yanlış tepe skorları en çok 400, hedef skorları) -> dolgulu dizi (yanlış tepe dolgusu -inf, hedef dolgusu NaN)."""
    n = len(t)
    Y = np.full((n, 400), -np.inf, np.float32)
    H = np.full((n, max(len(x[1]) for x in t)), np.nan, np.float32)   # NaN = dolgu; -inf = kaçırılan hedef (sayılır)
    for i, (y, hs) in enumerate(t):
        Y[i, :len(y)] = y
        H[i, :len(hs)] = hs
    return Y, H


def esik(Y, sec, fa):
    y = Y[sec].ravel()
    m = min(int(round(fa * len(sec))), len(y) - 1)
    return np.partition(-y, m)[m] * -1


def tetik_siniri(S, tetik):
    """En küçük tamsayı K >= 0: kal haritalarının en çok `tetik` oranında S > K."""
    for K in range(0, 100000):
        if np.mean(S > K) <= tetik:
            return K
    raise RuntimeError("kapı sınırı bulunamadı")


def sayi(Y, H, e):
    return np.count_nonzero(Y > e, axis=1), np.count_nonzero(H > e, axis=1)


class Veri:
    def __init__(self, ad):
        self.ad = ad
        girdi = KOK / ad
        kal = pickle.load(open(girdi / "skor_kal.pkl", "rb"))
        self.nk, self.tohumlar, self.adlar = kal["n"], kal["tohumlar"], kal["adlar"]
        assert all(k in self.adlar for k in KOLLAR)
        self.kosullar = [c for c in ANA + YAPI if (girdi / f"skor_{c}.pkl").exists()]
        anah = [("ag_genel", t) for t in self.tohumlar] + [(k, 0) for k in KOLLAR]
        self.Yk, self.Hk = {}, {}
        for a in anah:
            self.Yk[a], self.Hk[a] = doldur(kal["skor"][a])
        self.nt, self.Y, self.H, self.nh = {}, {}, {}, {}
        for c in self.kosullar:
            z = pickle.load(open(girdi / f"skor_{c}.pkl", "rb"))
            self.nt[c] = z["n"]
            for a in anah:
                self.Y[(c, a)], self.H[(c, a)] = doldur(z["skor"][a])
            nh = [(~np.isnan(self.H[(c, a)])).sum(1) for a in anah]
            assert all((x == nh[0]).all() for x in nh), "hedef sayıları dedektörler arasında farklı"
            self.nh[c] = nh[0]
        self.ag = [("ag_genel", t) for t in self.tohumlar]
        self.kollar = [(k, 0) for k in KOLLAR]

    def olc(self, sk, st, fa_dusuk, tetik):
        """Tek çekim: sk = kal sahne indisleri, st[c] = test sahne indisleri. Döner: {kosul: {metrik: dizi (tohum,) ya da sayı}}."""
        ek = {a: esik(self.Yk[a], sk, FA) for a in self.ag + self.kollar}
        tl = {a: esik(self.Yk[a], sk, fa_dusuk) for a in self.ag}
        K = {}
        for a in self.ag:
            S = np.count_nonzero(self.Yk[a][sk] > tl[a], axis=1) + np.count_nonzero(self.Hk[a][sk] > tl[a], axis=1)
            K[a] = tetik_siniri(S, tetik)
        sonuc = {}
        for c in self.kosullar:
            s = st[c]
            n, nh = len(s), self.nh[c][s].sum()
            fb = {k: sayi(self.Y[(c, k)], self.H[(c, k)], ek[k]) for k in self.kollar}
            r = dict(net_pd=[], net_fa=[], gate=[])
            for k in KOLLAR:
                r[f"hyb_pd_{k}"], r[f"hyb_fa_{k}"] = [], []
                r[f"fb_pd_{k}"] = 100 * fb[(k, 0)][1][s].sum() / nh
                r[f"fb_fa_{k}"] = fb[(k, 0)][0][s].sum() / n
            for a in self.ag:
                Y, H = self.Y[(c, a)], self.H[(c, a)]
                cy, ch = sayi(Y, H, ek[a])
                Sx = np.count_nonzero(Y > tl[a], axis=1) + np.count_nonzero(H > tl[a], axis=1)
                g = Sx > K[a]
                r["net_pd"].append(100 * ch[s].sum() / nh)
                r["net_fa"].append(cy[s].sum() / n)
                r["gate"].append(g[s].mean())
                for k in KOLLAR:
                    cyf, chf = fb[(k, 0)]
                    r[f"hyb_pd_{k}"].append(100 * np.where(g, chf, ch)[s].sum() / nh)
                    r[f"hyb_fa_{k}"].append(np.where(g, cyf, cy)[s].sum() / n)
            sonuc[c] = {m: (np.array(v) if isinstance(v, list) else v) for m, v in r.items()}
        return sonuc


def calistir(ad):
    v = Veri(ad)
    nd = len(v.tohumlar)
    tum_k = np.arange(v.nk)
    tum_t = {c: np.arange(v.nt[c]) for c in v.kosullar}
    nokta = v.olc(tum_k, tum_t, FA_DUSUK, TETIK)
    # bootstrap: kal sahneleri (eşik + kapı + yedek eşiği) + test sahneleri + ağ tohumları yeniden örneklenir
    rng = np.random.default_rng(TOHUM)
    metrik = list(nokta[v.kosullar[0]].keys())
    kayit = {c: {m: [] for m in metrik} for c in v.kosullar}
    for b in range(B):
        sk = rng.integers(0, v.nk, v.nk)
        st = {c: rng.integers(0, v.nt[c], v.nt[c]) for c in v.kosullar}
        ts = rng.integers(0, nd, nd)
        o = v.olc(sk, st, FA_DUSUK, TETIK)
        for c in v.kosullar:
            for m in metrik:
                x = o[c][m]
                kayit[c][m].append(float(np.mean(np.take(x, ts))) if isinstance(x, np.ndarray) else float(x))
        if b % 100 == 0:
            print(f"[{ad}] çekim {b}/{B}", flush=True)

    def nk(c, m):
        x = nokta[c][m]
        return float(np.mean(x)) if isinstance(x, np.ndarray) else float(x)

    def aralik(c, m):
        a = np.array(kayit[c][m])
        return float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5))

    def f(x, p=1):
        return f"{x:.{p}f}"

    metin = [f"# Deney 29 — {ad}: yanlış tespit kapısı (B = {B}, tohum {TOHUM}; kal = {v.nk}, ağ tohumu = {nd})\n"]
    metin.append("Birincil parametreler: t_düşük = kal'da 0,1 yanlış tepe/harita, kapı tetik oranı %1, yedek ve ağ eşiği kal'da 0,01/harita. Yakalama %, yanlış tespit/harita; [%95 aralık].\n")
    metin.append("## Tablo 1 — ağ (kapısız) ve kapı tetik oranı\n")
    metin.append("| koşul | ağ yakalama | ağ yanlış tespit | kapı tetik oranı (tohum ortalaması) |")
    metin.append("|---|---|---|---|")
    for c in v.kosullar:
        lo, hi = aralik(c, "net_fa")
        metin.append(f"| {c} | {f(nk(c, 'net_pd'))} | {nk(c, 'net_fa'):.3f} [{lo:.3f}, {hi:.3f}] | {100 * nk(c, 'gate'):.1f} % |")
    cikti = dict(veri=ad, B=B, kosullar=v.kosullar, kol={})
    gecti = {}
    for k in KOLLAR:
        metin.append(f"\n## Tablo 2 — yedek: {k}\n")
        metin.append("| koşul | yedek tek başına: yakalama / yanlış tespit | kapılı melez: yakalama [aralık] | kapılı melez: yanlış tespit [aralık] | melez − ağ yakalama | üst sınır ≤ 0,03 |")
        metin.append("|---|---|---|---|---|---|")
        v1, v2, v3, ayr = [], [], [], {}
        for c in v.kosullar:
            hp, hy = nk(c, f"hyb_pd_{k}"), nk(c, f"hyb_fa_{k}")
            plo, phi = aralik(c, f"hyb_pd_{k}")
            ylo, yhi = aralik(c, f"hyb_fa_{k}")
            fark = hp - nk(c, "net_pd")
            if c in YAPI:
                ok = hy <= SINIR
                v1.append(ok)
            else:
                v2.append(hy <= max(SINIR, nk(c, "net_fa")))
                v3.append(-fark <= KAYIP)
            ayr[c] = dict(hyb_pd=hp, hyb_fa=hy, net_pd=nk(c, "net_pd"), net_fa=nk(c, "net_fa"), gate=nk(c, "gate"),
                          fb_pd=nk(c, f"fb_pd_{k}"), fb_fa=nk(c, f"fb_fa_{k}"), hyb_fa_ust975=yhi, hyb_pd_alt25=plo, hyb_pd_ust975=phi)
            metin.append(f"| {c} | {f(nk(c, f'fb_pd_{k}'))} / {nk(c, f'fb_fa_{k}'):.3f} | {f(hp)} [{f(plo)}, {f(phi)}] | {hy:.3f} [{ylo:.3f}, {yhi:.3f}] | {fark:+.1f} | {'✓' if yhi <= 0.03 else '✗'} |")
        ok_k = all(v1) and all(v2) and all(v3)
        gecti[k] = ok_k
        metin.append(f"\nV1 (yapısal 3 koşulda yanlış tespit ≤ 0,02): **{'sağlandı' if all(v1) else 'sağlanmadı'}** | V2 (ana koşullarda yanlış tespit kapı yüzünden artmadı): **{'sağlandı' if all(v2) else 'sağlanmadı'}** | V3 (ana koşullarda yakalama kaybı ≤ 1 puan): **{'sağlandı' if all(v3) else 'sağlanmadı'}** → kol **{'GEÇERLİ' if ok_k else 'GEÇERSİZ'}**")
        cikti["kol"][k] = dict(V1=all(v1), V2=all(v2), V3=all(v3), gecerli=ok_k, ayrinti=ayr)
    # betimleyici duyarlılık (yalnız nokta tahmini)
    metin.append("\n## Tablo 3 — duyarlılık (betimleyici, karar vermez; yalnız nokta tahmini): yapısal koşullarda kapılı melez yanlış tespit, ana koşullarda en büyük yakalama kaybı, ana koşullarda ortalama tetik oranı\n")
    metin.append("| t_düşük (yanlış tepe/harita) | tetik | kol | " + " | ".join(YAPI) + " | en büyük ana kayıp (puan) | ana tetik % |")
    metin.append("|---|---|---|" + "---|" * (len(YAPI) + 2))
    duy = {}
    for fd, tt in DUYARLILIK:
        o = v.olc(tum_k, tum_t, fd, tt)
        for k in KOLLAR:
            yap = [float(np.mean(o[c][f"hyb_fa_{k}"])) if c in o else float("nan") for c in YAPI]
            kayip = max(float(np.mean(o[c]["net_pd"]) - np.mean(o[c][f"hyb_pd_{k}"])) for c in ANA if c in o)
            tet = 100 * float(np.mean([np.mean(o[c]["gate"]) for c in ANA if c in o]))
            duy[f"{fd}_{tt}_{k}"] = dict(yapi=yap, ana_kayip=kayip, ana_tetik=tet)
            metin.append(f"| {fd} | {tt} | {k} | " + " | ".join(f"{y:.3f}" for y in yap) + f" | {kayip:+.1f} | {tet:.1f} |")
    cikti["duyarlilik"] = duy
    cikti["gecerli_kollar"] = [k for k in KOLLAR if gecti[k]]
    CIKTI.mkdir(parents=True, exist_ok=True)
    (CIKTI / f"karar29_{ad}.md").write_text("\n".join(metin), encoding="utf8")
    json.dump(cikti, open(CIKTI / f"karar29_{ad}.json", "w", encoding="utf8"), ensure_ascii=False, indent=1, default=float)
    print("\n".join(metin))
    return cikti


def main():
    sonuc = {ad: calistir(ad) for ad in VERILER}
    k_iki = set(KOLLAR)
    for s in sonuc.values():
        k_iki &= set(s["gecerli_kollar"])
    k_biri = set()
    for s in sonuc.values():
        k_biri |= set(s["gecerli_kollar"])
    if DUMAN:
        karar = "DUMAN: karar yok"
    elif len(sonuc) == 2 and k_iki:
        karar = f"GEÇERLİLİK DOĞRULANDI (iki veri kümesinde de geçerli kol: {sorted(k_iki)})"
    elif k_biri:
        karar = f"KISMEN (en az bir veri kümesinde geçerli kol: {sorted(k_biri)}; iki veri kümesinde ortak geçerli kol yok)"
    else:
        karar = "REDDEDİLDİ (hiçbir kol hiçbir veri kümesinde geçerli değil)"
    satir = f"\n# Birleşik karar (OLCUTLER29 §4)\n\n**{karar}**\n"
    print(satir)
    CIKTI.mkdir(parents=True, exist_ok=True)
    (CIKTI / "karar29.md").write_text(satir + "\n" + "\n\n".join((CIKTI / f"karar29_{ad}.md").read_text(encoding="utf8") for ad in sonuc), encoding="utf8")
    json.dump(dict(karar=karar, ortak_gecerli=sorted(k_iki), biri_gecerli=sorted(k_biri)), open(CIKTI / "karar29.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
