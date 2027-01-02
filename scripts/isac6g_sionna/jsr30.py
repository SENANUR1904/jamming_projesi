"""Deney 30 parça A (OLCUTLER30.md): karıştırıcı / hedef güç oranı (JSR) tablosu — veri24 test sahneleri, deney 24 ile AYNI sahne ve gürültü çekimi.

  OMP_NUM_THREADS=1 python -X utf8 jsr30.py            (varsayılan: 6 parça = 300 sahne / aile; çıktı cikti/d30/jsr30.md/json)
  DUMAN=1 python -X utf8 jsr30.py                      (hata arama: eski veri3, 1 parça; sayılar kullanılmaz)

sahne_rd (deney2.py) karıştırıcı bileşeni ayrı izlenecek biçimde AYNEN yeniden yazılır (aynı rastgele çekim sırası); toplam harita, deney2.sahne_rd ile
karşılaştırılır (fark > 1e-9 ise durur). Hiçbir dedektör ya da ağ çalıştırılmaz.
Ölçüler (16 antenin toplam gücü, menzil-Doppler hücresi başına; nominal gürültü sigma2 ile):
  JSR_ort  = karıştırıcının harita ortalama gücü / hedef tepe gücü          (dB)
  JSR_tepe = karıştırıcının haritadaki en büyük hücre gücü / hedef tepe gücü (dB)
  JNR_ort  = karıştırıcının harita ortalama gücü / (A sigma2) ; SNR_hedef = hedef tepe gücü / (A sigma2)
Hedef tepe gücü: hedef çevresinde 3x3 hücrenin en büyüğü (gürültüsüz yankı), sahnedeki GÜCÜ > 0 hedeflerin ortancası; hiç güçlü hedefi olmayan sahne atlanır ve sayılır.
"""
import json
import os
import pathlib

import numpy as np

import deney24 as m

d, d1, p = m.d, m.d1, m.p
KOK, BANT, A, TOHUM_RT, VERI, DUMAN = m.KOK, m.BANT, m.A, m.TOHUM_RT, m.VERI, m.DUMAN
AILELER = ["genis_bant", "kismi_bant", "ton", "darbeli", "menzil_seridi", "doppler_seridi"]
PARCA = 1 if DUMAN else 6
CIKTI = KOK / "cikti" / ("d30_duman" if DUMAN else "d30")
N, M = p.N, p.M


def isle(RD_D):
    """(N, M, A) -> menzil-Doppler haritası (sahne_rd'nin son adımı; doğrusal)."""
    D = RD_D - RD_D.mean(1, keepdims=True)
    return np.fft.ifft(np.fft.fft(D * p.W, axis=1), axis=0) * np.sqrt(N / M)


def sahne_parcali(rng, H, G, aile, sigma2):
    """deney2.sahne_rd ile AYNI çekim sırası; (toplam_RD, karıştırıcı_RD). H: (A, N, M)."""
    gur = sigma2 * 10 ** (rng.uniform(-3, 3) / 10)
    D = np.transpose(H, (1, 2, 0)).astype(np.complex128) + np.sqrt(gur) * p.cn(rng, N, M, A)
    if rng.random() < 0.3:
        ig = gur * 10 ** (rng.uniform(-10, 3) / 10)
        D += np.sqrt(ig) * p.cn(rng, N, M)[:, :, None] * d.dizi(A, rng.uniform(-1.2, 1.2))
    J = np.zeros_like(D)
    Gt = G.T[:, None, :]
    if aile == "menzil_seridi":
        r = rng.uniform(3, N - 4)
        iz = np.exp(-2j * np.pi * np.arange(N) * r / N)[:, None] * np.exp(2j * np.pi * rng.random(M))[None, :]
        J = np.sqrt(gur * 10 ** (rng.uniform(-15, 0) / 10)) * iz[:, :, None] * Gt
    elif aile == "doppler_seridi":
        dd = rng.uniform(3, M / 2 - 1) * rng.choice([-1, 1])
        iz = np.exp(2j * np.pi * np.arange(M) * dd / M)[None, :] * np.exp(2j * np.pi * rng.random(N))[:, None]
        J = np.sqrt(gur * 10 ** (rng.uniform(-15, 0) / 10)) * iz[:, :, None] * Gt
    else:
        oran = rng.uniform(0, 15)
        mu = d1.maske(rng, aile, gur * 10 ** (oran / 10))
        J = np.sqrt(mu)[:, :, None] * p.cn(rng, N, M)[:, :, None] * Gt
    return isle(D + J), isle(J), gur


