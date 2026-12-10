# Yoğun kentsel sahne (Munich): sonuç (7 Aralık 2026)

Ölçütler: [OLCUTLER9.md](OLCUTLER9.md) (veri üretilmeden önce yazıldı). 28 GHz, 16 anten, cadde ağları `ag_genel` (8 tohum, yeniden
eğitim yok), altı klasik dedektör, 1000 eşik + 1000 test sahnesi. Çalıştırma: `uret9.py`, `deney9.py` (zincir9c.sh); ham sonuç
`cikti/d9/M1.json`, özet `karar8.py`.

## Karar

- **S: 2/4 koşul -> ölçüt sağlanmadı -> "üstünlük yoğun kent kanyonunda yok" (yazılı kurala göre).**
- Ama tablo karışık ve kuralın hemen altında: D dört koşulun dördünde de pozitif ve dördünde de %95 aralığın alt sınırı sıfırın
  üstünde; yalnız büyüklük 5 puanın altına düşen iki koşul var (kuralın eşiği). Büyüklük cadde sahnesinin (11,6-19,7) belirgin gerisinde.

## Sayılar (eşit yanlış tespit 0,01/harita; D = ağ - o testte en iyi klasik, puan; %95 aralık)

| Koşul | En iyi klasik | D |
|---|---|---|
| Saldırısız | ikikat_satir_sutun | +4,7 [+2,9; +12,8] |
| Geniş bant | komsu_genel | +2,7 [+1,4; +10,7] |
| Kısmi bant | komsu_genel | +6,6 [+0,4; +12,3] |
| Ton | komsu_genel | +5,2 [+1,2; +14,7] |

## Betimleyici

- **G = 11,9** (en iyi klasiğin eşik sahnelerinde 0,1 -> 0,01 düşüşü); önceki tahminle (G >= 5 ise ağ önde) **uyumlu**; sokak sahnesi
  dışında G >= 5 olan ve ağın önde kaldığı ikinci ortam budur. Doğrulama denmez: yalnız iki ortam.
- **Gürültü:** bu sahnenin ayar gürültüsü sokak sahnesininkinden 4,6 dB **yüksek** (hedef tepe SNR'ı sokağa göre ~4,6 dB düşük yankı).
  Yani daha zayıf bir istasyon demek; kampüs tek direk sonucundaki gibi 28 dB daha güçlü bir istasyon varsayımı yok. Betimleyici:
  sokak gürültüsüyle klasik 0,01 noktasında %71,1 (kendi gürültüsüyle %63,0).
- **0,03 ve 0,1 noktaları:** D -0,2 ile -2,2 (ağ hafif geride; 0,03'te aralıklar sıfırı içeriyor, 0,1'de üç koşulda üst sınır da
  sıfırın altında); önceki sonuçlardaki gibi kazanç yalnız 0,01'de.
- **Sabit eşik (eşik sahnelerinden):** D +6,0 ile +9,7, aralıkların alt sınırı hepsinde > 0.
- Hareketli hedef yolu ortancası sahne başına 11; 1446 hedef.

## Beklentiyle karşılaştırma

"G >= 5 çıkar; ağ en az bir koşulda önde, dört koşulun hepsinde ölçüt sağlanmaz": **tuttu** (G 11,9; S 2/4). Yön güvenim yarı yarıyaydı;
sonuç ağın lehine yön gösterdi ama eşiğin altında kaldı.

## Sınırlar

Tek kent kesiti (Munich'in en kapalı koridoru, zemin düz), tek bant, bütün yüzeylerde saçılma 0,3, 8 araba, çevrimsel önek aşımı
modellenmez. Klasik sürümün test verisinde seçilmesi klasiğe küçük avantaj verir (bu yüzden D tahminleri temkinli).
Uyarlanabilir dedektörler bu sahnede yoktur.
