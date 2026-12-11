"""OLCUTLER20.md: kalibrasyon (K), hiperparametre (H), eksenel dikkat ağı (TR), çok bantlı/çok antenli eğitim (D).

GPU'lu ortam:  C:/Users/Nurhat/torch-gpu-venv/Scripts/python.exe -X utf8 karisik20.py KOMUT ...
  veri_d                 D20 eğitim verisi (12000 sahne, 6 ortam karışımı; en çok 3 işçi)     -> cikti/d20/egitim_D.npz
  yeni                   yeni ortamların (7 GHz/16, 28 GHz/8) kal+test sahneleri + h6 skorları  -> cikti/d20/yeni_*.pkl
  egit ARM TOHUM         bir ağ eğitir (ARM: T20, c1..c7, TRa, TRb, H20, TR20, D20)             -> cikti/d20/ARM_TOHUM.pt/.json
  secim                  aşama-1 sonuçlarından H20 ve TR20 ayarını seçer (ön kayıt kuralı)      -> cikti/d20/secilen.json
  degerlendir            test koşullarında 12 + 6 koşul                                         -> cikti/d20/sonuc.json, karar.md
  kalibrasyon            M0/M1/M2 son işlemleri (parça K)                                       -> cikti/d20/kalibrasyon.json, kalibrasyon.md
SMOKE20=1: yalnız hata arama (cikti/d20_smoke; sayılar kullanılmaz).
"""
import concurrent.futures as cf
import json
import os
import pickle
import sys
import time

import numpy as np

import karisik19 as k19

e17, d, d1, d3, p, k, g, u17 = k19.e17, k19.d, k19.d1, k19.d3, k19.p, k19.k, k19.g, k19.u17
KOK = k19.KOK
SMOKE = bool(os.environ.get("SMOKE20"))
CIKTI = KOK / "cikti" / ("d20_smoke" if SMOKE else "d20")
N, M = p.N, p.M
TOHUMLAR = [1, 2, 3]
BOL = 55                      # parça c >= 55: doğrulama
TUM11 = k19.TUM11
ESKI_ALTI, YENI = k19.ESKI_ALTI, u17.YENI
NPARCA = 2 if SMOKE else 60
NTEKRAR = 1 if SMOKE else 4

# ------------------------------------------------------------------ ortamlar (parça D)
ORTAM = {0: ("f28", 16), 1: ("f28", 16), 2: ("f7", 16), 3: ("f7", 16), 4: ("f28", 8), 5: ("f7", 8)}
YENI_ORTAM = {"f7_16": ("f7", 16), "f28_8": ("f28", 8)}
YENI_KOS = [("saldirisiz", None), ("genis_bant", "genis_bant"), ("darbeli", "darbeli")]

# ------------------------------------------------------------------ konfigürasyonlar (parça H / TR / D)
TABAN = dict(arch="cnn", lr=3e-3, pw=20.0, tur=12, k=32, parti=64, kirp=64, opt="adam", veri="T")
CFG = dict(T20=dict(TABAN), c0=dict(TABAN),
           c1=dict(TABAN, lr=1e-3), c2=dict(TABAN, lr=1e-2), c3=dict(TABAN, pw=5.0), c4=dict(TABAN, pw=50.0),
           c5=dict(TABAN, tur=24), c6=dict(TABAN, k=48), c7=dict(TABAN, parti=32),
           TRa=dict(TABAN, arch="dikkat", lr=1e-3, kirp=128, opt="adamw"),
           TRb=dict(TABAN, arch="dikkat", lr=3e-3, kirp=128, opt="adamw"),
           D20=dict(TABAN, veri="D"))
SWEEP = ["c1", "c2", "c3", "c4", "c5", "c6", "c7"]


def cfg_al(arm):
    if arm in CFG:
        return CFG[arm]
    sec = json.load(open(CIKTI / "secilen.json", encoding="utf8"))
    if arm == "H20":
        return sec["H20"]
    if arm == "TR20":
        return sec["TR20"]
    raise SystemExit(f"bilinmeyen kol {arm}")


