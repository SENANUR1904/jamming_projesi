"""OLCUTLER16 ikincil analiz: hedef ortamda küçük ince ayar (ağırlıklar yeni ağlar olarak saklanır; zero-shot sonuçlar değişmez).

Normal Python, OMP_NUM_THREADS=1 ile:  python -X utf8 ince16.py ENV [tohum...]      (varsayılan tohumlar 1 2 3)
Veri: ENV'in 'ince' sahneleri (uret16.py, EKGET=500; zero-shot kal/test sahnelerinden bağımsız tohum), saldırısız, cadde gürültüsü, iki gürültü çekimi (tekrar 0,1).
Tarif: cadde eğitim tarifinin aynısı (BCE pos_weight 20, 64 satırlık kırpmalar %70 hedef çevresinden, toplu 64) ama başlangıç = cadde ağı, Adam 3e-4, kosinüs, TUR tur.
Değerlendirme: deney16 önbelleğindeki aynı kal/test sahneleri (q ve 14 dedektörün skorları aynen); ince ayarlı ağ için eşit yanlış tespit 0,01'de D (h14'ün en iyisi) ve
kendi-kal eşikli yanlış tespit/yakalama. Dedektörler hedef ortamda ayarlanmaz (adaletsiz karşılaştırma; OLCUTLER16'da yazılı).
Çıktı: cikti/d16/ince_ENV.json, ağlar cikti/d16/ince_ENV_t.pt
"""
import concurrent.futures as cf
import json
import os
import pathlib
import pickle
import sys
import time

import numpy as np

import deney16 as e16

d3, d, d1, p, k = e16.d3, e16.d, e16.d1, e16.p, e16.k
KOK = e16.KOK
TUR = int(os.environ.get("TUR", 4))
LR = 3e-4


def ince_parca(is_):
    env, sigma2, c, tekrar = is_
    p.A = e16.g.A = e16.A
    z = np.load(e16.ortam_yolu(env, "ince", c))
    H = z["yanki"][:, :e16.A]
    hed = [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in z["hedefler"]]
    q = np.empty((len(H), p.N, p.M), np.float32)
    for i in range(len(H)):
        rng = np.random.default_rng([2616, c, i, tekrar])
        q[i] = k.onisle(d.sahne_rd(rng, H[i], None, None, e16.A, sigma2))[0]
    return q, hed


