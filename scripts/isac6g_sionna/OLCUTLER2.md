# İkinci Sionna deneyi: anten sayısı ve 6G üst orta bant (deneyden önce yazıldı, 2 Aralık 2026)

**Amaç.** TR Dizin makalesi için 6G ile ilgili iki ekseni sınamak: büyük dizi (4, 8, 16 anten) ve 7,8 GHz.

**Yapılandırmalar.** 28 GHz: 4, 8, 16 anten. 7,8 GHz: 4, 16 anten. Her biri 3 tohum. Sahne, araba yerleşimi, jamming
türleri, dedektörler (iki ön işlem; CA-CFAR, komşu toplamalı, sık örneklemeli; ağ) ilk Sionna deneyiyle aynı. İki bantta
aynı geometriler kullanılır. Eşik: normal veriden harita başına 0,1 yanlış tespit.

**İlk Sionna deneyinden farklar (baştan belirlenen):** veri yeniden üretildi (16 anten, ışın sayısı 500 bin yerine 200 bin);
4 ve 8 anten, 16 antenli verinin ilk elemanlarıdır; gürültü gücü her bant için aynı kuralla (4 antende ortanca hedef tepe
SNR'ı 14 dB, yalnız yankı gücünden) belirlenir ve anten sayısıyla değiştirilmez; "üst sınır" ağı eğitilmez; 7,8 GHz'te
hız çözünürlüğü aynı kalsın diye algılama sembolleri 29 sembolde bir alınır.

| No | Kontrol | Karar |
|---|---|---|
| G0 | Her yapılandırmada saldırısız en iyi klasik yakalama %20-%95 arasında mı? | Değilse o yapılandırma "doymuş / boş" diye işaretlenir |
| K1 | Her yapılandırmada: ağ en az 2 jamming türünde, eşit yanlış tespitte en iyi klasikten >= 5 puan iyi ve normal eşikte yanlış tespiti klasiğin 2 katını (en az 0,2) aşmıyor mu? | O yapılandırmada "öğrenme katkı veriyor / vermiyor" |
| A1 | Anten sayısı veya bant K1 sonucunu değiştiriyor mu? | Değiştirmiyorsa "sonuç bu aralıkta anten sayısına/banda bağlı değil" |

**Yalnız betimleyici (ölçüt yok):** tespit eğrileri (yakalama - harita başına yanlış tespit) ve geniş/kısmi bantta
jammer-gürültü oranı taraması (-5 ile 20 dB). Süre sınırı nedeniyle tarama yalnız 28 GHz, 4 ve 16 antende ve tek tohumla yapılır
(koşudan önce, deneme koşusunun hız ölçümünden sonra not edildi).

**Önceden beklentim:** K1 hiçbir yapılandırmada sağlanmaz. Anten arttıkça iki tarafın da yakalaması artar.