# ------------------------------------------------------------------ ağlar
def ag_kur_k(kk=32):
    """ikinci.ag_kur ile aynı yapı, genişlik parametreli (kk=32 -> 37.857 parametre)."""
    import torch.nn as nn

    def kat(a, c, kern, dil):
        return [nn.Conv2d(a, c, kern, padding=dil * (kern // 2), dilation=dil, padding_mode="circular"), nn.ReLU()]

    class Ag(nn.Module):
        def __init__(self):
            super().__init__()
            self.govde = nn.Sequential(*kat(1, kk, 5, 1), *kat(kk, kk, 3, 2), *kat(kk, kk, 3, 4), *kat(kk, kk, 3, 8), *kat(kk, kk, 3, 1))
            self.bas = nn.Conv2d(kk, 1, 1)

        def forward(self, x):
            return self.bas(self.govde(x))

    return Ag()


def dikkat_kur(c=48, blok=3, bas=4, kk=32):
    import torch.nn as nn

    class Blok(nn.Module):
        def __init__(self):
            super().__init__()
            self.dw = nn.Conv2d(c, c, 3, padding=1, groups=c, padding_mode="circular")
            self.n1, self.n2, self.n3 = nn.LayerNorm(c), nn.LayerNorm(c), nn.LayerNorm(c)
            self.a_d = nn.MultiheadAttention(c, bas, batch_first=True)
            self.a_m = nn.MultiheadAttention(c, bas, batch_first=True)
            self.mlp = nn.Sequential(nn.Linear(c, 2 * c), nn.GELU(), nn.Linear(2 * c, c))

        def forward(self, x):                       # (B, C, R, D)
            x = x + self.dw(x)
            B, C, R, D = x.shape
            t = x.permute(0, 2, 3, 1)               # (B, R, D, C)
            u = self.n1(t).reshape(B * R, D, C)     # Doppler ekseninde dikkat
            t = t + self.a_d(u, u, u, need_weights=False)[0].reshape(B, R, D, C)
            u = self.n2(t).permute(0, 2, 1, 3).reshape(B * D, R, C)   # menzil ekseninde dikkat
            a = self.a_m(u, u, u, need_weights=False)[0].reshape(B, D, R, C).permute(0, 2, 1, 3)
            t = t + a
            t = t + self.mlp(self.n3(t))
            return t.permute(0, 3, 1, 2)

    class Ag(nn.Module):
        def __init__(self):
            super().__init__()
            self.gov = nn.Sequential(nn.Conv2d(1, kk, 5, padding=2, padding_mode="circular"), nn.ReLU(),
                                     nn.Conv2d(kk, kk, 3, padding=1, padding_mode="circular"), nn.ReLU())
            self.yama = nn.Conv2d(kk, c, 4, stride=4)
            self.bloklar = nn.Sequential(*[Blok() for _ in range(blok)])
            self.yuk = nn.ConvTranspose2d(c, kk, 4, stride=4)
            self.son = nn.Sequential(nn.Conv2d(kk, kk, 3, padding=1, padding_mode="circular"), nn.ReLU())
            self.bas = nn.Conv2d(kk, 1, 1)

        def forward(self, x):
            f = self.gov(x)
            y = self.yuk(self.bloklar(self.yama(f)))
            return self.bas(self.son(f + y))

    return Ag()


def ag_olustur(cfg):
    return ag_kur_k(cfg["k"]) if cfg["arch"] == "cnn" else dikkat_kur()


def parametre(m):
    return sum(x.numel() for x in m.parameters())


# ------------------------------------------------------------------ eğitim (deney2.egit'in genellemesi)
def egit_genel(P, hedefler, tohum, aygit, cfg):
    import torch

    torch.manual_seed(tohum)
    rng = np.random.default_rng(tohum)
    X = p.girdi(P, True, 0.0).astype(np.float32)
    Y = np.zeros_like(X)
    for i, h in enumerate(hedefler):
        for r, dd in h:
            Y[i][np.ix_([(r + a) % N for a in (-1, 0, 1)], [(dd + b) % M for b in (-1, 0, 1)])] = 0.3
            Y[i][r, dd] = 1
    m = ag_olustur(cfg).to(aygit)
    opt = (torch.optim.Adam(m.parameters(), cfg["lr"]) if cfg["opt"] == "adam"
           else torch.optim.AdamW(m.parameters(), cfg["lr"], weight_decay=1e-2))
    tur, B, H = (1 if SMOKE else cfg["tur"]), cfg["parti"], cfg["kirp"]
    plan = torch.optim.lr_scheduler.CosineAnnealingLR(opt, tur * (len(X) // B))
    kayip = torch.nn.BCEWithLogitsLoss(pos_weight=torch.tensor(float(cfg["pw"])).to(aygit))
    t0 = time.time()
    for t in range(tur):
        sira = rng.permutation(len(X))
        l = None
        for b in range(len(X) // B):
            xs, ys = [], []
            for i in sira[b * B:(b + 1) * B]:
                if hedefler[i] and rng.random() < 0.7:
                    r0 = (hedefler[i][rng.integers(len(hedefler[i]))][0] - rng.integers(8, H - 8)) % N
                else:
                    r0 = rng.integers(N)
                idx = (r0 + np.arange(H)) % N
                xs.append(X[i][idx])
                ys.append(Y[i][idx])
            opt.zero_grad()
            l = kayip(m(torch.from_numpy(np.stack(xs))[:, None].to(aygit)), torch.from_numpy(np.stack(ys))[:, None].to(aygit))
            l.backward()
            opt.step()
            plan.step()
        print(f"    tur {t + 1}/{tur} kayip {float(l.item()):.4f} ({time.time() - t0:.0f} sn)", flush=True)
    m.eval()
    return m


def veri_dosyasi(ad):
    return (k19.CIKTI.parent / "d19" / "egitim_T.npz") if ad == "T" else CIKTI / "egitim_D.npz"


def yukle_egitim(ad):
    z = np.load(veri_dosyasi(ad))
    q = z["q"]
    hed = [[tuple(x) for x in h] for h in json.loads(str(z["hed"]))]
    c = (np.arange(len(q)) // 50) % 60
    va = c >= BOL
    tr_i, va_i = np.flatnonzero(~va), np.flatnonzero(va)
    return q[tr_i], [hed[i] for i in tr_i], q[va_i], [hed[i] for i in va_i]


def olu_mu(m, qv, hv, aygit):
    """Ön kayıtlı çöküş kontrolü: (a) çıktı sd <= 1e-4 ya da (b) sahnelerin >= %20'sinde harita maksimumu aynı hücrede."""
    S = d.ag_haritasi(m, qv[:200], aygit)
    sd = float(S.std())
    arg = S.reshape(len(S), -1).argmax(1)
    oran = float(np.bincount(arg).max() / len(arg))
    return (sd <= 1e-4 or oran >= 0.2), sd, oran


def pd_val(m, qv, hv, aygit):
    S = d.ag_haritasi(m, qv, aygit)
    sb = d3.sahne_basi(S, hv)
    hepsi = np.arange(len(sb))
    return 100 * d3.yakalama(sb, hepsi, d3.esikli(sb, hepsi, 0.01))


def egit(arm, tohum):
    import torch

    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.deterministic = True
    CIKTI.mkdir(parents=True, exist_ok=True)
    hedef = CIKTI / f"{arm}_{tohum}.pt"
    if hedef.exists():
        print(f"{arm} tohum {tohum}: var, atlandı", flush=True)
        return
    cfg = cfg_al(arm)
    if cfg["veri"] == "D":
        while not (CIKTI / "egitim_D.done").exists():
            time.sleep(30)
    aygit = "cuda" if torch.cuda.is_available() else "cpu"
    q, hed, qv, hv = yukle_egitim(cfg["veri"])
    t0 = time.time()
    yeniden = []
    for deneme in range(2):
        m = egit_genel(q, hed, tohum + 30 * deneme, aygit, cfg)
        olu, sd, oran = olu_mu(m, qv, hv, aygit)
        if not olu:
            break
        yeniden.append(dict(tohum=tohum + 30 * deneme, sd=sd, ayni_hucre=oran))
        print(f"  UYARI: ölü ağ (sd {sd:.2g}, aynı hücre oranı {oran:.2f}); yeniden eğitiliyor", flush=True)
    pv = pd_val(m, qv, hv, aygit)
    torch.save(m.cpu().state_dict(), hedef)
    json.dump(dict(arm=arm, tohum=tohum, cfg=cfg, pd_val=pv, parametre=parametre(m), yeniden=yeniden, olu_son=bool(olu), sn=time.time() - t0),
              open(CIKTI / f"{arm}_{tohum}.json", "w", encoding="utf8"))
    print(f"{arm} tohum {tohum}: pd_val {pv:.2f}  parametre {parametre(m)}  yeniden {len(yeniden)}  ({time.time() - t0:.0f} sn)", flush=True)


def bilgi(arm, tohum):
    return json.load(open(CIKTI / f"{arm}_{tohum}.json", encoding="utf8"))


def secim():
    """Ön kayıt kuralları: H20 = aşama-1'in en iyisi, c0'dan >= 2,0 puan iyiyse; TR20 lr = TRa/TRb'den pd_val yüksek olanı."""
    c0 = bilgi("T20", 1)["pd_val"]
    pv = {a: bilgi(a, 1)["pd_val"] for a in SWEEP if (CIKTI / f"{a}_1.json").exists()}
    en = max(pv, key=pv.get)
    sec = dict(c0=c0, sweep=pv)
    if pv[en] >= c0 + 2.0:
        sec["H20"] = CFG[en]
        sec["H20_ad"] = en
    else:
        sec["H20"] = None
        sec["H20_ad"] = None
    tr = {a: bilgi(a, 1)["pd_val"] for a in ("TRa", "TRb") if (CIKTI / f"{a}_1.json").exists()}
    sec["TR"] = tr
    sec["TR20"] = CFG[max(tr, key=tr.get)] if tr else None
    sec["TR20_ad"] = max(tr, key=tr.get) if tr else None
    json.dump(sec, open(CIKTI / "secilen.json", "w", encoding="utf8"), indent=1)
    print(json.dumps(sec, indent=1), flush=True)


# ------------------------------------------------------------------ D20 verisi
def isle_d(is_):
    sigma2, c, t = is_
    bant, A_ = ORTAM[(c + t) % 6]
    p.A = g.A = A_
    fam = TUM11
    z = np.load(d.veri_yolu(bant, "egitim", c))
    H = z["yanki"][:, :A_]
    hed = [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in z["hedefler"]]
    n = len(H)
    q = np.empty((n, N, M), np.float32)
    tur = []
    onb = {}

    def kanal(dosya):
        if dosya not in onb:
            jm = np.load(d.veri_yolu(bant, "jammer", dosya))["kanal"][:, :A_]
            onb[dosya] = jm / np.sqrt((np.abs(jm) ** 2).mean((1, 2), keepdims=True))
        return onb[dosya]

    for i in range(n):
        rng = np.random.default_rng([20, 0, c, t, i])
        aile = None if rng.random() < 0.5 else fam[int(rng.integers(len(fam)))]
        tur.append(aile or "saldirisiz")
        if aile is None:
            RD = d.sahne_rd(rng, H[i], None, None, A_, sigma2[bant])
        elif aile in YENI:
            sira = u17.JAM_SIRA[aile]
            RD = u17.sahne_rd17(rng, H[i], kanal((1000 + 1000 * sira) // 50 + (c % 20))[i], aile, A_, sigma2[bant], d, p)
        else:
            RD = d.sahne_rd(rng, H[i], kanal(c % 20)[i], aile, A_, sigma2[bant])
        q[i] = k.onisle(RD)[0]
    return q, hed, tur


def veri_d():
    t0 = time.time()
    sigma2 = {b: d.gurultu_gucu(b) for b in ("f28", "f7")}
    with cf.ProcessPoolExecutor(3) as h:
        parca = list(h.map(isle_d, [(sigma2, c, t) for t in range(NTEKRAR) for c in range(NPARCA)]))
    q = np.concatenate([x[0] for x in parca])
    hed = sum((x[1] for x in parca), [])
    tur = sum((x[2] for x in parca), [])
    CIKTI.mkdir(parents=True, exist_ok=True)
    np.savez(CIKTI / "egitim_D.npz", q=q, hed=np.array(json.dumps(hed)), tur=np.array(tur))
    (CIKTI / "egitim_D.done").write_text(json.dumps({a: tur.count(a) for a in ["saldirisiz"] + TUM11}))
    print(f"D20 verisi hazır, {len(q)} sahne ({time.time() - t0:.0f} sn)", flush=True)


# ------------------------------------------------------------------ yeni ortam koşulları (h6)
def isle_yeni(is_):
    bant, A_, sigma2, kume, c, aile = is_
    p.A = g.A = A_
    z = np.load(d.veri_yolu(bant, kume, c))
    H = z["yanki"][:, :A_]
    hed = [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in z["hedefler"]]
    n = len(H)
    jam = None
    if aile is not None:
        sira = d1.AILE_NO[aile] - 1
        jam = np.load(d.veri_yolu(bant, "jammer", (1000 + 1000 * sira) // 50 + c))["kanal"][:, :A_]
        jam = jam / np.sqrt((np.abs(jam) ** 2).mean((1, 2), keepdims=True))
    q = np.empty((n, N, M), np.float32)
    istat = [np.empty((n, N, M), np.float32) for _ in e17.KLASIK6]
    for i in range(n):
        rng = np.random.default_rng([20, 1 if bant == "f7" else 0, A_, d1.KUME_NO[kume], c, d1.AILE_NO.get(aile, 0), i])
        RD = d.sahne_rd(rng, H[i], None if aile is None else jam[i], aile, A_, sigma2)
        q[i] = k.onisle(RD)[0]
        for j, S in enumerate(g.istatistikler(RD)):
            istat[j][i] = S
    return q, hed, [d3.sahne_basi(S, hed) for S in istat]


def yeni():
    t0 = time.time()
    CIKTI.mkdir(parents=True, exist_ok=True)
    npar = 1 if SMOKE else 20
    with cf.ProcessPoolExecutor(3) as h:
        for ort, (bant, A_) in YENI_ORTAM.items():
            sigma2 = d.gurultu_gucu(bant)
            isler = [("kal", "kal", None)] + [(ad, "test", aile) for ad, aile in YENI_KOS]
            for ad, kume, aile in isler:
                yol = CIKTI / f"yeni_{ort}_{ad}.pkl"
                if yol.exists():
                    continue
                parca = list(h.map(isle_yeni, [(bant, A_, sigma2, kume, c, aile) for c in range(npar)]))
                q = np.concatenate([x[0] for x in parca])
                hed = sum((x[1] for x in parca), [])
                skor = {det: sum((x[2][j] for x in parca), []) for j, det in enumerate(e17.KLASIK6)}
                pickle.dump((q, hed, skor), open(yol, "wb"))
                print(f"yeni koşul hazır: {ort}/{ad} ({time.time() - t0:.0f} sn)", flush=True)


# ------------------------------------------------------------------ değerlendirme
def ag_yukle(arm, t):
    import torch

    b = bilgi(arm, t)
    m = ag_olustur(b["cfg"])
    m.load_state_dict(torch.load(CIKTI / f"{arm}_{t}.pt", map_location="cpu", weights_only=True))
    return m.eval()


def ag_yukle_genel(arm, t):
    """T (deney 19) ve B bu dizinde değil: cikti/d19."""
    import torch

    if arm in ("T", "B"):
        m = k.ag_kur()
        m.load_state_dict(torch.load(k19.CIKTI.parent / "d19" / f"{arm}_{t}.pt", map_location="cpu", weights_only=True))
        return m.eval()
    return ag_yukle(arm, t)


def kosullar_listesi():
    """(ad, grup, kal_pkl, test_pkl, havuzlar) ; 12 ana + 6 yeni."""
    liste = []
    for ad, _, _ in k19.KOSULLAR:
        liste.append((ad, "ana", k19.KOSUL_TMP.parent / "kosul_onbellek" / "kal_kal.pkl", k19.KOSUL_TMP.parent / "kosul_onbellek" / f"test_{ad}.pkl",
                      dict(h14=e17.ADLAR, h6=e17.KLASIK6)))
    for ort in YENI_ORTAM:
        for ad, _ in YENI_KOS:
            liste.append((f"{ort}/{ad}", ort, CIKTI / f"yeni_{ort}_kal.pkl", CIKTI / f"yeni_{ort}_{ad}.pkl", dict(h6=e17.KLASIK6)))
    return liste


K19_TMP = k19.KOSUL_TMP.parent / "kosul_onbellek"


def donustur(S, yontem):
    if yontem == "M0":
        return S
    S = S.astype(np.float32)
    if yontem == "M2":
        S = S - np.median(S, axis=2, keepdims=True)
        S = S - np.median(S, axis=1, keepdims=True)
    med = np.median(S, axis=(1, 2), keepdims=True)
    mad = np.median(np.abs(S - med), axis=(1, 2), keepdims=True) * 1.4826 + 1e-6
    return (S - med) / mad


def ag_listesi(armlar):
    return [a for a in armlar if all((CIKTI / f"{a}_{t}.pt").exists() or (a in ("T", "B") and (k19.CIKTI.parent / "d19" / f"{a}_{t}.pt").exists())
                                      for t in TOHUMLAR)]


def degerlendir(armlar=("T", "T20", "H20", "TR20", "D20")):
    import torch

    torch.set_num_threads(3)
    aygit = "cuda" if torch.cuda.is_available() else "cpu"
    armlar = ag_listesi(armlar)
    aglar = {(a, t): ag_yukle_genel(a, t).to(aygit) for a in armlar for t in TOHUMLAR}
    print(f"kollar: {armlar}; {len(aglar)} ağ yüklendi, aygıt {aygit}", flush=True)
    t0 = time.time()
    esik_onb, esik_det_onb = {}, {}
    sonuc = {}
    for ad, grup, kal_yol, test_yol, havuzlar in kosullar_listesi():
        if not test_yol.exists():
            print(f"atlandı (yok): {ad}", flush=True)
            continue
        if kal_yol not in esik_onb:
            qk, hk, skor_k = pickle.load(open(kal_yol, "rb"))
            hepsi_k = np.arange(len(hk))
            esik_onb[kal_yol] = {a: d3.esikli(d3.sahne_basi(d.ag_haritasi(m, qk, aygit), hk), hepsi_k, 0.01) for a, m in aglar.items()}
            esik_det_onb[kal_yol] = {x: d3.esikli(skor_k[x], hepsi_k, 0.01) for x in skor_k}
        esik, esik_det = esik_onb[kal_yol], esik_det_onb[kal_yol]
        q, hed, skor = pickle.load(open(test_yol, "rb"))
        n = len(hed)
        hepsi = np.arange(n)
        ag_skor = {a: d3.sahne_basi(d.ag_haritasi(m, q, aygit), hed) for a, m in aglar.items()}
        rng = np.random.default_rng(12345)
        ornek = [hepsi] + [rng.integers(0, n, n) for _ in range(30 if SMOKE else 1000)]
        s = {}
        for hv, havuz in havuzlar.items():
            ref01, p01 = k19.havuz_ref(skor, havuz, n, 0.01)
            s[hv] = dict(ref=ref01, pd_ref=100 * p01[ref01], a_ref=k19.pd_ornek(skor[ref01], ornek))
        pdagi, ytag = {}, {}
        for a in armlar:
            pdagi[a] = np.array([k19.pd_ornek(ag_skor[(a, t)], ornek) for t in TOHUMLAR]).mean(0)
            ytag[a] = [float(sum((y > esik[(a, t)]).sum() for y, _ in ag_skor[(a, t)]) / n) for t in TOHUMLAR]
        sat = {}
        for a in armlar:
            r = dict(pd_ag=float(pdagi[a][0]), yt=float(np.mean(ytag[a])), yt_min=float(min(ytag[a])), yt_maks=float(max(ytag[a])),
                     pd_tohum=[100 * float(d3.yakalama(ag_skor[(a, t)], hepsi, d3.esikli(ag_skor[(a, t)], hepsi, 0.01))) for t in TOHUMLAR])
            for hv in havuzlar:
                fark = pdagi[a] - s[hv]["a_ref"]
                alt, ust = np.percentile(fark[1:], [2.5, 97.5])
                kk = pdagi[a] - pdagi["T20"] if "T20" in pdagi else None
                r[hv] = dict(D=float(fark[0]), alt=float(alt), ust=float(ust))
                if kk is not None:
                    kalt, kust = np.percentile(kk[1:], [2.5, 97.5])
                    r[hv].update(K=float(kk[0]), K_alt=float(kalt), K_ust=float(kust))
            sat[a] = r
        for hv in havuzlar:
            s[hv].pop("a_ref")
        sonuc[ad] = dict(grup=grup, n=n, havuz=s, ag=sat)
        print(f"{ad:24s} " + " ".join(f"{a}: D {sat[a]['h14' if 'h14' in havuzlar else 'h6']['D']:+6.1f}" for a in armlar) + f" ({time.time() - t0:.0f} sn)", flush=True)
    CIKTI.mkdir(parents=True, exist_ok=True)
    json.dump(sonuc, open(CIKTI / "sonuc.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
    karar()


def karar():
    sonuc = json.load(open(CIKTI / "sonuc.json", encoding="utf8"))
    ana = [c for c in sonuc if sonuc[c]["grup"] == "ana"]
    yeni_k = [c for c in sonuc if sonuc[c]["grup"] != "ana"]
    armlar = list(sonuc[ana[0]]["ag"])
    satir = ["# Deney 20 karar özeti (ön kayıt OLCUTLER20.md; D = ağ - havuz en iyisi, ana koşullarda h14, yeni ortamlarda h6; K = kol - T20)\n"]
    satir.append("## D(0,01), 3 tohum ort.; parantezde yanlış tespit/harita (kal eşiği)\n")
    satir.append("| Koşul | havuz en iyi | " + " | ".join(armlar) + " |")
    satir.append("|" + "---|" * (2 + len(armlar)))
    for c in ana + yeni_k:
        hv = "h14" if "h14" in sonuc[c]["havuz"] else "h6"
        r = sonuc[c]
        satir.append(f"| {c} | {r['havuz'][hv]['ref']} ({r['havuz'][hv]['pd_ref']:.1f}) | " + " | ".join(
            f"{r['ag'][a][hv]['D']:+.1f} ({r['ag'][a]['yt']:.3f})" for a in armlar) + " |")
    satir.append("\n## K (kol − T20), puan\n")
    satir.append("| Koşul | " + " | ".join(a for a in armlar if a != "T20") + " |")
    satir.append("|" + "---|" * (1 + len(armlar) - 1))
    for c in ana + yeni_k:
        hv = "h14" if "h14" in sonuc[c]["havuz"] else "h6"
        satir.append(f"| {c} | " + " | ".join(
            f"{sonuc[c]['ag'][a][hv]['K']:+.1f} [{sonuc[c]['ag'][a][hv]['K_alt']:+.1f};{sonuc[c]['ag'][a][hv]['K_ust']:+.1f}]" for a in armlar if a != "T20") + " |")

    def kler(a, kosul):
        return [sonuc[c]["ag"][a]["h14" if "h14" in sonuc[c]["havuz"] else "h6"]["K"] for c in kosul]

    for a, ad in (("H20", "H (hiperparametre)"), ("TR20", "TR (dikkat)")):
        if a in armlar:
            kk = kler(a, ana)
            ort, poz = float(np.mean(kk)), sum(x > 0 for x in kk)
            if a == "H20":
                et = "yararlı" if (ort >= 3 and poz >= 8) else "yararsız / gürültü düzeyinde"
            else:
                et = "daha iyi" if (ort >= 3 and poz >= 8) else ("denk" if ort > -3 else "kötü")
            satir.append(f"\n## Karar {ad}: 12 ana koşulda ort K = {ort:+.2f}, K>0 koşul sayısı {poz}/12 -> {et}")
    if "D20" in armlar:
        kn, ka = kler("D20", yeni_k), kler("D20", ana)
        y5 = sum(x >= 5 for x in kn)
        et = ("yararlı" if (y5 >= 3 and np.mean(ka) >= -3) else ("kısmen" if y5 >= 1 else "tek ortam eğitimi zaten genelliyor")) if np.mean(ka) >= -3 else "çeşitlilik bedeli var"
        satir.append(f"\n## Karar D (çeşitli veri): yeni 6 koşulda K≥5 olan = {y5}/6 (K: " + ", ".join(f'{x:+.1f}' for x in kn) + f"); 12 ana koşulda ort K {np.mean(ka):+.2f} -> {et}")
    (CIKTI / "karar.md").write_text("\n".join(satir), encoding="utf8")
    print("\n".join(satir), flush=True)


# ------------------------------------------------------------------ parça K
def kalibrasyon(armlar=("B", "T", "T20", "H20", "TR20")):
    import torch

    torch.set_num_threads(3)
    aygit = "cuda" if torch.cuda.is_available() else "cpu"
    armlar = ag_listesi(armlar)
    aglar = {(a, t): ag_yukle_genel(a, t).to(aygit) for a in armlar for t in TOHUMLAR}
    yontemler = ["M0", "M1", "M2"]
    qk, hk, _ = pickle.load(open(K19_TMP / "kal_kal.pkl", "rb"))
    hepsi_k = np.arange(len(hk))
    Sk = {a: d.ag_haritasi(m, qk, aygit) for a, m in aglar.items()}
    esik = {(a, y): d3.esikli(d3.sahne_basi(donustur(Sk[a], y), hk), hepsi_k, 0.01) for a in aglar for y in yontemler}
    del Sk
    t0 = time.time()
    sonuc = {}
    for ad, _, _ in k19.KOSULLAR:
        q, hed, skor = pickle.load(open(K19_TMP / f"test_{ad}.pkl", "rb"))
        n = len(hed)
        hepsi = np.arange(n)
        ref01, p01 = k19.havuz_ref(skor, e17.ADLAR, n, 0.01)
        pd_ref = 100 * p01[ref01]
        S = {a: d.ag_haritasi(m, q, aygit) for a, m in aglar.items()}
        sat = {}
        for (a, t) in aglar:
            for y in yontemler:
                sb = d3.sahne_basi(donustur(S[(a, t)], y), hed)
                yt = float(sum((z > esik[((a, t), y)]).sum() for z, _ in sb) / n)
                pd = 100 * float(d3.yakalama(sb, hepsi, d3.esikli(sb, hepsi, 0.01)))
                sat.setdefault(a, {}).setdefault(y, []).append((yt, pd - pd_ref))
        sonuc[ad] = {a: {y: dict(yt=float(np.mean([v[0] for v in sat[a][y]])), D=float(np.mean([v[1] for v in sat[a][y]]))) for y in yontemler} for a in sat}
        print(f"{ad:15s} " + " ".join(f"{a}:" + "/".join(f"{sonuc[ad][a][y]['yt']:.3f}" for y in yontemler) for a in armlar) + f" ({time.time() - t0:.0f} sn)", flush=True)
    CIKTI.mkdir(parents=True, exist_ok=True)
    json.dump(sonuc, open(CIKTI / "kalibrasyon.json", "w", encoding="utf8"), indent=1)
    satir = ["# Parça K: kalibrasyon (yt = kal eşiğiyle harita başına yanlış tespit; sağlıklı 0,005–0,02; D = h14'e göre)\n",
             "| Kol | Yöntem | sağlıklı koşul /12 | en kötü oran | ort D |", "|---|---|---|---|---|"]
    ozet = {}
    for a in armlar:
        for y in yontemler:
            yt = [sonuc[c][a][y]["yt"] for c, _, _ in k19.KOSULLAR]
            Dk = [sonuc[c][a][y]["D"] for c, _, _ in k19.KOSULLAR]
            sag = sum(0.005 <= v <= 0.02 for v in yt)
            kotu = max(max(v / 0.01, 0.01 / max(v, 1e-6)) for v in yt)
            ozet[(a, y)] = (sag, float(np.mean(Dk)))
            satir.append(f"| {a} | {y} | {sag} | {kotu:.1f} | {np.mean(Dk):+.1f} |")
    if "T20" in armlar:
        satir.append("\n## Karar K (T20): M düzeltir ⇔ sağlıklı koşul ≥ M0'dan +2 ve ort D en çok 3 düşer")
        for y in ("M1", "M2"):
            s0, D0 = ozet[("T20", "M0")]
            sy, Dy = ozet[("T20", y)]
            satir.append(f"- {y}: sağlıklı {s0} -> {sy}, ort D {D0:+.1f} -> {Dy:+.1f} -> " + ("DÜZELTİR" if (sy >= s0 + 2 and Dy >= D0 - 3) else "düzeltmez"))
    (CIKTI / "kalibrasyon.md").write_text("\n".join(satir), encoding="utf8")
    print("\n".join(satir), flush=True)


if __name__ == "__main__":
    komut = sys.argv[1]
    if komut == "veri_d":
        veri_d()
    elif komut == "yeni":
        yeni()
    elif komut == "egit":
        egit(sys.argv[2], int(sys.argv[3]))
    elif komut == "secim":
        secim()
    elif komut == "degerlendir":
        degerlendir()
    elif komut == "kalibrasyon":
        kalibrasyon()
    elif komut == "karar":
        karar()
    else:
        raise SystemExit(__doc__)
