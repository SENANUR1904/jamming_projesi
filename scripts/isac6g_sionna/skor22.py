"""Deney 27 hazırlık (OLCUTLER27.md): deney 22'nin (veri3) önbelleğe alınmış sahne başı dedektör skorlarından + donmuş 8 ağın çıkarımından
cikti/d22/skor_<koşul>.pkl dosyalarını üretir (deney 24'ün skor_*.pkl biçimiyle aynı). Yeni sahne üretilmez, hiçbir şey yeniden ayarlanmaz/eğitilmez.

  OMP_NUM_THREADS=1 python -X utf8 skor22.py
Önbellek eksikse yeniden hesaplamaya GİRMEZ, hata verir.
"""
import hashlib
import json
import pickle
import time

import numpy as np

import deney22 as m

CIKTI = m.KOK / "cikti" / "d22"


def onbellek(kume, aile, c, ayarlar):
    return m.TMP / f"{kume}_{aile}_{c}_{hashlib.md5(json.dumps(ayarlar, sort_keys=True).encode()).hexdigest()[:8]}.pkl"


def main():
    import torch

    torch.set_num_threads(3)
    t0 = time.time()
    tohumlar = list(range(1, 9))
    ayarlar = m.secilen_ayar()
    adlar = m.KLASIK6 + m.AYLAR
    sigma2 = m.d.gurultu_gucu(m.BANT)
    aglar = {}
    for t in tohumlar:
        net = m.k.ag_kur()
        net.load_state_dict(torch.load(m.d.CIKTI / f"{m.BANT}_{m.A}_{t}_ag_genel.pt", map_location="cpu", weights_only=True))
        net.eval()
        aglar[("ag_genel", t)] = net
    isler = [("kal", None)] + [("test", None if c == "test" else c) for c in m.AILE]
    for kume, aile in isler:
        eksik = [c for c in range(m.PARCA_SAYISI) if not onbellek(kume, aile, c, ayarlar).exists()]
        assert not eksik, f"önbellek eksik: {kume}/{aile} parçalar {eksik}"
    for kume, aile in isler:
        parca = [pickle.load(open(onbellek(kume, aile, c, ayarlar), "rb")) for c in range(m.PARCA_SAYISI)]
        q = np.concatenate([x[0] for x in parca])
        hed = sum((x[1] for x in parca), [])
        skor = {(det, 0): sum((x[2][j] for x in parca), []) for j, det in enumerate(adlar)}
        for anahtar, net in aglar.items():
            skor[anahtar] = m.d3.sahne_basi(m.d.ag_haritasi(net, q, "cpu"), hed)
        n = len(hed)
        if kume == "kal":
            pickle.dump(dict(skor=skor, n=n, adlar=adlar, tohumlar=tohumlar), open(CIKTI / "skor_kal.pkl", "wb"))
            ad = "kal"
        else:
            ad = aile or "test"
            pickle.dump(dict(skor=skor, n=n), open(CIKTI / f"skor_{ad}.pkl", "wb"))
        print(f"{ad}: {n} sahne ({time.time() - t0:.0f} sn)", flush=True)
    print("bitti", flush=True)


if __name__ == "__main__":
    main()
