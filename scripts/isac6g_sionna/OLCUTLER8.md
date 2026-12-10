# Dört ek deney: neden, uyarlanabilir klasik taban, tohum sayısı, saçılma (veri üretilmeden/çalıştırılmadan önce yazıldı, 6 Aralık 2026)

**Neden.** Kullanıcı isteği: makalenin "eksik bilimsel noktaları" kapatılsın (SONUC7 sonrası öneri listesi). Bu dosya,
dört deneyin hiçbiri çalıştırılmadan önce ölçütleri sabitler. Yoğun kentsel sahne (Munich) ayrı bir dosyada
(OLCUTLER9.md) önceden yazılacaktır. **Standart 3GPP TR 38.901 kanalı yapılmayacaktır:** bu belge hedef yankısı için
tek-konumlu (monostatik) algılama kanalı tanımlamaz (algılama kanalı yalnız Rel-19 ek bölümündedir) ve elimizdeki ortamda
uygulaması yoktur; yerine saçılma katsayısı değişimiyle sağlamlık kontrolü (Ek-D) konmuştur. Bu fark makalede açıkça yazılacaktır.

**Bu yazılırken görülenler.** SONUC1-7'nin hepsi; cadde sahnesinde (veri3, f28, 16 anten) ağ 0,01 noktasında klasiğin
11,6-19,7 puan önünde (SONUC3), kampüste hiçbir yerde önde değil. Uyarlanabilir dedektör kodunun (`adaptif.py`) yalnız
hız ve sayısal sağlık denemesi (6 sahne, sonuçlar kaydedilmedi); hiçbir ağ/klasik karşılaştırma görülmedi.

Ortak: 28 GHz, 16 anten, cadde gürültü gücü (`deney2.gurultu_gucu("f28")`, değişmez), cadde sahnesinin kayıtlı ağları
(`ag_genel`), eşik sahneleri 1000 ("kal"), test 1000; koşullar: saldırısız, geniş bant, kısmi bant, ton (ana dört) +
darbeli, menzil şeridi, Doppler şeridi (betimleyici). D = ağın yakalaması (tohum ortalaması) - havuzdaki en iyi klasik,
eşit yanlış tespit 0,01/harita, puan, %95 yeniden örnekleme aralığı (1000 örnek, test sahneleri üzerinden). "Ölçüt
sağlandı (S)": ana dört koşulun en az 3'ünde D >= 5 ve aralığın alt sınırı > 0. G = en iyi klasiğin eşik sahnelerinde
0,1 ve 0,01 noktaları arasındaki yakalama düşüşü (puan).

## Ek-A. Neden (müdahale): çok yollu hayalet yankılar

Sokak sahnesinde klasik dedektör 0,01'de çok hedef yitiriyor (G ~ 15), kampüste yitirmiyor (G 0,6-3,7). Önerilen
açıklama: sokakta bina duvarlarından yansıyan, hedefle aynı Dopplerde gözüken çok yollu "hayalet" yankılar, eşiği
yükselttiğinde gerçek hedefi gömüyor.

Müdahale: aynı sahne, **aynı araba yerleşimleri** (uret3 ile aynı tohum dizisi), yalnız yankıda ışın derinliği 1
(yalnız doğrudan geri yansıma; bina-araba çok yollu yankı yok). Yeni "kal" ve "test" sahneleri (1000 + 1000),
karıştırıcı kanalları veri3'tekiler (karıştırıcı yolu değiştirilmez). Dedektör ve ağlar değişmez, ağlar yeniden eğitilmez.

