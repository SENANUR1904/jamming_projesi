# Uyarlanabilir dedektörlerin 0,01 noktasında yeniden ayarı (TASLAK, çalıştırılmadan önce yazıldı; onay bekliyor)

Tarih: 1 Ocak 2027. Durum: **kullanıcı 1 Ocak 2027'de onayladı** ("tamam başla"; bilgisayarı çok zorlamama koşuluyla); koşular aşağıdaki yürütme notlarındaki sırayla başladı. Bu bölümün üstündeki ölçütlerde, koşu başlamadan önce hiçbir şey değiştirilmedi.

**Neden.** Future Internet major revizyonu: dört hakemin dördü de (H1-2, H2-1, H3-1, H4-1) uyarlanabilir dedektörlerin (AMF, Kelly, ACE, mah)
0,03 noktasında ayarlanıp 0,01 noktasında karşılaştırıldığını, seçilen ayarların ızgara kenarında kaldığını ve daha geniş bir ızgarayla
0,01'de yeniden ayar gerektiğini söylüyor. SONUC11 sınırlılıkları aynısını yazıyor (dört ailenin hepsi 17/9 pencere, AMF açı ızgarası 64 ve yükleme 1e-3
seçti: hepsi ızgara kenarı). Ayrıca H3-1: Kelly (%9,7) ve ACE (%5,2) ilk sonuçları neden bu kadar düşük, yardımcı hücre sayısı 16 antene göre nedir.

**Değişmeyenler (OLCUTLER11 ile aynı):** kod `ayar11.py` / `adaptif2.py` (kopyalanıp ayar22.py yapılır, eskisine dokunulmaz), ayar verisi yalnız
**eğitim sahneleri** (veri2 cadde egitim_000-001 ve egitim_004-007; veri2 11 Aralık'ta silindi, `uret2.py f28` ile aynı tohumlarla yeniden üretilir ve ilk
parçaların eski sonuçlarla örtüştüğü kontrol edilir), tohum 21, 4 ana koşul, iki aşamalı seçim, aşama 2'de taze sahneler, "seçim sonrası hiçbir şey değiştirilmez".
Değerlendirme: veri3 cadde f28, 16 anten, aynı 8 tohumlu ağ (`ag_genel`, yeniden eğitim yok), eşik sahneleri 1000, test 1000.

## Değişen 1: seçim ölçütü

Puan = ana 4 koşulda (her koşulun kendi eğitim sahnelerinden ayarlanan eşik) harita başına **0,01** yanlış tespitte ortalama yakalama (%). Eşitlikte (<=0,5 puan)
listedeki ilk (daha ucuz) seçilir. Eski ölçüt (0,03) karşılaştırma için de hesaplanıp yazılır, seçimde kullanılmaz.

## Değişen 2: ayar uzayı (genişletilmiş)

| Parametre | Eski | Yeni |
|---|---|---|
| ön işlem | ham, genel, satir_sutun | aynı |
| pencere/koruma | (9,5) (13,5) (17,9) | (9,5) (13,5) (17,9) **(25,9) (25,13) (33,13)** |
| köşegen yükleme | 1e-3 1e-2 1e-1 1 | **1e-4** 1e-3 1e-2 1e-1 1 |
| açı toplama | max, ort | aynı |
| son işlem | yok, k3, k3c | aynı |
| açı ızgarası (aşama 2) | 16 32 64 | **128** da eklenir (32 64 128; 16 çıkarıldı: eski sonuçta belirgin kötüydü) |

Aşama 1: 3 ön işlem x 6 pencere x 5 yükleme x 3 son işlem x (AMF/Kelly/ACE x 2 toplama + mah) = 1.890 ayar (eski 756); açı 32. Aile başına en iyi 2 aşama 2'ye geçer.
Pencerelerin harita boyutuna sığması kod denemesinde (`dene`) doğrulanır; sığmayan pencere listeden çıkarılır ve bu dosyaya tarihli not düşülür.

**Kenar kuralı (önceden):** Aşama 2 sonunda seçilen ayar yine bir parametrenin **en uç değerindeyse**, o parametre bir adım daha genişletilen **tek bir** ek tur
yapılır (örn. pencere (33,13) seçildiyse (41,17) eklenir). Ek turdan sonra kenarda kalırsa makalede "ızgara kenarında" diye açıkça yazılır; üçüncü tur yok.

**Süre bütçesi:** ayar toplamı en çok ~10 saat (3 işçi). Önce `dene` (küçük sahne sayısı) ile süre ölçülür; bütçeyi aşarsa ızgara, veri görülmeden, yukarıdaki sırayla küçültülür
(önce (33,13), sonra yükleme 1e-4) ve nedeni bu dosyaya yazılır.

