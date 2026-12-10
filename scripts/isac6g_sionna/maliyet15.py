"""Hesap maliyeti (OLCUTLER15.md, Görev 2): ağ (ag_genel) ile CFAR / AMF dedektörlerinin harita başına çıkarım süresi, parametre sayısı, yaklaşık işlem.

Çalıştırma (makine boşken, tek iş parçacıklı sayısal kütüphanelerle):
    OMP_NUM_THREADS=1 python -X utf8 maliyet15.py
Çıktı: cikti/d15/maliyet.json ve ekrana Markdown tablosu.

"Harita" = bir menzil-Doppler sahnesi (N x M x 16 anten, ham RD girdisi) -> aynı boyda istatistik haritası. Süre, ham RD'den harita çıkana kadar tüm hattı kapsar
(ön işlem dahil). Girdi: veri3 f28 "test_000" ilk 5 sahne (gürültülü, cadde); süre sahne içeriğine pek bağlı değildir (yine de 5 sahne dönüşümlü kullanılır).
Isınma: 2 çağrı (atılır). Duvar süresine ek olarak işlemci süresi (process_time) de kaydedilir (meşgul makinede daha güvenilir). Tekrar: hızlı dedektörler 15, yavaşlar (özayrışımlı uyarlanabilir) 6; ortalama +- standart sapma (ms).
CPU: numpy/scipy tek iş parçacığı (OMP_NUM_THREADS=1); torch 1 ve 4 iş parçacığı. GPU: yalnız torch.cuda.is_available() ise ölçülür (bu kurulumda torch CPU-only olabilir).
MAC/FLOP değerleri ÇÖZÜMSEL ve YAKLAŞIKTIR (donanım sayacı yok); karmaşık MAC = 4 gerçek MAC sayıldı, 1 MAC = 2 FLOP. Özayrışım için sabit tahmin kullanıldı (aşağıda).
"""
import importlib.util
import json
import os
import pathlib
import platform
import sys
import time

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent
_tanim = importlib.util.spec_from_file_location("deney3_sionna", KOK / "deney3.py")
d3 = importlib.util.module_from_spec(_tanim)
sys.modules["deney3_sionna"] = d3
_tanim.loader.exec_module(d3)
d, d1, p, k, g = d3.d, d3.d1, d3.p, d3.k, d3.g
import adaptif2 as a2  # noqa: E402
import cfar14 as c14  # noqa: E402
import deney11 as e11  # noqa: E402
import torch  # noqa: E402

A, BANT = 16, "f28"
p.A = g.A = A
N, M = p.N, p.M
ISINMA, TEKRAR_HIZLI, TEKRAR_YAVAS = 2, 15, 6
CIKTI = KOK / "cikti" / "d15"
AILELER = ["ca", "go", "so", "os"]


def sahneler(n=5):
    z = np.load(KOK / "cikti" / "veri3" / BANT / "test_000.npz")
    sigma2 = d.gurultu_gucu(BANT)
    return [d.sahne_rd(np.random.default_rng([9, 1, 0, 0, i]), z["yanki"][i, :A], None, None, A, sigma2) for i in range(n)]


def olc(fn, RDler, tekrar, esnek_sync=None):
    for i in range(ISINMA):
        fn(RDler[i % len(RDler)])
        if esnek_sync:
            esnek_sync()
    t, tc = [], []
    for i in range(tekrar):
        t0, c0 = time.perf_counter(), time.process_time()
        fn(RDler[i % len(RDler)])
        if esnek_sync:
            esnek_sync()
        t.append(1e3 * (time.perf_counter() - t0))
        tc.append(1e3 * (time.process_time() - c0))
    olc.cpu = float(np.mean(tc))                       # işlemci süresi (tüm iş parçacıkları toplamı): meşgul makinede duvar süresine göre daha az etkilenir
    return float(np.mean(t)), float(np.std(t, ddof=1)), tekrar


# ---------------------------------------------------------------- hat tanımları
def genel_p(RD):
    return g.genel_beyaz(RD).astype(np.float32)


def ag_hat(m, aygit="cpu"):
    def f(RD):
        P = g.genel_beyaz(RD).astype(np.float32)
        x = p.girdi(P[None], True, 0.0).astype(np.float32)
        with torch.no_grad():
            return m(torch.from_numpy(x)[:, None].to(aygit))[:, 0].cpu().numpy()
    return f


