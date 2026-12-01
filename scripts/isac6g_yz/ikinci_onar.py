"""SAPMA (OLCUTLER_2.md'de yok): 3. tohumun 'ag_genel' ağı eğitimde çöktü (her hücrede aynı sabit çıktı).

Aynı veri ve ayarlarla, yalnız ağın başlangıç tohumu değiştirilerek (3 -> 33) yeniden eğitilir; yalnız o ağın satırları
güncellenir. Çökmüş sonuç ikinci_3_cokmus.json olarak saklanır.

Çalıştırma: python -X utf8 ikinci_onar.py
"""
import concurrent.futures as cf
import json
import shutil

import torch

import ikinci as k
import pilot as p

if __name__ == "__main__":
    torch.set_num_threads(5)
    p.ag_kur = k.ag_kur
    tohum, taban = 3, 3 * 100000 + 20000
    kosullar = ["kal", "test"] + p.AILELER
    with cf.ProcessPoolExecutor(6) as havuz:
        X, h = k.kume(havuz, taban, None, k.ADET["egitim"])
        veri = {}
        for j, ad in enumerate(kosullar):
            aile = ad if ad in p.AILELER else None
            veri[ad] = k.kume(havuz, taban + 1000 + 100 * j, aile, k.ADET["saldiri" if aile else ad])
    print("veri hazır", flush=True)
    m, olcek = p.egit(X[0], h, True, 33, tur=12)
    torch.save(m.state_dict(), p.CIKTI / "ikinci_ag_genel_3_yeniden.pt")

    satir, t = [], None
    for ad in kosullar:
        Xd, hd = veri[ad]
        y, hs, n = p.tepeler(p.ag_calistir(m, olcek, Xd[0], True)[0], hd)
        if ad == "kal":
            t = p.esik_sec(y, n)
            continue
        satir.append(dict(tohum=tohum, det="ag_genel", kosul=ad, yt=float((y > t).sum() / n), pd=float((hs > t).mean()),
                          pd_esit_yt=float((hs > p.esik_sec(y, n)).mean())))
        print(ad, satir[-1], flush=True)

    yol = p.CIKTI / "ikinci_3.json"
    shutil.copy(yol, p.CIKTI / "ikinci_3_cokmus.json")
    eski = [s for s in json.load(open(yol, encoding="utf8")) if s["det"] != "ag_genel"]
    json.dump(eski + satir, open(yol, "w", encoding="utf8"))
    k.ozet()
