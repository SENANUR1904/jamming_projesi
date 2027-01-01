"""GPU gecikmesi ve bellek ölçümü (OLCUTLER23.md). Çalıştırma (makine boşken):
    OMP_NUM_THREADS=1 python -X utf8 maliyet23.py
Çıktı: cikti/d23/maliyet23.json ve ekrana satırlar. maliyet15.py'ye dokunulmaz, yardımcıları (sahneler, MAC) ondan alınır.
"""
import json
import os
import platform
import sys
import time

import numpy as np

import maliyet15 as m15
import adaptif2 as a2
import adaptif2_gpu as a2g
import cfar14 as c14
import torch

d, p, k, g = m15.d, m15.p, m15.k, m15.g
A, BANT, N, M = m15.A, m15.BANT, m15.N, m15.M
KOK = m15.KOK
CIKTI = KOK / "cikti" / "d23"
DEV = "cuda"
satirlar = []


def kaydet(ad, aygit, kume, ms, bellek=None, **ek):
    ms = np.asarray(ms)
    r = dict(ad=ad, aygit=aygit, kume=kume, ms_ort=float(ms.mean()), ms_std=float(ms.std(ddof=1)) if len(ms) > 1 else 0.0,
             ms_ortanca=float(np.median(ms)), ms_p95=float(np.percentile(ms, 95)), tekrar=int(len(ms)), bellek_mb=bellek, **ek)
    satirlar.append(r)
    b = "" if bellek is None else f" | en yüksek GPU bellek {bellek['en_yuksek_ayrilan_mb']:.0f} MB (ayrılmış {bellek['en_yuksek_ayrilmis_mb']:.0f} MB)"
    print(f"{ad:74s} {aygit:4s} küme {kume:2d} | {r['ms_ort']:8.2f} +- {r['ms_std']:6.2f} ms (ortanca {r['ms_ortanca']:.2f}, p95 {r['ms_p95']:.2f}) "
          f"harita başına {r['ms_ort'] / kume:.3f} ms{b}", flush=True)


def gpu_bellek():
    return dict(en_yuksek_ayrilan_mb=torch.cuda.max_memory_allocated() / 2 ** 20, en_yuksek_ayrilmis_mb=torch.cuda.max_memory_reserved() / 2 ** 20)


def zamanla_gpu(fn, isinma, tekrar):
    """CUDA olaylarıyla (yalnız GPU iş süresi); fn GPU'ya yalnız gönderim yapar."""
    for _ in range(isinma):
        fn()
    torch.cuda.synchronize()
    ms = []
    for _ in range(tekrar):
        a, b = torch.cuda.Event(enable_timing=True), torch.cuda.Event(enable_timing=True)
        a.record()
        fn()
        b.record()
        torch.cuda.synchronize()
        ms.append(a.elapsed_time(b))
    return ms


def zamanla_duvar(fn, isinma, tekrar, sync=True):
    """Duvar saati (perf_counter), her çağrı sonunda GPU senkron: uçtan uca gecikme."""
    for i in range(isinma):
        fn(i)
    if sync:
        torch.cuda.synchronize()
    ms = []
    for i in range(tekrar):
        t0 = time.perf_counter()
        fn(i)
        if sync:
            torch.cuda.synchronize()
        ms.append(1e3 * (time.perf_counter() - t0))
    return ms


def genel_P_gpu(RD):
    """RD (N, M, A) karmaşık GPU tensörü -> genel beyazlatılmış güç haritası (N, M) (g.genel_beyaz ile aynı hesap)."""
    x = RD.reshape(-1, A)
    R = (x.T.to(torch.complex128) @ x.conj().to(torch.complex128)) / len(x)
    Ri = torch.linalg.inv(R + 1e-6 * R.diagonal().real.sum() / A * torch.eye(A, dtype=torch.complex128, device=RD.device)).to(torch.complex64)
    return torch.einsum("ij,jk,ik->i", x.conj(), Ri, x).real.reshape(N, M)


def ca_cfar_gpu(P, w, gd):
    """g.cfar ile aynı hesap (dairesel kutu toplamı), GPU."""
    Pd = P[None].to(torch.float64)
    buyuk = a2g._kutu_toplami(Pd, w)[0]
    ic = a2g._kutu_toplami(Pd, gd)[0]
    return (P.to(torch.float64) / ((buyuk - ic) / (w ** 2 - gd ** 2))).to(torch.float32)