## Yardımcı hücre sayısı (H3-1)

Her (pencere, koruma) için yardımcı hücre sayısı = pencere alanı - koruma alanı, 16 antene oranıyla tablo (koşu gerektirmez): eski ilk ayar (9,5) için yardımcı hücre sayısı
ve koşullama (R'nin tekilliği) yazılır; Kelly/ACE'nin düşük çıkmasının nedeni için "yardımcı hücre / anten" oranı verilir. Bu tablo veri okumadan hesaplanır.

## Değerlendirme (donmuş ayarla)

SONUC11 düzeni: h6 (6 klasik) ve h10 (6 klasik + 4 ayarlı uyarlanabilir) havuzları. **Fark:** koşullar yalnız 4 ana değil, **7**: saldırısız, geniş bant, kısmi bant, ton
+ **darbeli, menzil şeridi, Doppler şeridi** (H2/H3 bunların dışarıda bırakılmasını eleştirdi). D = 8 tohum ortalama ağ yakalaması - havuzdaki en iyi dedektör,
eşit yanlış tespit 0,01/harita, 1000 örnek yeniden örnekleme %95 aralığı (eski yöntem). **Ek raporlar:** (a) sabit eşik (eşik yalnızca saldırısız "kal" sahnelerinden, 0,01) ile yakalama ve
yanlış tespit/harita; (b) oracle eşitleme açıkça "oracle" etiketiyle; (c) yeniden ayardan önceki (SONUC11) D ile yan yana.

**Etiket yok, sayı var:** S4 = ana 4 koşuldan kaçında D >= 5 ve alt sınır > 0; S7 = 7 koşuldan kaçında. "Korunuyor/kısmen" gibi etiketlere yaslanılmaz;
makalede "S4 = x/4, S7 = y/7" diye yazılır. Önceki SONUC11 karar kuralı (S4 >= 3 "korunuyor") karşılaştırma için yeniden hesaplanır ama tek başına başlık cümlesi olmaz.
Ayarlı uyarlanabilir dedektör bir koşulda havuzdaki en iyiyse bu açıkça yazılır.

## Beklentim (yazılırken, düşük-orta güvenle)

- Yeni ayar, ayarlı AMF'yi 0,01'de **2-8 puan** artırır (eski ayar 0,03'te seçilmişti; pencere/yükleme kenarındaydı). En çok mah ve satir_sutun/genel + k3c'de.
- D ana 4 koşulda **1-6 puan küçülür** (SONUC11: +5,5..+8,7 civarı). Bir koşulda D'nin alt sınırı sıfırın altına inme olasılığı ~%50. S4 >= 3 kalma olasılığı ~%40.
- Darbeli ve Doppler şeridinde ağ zaten geride (SONUC3/8); yeni ayar bunu değiştirmez. S7 büyük olasılıkla S4'ten küçük (<= 4/7).
- Seçim yine en büyük pencerede (33,13) kalırsa (olasılık ~%50), kenar kuralı çalışır.
- Kelly ve ACE ayarla ancak AMF'yi yakalar, geçmez (~%75).

## Karar ve makale

Sayılar ne çıkarsa makaleye yazılır. Ağ üstünlüğü küçülürse özet/başlık/sonuç buna göre daraltılır. Bu deney hakem yanıtında H1-2, H2-1, H3-1, H4-1'e **tek ortak yanıt** olarak kullanılır.
Commit/push yalnız istenirse.

## Yürütme notları (1 Ocak 2027; hiçbir ayar sonucu görülmeden yazıldı)

1. **Eğitim sahneleri yeniden üretildi** (`uret22.py`; `uret2.py` ile aynı tohum ve işlevler, yalnız gereken parçalar: eğitim 000-002 gürültü kalibrasyonu, 000-001 aşama 1, 004-007 aşama 2; jammer parçaları 20,21,24-27 / 40,41,44-47 / 80,81,84-87). Süre ~6 dk.
2. **Doğrulama (`ayar22.py dogrula`, eski d11 sonuçlarıyla):** "test" koşulunda gürültü gücü ve sahneler eski sonuçla örtüşüyor (sahnelerin çoğunda fark ~1e-3 ve altı, bazılarında sıfır); ancak birkaç sahnede ve jammer
   koşullarının çoğunda sahne başına fark büyük (örn. geniş bant AMF tepelerinde 3-8 birim, ölçek ~100). Yani yeniden üretim **birebir aynı değil**: ışın izleme/örnekleme rastgeleliği (Sionna) aynı tohumla bile aynı yolları vermiyor. Dağılım aynı kabul edildi
   (aynı sahne, aynı üretici, aynı tohum); bu yalnız **eğitim sahnelerini** ilgilendirir, değerlendirme verisi (veri3) hiç yeniden üretilmedi. Makalede "ayar sahneleri yeniden üretildi, birebir aynı değildir" diye yazılacak. Tutarlılık kontrolü olarak aşama 1 bittikten sonra eski ızgarayla ortak ayarların
   0,03 puanları eski (SONUC11) puanlarla karşılaştırılacak (beklenti: birkaç puan içinde).
3. **Süre ölçümü (`ayar22.py dene`):** sahne başına <=15 sn (1.890 ayar, 18 grup). Aşama 1 ~400 sahne/3 işçi ≈ 35-40 dk tahmin; bütçe (10 saat) aşılmıyor, **ızgara küçültülmedi.**
4. **Eşitlikte "daha ucuz"** kodda şöyle tanımlandı: önce açı sayısı, sonra pencere alanı, sonra ön işlem (ham < genel < satir_sutun), sonra topla (max < ort), sonra son işlem (yok < k3 < k3c); puan farkı <= 0,5 ise en ucuz olan seçilir (aşama 2 için). Aşama 1'de ilk 2 yalnız puana göre (eşitlikte aynı maliyet sırası).
5. **Kenar kuralı kodu (`a3`):** uç değerler: pencere (33,13) -> (41,17); yükleme 1e-4 -> 1e-5, 1,0 -> 10; açı 128 -> 256. Ek turda yalnız seçilen ayar ve ilgili parametrenin genişletilmiş değerleri aynı aşama 2 sahnelerinde denenir; ek tur sonunda yine yeni uç değerdeyse "kenarda" diye raporlanır, üçüncü tur yok.
6. **Bağlam satırları (seçime girmez):** aşama 2'de SONUC11'de seçilen eski ayarlar ve SONUC8 ayarı da aynı sahnelerde puanlanıp yazılır.
7. İşlemci: 3 işçi x 1 iş parçacığı (16 mantıksal işlemcinin ~%20'si); kullanıcı isteğiyle çalışırken kaynak kullanımı kontrol edilir.

## Ayar sonuçları (1 Ocak 2027; değerlendirme sonuçları görülmeden, yalnız eğitim sahneleri)

- **Tutarlılık:** yeniden üretilen sahnelerde eski ızgarayla ortak 756 ayarın 0,03 puanı eskisiyle karşılaştırıldı: ortalama fark +0,02, std 0,51, en büyük |fark| 2,8, korelasyon 1,000. Yani yeniden üretim istatistiksel olarak eskiyle denk.
- **Aşama 1** (1.890 ayar, ~55 dk): tüm ailelerde en iyiler büyük pencerelerde ve `k3c` ile; 0,01 puanı eski ızgaranın en iyisine göre AMF 60,8->62,4; Kelly 58,7->61,7; ACE 48,4->50,4; mah 57,8->61,7 (aşama 1 sahneleri, seçim yanlılığı var).
- **Aşama 2** (taze sahneler, ~1,5 saat), seçilenler:
  AMF genel|25/9|yükleme 1,0|açı 32|max|k3c (60,5); Kelly ham|25/9|0,1|32|max|k3c (59,6); ACE satir_sutun|33/13|1e-4|32|max|k3c (44,6); mah ham|33/13|1e-4|k3c (53,1).
  Aynı sahnelerde eski (SONUC11) seçimler: AMF 52,6; Kelly 52,1; ACE 41,9; mah 51,3 (0,01 puanı). Ayarlı AMF/Kelly bu sahnelerde en iyi klasikten (komsu_satir_sutun 48,3) iyi; ACE ve mah iyi değil / sınırda.
  Açı ızgarası 64/128 hiçbir ailede 32'yi geçmedi. ACE'de 1e-4 ile 1e-3 (mah'ta da) aynı puan; eşitlikte listedeki ilk (1e-4) alındı.
- **Kenar kuralı, ek tur** (AMF yükleme 1,0->10; ACE ve mah pencere (33,13)->(41,17) ve yükleme 1e-4->1e-5): hiçbir ayar değişmedi (AMF yükleme 10: 58,0 < 60,5; ACE/mah 41/17: 40,8 / 51,7 < 44,6 / 53,1; 1e-5 = 1e-4). **Seçimler ızgara kenarında kalmadı**, üçüncü tur yok. Ayarlar donduruldu (`ayar_son.json`).
- **Not (açı ızgarası alt ucu):** seçilen açı 32 aşama 2 ızgarasının alt ucu; 16'nın eski sonuçta belirgin kötü olduğu bilindiği için aşağı genişletilmedi (yukarıdaki tablo kuralıyla uyumlu).
- Değerlendirme (`deney22.py`, 7 koşul, 8 tohum) bu noktada başlatıldı.
