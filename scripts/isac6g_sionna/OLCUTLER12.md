# Zayıf noktayı azaltma denemesi: karıştırmalı eğitim (A) ve satır-sütun beyazlatılmış girdi (B) (çalıştırmadan önce yazıldı, 8 Aralık 2026)

**Neden.** Sokak sahnesinde (veri3, 28 GHz, 16 anten) yalnız karıştırmasız veriyle eğitilen `ag_genel`, darbeli
(D(0,01) yaklaşık -42 puan), menzil şeridi (-13..-23) ve Doppler şeridi (-47..-48) karıştırmada en iyi klasik dedektörün
çok gerisinde ve normal eşikte yanlış alarmı tutamıyor (SONUC3: 0,36-12,8 yanlış tespit/harita). Bu belge, iki
müdahalenin bu zayıflığı azaltıp azaltmadığını çalıştırmadan önce sabitler. Hiçbir sayı bu yazılırken yeni görülmedi;
bilinenler SONUC3 ve SONUC8'dir (temel ağların sayıları orada).

## Ortak düzen (iki müdahalede ve temelde aynı)

- Değerlendirme: deney8 akışı, `veri3/f28`, 1000 eşik ("kal") + 1000 test sahnesi, `deney3.YENI_TOHUM=9` gürültü ve karıştırma
  çekimi, cadde gürültü gücü (`deney2.gurultu_gucu("f28")`, değişmez), karıştırıcı kanalları veri3'ten. Havuz: 6 eski klasik
  dedektör (`g.YONTEM`); uyarlanabilir dedektörler **bu denemede yoktur** (SONUC8'de hiç rekabetçi çıkmadılar ve en iyi klasik
  değişmedi; yeniden hesaplamak gereksiz hesap yükü olurdu).
- Ağ yapısı (`ikinci.ag_kur`), eğitim tarifi (`deney2.egit`: 12 tur, Adam 3e-3, kayıp aynı, 64 satırlık kırpma), tohum sayısı
  3 (tohumlar 1, 2, 3; başlangıç ağırlıkları tohumla aynı eşlenir), eğitim ölçeği **6000 sahne** (veri2 "egitim" 60 parça x 2 tekrar).
  Eğitim yalnız `cikti/veri2/f28/egitim_*` ve `cikti/veri2/f28/jammer_000-019` (eğitim karıştırıcı havuzu, değerlendirmedeki
  kanallardan ayrık) ile yapılır. Değerlendirme sahneleri eğitimde ve ayarda kullanılmaz; hiçbir ayar test sahnelerine göre yapılmaz.
- Çökme: eğitimden sonra karıştırmasız haritada çıktının standart sapması <= 1e-4 ise tohum+30 ile bir kez yeniden denenir;
  yine olursa raporlanır.
- **Temel (karşılaştırma):** `ag_genel` tohum 1-3 (cikti/d2/f28_16_{1,2,3}_ag_genel.pt, yeniden eğitilmez), girdi genel
  beyazlatma, yalnız karıştırmasız eğitim.

## Müdahale B: satır-sütun beyazlatılmış girdi

Ağ aynı, girdi `k.onisle(RD)[1]` (menzil satırı ve Doppler sütunu kovaryansıyla beyazlatma) yerine genel `[0]`. Eğitim
karıştırmasız. Bu ağ zaten mevcuttur (`ag_satir_sutun`, tohum 1-3, `deney2.py` tarifiyle ve aynı eğitim miktarıyla eğitildi); yeniden
eğitilmez, yeni deneyde yeniden değerlendirilir. (SONUC3'te bu ağ darbeli/şerit koşullarında "seçilmiş sürüm" olarak zaten sınanmıştı;
burada dört ana koşul ve yanlış alarm denetimiyle aynı düzende yan yana verilir.)

## Müdahale A: karıştırmalı eğitim (görülmemiş aile korunur)

Eğitim sahnelerinin **yarısı karıştırmasız, yarısı** (her sahne için eşit olasılıkla) **{geniş bant, ton}** ailelerinden
birinin karıştırıcısı eklenerek kurulur; toplam sahne ve tur sayısı temelle aynıdır (yani karıştırmasız sahne sayısı yarıya iner).
Karıştırma, değerlendirmedekiyle aynı kod (`deney2.sahne_rd`) ve aynı güç aralığı (gürültünün 0-15 dB üstü) ile yapılır, karıştırıcı kanalı
veri2 eğitim havuzundan (jammer_{parça%20}). Girdi genel beyazlatma (`ag_genel`).

**"Görülmemiş" tanımı.** Eğitimde görülen aileler: geniş bant, ton. **Eğitimde hiç görülmeyen: kısmi bant, darbeli, menzil
şeridi, Doppler şeridi.** Bu ailelerin hiçbir sahnesi, parametresi, karıştırıcı kanalı eğitime girmez.
Dürüstlük notu: kısmi bant, geniş bant/ton'a komşu bir ailedir (menzilde bir bant; ton: 1-3 menzil satırı; kısmi bant: menzilin %10-40'ı
tüm Doppler boyunca); menzil şeridi de menzilde yerel, tüm Doppler boyunca uzanan bir izdir ve tona yapısal olarak yakındır.
Darbeli (Doppler sütunları) ve Doppler şeridi (tek Doppler çizgisi) ise eğitimde menzil eksenine hizalı bir benzeri olmayan
Doppler-sütunlu yapılardır. Bu yüzden "görülmemiş" olmaları bağımsız bir genelleme sınaması olarak aynı ağırlıkta değildir; sonuç yorumlanırken
bu yakınlık açıkça yazılır. Dört ana koşuldan geniş bant ve ton **görülmüş** ailelerdir: bu iki koşuldaki D, genelleme değil
"karıştırmalı eğitim zarar vermiyor / yarar sağlıyor mu" ölçüsüdür.