def klasik_hat(ayar):
    return lambda RD: c14.haritalar(RD, [tuple(ayar)], g)


def eski_en_iyi(RD):                     # komsu_satir_sutun: satır-sütun beyazlatma + 3x3 komşu toplamı + CA-CFAR 15/7
    from scipy.ndimage import convolve
    return g.cfar(convolve(g.satir_sutun_beyaz(RD, 1), g.CEKIRDEK, mode="wrap"), 15, 7)


def uyarlanabilir_hat(s):
    def f(RD):
        return a2.haritalar(RD, s["on"], s["pencere"], s["koruma"], [s["yukleme"]], s["aci"],
                            [s["topla"] or "max"], [s["son"]], [s["dedektor"]])
    return f


# ---------------------------------------------------------------- çözümsel işlem (yaklaşık)
def ag_mac(m):
    toplam, parametre, katman = 0, 0, []

    def kanca(mod, girdi, cikti):
        mac = cikti.numel() * (mod.in_channels // mod.groups) * mod.kernel_size[0] * mod.kernel_size[1]
        katman.append(mac)

    for mod in m.modules():
        if isinstance(mod, torch.nn.Conv2d):
            mod.register_forward_hook(kanca)
    with torch.no_grad():
        m(torch.zeros(1, 1, N, M))
    parametre = sum(x.numel() for x in m.parameters())
    return int(sum(katman)), int(parametre)


def mac_genel():                          # kovaryans A^2 (tam matris hesaplanıyor) + ikinci dereceden biçim (A^2 + A); karmaşık MAC = 4 gerçek MAC
    return 4 * (A * A + A * A + A) * N * M


def mac_satir_sutun():                    # iki aşama: kovaryans (A^2) + üçgen çözüm (~A^2/2) hücre başına, her aşamada
    return 2 * 4 * (A * A + A * A // 2) * N * M


CFAR_MAC = dict(      # hücre başına yaklaşık gerçek MAC (ön işlem dışında); w: pencere, gd: koruma
    CA=lambda w, gd: 2 * 2 * 2 + 4,                     # iki ayrılabilir uniform_filter (ikişer geçiş) + bölme: ~O(1)/hücre
    GO=lambda w, gd: 2 * w * w + 4,                     # correlate: iki yarı çekirdek, her biri w x w (çekirdeğin yarısı sıfır ama tam çekirdek taranıyor)
    SO=lambda w, gd: 2 * w * w + 4,
    OS50=lambda w, gd: w * w - gd * gd,                 # percentile_filter: seçim algoritması ~ pencere hücre sayısı karşılaştırma/hücre (MAC değil, karşılaştırma)
    OS75=lambda w, gd: w * w - gd * gd,
)
KOMSU_MAC = 9


def uyarlanabilir_mac(s):
    """Hücre başına yaklaşık gerçek MAC-eşdeğeri (özayrışım için sabit: Hermitsel A x A özayrışım ~ 36 A^3 gerçek FLOP ~ 18 A^3 MAC)."""
    A2 = A * (A + 1) // 2
    ozet = {}
    ozet["yerel kovaryans (kutu toplamı, cumsum)"] = 2 * A2 * 8                         # gerçek+sanal, iki kutu, iki eksen: ~8 işlem/giriş
    ozet["özayrışım (eigh)"] = 18 * A ** 3
    ozet["yönlendirme: U^H s' (A x A) @ (A x aci)"] = 4 * A * A * s["aci"]
    if s["dedektor"] != "mah":
        ozet["AMF/Kelly/ACE pay-payda (aci başına ~3A karmaşık MAC)"] = 4 * 3 * A * s["aci"]
    ozet["U^H x, istatistik"] = 4 * A * A + 8 * A
    if s["on"] == "genel":
        ozet["ön işlem (genel beyazlatma, hücre başına)"] = mac_genel() // (N * M)
    if s["on"] == "satir_sutun":
        ozet["ön işlem (satır-sütun, hücre başına)"] = mac_satir_sutun() // (N * M)
        ozet["satır-sütun: yönlendirme dönüşümü (Sp)"] = 4 * A * A * s["aci"]
    return ozet


def main():
    torch.set_num_threads(1)
    RDler = sahneler()
    print(f"N={N} M={M} A={A} | torch {torch.__version__} cuda={torch.cuda.is_available()} | cpu_count {os.cpu_count()} | {platform.processor()}", flush=True)
    try:
        import psutil
        for _ in range(60):                         # makine meşgulse (başka süreçler) en çok ~5 dk boşalmasını bekle
            yuk = psutil.cpu_percent(interval=5.0)
            if yuk < 25:
                break
        print(f"ölçüm öncesi toplam CPU kullanımı: %{yuk:.0f} (hedef < %25)", flush=True)
    except Exception:
        yuk = None

    m = k.ag_kur()
    m.load_state_dict(torch.load(d.CIKTI / f"{BANT}_{A}_1_ag_genel.pt", map_location="cpu", weights_only=True))
    m.eval()
    mac_ag, par_ag = ag_mac(m)

    satirlar = []

    def ekle(ad, grup, fn, tekrar, flop, parametre, not_="", girdi=None, **ek):
        o, sd, n = olc(fn, RDler if girdi is None else girdi, tekrar)
        r = dict(ad=ad, grup=grup, ms_ort=o, ms_std=sd, tekrar=n, ms_cpu=olc.cpu, flop=flop, parametre=parametre, not_=not_, **ek)
        satirlar.append(r)
        print(f"{ad:58s} {o:9.2f} +- {sd:7.2f} ms (cpu {olc.cpu:8.2f})  (n={n})  FLOP~{flop:.2e}  parametre {parametre}", flush=True)

    # --- ön işlemler
    ekle("ön işlem: genel beyazlatma (g.genel_beyaz)", "on_islem", lambda RD: g.genel_beyaz(RD), TEKRAR_HIZLI, 2 * mac_genel(), 0)
    ekle("ön işlem: satır-sütun beyazlatma (g.satir_sutun_beyaz)", "on_islem", lambda RD: g.satir_sutun_beyaz(RD, 1), TEKRAR_HIZLI, 2 * mac_satir_sutun(), 0)

    # --- CFAR çekirdeği (ön işlem hazır): yalnız (komşu toplamı +) CFAR adımı; girdi genel beyazlatılmış güç haritaları
    from scipy.ndimage import convolve as cv
    Pler = [genel_p(RD) for RD in RDler]
    for tip, w, gd in [("CA", 21, 9), ("CA", 15, 7), ("GO", 15, 7), ("SO", 11, 5), ("OS75", 11, 5), ("OS75", 15, 7)]:
        mac = (CFAR_MAC[tip](w, gd) + KOMSU_MAC) * N * M
        ekle(f"CFAR çekirdeği (3x3 komşu + {tip} {w}/{gd}; ön işlem hazır)", "cfar_cekirdek",
             lambda P, tip=tip, w=w, gd=gd: c14.cfar(cv(P, c14.CEKIRDEK, mode="wrap"), w, gd, tip), TEKRAR_HIZLI, 2 * mac, 0, girdi=Pler)

    # --- klasik CFAR
    ekle("eski en iyi klasik: komsu_satir_sutun (SS-beyaz + 3x3 + CA 15/7)", "cfar", eski_en_iyi, TEKRAR_HIZLI,
         2 * (mac_satir_sutun() + (KOMSU_MAC + CFAR_MAC["CA"](15, 7)) * N * M), 0)
    kumeler = {}
    if (CIKTI / "ayar_secilen.json").exists():
        kumeler["Y"] = json.load(open(CIKTI / "ayar_secilen.json", encoding="utf8"))
    kumeler["E"] = json.load(open(KOK / "cikti" / "d14" / "ayar_secilen.json", encoding="utf8"))
    for ad_k, s in kumeler.items():
        for a in AILELER:
            ay = (s[a]["on"], s[a]["pencere"], s[a]["koruma"], s[a]["tip"], s[a]["komsu"])
            on_mac = dict(ham=2 * A * N * M, genel=mac_genel(), satir_sutun=mac_satir_sutun())[ay[0]]
            mac = on_mac + (CFAR_MAC[ay[3]](ay[1], ay[2]) + (KOMSU_MAC if ay[4] else 0)) * N * M
            ekle(f"ayarlı {ad_k} {a.upper()}: {'|'.join(str(x) for x in ay)}", "cfar", klasik_hat(ay), TEKRAR_HIZLI, 2 * mac, 0,
                 not_="CFAR ayar sayısı 5 (öğrenilen parametre yok)")

    # --- uyarlanabilir (AMF vb.)
    for s in e11.secilen_ayar():
        mc = uyarlanabilir_mac(s)
        flop = 2 * sum(mc.values()) * N * M
        for th in (1, 4):
            torch.set_num_threads(th)
            ekle(f"ayarlı {s['dedektor'].upper()} ({s['on']}, {s['pencere']}/{s['koruma']}, açı {s['aci']}), torch {th} iş parçacığı", "uyarlanabilir",
                 uyarlanabilir_hat(s), TEKRAR_YAVAS, flop, 0, not_="özayrışım maliyeti tahmini sabit (yaklaşık)", is_parcacigi=th, ayrinti=mc)
    torch.set_num_threads(1)

    # --- ağ
    flop_ag = 2 * mac_ag * 1
    flop_on = 2 * mac_genel()
    for th in (1, 4):
        torch.set_num_threads(th)
        ekle(f"ağ hattı (genel beyazlatma + log + 5 evrişim), CPU torch {th} iş parçacığı", "ag", ag_hat(m), TEKRAR_HIZLI,
             flop_ag + flop_on, par_ag, not_=f"ağ MAC {mac_ag:.3e}, parametre {par_ag}", is_parcacigi=th, mac_ag=mac_ag)
    torch.set_num_threads(1)
    # yalnız ağ (ön işlem dışında): önceden hesaplanmış girdiyle
    x0 = p.girdi(g.genel_beyaz(RDler[0]).astype(np.float32)[None], True, 0.0).astype(np.float32)
    xt = torch.from_numpy(x0)[:, None]
    for th in (1, 4):
        torch.set_num_threads(th)
        ekle(f"yalnız ağ ileri geçiş (girdi hazır), CPU torch {th} iş parçacığı", "ag_cekirdek", lambda RD, xt=xt: m(xt).detach().numpy(), TEKRAR_HIZLI,
             flop_ag, par_ag, is_parcacigi=th)
    # toplu (8 harita): harita başına süre
    xb = xt.repeat(8, 1, 1, 1)
    for th in (1, 4):
        torch.set_num_threads(th)
        o, sd, n = olc(lambda RD: m(xb).detach().numpy(), RDler, 8)
        satirlar.append(dict(ad=f"yalnız ağ ileri geçiş, 8'li küme, harita başına, CPU torch {th} iş parçacığı", grup="ag_cekirdek", ms_ort=o / 8, ms_std=sd / 8, ms_cpu=olc.cpu / 8,
                             tekrar=n, flop=flop_ag, parametre=par_ag, not_="küme süresi / 8", is_parcacigi=th))
        print(f"{'yalnız ağ, 8li küme, harita başına, CPU ' + str(th) + ' iş parçacığı':58s} {o / 8:9.2f} +- {sd / 8:7.2f} ms", flush=True)
    torch.set_num_threads(1)
    # GPU
    if torch.cuda.is_available():
        mg = m.to("cuda")
        sync = torch.cuda.synchronize
        xg = xt.to("cuda")
        o, sd, n = olc(lambda RD: mg(xg), RDler, 30, sync)
        satirlar.append(dict(ad="yalnız ağ ileri geçiş, GPU (veri GPU'da, senkron)", grup="ag_cekirdek", ms_ort=o, ms_std=sd, tekrar=n, flop=flop_ag, parametre=par_ag))
        print(f"GPU ağ (girdi GPU'da): {o:.2f} +- {sd:.2f} ms", flush=True)
        o, sd, n = olc(ag_hat(mg, "cuda"), RDler, 30, sync)
        satirlar.append(dict(ad="ağ hattı, GPU (ön işlem CPU'da + aktarım + ağ GPU'da)", grup="ag", ms_ort=o, ms_std=sd, tekrar=n, flop=flop_ag + flop_on, parametre=par_ag))
        print(f"GPU ağ hattı: {o:.2f} +- {sd:.2f} ms", flush=True)
    else:
        print("UYARI: torch.cuda.is_available() False (torch CPU-only derleme); GPU süresi ÖLÇÜLEMEDİ.", flush=True)

    CIKTI.mkdir(parents=True, exist_ok=True)
    json.dump(dict(N=N, M=M, A=A, torch=torch.__version__, cuda=torch.cuda.is_available(), cpu=platform.processor(), cpu_sayisi=os.cpu_count(),
                   cpu_yuku_once=yuk, satirlar=satirlar, ag_mac=mac_ag, ag_parametre=par_ag, isinma=ISINMA), open(CIKTI / "maliyet.json", "w", encoding="utf8"),
              ensure_ascii=False, indent=1)
    print("bitti", flush=True)


if __name__ == "__main__":
    main()
