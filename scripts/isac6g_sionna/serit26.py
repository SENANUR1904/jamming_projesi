"""Deney 26 (OLCUTLER26.md) parça S: Doppler şeridinde ağın yanlış alarmları nerede? Oracle oyuk karşı-olgusu.

Normal Python, OMP_NUM_THREADS=1 ile:  python -X utf8 serit26.py     (veri24 test ilk 6 parça = 300 sahne; DUMAN=1: eski veri3, 1 parça)
Aynı 300 sahne dört biçimde: (F) karıştırıcısız, (S) Doppler şeridi, (FN) karıştırıcısız + şerit hücresi oyuk, (SN) şerit + şerit hücresi oyuk (oyuk = sütunlar gürültü düzeyinde rastgele değerle doldurulur).
Ağ: donmuş ag_genel tohum 1-8. Eşik: deney 24 kal sahnelerinden 0,01/harita (cikti/d24/skor_kal.pkl), tüm biçimlerde aynı.
Çıktı: cikti/d26/serit.json ve serit.md
"""
import json
import os
import pathlib
import pickle
import sys

import numpy as np
from scipy.ndimage import maximum_filter

import deney26 as dn

d, d1, p, k, g = dn.d, dn.d1, dn.p, dn.k, dn.g
DUMAN = dn.DUMAN
A = 16
YARICAP = 2
TOHUM_RT = 26
SATIR_NO = 200


def onisle_genel(RD):
    """k.onisle(RD)[0] ile birebir aynı (genel beyazlatma); ikinci çıktıyı (satır-sütun) hesaplamaz, oyuklu sütunlarda Cholesky bozulduğu için."""
    x = RD.reshape(-1, p.A)
    R = x.T @ np.conj(x) / len(x)
    Ri = np.linalg.inv(R + 1e-6 * np.trace(R).real / p.A * np.eye(p.A))
    return np.einsum("ij,jk,ik->i", np.conj(x), Ri, x).real.reshape(p.N, p.M)


def esik_kal(skor_k, a, fa=0.01):
    t = skor_k[a]
    y = np.concatenate([x[0] for x in t])
    m = min(int(round(fa * len(t))), len(y) - 1)
    return -np.partition(-y, m)[m]


def cdist(a, b, M):
    return np.minimum((a - b) % M, (b - a) % M)


def analiz(H, hed, bin_s, e):
    """H: (n,N,M) ağ haritaları; hed: sahne başı hedef listesi; bin_s: sahne başı şerit Doppler hücresi; e: eşik.
    Döner: yanlış alarm sayısı, yakınlık sayıları (<=2, <=6 hücre), hedef yakalama toplamları (şerit yakınında / uzağında)."""
    N, M = p.N, p.M
    fa = yak2 = yak6 = 0
    hit_yakin = hit_uzak = n_yakin = n_uzak = 0
    for s, h, b in zip(H, hed, bin_s):
        r, dd = np.nonzero(s == maximum_filter(s, 3, mode="wrap"))
        v = s[r, dd]
        uyan = np.zeros(len(v), bool)
        for hr, hd in h:
            yakin = (cdist(r, hr, N) <= 2) & (cdist(dd, hd, M) <= 2)
            uyan |= yakin
            ok = bool(yakin.any() and v[yakin].max() > e)
            if cdist(hd, b, M) <= YARICAP:
                n_yakin += 1
                hit_yakin += ok
            else:
                n_uzak += 1
                hit_uzak += ok
        yan = (~uyan) & (v > e)
        fa += int(yan.sum())
        uz = cdist(dd[yan], b, M)
        yak2 += int((uz <= 2).sum())
        yak6 += int((uz <= 6).sum())
    return fa, yak2, yak6, hit_yakin, n_yakin, hit_uzak, n_uzak


