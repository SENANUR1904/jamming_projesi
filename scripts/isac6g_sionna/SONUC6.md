# Kampüsün öbür yolları: sonuç (5 Aralık 2026)

Ölçütler: [OLCUTLER6.md](OLCUTLER6.md) (veri üretilmeden önce yazıldı). 28 GHz, 16 anten, cadde ağları `ag_genel`
(yeniden eğitim yok), yol başına 1000 eşik + 1000 test sahnesi. Çalıştırma: `zincir7.sh` (4 Aralık 23:42'de başladı,
5 Aralık 02:32'de durduruldu, 12:57'de kaldığı yerden sürdü); ham sonuç `cikti/d6/`.

## Kararlar

- **Dört yeni yolun hiçbiri ölçütü geçmedi** (S: 0/4 koşul, dört yolda da) -> "üstünlük kampüsün sınanan öbür
  yollarında da yok".
- **Tahmin H: ayırt edici biçimde sınanamadı.** Dört yolda da tuttu (G < 5 ve D < 5), ama G >= 5 olan hiçbir yeni yol
  çıkmadı; tahminin "G büyükse ağ öne geçer" yarısı hiç sınanmadı.

## Sayılar (eşit yanlış tespit 0,01/harita; D = ağ - o yolda en iyi klasik, puan)

| Yol | G | Saldırısız | Geniş bant | Kısmi bant | Ton |
|---|---|---|---|---|---|
| y1 | 1,4 | -1,6 [-2,8; -0,1] | -1,9 | -3,1 | -3,6 |
| y2 | 1,0 | -2,3 [-4,0; +0,3] | -2,2 | -3,2 | -3,0 |
| y3 | 0,7 | -1,0 [-1,9; +1,1] | -1,4 | -2,6 | -1,6 |
| y4 | 0,6 | -1,5 [-2,5; -0,4] | -1,5 | -3,9 | -2,7 |

16 yol-koşul birleşiminin 16'sında D eksi; 13'ünde %95 aralığın üst sınırı da sıfırın altında. En iyi klasik hemen her
yerde `ikikat_genel`.

## Betimleyici

- 0,03: D -0,8 ile -3,2; 0,1: -0,1 ile -2,4; yolun eşik sahnelerinden sabit eşik: -1,5 ile -3,1 (ağın yanlış tespiti
  0,004-0,016/harita).
- Altı ortam, saldırısız (G eşik sahnelerinden, aynı tanım; `dusus6.py`):

| Ortam | G | D (cadde ağı) |
|---|---|---|
| Cadde sahnesi | 14,8 | +12,4 [5,4; 18,9] |
| Kampüs 1. yol (SONUC4) | 1,5 | -2,9 [-5,0; -1,6] |
| Kampüs y1-y4 | 0,6-1,4 | -1,0 ile -2,3 |

G >= 5 olan tek ortam cadde sahnesidir. Altı noktanın gösterdiği ilişki **tek bir uç noktaya** dayanır.

## Beklentiyle karşılaştırma

"Çoğu yeni yol S'yi geçmez" beklentisi tuttu (hiçbiri geçmedi).

## Sınırlar

Beş kampüs yolu aynı modelden ve birbirine benzer: açık ortam, binalar yoldan uzak, bütün yüzeyler beton, ağaç yok.
Beş yol beş bağımsız ortam sayılmamalıdır. Yerinde eğitim yalnız 1. yolda denendi (SONUC5). G'nin büyük olduğu başka
ortamlar (yoğun kentsel sahneler) sınanmadı. Tek bant, tek anten sayısı.