def hedef_tepe_gucu(H, hed):
    """Gürültüsüz yankıdan (H: (A, N, M)) hedef çevresi 3x3'ün en büyük toplam (anten) gücü; sahnedeki hedeflerin ortancası."""
    R = isle(np.transpose(H, (1, 2, 0)).astype(np.complex128))
    P = (np.abs(R) ** 2).sum(2)
    v = [P[np.ix_([(r + a) % N for a in (-1, 0, 1)], [(dd + b) % M for b in (-1, 0, 1)])].max() for r, dd in hed]
    v = [x for x in v if x > 0]                              # gürültüsüz yankısı sıfır olan (görünmez) hedefler ortancaya girmez
    return float(np.median(v)) if v else float("nan")


def main():
    sigma2 = d.gurultu_gucu(BANT)
    sonuc, satir = {}, []
    for aile in AILELER:
        sira = d1.AILE_NO[aile] - 1
        jsr_o, jsr_t, jnr_o, snr_h = [], [], [], []
        atlanan = 0
        for c in range(PARCA):
            z = np.load(m.yol("test", c))
            H = z["yanki"][:, :A]
            hed = [[(int(r), int(dd)) for r, dd, _, _ in json.loads(x)] for x in z["hedefler"]]
            jam = np.load(KOK / "cikti" / VERI / BANT / f"jammer_{(1000 + 1000 * sira) // 50 + c:03d}.npz")["kanal"][:, :A]
            jam = jam / np.sqrt((np.abs(jam) ** 2).mean((1, 2), keepdims=True))
            denetlendi = False
            for i in range(len(H)):
                if not hed[i]:
                    continue
                rng = np.random.default_rng([TOHUM_RT, d1.KUME_NO["test"], c, d1.AILE_NO[aile], i])
                toplam, J, _ = sahne_parcali(rng, H[i], jam[i], aile, sigma2)
                if not denetlendi:                                               # aynı çekimle deney2.sahne_rd'ye eşit olmalı (her parçanın ilk sahnesi)
                    denetlendi = True
                    rng2 = np.random.default_rng([TOHUM_RT, d1.KUME_NO["test"], c, d1.AILE_NO[aile], i])
                    ref = d.sahne_rd(rng2, H[i], jam[i], aile, A, sigma2)
                    assert np.abs(ref - toplam).max() < 1e-9 * max(1.0, np.abs(ref).max()), f"yeniden yazım sahne_rd ile farklı ({aile}, parça {c})"
                PJ = (np.abs(J) ** 2).sum(2)
                Pt = hedef_tepe_gucu(H[i], hed[i])
                if not (Pt > 0 and PJ.mean() > 0):                                # güçlü hedefi olmayan sahne (ya da karıştırıcı gücü 0) atlanır ve sayılır
                    atlanan += 1
                    continue
                jsr_o.append(10 * np.log10(PJ.mean() / Pt))
                jsr_t.append(10 * np.log10(PJ.max() / Pt))
                jnr_o.append(10 * np.log10(PJ.mean() / (A * sigma2)))
                snr_h.append(10 * np.log10(Pt / (A * sigma2)))
        q = lambda x: [float(np.percentile(x, v)) for v in (10, 50, 90)]
        sonuc[aile] = dict(n=len(jsr_o), atlanan=atlanan, JSR_ort=q(jsr_o), JSR_tepe=q(jsr_t), JNR_ort=q(jnr_o), SNR_hedef=q(snr_h),
                           oran_tepe_ge0=float(np.mean(np.array(jsr_t) >= 0)), oran_ort_ge0=float(np.mean(np.array(jsr_o) >= 0)))
    satir.append(f"# Deney 30 parça A — JSR tablosu (veri24 test sahneleri, ilk {PARCA * 50} sahne / aile; hedefsiz sahneler atlandı)\n")
    satir.append("Değerler: ortanca [%10, %90] dB; 16 antenin toplam gücü, nominal gürültü sigma2'ye göre. JSR = karıştırıcı gücü / hedef tepe gücü.\n")
    satir.append("| aile | n (atlanan) | hedef tepe SNR | karıştırıcı ort. JNR | JSR_ort | JSR_tepe | JSR_tepe ≥ 0 dB oranı | JSR_ort ≥ 0 dB oranı |")
    satir.append("|---|---|---|---|---|---|---|---|")
    f = lambda v: f"{v[1]:.1f} [{v[0]:.1f}, {v[2]:.1f}]"
    for aile, s in sonuc.items():
        satir.append(f"| {aile} | {s['n']} ({s['atlanan']}) | {f(s['SNR_hedef'])} | {f(s['JNR_ort'])} | {f(s['JSR_ort'])} | {f(s['JSR_tepe'])} | {100 * s['oran_tepe_ge0']:.0f} % | {100 * s['oran_ort_ge0']:.0f} % |")
    CIKTI.mkdir(parents=True, exist_ok=True)
    (CIKTI / "jsr30.md").write_text("\n".join(satir), encoding="utf8")
    json.dump(sonuc, open(CIKTI / "jsr30.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print("\n".join(satir))


if __name__ == "__main__":
    main()