**Ek kol A2 (koşullu, yalnız zaman yeterse; çekirdek karara girmez).** Bir-aile-dışarıda: eğitim ailelerinin hepsi (geniş bant, kısmi
bant, ton, menzil şeridi, Doppler şeridi) ama **darbeli dışarıda**; aynı tarif, 3 tohum. Amaç: ailelerin çoğu görülünce, görülmemiş
tek aile (darbeli) kapanıyor mu. A bittikten ve değerlendirildikten sonra, bütçe kalırsa çalıştırılır; çalıştırılmazsa SONUC12'de açıkça "çalıştırılmadı" yazılır.

## Ölçütler

D(0,01) = ağın yakalaması (3 tohum ortalaması) - havuzdaki en iyi eski klasik (her koşulda kendi test sahnelerinde seçilir: klasik
için cömert tarafa hata), eşit yanlış tespit 0,01/harita, puan; %95 yeniden örnekleme aralığı (1000 örnek, test sahneleri üzerinden).
Ana dört koşul: saldırısız, geniş bant, kısmi bant, ton. Zayıf üç koşul: darbeli, menzil şeridi, Doppler şeridi.
Aynı örneklemlerden müdahale-eksi-temel farkı K = D_X - D_temel (eşleşik, aralıklı).
Yanlış alarm denetimi: eşik karıştırmasız eşik sahnelerinden (0,01/harita) alınır ("normal eşik"); her koşulda ağın ve ref. klasiğin
harita başına yanlış tespiti (yt_kal) ve yakalaması (pd_kal) bildirilir. Betimleyici: 0,03 ve 0,1 noktaları.

## Karar kuralı (her müdahale için ayrı ayrı)

- **Zarar yok:** karıştırmasız koşulda D_X >= D_temel - 5 ve ana dört koşulun en az 3'ünde S (D >= 5 ve alt sınır > 0) sağlanıyor.
- **Zayıflık giderildi:** zayıf üç koşuldan en az 2'sinde D_X(0,01) >= -5 **ve** normal eşikte yt_kal <= 0,05/harita; ayrıca zarar yok.
- **Kısmen azaldı:** zayıf üç koşuldan en az 2'sinde K >= 10 puan ve K'nın alt sınırı > 0 (giderildi sayılmadan), ya da 1 koşulda "giderildi";
  zarar yok.
- **Etkisiz:** yukarıdakilerin hiçbiri; **Zararlı:** zarar yok sağlanmıyor.
- Ayrıca her zayıf koşul için tek tek K ve yt_kal yazılır (genel karar tek koşuldaki iyileşmeyi gizlememeli).

## Beklentim (düşük-orta güvenle)

- **A:** menzil şeridinde belirgin iyileşme (K >= 10; ton/kısmi bantla yapısal yakınlık nedeniyle; yt_kal belirgin düşer), darbeli ve Doppler şeridinde
  küçük veya yok (K < 10; Doppler-sütunlu yapı eğitimde yok), D(0,01) hâlâ -20'nin altında. Genel karar: **"kısmen azaldı"** (menzil şeridi tek başına "giderildi" olursa da bu kural bunu "kısmen" sayar).
  Saldırısız koşulda küçük bir kayıp (0-4 puan, karıştırmasız eğitim verisi yarıya indiği için). Geniş bant ve ton'da temele göre +0-5.
- **B:** etkisiz. Satır-sütun beyazlatma bu üç girişimi kendi başına temizlemiyor (SONUC3'te zaten seçilmiş sürüm olarak -20..-43 geride);
  yt_kal darbeli ve Doppler şeridinde yüksek kalır (>0,05). Saldırısız koşulda temelden 2-8 puan geride bile olabilir.
- Her iki müdahalenin zayıf üç koşuldaki üçünü de kapatmasını beklemiyorum.

## Sınırlar (önceden)

Üç tohum; eğitim miktarı sabit tutulduğu için A'da karıştırmasız eğitim sahnesi yarıya iner (A'nın yararı veya zararı bununla da karışır).
A'nın eğitimi, değerlendirmedeki karıştırıcı dalga biçimi üretimini aynen paylaşır (yalnız karıştırıcı kanalları ve tohum ayrık); bu iyimser bir
genellemedir. Klasik referans her koşulda test sahnelerinde seçilir. Uyarlanabilir dedektörler havuza alınmadı. Tek sahne türü (cadde).
Test sahneleri ve eşik sahneleri veri3'tendir; eğitim veri2'den (aynı sahne, ayrık araba yerleşimleri). Yeni eğitimin tek varyantı denendi;
başka karışım oranları, aile kümeleri veya daha uzun eğitim denenmedi.
