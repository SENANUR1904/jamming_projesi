"""Deney 28 (OLCUTLER28.md) parça G özellikleri: her test sahnesi için gürültüsüz, hedef dışı deterministik yankı (hayalet) ölçüleri.

  OMP_NUM_THREADS=1 python -X utf8 ozellik28.py [duman]
Girdi yalnız kanal dosyalarıdır (H); dedektör sonucu kullanılmaz. Gürültü gücü nominal sigma2 (sahne gürültü çekimine bağlı değildir).
Çıktı: cikti/d28/ozellik_d24.npz (veri24 test), ozellik_d22.npz (veri3 test): n_g0, n_g6, emax_db, tepe_db (hedef tepe SNR ortancası), n_hedef.
"""
import importlib.util
import json
import pathlib
import sys

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent
_t = importlib.util.spec_from_file_location("deney3_sionna", KOK / "deney3.py")
d3 = importlib.util.module_from_spec(_t)
sys.modules["deney3_sionna"] = d3
_t.loader.exec_module(d3)
d, p = d3.d, d3.p
N, M, A = p.N, p.M, 16
DUMAN = len(sys.argv) > 1 and sys.argv[1] == "duman"


def ozellik(H, hed, sigma2):
    Dm = H - H.mean(2, keepdims=True)
    RD = np.fft.ifft(np.fft.fft(Dm * p.W[:, :, 0][None], axis=2), axis=1) * np.sqrt(N / M)
    snr = 10 * np.log10((np.abs(RD) ** 2).sum(0) / (A * sigma2) + 1e-30)
    mask = np.ones((N, M), bool)
    tepe = []
    for r, dd, _, _ in hed:
        ir, idd = [(r + a) % N for a in range(-2, 3)], [(dd + b) % M for b in range(-2, 3)]
        mask[np.ix_(ir, idd)] = False
        tepe.append(snr[np.ix_([(r + a) % N for a in (-1, 0, 1)], [(dd + b) % M for b in (-1, 0, 1)])].max())
    nt = snr[mask]
    return int((nt >= 0).sum()), int((nt >= 6).sum()), float(nt.max()), (float(np.median(tepe)) if tepe else np.nan), len(hed)


def main():
    sigma2 = d.gurultu_gucu("f28")
    for ad, veri in (("d24", "veri24"), ("d22", "veri3")):
        if DUMAN and ad == "d24":
            continue
        cikti = {k: [] for k in ("n_g0", "n_g6", "emax_db", "tepe_db", "n_hedef")}
        for c in range(1 if DUMAN else 20):
            z = np.load(KOK / "cikti" / veri / "f28" / f"test_{c:03d}.npz")
            for H, h in zip(z["yanki"][:, :A], z["hedefler"]):
                o = ozellik(H, json.loads(str(h)), sigma2)
                for key, v in zip(cikti, o):
                    cikti[key].append(v)
        (KOK / "cikti" / ("d28_duman" if DUMAN else "d28")).mkdir(parents=True, exist_ok=True)
        np.savez(KOK / "cikti" / ("d28_duman" if DUMAN else "d28") / f"ozellik_{ad}.npz", **{k: np.array(v) for k, v in cikti.items()})
        print(ad, len(cikti["n_g0"]), "sahne", flush=True)


if __name__ == "__main__":
    main()
