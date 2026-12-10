# Yeni bozucu türleriyle dayanıklılık testi (çalıştırılmadan önce yazıldı, 9 Aralık 2026)

**Amaç.** Ağ (`ag_genel`) ve ayarlı dedektörler şimdiye dek yalnız dört koşulda (saldırısız, geniş bant, kısmi bant, ton) karşılaştırıldı (SONUC8, 11, 13, 14).
Bir hakem "bozucu türü değişince üstünlük sürüyor mu?" diye sorabilir. Bu deney, eğitimde ve ayarda **hiç görülmemiş** beş yeni bozucu koşulunda
ağın ve dedektörlerin davranışını ölçer. **Ana sonuç zero-shot'tır:** ağ (`ag_genel`, 8 tohum, yalnız saldırısız veriyle eğitilmiş, kayıtlı dosyalar) ve dedektör
ayarları (cikti/d11/ayar_secilen.json, cikti/d14/ayar_secilen.json) **aynen sabit**, hiçbir şey yeniden eğitilmez/ayarlanmaz. Kapsam yalnız sinyal modeli düzeyindedir
(donanım ayrıntısı yok; bozucu = ızgara düzeyinde bir karmaşık işaret).

Kod: `uret17.py` (bozucu üretimi), `deney17.py` (ana, zero-shot), `karisik17.py` (ikincil: karışık eğitim), `karar17.py` (özet); çıktı `cikti/d17/`.

## Bozucu türleri ve güç normalizasyonu

Kanal, gürültü, komşu girişim, 2B işleme ve jammer->baz kanalı (veri3 `jammer_*.npz`, alt taşıyıcıya bağlı, antene bağlı) eski koşullarla **aynıdır** (deney2.sahne_rd).
**Güç eşitleme:** her tür için bozucu ızgarası (256 alt taşıyıcı x 64 sembol) ortalama gücü *tam* 1'e normalleştirilir ve eski koşullardaki gibi
`gürültü gücü x 10^(JNR/10)` ile ölçeklenir; JNR sahne başına U(0, 15) dB (eski geniş bant/kısmi bant/ton ile aynı dağılım, aynı tanım: ızgara ortalaması).
Yani her türde toplam bozucu enerjisi aynıdır; fark gücün zaman-frekanstaki dağılımı ve faz yapısıdır. (Not: bu, gücü kısa süreye/dar banda sıkıştıran türlerde
anlık gücü ortalamanın katları yapar: darbe_25'te açık sembollerde 4x, yavaş chirp'te bir sembolde ~16x daha dar bantta ~16x yoğunluk.)

| Koşul | Model |
|---|---|
| `chirp_yavas` | Testere dişi FM taraması; zaman tanımlı örnekten OFDM sembol sembol (CP atılıp FFT) ızgaraya alınır; tarama periyodu 16 sembol (her sahnede x U(0.85,1.15)), yön, evre ve zaman kayması rastgele. Bir sembolde bandın ~1/17'si dolu (~15 alt taşıyıcı), sembolden sembole kayar. |
| `chirp_hizli` | Aynı, tarama periyodu 0,5 sembol; bir sembolde bandın büyük kısmı doludur (yapılı, gürültü değil). |
| `darbe_50` | Geniş bant gürültü, periyodik kapı: periyot U(6,10) sembol, görev oranı 0,5, evre rastgele. |
| `darbe_25` | Aynı, görev oranı 0,25. |
| `tepkili` | Bozucu radar yankısının hareketli bileşeninin alt taşıyıcı güç profilini dinler, genişliği U(0,1; 0,3)xN bandı en çok yankı enerjisi taşıyan yere koyar (kısmi banttan farkı: konum rastgele değil, yankıya göre) ve dinleme gecikmesiyle m0 ~ U(0,1; 0,3)xM sembolünden sonra açılır. Sahte hedef/yineleyici (DRFM) **yok**. Bu, "akıllı bozucu"nun yalnız bant seçimi yaklaşığıdır. |

Saldırısız eşik sahneleri (`kal`, 1000 sahne) ve test sahneleri (`test`, 1000 sahne; veri3 cadde f28, 16 anten) eski deneylerle aynı sahnelerdir; tohum kimliği
(10..14) yeni, yani gürültü çekimleri eski koşullarınkinden bağımsızdır. d11/d14 önbelleğindeki `kal` sonuçları (aynı eşik sahneleri, aynı ayar) yeniden kullanılır.

## Ölçü ve karar kuralı

