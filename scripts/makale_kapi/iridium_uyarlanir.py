"""Kapı testi, 2. adım: zaman içinde kaymayı uyarlanır eşik düzeltiyor mu ve bunu yaparken
uzun süren bir jammer'ı "normal" diye yutuyor mu?

Senaryo: model başka ortamda eğitilmiş, yeni ortamda temiz akış zaman sırasıyla geliyor.
Çalıştırma: python -X utf8 iridium_uyarlanir.py   (iridium_deney.py ile aynı veri)
"""
import json

import numpy as np
import pandas as pd

from iridium_deney import ALFA, CIKTI, Enerji, Orman, esik_conformal, yukle

N = 200          # kalibrasyon penceresi (parça)
GAMA = 0.005     # uyarlanır conformal adım boyu


def sabit(s):
    return np.full(len(s) - N, esik_conformal(s[:N]))


def kayan(s, korumali=False):
    """Eşik son N skordan. korumali: alarm verilen parça pencereye alınmaz."""
    pencere = list(s[:N])
    esikler = np.empty(len(s) - N)
    for t in range(N, len(s)):
        e = esik_conformal(np.array(pencere[-N:]))
        esikler[t - N] = e
        if not (korumali and s[t] > e):
            pencere.append(s[t])
    return esikler


def aci(s):
    """Gibbs-Candès uyarlanır conformal: her alarm yanlış sayılır (saldırı nadir varsayımı)."""
    esikler = np.empty(len(s) - N)
    a = ALFA
    for t in range(N, len(s)):
        kal = np.sort(s[t - N:t])
        k = int(np.ceil((N + 1) * (1 - np.clip(a, 1.0 / (N + 1), 1.0))))
        e = kal[min(max(k, 1), N) - 1]
        esikler[t - N] = e
        a += GAMA * (ALFA - float(s[t] > e))
    return esikler


YONTEM = {"sabit (bir kez kalibre)": sabit, "kayan pencere": kayan,
          "kayan + alarmı dışla": lambda s: kayan(s, True), "uyarlanır conformal": aci}


def main():
    temiz, saldiri = yukle(200)
    ortamlar = list(temiz)
    temiz_sonuc, saldiri_sonuc = [], []
    rng = np.random.default_rng(0)
    for sinif in [Enerji, Orman]:
        for kaynak in ortamlar:
            d = sinif().egit(temiz[kaynak][:int(.4 * len(temiz[kaynak]))], 0)
            for hedef in ortamlar:
                if hedef == kaynak:
                    continue
                s = d.skor(temiz[hedef])
                for ad, f in YONTEM.items():
                    alarm = s[N:] > f(s)
                    blok = np.array([b.mean() for b in np.array_split(alarm, 10)])
                    temiz_sonuc.append(dict(det=sinif.ad, yontem=ad, hedef=hedef, fa=float(alarm.mean()),
                                            en_kotu_blok=float(blok.max()), asan_blok=float((blok > 2 * ALFA).mean())))
                anahtar = (hedef, "AWGN")
                if anahtar not in saldiri:
                    continue
                js = d.skor(saldiri[anahtar])
                for uzun in [50, 200, 1000]:
                    if len(s) < N + 200 + uzun:
                        continue
                    for _ in range(5):
                        bas = int(rng.integers(N + 100, len(s) - uzun - 50))
                        j0 = int(rng.integers(0, max(1, len(js) - uzun)))
                        x = s.copy()
                        x[bas:bas + uzun] = js[j0:j0 + uzun]
                        for ad, f in YONTEM.items():
                            alarm = x[N:] > f(x)
                            a = alarm[bas - N:bas - N + uzun]
                            c = max(1, uzun // 4)
                            saldiri_sonuc.append(dict(det=sinif.ad, yontem=ad, uzunluk=uzun, yakalama=float(a.mean()),
                                                      ilk_ceyrek=float(a[:c].mean()), son_ceyrek=float(a[-c:].mean())))
        print("bitti", sinif.ad, flush=True)

    pd.set_option("display.width", 200)
    t = pd.DataFrame(temiz_sonuc)
    print("\n=== Temiz akışta yanlış alarm (hedef 0.05; 12 ortam çifti ortalaması) ===")
    g = t.groupby(["det", "yontem"])
    print(pd.DataFrame({"fa_ort": g.fa.mean(), "fa_en_kotu_cift": g.fa.max(), "en_kotu_blok_ort": g.en_kotu_blok.mean(),
                        "2x_asan_blok_orani": g.asan_blok.mean()}).round(3).to_string())
    print("\n=== Akışa gömülü jammer (AWGN) ===")
    s = pd.DataFrame(saldiri_sonuc)
    print(s.groupby(["det", "yontem", "uzunluk"])[["yakalama", "ilk_ceyrek", "son_ceyrek"]].mean().round(3).to_string())
    json.dump(dict(temiz=temiz_sonuc, saldiri=saldiri_sonuc), open(CIKTI / "iridium_uyarlanir.json", "w", encoding="utf8"))

    # kontrol: zaman sıralı yeniden kalibrasyonda ortam bazında kırılım (ortalamayı hangi ortam sürüklüyor?)
    for c in [200, 1000]:
        y = pd.DataFrame(json.load(open(CIKTI / f"iridium_sonuc_{c}.json", encoding="utf8"))["yeniden"])
        y = y[(y.det == "isolation_forest") & (y.bicim == "bitisik")]
        print(f"\n=== Kontrol, parça={c}: bitişik kalibrasyonda hedef ortama göre ortalama yanlış alarm ===")
        print(y.pivot_table(index="n", columns="hedef", values="fa_ort").round(3).to_string())


if __name__ == "__main__":
    main()
