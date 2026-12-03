# Anten sayısı ve bant deneyi: sonuç (3 Aralık 2026)

Ölçütler: [OLCUTLER2.md](OLCUTLER2.md). Kod: `uret2.py` (sahne), `deney2.py` (dedektörler), `onar2.py` (çöken ağ).
5 yapılandırma x 3 tohum. Tohumlar gürültü, jammer çekimi ve ağ başlangıcını değiştirir; yankı geometrileri ortaktır.
Benzetimdir, ölçüm değil.

## Ölçütlere göre

| Ölçüt | Sonuç |
|---|---|
| G0 | Geçti: saldırısız en iyi klasik yakalama %64,7 - %74,3 |
| K1 | Beş yapılandırmanın hiçbirinde sağlanmadı (karıştırma altında en büyük kazanç 2,2 puan) |
| A1 | Anten sayısı ve bant K1 sonucunu değiştirmiyor |

## Eşit yanlış tespitte (0,1/harita) fark: en iyi ağ - en iyi klasik, puan

| Koşul | 28 GHz A=4 | A=8 | A=16 | 7,8 GHz A=4 | A=16 |
|---|---:|---:|---:|---:|---:|
| Saldırısız | -0,9 | +0,2 | +2,6 | -1,3 | +2,0 |
| Geniş bant | -2,1 | -0,8 | +2,2 | -1,9 | +1,9 |
| Kısmi bant | -2,7 | -1,3 | +2,0 | -2,2 | +1,8 |
| Darbeli | -2,7 | -1,5 | -2,6 | -2,4 | -2,3 |
| Ton | -2,6 | -1,2 | +2,2 | -2,2 | +2,1 |
| Menzil şeridi | -0,9 | -0,5 | +0,4 | -1,8 | +0,1 |
| Doppler şeridi | -2,8 | -24,3 | -26,7 | -3,2 | -40,0 |

## Sıkı yanlış alarm noktaları (betimleyici; ölçüt değil)

16 antende (iki bant) saldırısız, geniş bant, kısmi bant ve tonda ağ, 0,01 yanlış tespit/haritada 15,1-21,2 puan, 0,03'te
8,4-12,9 puan öndedir. Darbelide 7,7-20,3 puan geridedir; Doppler şeridinde daha da geridedir. Bu, sonuçlar görüldükten
sonra öne çıkarıldı. 0,01 noktası 1000 haritada yalnız 10 yanlış tespite dayanır; eşik test etiketleriyle ayarlanır.
Doğrulamak için ölçütü önden yazılmış ayrı bir deney gerekir. Bu deney sonradan yapıldı: [SONUC3.md](SONUC3.md).

## Beklentiyle karşılaştırma

Önceden beklenen "K1 hiçbirinde sağlanmaz" ve "anten artınca iki tarafın yakalaması artar" doğru çıktı (Doppler şeridinde
ağ hariç). Doppler şeridindeki çöküş ve sıkı noktalardaki ağ üstünlüğü beklenmiyordu; nedenleri incelenmedi.

## Sapmalar

- 28 GHz, 4 anten, 3. tohumda `ag_genel` eğitimi çöktü (saldırısız testte yakalama sıfır). Yalnız o ağ farklı başlangıçla
  yeniden eğitildi. Eski sonuç `cikti/d2/f28_4_3.json.cokmus` dosyasındadır.
- Yeni 28 GHz verisinde gürültü gücü ilk Sionna deneyindekinden yaklaşık 2 dB yüksek; 4 antenli sayılar birebir kıyaslanmaz.