def main():
    import torch

    torch.set_num_threads(3)
    n_parca = 1 if DUMAN else 6
    tohumlar = list(range(1, 9)) if not DUMAN else [1, 2, 3]
    sigma2 = d.gurultu_gucu(dn.BANT)
    skor_k = pickle.load(open(dn.KOK / "cikti" / "d24" / "skor_kal.pkl", "rb"))["skor"]
    eslik = {t: esik_kal(skor_k, ("ag_genel", t)) for t in tohumlar}
    aglar = {}
    for t in tohumlar:
        m = k.ag_kur()
        m.load_state_dict(torch.load(d.CIKTI / f"{dn.BANT}_{A}_{t}_ag_genel.pt", map_location="cpu", weights_only=True))
        m.eval()
        aglar[t] = m
    p.A = g.A = A
    Q = {v: [] for v in ("F", "S", "FN", "SN")}
    hed_tum, bin_tum = [], []
    for c in range(n_parca):
        z = np.load(dn.yol("test", c))
        H = z["yanki"][:, :A]
        hed = [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in z["hedefler"]]
        sira = d1.AILE_NO["darbeli"] - 1
        jam = np.load(dn.KOK / "cikti" / dn.VERI / dn.BANT / f"jammer_{(1000 + 1000 * sira) // 50 + c:03d}.npz")["kanal"][:, :A]
        jam = jam / np.sqrt((np.abs(jam) ** 2).mean((1, 2), keepdims=True))
        for i in range(len(H)):
            tohum = [TOHUM_RT, d1.KUME_NO["test"], c, SATIR_NO, i]
            RD_s, meta = dn.sahne_rd26(np.random.default_rng(tohum), H[i], jam[i], "doppler_seridi", A, sigma2)
            dd = meta["dd"]
            RD_f, _ = dn.sahne_rd26(np.random.default_rng(tohum), H[i], jam[i], None, A, sigma2)
            RD_sn, _ = dn.sahne_rd26(np.random.default_rng(tohum), H[i], jam[i], "doppler_seridi", A, sigma2, notch_dd=dd, notch_yaricap=YARICAP)
            RD_fn, _ = dn.sahne_rd26(np.random.default_rng(tohum), H[i], jam[i], None, A, sigma2, notch_dd=dd, notch_yaricap=YARICAP)
            for v, RD in (("S", RD_s), ("F", RD_f), ("SN", RD_sn), ("FN", RD_fn)):
                Q[v].append(onisle_genel(RD))
            hed_tum.append(hed[i])
            bin_tum.append(int(round(dd)) % p.M)
        print(f"parça {c + 1}/{n_parca} sahneler hazır", flush=True)
    n = len(hed_tum)
    sonuc = dict(n_sahne=n, yaricap=YARICAP)
    for v in Q:
        q = np.stack(Q[v]).astype(np.float32)
        satir = []
        for t in tohumlar:
            Hm = d.ag_haritasi(aglar[t], q, "cpu")
            fa, y2, y6, hy, ny, hu, nu = analiz(Hm, hed_tum, bin_tum, eslik[t])
            satir.append(dict(tohum=t, fa_harita=fa / n, yakin2=y2, yakin6=y6, fa_toplam=fa,
                              pd_yakin=hy / max(ny, 1), n_yakin=ny, pd_uzak=hu / max(nu, 1), n_uzak=nu))
        sonuc[v] = satir
        print(v, "FA/harita", np.mean([s["fa_harita"] for s in satir]).round(3), flush=True)
    out = dn.KOK / "cikti" / ("d26_duman" if DUMAN else "d26")
    out.mkdir(parents=True, exist_ok=True)
    json.dump(sonuc, open(out / "serit.json", "w", encoding="utf8"), indent=1)
    ad = dict(F="F: karıştırıcısız", S="S: Doppler şeridi", FN="FN: karıştırıcısız + oyuk", SN="SN: şerit + oyuk")
    md = ["| biçim | yanlış alarm/harita (8 tohum ort.) | şerit ±2 hücrede % | şerit ±6 hücrede % | hedef yakalama, şerit ±2 dışı % | hedef yakalama, şerit ±2 içi % (n) |", "|---|---|---|---|---|---|"]
    for v in ("F", "S", "FN", "SN"):
        s = sonuc[v]
        fa = np.mean([x["fa_harita"] for x in s])
        tp = sum(x["fa_toplam"] for x in s)
        y2 = 100 * sum(x["yakin2"] for x in s) / max(tp, 1)
        y6 = 100 * sum(x["yakin6"] for x in s) / max(tp, 1)
        pu = 100 * np.mean([x["pd_uzak"] for x in s])
        py = 100 * np.mean([x["pd_yakin"] for x in s])
        md.append(f"| {ad[v]} | {fa:.3f} | {y2:.1f} | {y6:.1f} | {pu:.1f} | {py:.1f} ({s[0]['n_yakin']}) |")
    (out / "serit.md").write_text("\n".join(md), encoding="utf8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