def on_gpu(RD):
    """RD (N, M, A) karmaşık GPU tensörü -> ağ girdisi (1, 1, N, M): genel beyazlatma + log + medyan çıkarma (g.genel_beyaz + p.girdi ile aynı hesap)."""
    P = genel_P_gpu(RD)
    z = torch.log(P + 1e-12)
    z = z - torch.quantile(z.flatten(), 0.5)
    return z[None, None]


def main():
    torch.set_num_threads(1)
    RDler = m15.sahneler()
    print(f"N={N} M={M} A={A} | torch {torch.__version__} cuda={torch.cuda.is_available()} | {torch.cuda.get_device_name(0)} | {platform.processor()}", flush=True)
    try:
        import psutil
        for _ in range(60):
            yuk = psutil.cpu_percent(interval=5.0)
            if yuk < 25:
                break
        print(f"ölçüm öncesi toplam CPU kullanımı: %{yuk:.0f} (hedef < %25)", flush=True)
    except Exception:
        yuk = None
    m = k.ag_kur()
    m.load_state_dict(torch.load(d.CIKTI / f"{BANT}_{A}_1_ag_genel.pt", map_location="cpu", weights_only=True))
    m.eval()
    mac_ag, par_ag = m15.ag_mac(m)
    print(f"ağ: {par_ag} parametre ({par_ag * 4 / 2 ** 20:.2f} MB fp32), {mac_ag:.3e} MAC/harita", flush=True)
    mg = m.to(DEV)
    agirlik_mb = torch.cuda.memory_allocated() / 2 ** 20
    x0 = p.girdi(g.genel_beyaz(RDler[0]).astype(np.float32)[None], True, 0.0).astype(np.float32)
    xt = torch.from_numpy(x0)[:, None].to(DEV)

    # ---------------- G1: ağ çekirdeği, GPU
    for kume in (1, 8, 32):
        xb = xt.repeat(kume, 1, 1, 1)
        torch.cuda.synchronize()
        torch.cuda.reset_peak_memory_stats()
        with torch.no_grad():
            ms = zamanla_gpu(lambda: mg(xb), 30, 200)
        kaydet("G1 ağ çekirdeği (girdi GPU'da, ileri geçiş)", "gpu", kume, ms, gpu_bellek(), agirlik_mb=agirlik_mb)

    # ---------------- G2: ağ hattı uçtan uca
    def hat_a(i):                                     # mevcut kod: CPU numpy ön işlem + aktarım + GPU ağ + sonucu geri al
        return m15.ag_hat(mg, DEV)(RDler[i % len(RDler)])

    def hat_b(i):                                     # ham karmaşık RD GPU'ya, ön işlem + ağ GPU'da, sonuç geri
        RD = torch.from_numpy(RDler[i % len(RDler)].astype(np.complex64)).to(DEV)
        with torch.no_grad():
            return mg(on_gpu(RD))[0, 0].cpu().numpy()

    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()
    kaydet("G2a ağ hattı uçtan uca: CPU ön işlem + aktarım + GPU ağ", "gpu", 1, zamanla_duvar(hat_a, 3, 30), gpu_bellek())
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()
    kaydet("G2b ağ hattı uçtan uca: GPU'da ön işlem + ağ (girdi ham karmaşık RD)", "gpu", 1, zamanla_duvar(hat_b, 5, 100), gpu_bellek())
    fark = max(float(np.abs(hat_a(i) - hat_b(i)).max()) for i in range(2))
    aralik = float(np.ptp(hat_a(0)))
    print(f"G2 doğrulama: a ile b çıktısı en büyük mutlak fark {fark:.3g} (çıktı aralığı {aralik:.3g})", flush=True)
    satirlar.append(dict(ad="G2 doğrulama", max_fark=fark, aralik=aralik))

    # ---------------- G4 (ilk koşudan SONRA eklendi, OLCUTLER23 not 1): klasik CA-CFAR hattı GPU'da, aynı koşulda
    def ca_gpu(i):
        RD = torch.from_numpy(RDler[i % len(RDler)].astype(np.complex64)).to(DEV)
        return ca_cfar_gpu(genel_P_gpu(RD), 15, 7).cpu().numpy()

    fark_ca = max(float(np.abs(ca_gpu(i) - c14.cfar(m15.genel_p(RDler[i]), 15, 7, "CA")).max() / np.abs(c14.cfar(m15.genel_p(RDler[i]), 15, 7, "CA")).max()) for i in range(2))
    print(f"G4 doğrulama: GPU CA-CFAR ile CPU çıktısı göreli en büyük fark {fark_ca:.2e}", flush=True)
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()
    kaydet("G4 genel beyazlatma + CA-CFAR 15/7, RD'den harita (ham karmaşık RD girdisi)", "gpu", 1, zamanla_duvar(ca_gpu, 5, 100), gpu_bellek(),
           dogrulama_goreli_fark=fark_ca)

    # ---------------- G3 + C1: donmuş uyarlanabilir dedektörler
    sec = json.load(open(CIKTI.parent / "d22" / "ayar_son.json", encoding="utf8"))["secilen"]
    for aile, s in sec.items():
        ys, ts, so, dd = [s["yukleme"]], [s["topla"] or "max"], [s["son"]], [s["dedektor"]]
        anahtar = (dd[0], ys[0], s["topla"], so[0])

        def gpu_fn(i, s=s, ys=ys, ts=ts, so=so, dd=dd, anahtar=anahtar):
            hm = a2g.haritalar(RDler[i % len(RDler)], s["on"], s["pencere"], s["koruma"], ys, s["aci"], ts, so, dd)
            return hm[anahtar].cpu().numpy()

        def cpu_fn(i, s=s, ys=ys, ts=ts, so=so, dd=dd, anahtar=anahtar):
            return a2.haritalar(RDler[i % len(RDler)], s["on"], s["pencere"], s["koruma"], ys, s["aci"], ts, so, dd)[anahtar]

        # doğrulama: GPU ile CPU çıktısı (2 sahne)
        gfark, ayni_tepe = 0.0, True
        for i in range(2):
            a, b = cpu_fn(i), gpu_fn(i)
            gfark = max(gfark, float(np.abs(a - b).max() / np.abs(a).max()))
            ayni_tepe &= (np.unravel_index(a.argmax(), a.shape) == np.unravel_index(b.argmax(), b.shape))
        print(f"{aile}: GPU/CPU doğrulama göreli en büyük fark {gfark:.2e}, en büyük tepe aynı konumda: {bool(ayni_tepe)}", flush=True)
        torch.cuda.synchronize()
        torch.cuda.reset_peak_memory_stats()
        ms = zamanla_duvar(gpu_fn, 3, 20)
        kaydet(f"G3 ayarlı {aile.upper()} ({s['on']}, {s['pencere']}/{s['koruma']}, açı {s['aci']}): RD'den harita", "gpu", 1, ms, gpu_bellek(),
               dogrulama_goreli_fark=gfark, ayni_tepe=bool(ayni_tepe))
        ms = zamanla_duvar(cpu_fn, 2, 6, sync=False)
        kaydet(f"C1 ayarlı {aile.upper()} ({s['on']}, {s['pencere']}/{s['koruma']}, açı {s['aci']}): CPU tek iş parçacığı", "cpu", 1, ms)

    # ---------------- C1: ağ ve klasik hatlar, CPU tek iş parçacığı
    mc = m.to("cpu")
    ag_cpu = m15.ag_hat(mc, "cpu")
    kaydet("C1 ağ hattı (CPU genel beyazlatma + log + ağ), CPU tek iş parçacığı", "cpu", 1, zamanla_duvar(lambda i: ag_cpu(RDler[i % len(RDler)]), 2, 15, sync=False))
    kaydet("C1 genel beyazlatma + CA-CFAR 15/7, CPU tek iş parçacığı", "cpu", 1,
           zamanla_duvar(lambda i: c14.cfar(m15.genel_p(RDler[i % len(RDler)]), 15, 7, "CA"), 2, 15, sync=False))
    kaydet("C1 komsu_satir_sutun (SS-beyaz + 3x3 + CA 15/7), CPU tek iş parçacığı", "cpu", 1,
           zamanla_duvar(lambda i: m15.eski_en_iyi(RDler[i % len(RDler)]), 2, 15, sync=False))

    CIKTI.mkdir(parents=True, exist_ok=True)
    json.dump(dict(N=N, M=M, A=A, torch=torch.__version__, gpu=torch.cuda.get_device_name(0), cpu=platform.processor(), cpu_sayisi=os.cpu_count(),
                   cpu_yuku_once=yuk, ag_parametre=par_ag, ag_mac=mac_ag, satirlar=satirlar), open(CIKTI / "maliyet23.json", "w", encoding="utf8"),
              ensure_ascii=False, indent=1)
    print("bitti", flush=True)


if __name__ == "__main__":
    main()
