# Yerinde eğitim sınaması sonucu: kampüste eğitilen ağ (4 Aralık 2026)

Ölçütler: [OLCUTLER5.md](OLCUTLER5.md) (veri üretilmeden önce yazıldı). 28 GHz, 16 anten, 3000 kampüs sahnesiyle
eğitim (tohum 1-3), 1000 yeni eşik + 1000 yeni test sahnesi. Çalıştırma: `zincir6.sh`; ham sonuç `cikti/d5/`.

## Karar: yerinde eğitim sorunu çözmüyor

Y1, Y2, Y3 ve Y4'ün dördü de 0/4 koşulla kaldı.

Eşit yanlış tespit 0,01/harita; D = kampüs ağı - kampüste en iyi klasik (puan), köşeli parantez %95 aralığı:

| Koşul | Klasik | Kampüs ağı | D | Kampüs ağı - cadde ağı (Y4) |
|---|---|---|---|---|
| Saldırısız | %62,0 | %59,6 | -2,4 [-3,7; -0,9] | -0,1 [-1,1; +0,9] |
| Geniş bant | %53,0 | %51,1 | -2,0 [-3,5; -0,8] | -0,1 [-1,3; +0,6] |
| Kısmi bant | %52,7 | %50,5 | -2,2 [-6,1; -0,7] | -0,4 [-3,5; +0,6] |
| Ton | %54,2 | %51,6 | -2,6 [-3,7; -1,6] | -0,0 [-0,6; +0,8] |

0,03 noktasında D -1,5 ile -2,2; 0,1'de -0,9 ile -1,5; kampüs eşiğiyle -1,7 ile -2,6 (ağın yanlış tespiti
0,009-0,012). En iyi klasik bu dört koşulda `ikikat_genel`.

Kampüste eğitmek, bu dört koşulda, cadde ağına göre ölçülebilir bir fark yaratmadı. SONUC4'teki "kayıp, ağın yalnız
cadde yankılarıyla eğitilmesinden" varsayımı **desteklenmedi**.

## Betimleyici

- **Darbeli, menzil, Doppler şeridi** (0,01): D -14,2, -11,3, -24,0. Kampüs ağı - cadde ağı: +1,8 [-3,2; +5,5],
  -8,5 [-15,5; -1,9], +5,9 [+3,3; +8,3] (yön tutarlı değil).
- Bu üç koşulun kampüs eşikli satırlarından darbeli ve Doppler'deki artı farklar **karşılaştırma değildir**: ağın yanlış
  tespiti 0,082 ve 1,39/harita (hedef 0,01).

## Sonradan bakılan (önceden yazılmış ölçüt değil)

Saldırısız test, en iyi klasik ve ağın (`ag_genel`) yakalaması, yanlış tespit/harita 0,01 -> 0,03 -> 0,1:

| Sahne | En iyi klasik | Ağ |
|---|---|---|
| Cadde (SONUC3 verisi) | %57,8 -> 66,1 -> 72,3 | %70,2 -> 72,4 -> 73,9 |
| Kampüs | %62,0 -> 63,2 -> 63,8 | %59,6 -> 61,2 -> 62,8 |

Caddede klasik dedektör, düşük yanlış tespitte, 0,1'de bulduğu hedeflerin bir bölümünü yitiriyor (14,5 puan); ağın
kazandığı pay bu. Kampüste aynı kayıp yalnız 1,7 puan: eğri neredeyse düz, düşük yanlış tespitte ağın kazanabileceği
pay çok küçük. Bu bir **betimlemedir**; klasik dedektörün caddede neden kaybettiği (örneğin güçlü bina yansımaları)
sınanmadı.

## Beklentiyle karşılaştırma

Y4'ün geçmesi bekleniyordu; **yanlış çıktı**. Y1'in geçme olasılığı yarıdan düşük görülmüştü; geçmedi.

## Sınırlar

Tek kampüs sahnesi, tek bant, tek ağ yapısı, aynı eğitim miktarı; daha büyük ağ veya daha çok veri denenmedi. Eğitim
kaybı kampüste (0,037-0,058) caddedekinden (0,026-0,037) yüksek kaldı. Bütün yüzeyler beton, ağaç yok. En iyi klasik
sürüm test verisinde altı aday arasından seçildi (OLCUTLER5'teki kural); bu, klasik tarafa küçük bir avantaj verebilir.
En iyi klasik sürüm sahneye göre değişti (caddede `komsu_satir_sutun`, kampüste `ikikat_genel`).