Dedektörler: eski 6 klasik + 4 ayarlı uyarlanabilir + 4 ayarlı klasik (h14) ve 8 tohumlu ağ. Ölçü: harita başına **0,01** yanlış tespit hedefiyle (koşulun kendi test
sahnelerinden eşik, SONUC8 "eşit yanlış tespit") yakalama. **D = ağ (8 tohum ortalaması) - havuzdaki en iyi dedektör**, %95 aralık: 1000 yeniden örnekleme (sahne düzeyi).
Ana havuz **h14** (en sert); h6 ve h10 da yazılır. Koşul başına etiket:
- **"ağ önde":** D >= 5 puan ve aralığın alt sınırı > 0 (SONUC8'in S ölçütüyle aynı),
- **"ağ geride":** aralığın üst sınırı < 0,
- aksi halde **"başa baş / belirsiz".**

S = "ağ önde" olan koşul sayısı (5 yeni koşuldan). **Karar:** S >= 3 -> "üstünlük görülmemiş bozucu türlerinde de korunuyor (zero-shot)"; S = 1-2 -> "kısmen, türe bağlı";
S = 0 -> "ortadan kalkıyor"; ayrıca "ağ geride" koşulları ayrıca adıyla yazılır (sayı S'e bakılmaksızın).

Ek ölçüler (her koşul için, karar kuralına girmez): **kalibrasyon kayması** = saldırısız eşik sahnelerinden alınan (hedef 0,01) sabit eşikle test sahnelerinde yanlış tespit/harita (ağ: 8 tohum ortalaması ve aralığı;
havuzun en iyisi: aynı), 0,005-0,02 aralığı "sağlıklı" sayılır (SONUC13 ile aynı), dışı "kayma"; bu eşikle yakalama; eşit yanlış tespit 0,03 ve 0,1 noktalarında D;
**G** = havuzdaki en iyi dedektörün (koşulun test sahnelerinde) 0,1 -> 0,01 yakalama düşüşü, ağın aynı düşüşü. Koşul başına tohum yayılımı (tohum başına yakalama) yazılır.

## İkincil analiz (ayrı rapor bölümü; ana sonuç değildir): karışık eğitim

Aynı ağ mimarisi ve tarifle (deney2.egit, 12 tur, aynı optimizer), **3 tohum (1, 2, 3)**, eğitim sahneleri veri2 `egitim` (6000 sahne, ~yarısı saldırısız, ~yarısı beş yeni türden eşit olasılıkla)
yeniden eğitilir. Jammer->baz kanalları veri2 `jammer` dosyalarından (test için kullanılan veri3 kanallarından ayrı). Değerlendirme: aynı test/eşik sahneleri, aynı sabit dedektörler (h14; dedektörler bu yeni türlere ayarlanmadı, yani karşılaştırma ağ lehine yanlı: ağ yeni türleri görmüş,
dedektörler görmemiş; bu da yazılır). Rapor: beş yeni koşulda D (s3 karışık ağ), eski dört koşulda D (karışık ağ eski üç bozucu türünü görmedi), temel ağın (tohum 1-3) aynı
sahnelerdeki değerleriyle yan yana; kalibrasyon. **Karışık ağ için ayrı bir karar kuralı yoktur; betimleyici rapor edilir.**

## Beklentilerim (yazılırken)

Önceki bulgular: temel ağ saldırısız eğitilmiş olmasına karşın dört koşulda ayarlı AMF'yi 5-9 puan geçti; eski "darbeli" (ardışık sembol bloğu) koşulunda ise klasiğin çok gerisinde kaldı (SONUC13: D -42, yanlış tespit/harita 1,0-1,7).

| Koşul | Beklenen durum (ağ, zero-shot) | Olasılık "ağ önde" |
|---|---|---|
| chirp_yavas | Dar bant gibi görünür (ton/kısmi banda yakın), ama kayar; D küçük pozitif ya da başa baş | ~%45 |
| chirp_hizli | Geniş bant gibi görünür; ağ muhtemelen önde | ~%55 |
| darbe_50 | Sembol ekseninde kapılama; ağ bozulur (kalibrasyon kayar), D başa baş ya da negatif | ~%25 |
| darbe_25 | En zor: enerji az sembolde yoğun; ağ büyük olasılıkla klasiğin gerisinde, yanlış tespit/harita hedefin kat kat üstünde | ~%10 |
| tepkili | Kısmi banda yakın (+gecikme); D ~ kısmi bant (+5) civarı | ~%50 |

Beklenen S (olasılık ağırlıklı) ~ 1,9. Karar dağılımı: S >= 3 ~%30, S = 1-2 ~%50, S = 0 ~%20. En az bir koşulda "ağ geride" ~%50 (en çok darbe_25/darbe_50).
Kalibrasyon: ağın yanlış tespit/harita değeri 0,005-0,02 dışına çıkar: darbeli türlerde ~%80, chirp_yavas'ta ~%40, diğerlerinde ~%30. Klasik dedektörlerin kayması ağdan küçük olur (CFAR yerel normalleştirir).
G: yeni koşullarda en iyi dedektörün G'si 8-15 puan (eski 4 koşuldaki aralığa yakın).
İkincil: karışık eğitim, ağı beş yeni koşulda toparlar (D >= 5 ve alt sınır > 0 en az 4/5 koşulda ~%65); darbe_25'te bile klasiği geçmesi ~%50; eski dört koşulda
temel ağa yakın (±3 puan) kalır ~%70 (eski türler için "unutma" ya da fayda beklemiyorum).

## Sınırlar (önceden)

- Beş koşul, her biri tek parametrik aile; "görülmemiş tür" evreni bundan geniş. Chirp ve tepkili modelleri bir sinyal modeli yaklaşığıdır, gerçek bir bozucuyu temsil etme iddiası yoktur.
- Güç eşitleme ızgara ortalaması üzerinedir; anlık/yerel güç türler arasında çok farklıdır (türleri "aynı zorlukta" saymak doğru değildir; D'nin türler arası farkı güçle karıştırılamaz).
- Tek sahne (cadde), 28 GHz, 16 anten; test 1000 sahne/koşul (yakalama standart hatası ~1,5 puan; D aralıkları tohum belirsizliğini kapsamaz).
- Dedektörlerin ayarı eski dört koşulda yapıldı; yeni türlere ayarlı değiller, ağ da değil. Zero-shot kıyas ikisi için de "kör"dür; ancak dedektörlerin yerel normalleştirmesi doğası gereği kısmen uyarlanır.
- Karışık eğitimde yalnız 3 tohum; eğitim türleriyle test türleri aynı üreteçten (aynı aile) olduğu için "dağılım içi" sonuçtur.
- Makine ortak; sayıları değiştirmeyen kısıtlar: en çok 4 işçi süreç, tek iş parçacığı.
