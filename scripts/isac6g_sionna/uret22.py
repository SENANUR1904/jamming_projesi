"""OLCUTLER22.md: veri2 f28'in yalnız ayar için gereken parçalarını yeniden üretir (veri2 11 Aralık 2026'da diskten silindi).

uret2.py ile AYNI rastgele tohumlar ve aynı işlevler; yalnız gereken parçalar:
  eğitim 000-002 (gürültü gücü kalibrasyonu) ve 004-007 (aşama 2 taze sahneler); eğitim 000-001 aşama 1
  jammer parçaları: aile sırası genis_bant=0, kismi_bant=1, ton=3 -> parça (1000+1000*sira)//50 + c, c in {0,1,4,5,6,7}
Sionna RT kurulu ortamın Python'uyla:  python -X utf8 uret22.py [dene]
Kaldığı yerden devam eder (var olan dosyaya dokunmaz).
"""
import json
import sys
import time

import numpy as np

import uret as u
import uret2 as u2

EGITIM = [0, 1, 2, 4, 5, 6, 7]
CHUNK = [0, 1, 4, 5, 6, 7]
JAMMER = sorted({(1000 + 1000 * s) // 50 + c for s in (0, 1, 3) for c in CHUNK})


def calistir(dene):
    u2.ayarla("f28")
    u.CIKTI.mkdir(parents=True, exist_ok=True)
    s, arabalar = u.sahne_kur()
    coz = u.rt.PathSolver()
    t0 = time.time()
    for c in EGITIM:
        dosya = u.CIKTI / f"egitim_{c:03d}.npz"
        if dosya.exists():
            continue
        p0 = c * u.PARCA
        rng = np.random.default_rng(sum(map(ord, "egitim")) * 1000 + p0)
        H, hed = [], []
        for i in range(u.PARCA):
            h = u.arabalari_yerlestir(s, arabalar, rng)
            H.append(u2.yanki(s, coz, p0 + i)[0])
            hed.append(json.dumps(h))
        np.savez(dosya, yanki=np.stack(H), hedefler=np.array(hed))
        print(f"egitim {c} | {time.time() - t0:.0f} sn", flush=True)
        if dene:
            return
    for c in JAMMER:
        dosya = u.CIKTI / f"jammer_{c:03d}.npz"
        if dosya.exists():
            continue
        p0 = c * u.PARCA
        rng = np.random.default_rng(777000 + p0)
        G, K, i = [], [], 0
        while len(G) < u.PARCA:
            g, k = u.jammer_kanali(s, coz, rng, p0 * 7 + i)
            i += 1
            if g is not None:
                G.append(g)
                K.append(k)
        np.savez(dosya, kanal=np.stack(G), konum=np.array(K))
        print(f"jammer {c} | {time.time() - t0:.0f} sn", flush=True)
        if dene:
            return
    print("bitti", flush=True)


if __name__ == "__main__":
    calistir(len(sys.argv) > 1 and sys.argv[1] == "dene")