def egit_ince(m, P, hedefler, tohum):
    import torch

    torch.manual_seed(tohum)
    rng = np.random.default_rng(tohum)
    N, M = p.N, p.M
    X = p.girdi(P, True, 0.0).astype(np.float32)
    Y = np.zeros_like(X)
    for i, h in enumerate(hedefler):
        for r, dd in h:
            Y[i][np.ix_([(r + a) % N for a in (-1, 0, 1)], [(dd + b) % M for b in (-1, 0, 1)])] = 0.3
            Y[i][r, dd] = 1
    opt = torch.optim.Adam(m.parameters(), LR)
    plan = torch.optim.lr_scheduler.CosineAnnealingLR(opt, TUR * (len(X) // 64))
    kayip = torch.nn.BCEWithLogitsLoss(pos_weight=torch.tensor(20.0))
    H, t0 = 64, time.time()
    m.train()
    for t in range(TUR):
        sira = rng.permutation(len(X))
        top, say = 0.0, 0
        for b in range(len(X) // 64):
            xs, ys = [], []
            for i in sira[b * 64:(b + 1) * 64]:
                if hedefler[i] and rng.random() < 0.7:
                    r0 = (hedefler[i][rng.integers(len(hedefler[i]))][0] - rng.integers(8, H - 8)) % N
                else:
                    r0 = rng.integers(N)
                idx = (r0 + np.arange(H)) % N
                xs.append(X[i][idx])
                ys.append(Y[i][idx])
            opt.zero_grad()
            l = kayip(m(torch.from_numpy(np.stack(xs))[:, None]), torch.from_numpy(np.stack(ys))[:, None])
            l.backward()
            opt.step()
            plan.step()
            top += float(l.item())
            say += 1
        print(f"    tur {t + 1}/{TUR} kayıp ort {top / say:.4f} ({time.time() - t0:.0f} sn)", flush=True)
    m.eval()
    return m


def main(env, tohumlar):
    import torch

    torch.set_num_threads(2)
    t0 = time.time()
    sigma2 = d.gurultu_gucu(e16.BANT)
    nince = len(list((e16.ORTAM[env]).glob("ince_*.npz")))
    assert nince >= 1, "ince sahne yok"
    with cf.ProcessPoolExecutor(2) as h:
        parca = [x for tk in (0, 1) for x in h.map(ince_parca, [(env, sigma2, c, tk) for c in range(nince)])]
    P = np.concatenate([x[0] for x in parca])
    hed = sum((x[1] for x in parca), [])
    print(f"ince16 {env}: {len(P)} harita ({nince} parça x 2 çekim), hedef {sum(len(x) for x in hed)} | {time.time() - t0:.0f} sn", flush=True)
    # değerlendirme verisi: deney16 önbelleği (mod sokak)
    mod = "sokak"
    ayarlar, kl = e16.e11.secilen_ayar(), e16.e14.secilen_klasik()

    def yukle(kume, aile):
        n = e16.PARCA_SAYISI
        parca = [e16.isle16((env, mod, sigma2, kume, c, aile, ayarlar, kl)) for c in range(n)]       # önbellekten
        q = np.concatenate([x[0] for x in parca])
        hh = sum((x[1] for x in parca), [])
        skor = {(det, 0): sum((x[2][j] for x in parca), []) for j, det in enumerate(e16.ADLAR)}
        return q, hh, skor

    kal_q, kal_hed, kal_skor = yukle("kal", None)
    n_kal = len(kal_hed)
    test = {kos: yukle("test", None if kos == "test" else kos) for kos in e16.ANA}
    sonuc = []
    for t in tohumlar:
        m = k.ag_kur()
        m.load_state_dict(torch.load(d.CIKTI / f"{e16.BANT}_{e16.A}_{t}_ag_genel.pt", map_location="cpu", weights_only=True))
        m = egit_ince(m, P, hed, 100 + t)
        torch.save(m.state_dict(), KOK / "cikti" / "d16" / f"ince_{env}_{t}.pt")
        kal_ag = d3.sahne_basi(d.ag_haritasi(m, kal_q, "cpu"), kal_hed)
        esik = d3.esikli(kal_ag, np.arange(n_kal), 0.01)
        for kos in e16.ANA:
            q, hh, skor = test[kos]
            n = len(hh)
            hepsi = np.arange(n)
            tg = d3.sahne_basi(d.ag_haritasi(m, q, "cpu"), hh)
            ref = max(e16.ADLAR, key=lambda x: d3.yakalama(skor[(x, 0)], hepsi, d3.esikli(skor[(x, 0)], hepsi, 0.01)))
            rng = np.random.default_rng(12345)
            ornek = [hepsi] + [rng.integers(0, n, n) for _ in range(1000)]
            fark = [100 * (d3.yakalama(tg, s, d3.esikli(tg, s, 0.01)) - d3.yakalama(skor[(ref, 0)], s, d3.esikli(skor[(ref, 0)], s, 0.01))) for s in ornek]
            alt, ust = np.percentile(fark[1:], [2.5, 97.5])
            sonuc.append(dict(env=env, tohum=t, kosul=kos, ref=ref, fark=float(fark[0]), alt=float(alt), ust=float(ust),
                              pd_ag=100 * d3.yakalama(tg, hepsi, d3.esikli(tg, hepsi, 0.01)),
                              pd_kal=100 * d3.yakalama(tg, hepsi, esik), yt_kal=float(sum((y > esik).sum() for y, _ in tg) / n)))
            s = sonuc[-1]
            print(f"  tohum {t} {kos:11s} ref {ref:20s} D {s['fark']:+6.1f} [{s['alt']:+.1f}, {s['ust']:+.1f}] pd {s['pd_ag']:.1f} | kendi-kal eşik pd {s['pd_kal']:.1f} yt {s['yt_kal']:.4f}", flush=True)
    json.dump(sonuc, open(KOK / "cikti" / "d16" / f"ince_{env}.json", "w", encoding="utf8"))
    print(f"bitti ({time.time() - t0:.0f} sn)", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], [int(x) for x in sys.argv[2:]] or [1, 2, 3])
