"""OLCUTLER13.md: cadde sahnesi (veri3/f28 gürültüsü, 16 anten) için artık ve U-Net ağlarını deney2.py'deki tarifle eğitir.

Tarif (deney2.egit ile aynı): aynı eğitim verisi (egitim, 2 x 60 parça x 50 sahne, tohum t), 12 tur, Adam 3e-3, kosinüs
çizelgesi, BCE pos_weight 20, 64 satırlık kırpmalar (%70'i hedef çevresinden), toplu 64, aynı kırpma rastgeleliği (tohum t).
Yalnız model farklı. Tur başı ortalama kayıp da kaydedilir.

  OMP_NUM_THREADS=1 python -X utf8 egit13.py 1 2 3            (3 işçi + 3 iş parçacığı)
Çıktı: cikti/d13/f28_16_<tohum>_<mimari>.pt ve ..._kayip.json. Varsa atlar.  DUMAN=1: küçük hata arama (cikti/d13_duman).
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
import concurrent.futures as cf  # noqa: E402
import importlib.util  # noqa: E402
import json  # noqa: E402
import pathlib  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402

KOK = pathlib.Path(__file__).resolve().parent
_tanim = importlib.util.spec_from_file_location("deney2_sionna", KOK / "deney2.py")
d = importlib.util.module_from_spec(_tanim)
sys.modules["deney2_sionna"] = d
_tanim.loader.exec_module(d)
d1, p = d.d1, d.p
sys.path.insert(0, str(KOK))
import mimari13 as mm  # noqa: E402

BANT, A = "f28", 16
DUMAN = bool(os.environ.get("DUMAN"))
CIKTI = KOK / "cikti" / ("d13_duman" if DUMAN else "d13")
ISCI = 3
MIMARILER = ["artik", "unet"]


def egit(model, P, hedefler, tohum, tur=12):
    """deney2.egit ile aynı adımlar; model dışarıdan, tur başı ortalama kayıp döner."""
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
    m = model
    opt = torch.optim.Adam(m.parameters(), 3e-3)
    plan = torch.optim.lr_scheduler.CosineAnnealingLR(opt, tur * (len(X) // 64))
    kayip = torch.nn.BCEWithLogitsLoss(pos_weight=torch.tensor(20.0))
    H, t0, egri = 64, time.time(), []
    for t in range(tur):
        sira = rng.permutation(len(X))
        toplam, say, son = 0.0, 0, None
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
            toplam += float(l.item())
            say += 1
            son = float(l.item())
        egri.append(dict(tur=t + 1, ortalama=toplam / say, son=son, sn=time.time() - t0))
        print(f"    tur {t + 1}/{tur} kayip ort {toplam / say:.4f} son {son:.4f} ({time.time() - t0:.0f} sn)", flush=True)
    m.eval()
    return m, egri


def saglik(m, P, hedefler):
    """Çökme kontrolü: çıktı sabit mi, hedef hücre logiti haritanın ortancasından yeterince yüksek mi (eğitim haritalarında)."""
    import torch

    idx = [i for i, h in enumerate(hedefler) if h][:100]
    ch = d.ag_haritasi(m, P[idx], "cpu")
    fark = []
    for i, c in zip(idx, ch):
        med = float(np.median(c))
        fark += [float(c[r, dd]) - med for r, dd in hedefler[i]]
    return float(ch.std()), float(np.mean(fark))


def egit_tohum(tohum, h):
    import torch

    kalan = [m for m in MIMARILER if not (CIKTI / f"{BANT}_{A}_{tohum}_{m}.pt").exists()]
    if not kalan:
        print(f"tohum {tohum}: var, atlandı", flush=True)
        return
    t0 = time.time()
    sigma2 = d.gurultu_gucu(BANT)
    temel = (BANT, A, sigma2)
    parca = list(h.map(d.isle, [(*temel, "egitim", c, None, tohum, t, False, None)
                                for t in (0, 1) for c in range(3 if DUMAN else 60)]))
    egitim = d1.topla(parca)
    print(f"tohum {tohum}: eğitim verisi hazır ({time.time() - t0:.0f} sn, {len(egitim[1])} sahne)", flush=True)
    P, hed = egitim[0][:, d.AGLAR.index("ag_genel")], egitim[1]
    for ad in kalan:
        for deneme in range(2):
            tt = tohum + 30 * deneme
            torch.manual_seed(tt)
            m = mm.kur(ad)
            print(f"tohum {tohum} {ad} deneme {deneme} (başlangıç tohumu {tt}) parametre {mm.parametre(m)}", flush=True)
            m, egri = egit(m, P, hed, tt, tur=1 if DUMAN else 12)
            std, marj = saglik(m, P, hed)
            print(f"  sağlık: çıktı sd {std:.4f}, hedef-ortanca logit farkı {marj:+.2f}", flush=True)
            json.dump(dict(mimari=ad, tohum=tohum, deneme=deneme, baslangic_tohumu=tt, parametre=mm.parametre(m), egri=egri,
                           cikti_sd=std, hedef_marji=marj), open(CIKTI / f"{BANT}_{A}_{tohum}_{ad}_kayip.json", "w"))
            if DUMAN or (std > 1e-4 and marj > 2.0):
                break
            print("  UYARI: ağ çöktü (sabit çıktı ya da hedef ayrımı yok), farklı başlangıçla yeniden eğitiliyor", flush=True)
        torch.save(m.state_dict(), CIKTI / f"{BANT}_{A}_{tohum}_{ad}.pt")
        print(f"tohum {tohum} {ad}: bitti, deneme {deneme} ({time.time() - t0:.0f} sn)", flush=True)


if __name__ == "__main__":
    import torch

    torch.set_num_threads(3)
    CIKTI.mkdir(parents=True, exist_ok=True)
    with cf.ProcessPoolExecutor(ISCI) as h:
        for t in sys.argv[1:]:
            egit_tohum(int(t), h)