- **Tahmin H-A:** derinlik 1'de G < 5 (derinlik 3'te G >= 5 olduğu aynı boru hattında yeniden ölçülür).
- Destek: G(derinlik 1) < 5. Çürütme: G(derinlik 1) >= 5 -> açıklama yanlış (G'nin kaynağı başka).
- Betimleyici: D'nin her iki derinlikte değeri (ağın önceki üstünlüğü hayalet yankıya mı bağlı).
- Sınır: derinlik 1 sahnede hedef yankı gücü de değişir (araba-bina-araba yolları kalkar); gürültü aynı tutulduğundan hedef SNR'ı
  değişebilir. Bu fark, derinlik 3'e göre tepe SNR ortancası olarak raporlanır.

## Ek-B. Uyarlanabilir dizi dedektörü (Kelly GLRT, AMF, ACE)

Üç dedektör `adaptif.py`'de tanımlıdır: yerel (komşu hücrelerden, koruma dışı) antenler arası kovaryans, köşegen yükleme
%1, 32 noktalı açı taraması, açı üzerinden en büyük. Tek serbest ayar pencere boyutudur ve **hedef verisinde değil**
şöyle seçilir: veri2 cadde sahnesi "egitim_000-003" (200 sahne; değerlendirmede hiç kullanılmıyor), dört ana koşul
(karıştırıcı kanalları veri2'den), seçenekler (pencere, koruma) in {(9,5), (13,5), (17,9)}; seçim ölçütü: üç dedektörün
en iyisinin dört koşuldaki ortalama yakalaması, eşit yanlış tespit 0,03/harita. Seçim sonrası değiştirilmez.

Havuz: 6 mevcut klasik + 3 uyarlanabilir = 9. Ağlar: 8 tohum (Ek-C). Veri: veri3 f28 (değerlendirme sahneleri).

- **Karar B:** ana dört koşulda D(9 havuz) için S: >= 3 koşul sağlıyorsa "üstünlük uyarlanabilir klasik karşısında
  korunuyor"; 0 koşul sağlıyorsa "ortadan kalkıyor"; 1-2 ise "kısmen". Aynı tablo 6'lı havuzla (SONUC3'ü yeniden üretir)
  da verilir.
- **Beklentim (düşük güvenle):** ağın farkı belirgin küçülür ve dört koşulun en az birinde ölçüt sağlanmaz; "kısmen" bekliyorum.
- Betimleyici: uyarlanabilir dedektörlerin tek başına yakalamaları; darbeli ve şerit karıştırmada yanlış alarm denetimi.

## Ek-C. Tohum sayısı

`ag_genel` ağları 4-8 tohumlarıyla, deney2'deki aynı tarifle (aynı eğitim verisi üretimi, 12 tur, çökerse bir kez yeniden)
eğitilir; toplam 8 tohum. Ek-B ve Ek-A karşılaştırmaları 8 tohum ortalamasıyla yapılır; 3 tohumlu (1-3) değerler de verilir.
Tohumlar arası standart sapma (D, 0,01, dört koşul) bildirilir. Karar yok; yalnız ana kararın (Ek-B) 3 ve 8 tohumla aynı
çıkıp çıkmadığı belirtilir.

## Ek-D. Sağlamlık: saçılma katsayısı

Aynı sahne ve yerleşimler, derinlik 3, saçılma katsayısı 0,1 ve 0,6 (esas deney 0,3). Kal/test 1000+1000 her biri,
karıştırıcı kanalları veri3'ten. Havuz: 6 klasik (uyarlanabilir yok), ağlar 1-3 (yeniden eğitim yok), aynı gürültü.

- **Karar D:** iki değerde de S sağlanırsa "cadde üstünlüğü saçılmaya karşı sağlam"; yalnız birinde ise "saçılmaya
  bağlı"; hiçbirinde ise "esas değer bile ayrıcalıklı".
- **Beklentim:** yön korunur (D > 0 dört koşulda) ama büyüklük değişir; S'yi iki değerde de geçmesini beklemiyorum.

## Sınırlar

Tek cadde sahnesi (basit sokak kanyonu, 8 araba); kampüs deneyleri bu dört deneyde yeniden çalıştırılmaz. Ek-A'da
ışın derinliği tek bir yapay müdahaledir (gerçek dünyada çok yolu kapatan bir şey yoktur). Uyarlanabilir dedektörde yalnız
pencere boyutu seçilir, başka bir ayar (yükleme, açı ızgarası) taranmaz; bu, klasik tarafı yine de eksik ayarlı
bırakabilir. Tohum sayısı 8'dir, 3'ten iyidir ama küçüktür.
