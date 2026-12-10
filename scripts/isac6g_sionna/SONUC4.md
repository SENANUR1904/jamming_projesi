# Yeni ortam sınaması sonucu: kampüs sahnesi (4 Aralık 2026)

Ölçütler: [OLCUTLER4.md](OLCUTLER4.md) (kampüs verisi üretilmeden önce yazıldı). 28 GHz, 16 anten, cadde sahnesinde
eğitilmiş kayıtlı ağlar (yeniden eğitim yok), 1000 eşik + 1000 test sahnesi (1481 hedef). Çalıştırma: `zincir5.sh`;
ham sonuç `cikti/d4/`.

## Karar: üstünlük yeni ortamda KORUNMADI

K1, K2 ve K3'ün üçü de 0/4 koşulla kaldı.

Eşit yanlış tespit 0,01/harita; D = ağ - kampüste en iyi klasik (puan), köşeli parantez %95 aralığı:

| Koşul | Klasik | Ağ | D | Caddede D (SONUC3) |
|---|---|---|---|---|
| Saldırısız | %63,1 | %60,2 | -2,9 [-5,0; -1,6] | +12,4 |
| Geniş bant | %50,8 | %48,5 | -2,4 [-3,8; -1,2] | +18,6 |
| Kısmi bant | %53,2 | %49,5 | -3,7 [-5,2; -2,4] | +16,2 |
| Ton | %55,2 | %51,4 | -3,8 [-6,1; -2,2] | +15,9 |

0,03 noktasında D -1,5 ile -3,1; 0,1'de -1,4 ile -2,5; kampüs eşiğiyle (K3) -1,4 ile -1,6 (ağın yanlış tespiti
0,015-0,018). Kampüste en iyi klasik çoğunlukla `ikikat_genel`.

## Betimleyici

- **Darbeli, menzil, Doppler şeridi** (0,01): D -10,9, -2,2, -30,5.
- **Cadde eşikleri hiç ayarlanmadan:** D saldırısız/geniş/kısmi/ton +10,6 ile +17,2 görünür, ama bu **eşit yanlış tespitte
  bir üstünlük değildir**: klasik dedektörlerin tümü kampüste 0,000 yanlış tespit/harita veriyor (eşik gereğinden sıkı,
  yakalama 63'ten 30-48'e düşüyor), ağ ise 0,004-0,007. Söylenebilecek olan yalnız ağın eşiğinin hedefe (0,01) daha yakın
  kaldığıdır. Doppler şeridinde ağın cadde eşiği 0,88 yanlış tespit/harita veriyor.
- Mutlak yakalama (saldırısız, 0,01): klasik caddede %57,8, kampüste %63,1; ağ caddede %70,2, kampüste %60,2. Sahneler
  farklı olduğundan (hedef görünürlüğü aynı değil) ortamlar arası mutlak karşılaştırma dikkatle okunmalıdır.

## Beklentiyle karşılaştırma

Üstünlüğün küçülmesi beklenmişti; tamamen kayboldu ve işaret değiştirdi. K1 için "geçme olasılığı yarıdan biraz yüksek"
tahmini yanlış çıktı.

## Sınırlar ve açık soru

Tek yeni ortam, tek bant, aynı benzetim aracı; bütün yüzeyler beton. Kaybın nedeni sınanmadı. En olası açıklama (ağın
yalnız cadde yankılarıyla eğitilmesi) bir varsayımdır; kampüste eğitilen ağ denenmedi.
