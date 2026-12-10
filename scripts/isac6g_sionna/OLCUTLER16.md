# Ortam genellemesi (hiçbir dedektör yeni ortamlarda çalıştırılmadan önce yazıldı, 9 Aralık 2026)

**Neden.** Bugüne kadarki ana üstünlük bulgusu (ağ, ayarlı klasik/uyarlanabilir havuzuna karşı) cadde sahnesinde (veri3/f28) ölçüldü ve ağ
yalnız bu sahnenin türünden verilerle eğitildi. Soru: **ağ, hiç görmediği bir ortamda yeniden eğitilmeden / yeniden ayarlanmadan ne yapıyor?**
Özellikle iki şey: (1) D (ağ - havuzdaki en iyi dedektör) korunuyor mu, (2) ağın **yanlış alarm kalibrasyonu** cadde sahnesinde belirlenen sabit
eşikle hedef ortamda kayıyor mu? (Bir dedektör gerçek hayatta eşik bir kez kurulup yeni ortama taşınırsa yalnız "eşit yanlış alarmda yakalama"
değil, gerçekleşen yanlış alarm da önemlidir.) Daha önce kampüs (SONUC4-6), tek direk (SONUC7), Munich (SONUC9) sahnelerinde 6 eski klasikle
bakılmıştı; burada **dondurulmuş ağ + dondurulmuş en güçlü dedektör havuzu (h14)** ile, yeni ortamlarla ve kalibrasyon ölçüsüyle bakılır.
Bu belge yazılırken görülenler: SONUC6, SONUC7, SONUC8, SONUC9, SONUC11, SONUC13, OLCUTLER14 ve `cikti/d14/temel.log`'un ilk satırları (cadde h14: D, h10 ile aynı çıktı, yani ayarlı klasikler
ayarlı AMF'yi geçmedi; S 2/4 "kısmen"). Yeni ortamların yer taraması yalnız geometriyle yapıldı (`yer16.py`), dedektör yok.

## Ortamlar (hepsi ağın hiç görmediği; cadde sahnesi eğitim ortamıdır)

Üretici aynı: `uret16.py`, `uret9.py`'nin (Munich) aynısını yeniden kullanır; **yalnız sahne dosyası ve koridorun yeri/yönelimi değişir.**
**Sabit tutulanlar:** 28 GHz, 16 anten (yarım dalga aralık), 256 alt taşıyıcı x 120 kHz, 64 sembol (algılama sembol aralığı 8,56 sembol),
yankı fiziği (Sionna PathSolver, derinlik 3, 200 000 ışın, yansıma + dağınık yansıma, saçılma katsayısı 0,3 her yüzeyde), 8 araba (aynı mesh,
metal, saçılma 0,3), araç şeritleri y = +5,6 ve -4,9 (+-0,5 m), x in [-40, 95] m, 0-3 hareketli araç (5-18 m/s), araçlar arası en az 6 m,
baz istasyonu yerel (-60, 0, 10) m ve alıcı dizisi/ışıma desenleri aynı, karıştırıcı konumu x in [-95, 100], |y| <= 6, z in [1,5; 8] m
(yol bulunamayan konum yeniden çekilir), karıştırıcı kanalı dalga biçimleri ve koşullar (saldırısız, geniş bant, kısmi bant, ton) aynı kod
(`deney2.sahne_rd`), sahne sayıları (1000 eşik + 1000 test; 50 ayar sahnesi yalnız ikincil gürültü modu için), gürültü gücü (aşağıya bak).
**Değişenler:** sahne geometrisi ve malzemeleri (sahnenin kendi ITU malzemeleri), koridorun küresel yeri ve yönelimi.

| Ortam | Sahne | Üretim | Koridor seçimi |
|---|---|---|---|
| M1 | Munich (Sionna hazır sahnesi) | mevcut veri (`uret9.py`, SONUC9) | en kapalı koridor, bina oranı 0,738 (önceden yazılmış kural, OLCUTLER9) |
| E1 | Etoile (Paris; Sionna hazır sahnesi) | `uret16.py E1` | **aynı kural**: en yüksek bina oranlı koridor (0,630; orijin (195,9; 185,7), yönelim 171 derece) |
| F1 | Floransa (Sionna hazır sahnesi) | `uret16.py F1` | **aynı kural**: en yüksek bina oranlı koridor (0,401; orijin (99,2; -75), yönelim 0 derece); dar ortaçağ sokaklarının en geniş uygun bölümü |
| A1 | Açık alan (kendi ürettiğim Mitsuba XML) | `sahne16.py` + `uret16.py A1` | tek düz zemin (800 x 800 m, ITU beton), hiç bina yok; çok yol yalnız zemin ve araçlar arası |
| K1 | Dar sürekli kanyon (kendi ürettiğim XML) | `sahne16.py` + `uret16.py K1` | zemin + iki sürekli beton duvar, iç yüzler y = +-9 m, yükseklik 40 m, x in [-300, 300] m |

Bina oranı, `munich_yer.py` tanımıdır (yolun iki yanında 8-30 m yanal uzaklıkta bina/kapalı örnek oranı). Etoile ve Floransa'da en kapalı koridorlar
Munich'ten daha açıktır (Floransa'nın sokakları 14 m açık zemin koşulunu çok az yerde sağlıyor); bu sahnelerin tipik koridorları neredeyse açık
(medyan bina oranı 0,01-0,04), yani A1'e yakın. Çok-yol yapısı bu beş ortamda belirgin farklıdır (açık: zemin yansıması; Floransa/Etoile: seyrek
ve düzensiz bina yüzeyleri; Munich: yoğun ve düzensiz; K1: tamamen düzenli, çok yansımalı).

**Gürültü (iki mod).** (a) **`sokak` (asıl):** cadde sahnesinin gürültü gücü aynen (donanımın sabit olduğu varsayımı; yeni ortamda yankı daha zayıf ya da
daha güçlüyse SNR değişir; bu da genellemenin parçasıdır). (b) `kendi` (ikincil, SNR eşlemeli): ortamın 50 ayar sahnesinden aynı 14 dB kuralıyla (deney9
ile aynı). İkinci mod, SNR kaymasını çok-yol yapısı farkından ayırmak içindir; **karar yalnız (a) ile verilir**, (b) betimleyicidir.

## Sabit tutulanlar (hedef ortamda ayar YOK)

- **Ağ:** `ag_genel`, 8 tohum (`f28_16_{1..8}_ag_genel.pt`), ağırlıklar ve eğitim değişmez, yeniden eğitim yok.
- **Klasik/uyarlanabilir:** 6 eski klasik (sabit pencereler) + SONUC11 ayarlı AMF/Kelly/ACE/mah (`cikti/d11/ayar_secilen.json`) + SONUC14 ayarlı CA/GO/SO/OS
  (`cikti/d14/ayar_secilen.json`); hepsi cadde eğitim sahnelerinde ayarlanmıştı, hedef ortamda hiçbir ayar yapılmaz. Havuz h14 (14 dedektör), karşılaştırma için h6 ve h10.
- **Eşikler:** `sokak_esik.json` (cadde `kal` sahnelerinden, 1000 harita; 0,01/0,03/0,1 yanlış tespit/harita; dedektör ve ağ tohumu başına).

## Ölçüler

Koşullar: saldırısız (test), geniş bant, kısmi bant, ton. Her ortamda:

1. **D(0,01)** (eşit yanlış tespit, eşik test sahnelerinden: deney14 ile aynı): 8 tohum ağ ortalaması - h14'ün en iyi dedektörü (koşul başına en iyi dedektör ayrı),
   1000 yeniden örnek %95 aralığı; ayrıca h6 ve h10 için. **S** = ana 4 koşulun en az 3'ünde D >= 5 ve alt sınır > 0. **G_h14** = en iyi dedektörün eşik sahnelerinde
   0,1'den 0,01'e yakalama düşüşü. Her koşulda en iyi dedektör hangisi.
2. **Kalibrasyon (asıl yeni ölçü):** cadde `kal` eşiği (0,01 yanlış tespit/harita hedefi) hedef ortamda **olduğu gibi** uygulanır; yanlış tespit/harita ve yakalama bildirilir:
   hem ağ (8 tohum ortalaması ve en kötü tohum) hem de her dedektör için; oran = yanlış tespit / 0,01. **"Kayma"** tanımı (önceden): oran dört koşulda ortancası
   > 2 ya da < 0,5. Kayma varsa ağın mı dedektörlerin mi daha çok kaydığı ayrı yazılır. Ek: hedef ortamın kendi `kal` eşiğiyle (kendi eşik) yakalama ve yanlış tespit
   (zaten deney9/14'te olduğu gibi).
3. Betimleyici: 0,03 ve 0,1 noktaları, ağın mutlak yakalaması, tohum başına dağılım.

## Karar kuralları (önceden)

- **Ortam başına genelleme kararı** (h14 üzerinden, cadde sahnesi h14 ile aynı S kuralı): S >= 3 "üstünlük bu ortamda korunuyor"; 1-2 "kısmen"; 0 ve ağ en az
  bir koşulda alt sınırı < 0 olarak geride ise "**ağ başarısız (klasik önde)**"; 0 ve D > 0 ise "üstünlük yok/ayırt edilemez". Cadde h14 sonucu (S 2/4, "kısmen") zaten
  sınırda olduğundan ek olarak **D_ortam - D_cadde** (aynı koşul, h14) bildirilir; yargı: |fark| <= 5 puan "benzer", D_ortam < D_cadde - 5 "kötüleşti", > D_cadde + 5 "iyileşti".
- **Kalibrasyon kararı:** kayma tanımı yukarıda; ağın yanlış alarm oranı cadde sahnesinde 0,005-0,018 (SONUC13) idi, hedef 0,01.
- **Genel:** beş ortamın (M1, E1, F1, A1, K1) kaçında S >= 3 ve kaçında ağ klasikten geride, olduğu gibi yazılır. "Ağ genelleniyor" demek için en az 4/5 ortamda D_ortam > 0 (alt sınır > 0)
  ve kalibrasyon kayması olmaması gerekir; aksi halde "genelleme sınırlı".

## Beklentilerim (düşük-orta güvenle)

- **M1 (Munich), h14:** D küçük: -1...+4 (koşul ortalaması ~+2); S 0/4 (~%65 olasılık), 1-2/4 (~%30), >=3 (~%5). Munich'in yankısı caddeninkinden ~4,6 dB güçlü (SONUC9: aynı 14 dB kuralı için gürültü 4,6 dB yüksek çıkıyor); cadde gürültüsüyle SNR bu kadar **yüksek** kalır
  (yazılırken yönü ters yazılmıştı, ilk hızlı denemede tepe SNR'ı 14,4 dB görünce düzeltildi; hiçbir D/yakalama görülmeden). D'nin işareti belirsiz (ağ lehine ~%60).
- **E1/F1 (daha açık gerçek sahneler):** D, cadde (+5..+9) ile Munich arasında ya da altında; F1'de S 0-1/4 ~%60. Ağın eğitim ortamı dışında klasik sınırın altına inmesi (D < 0) olasılığı ~%25.
- **A1 (açık alan):** az yol/ghost -> dedektörler yüksek yakalar (0,01'de bile %80+), D <= 0, "ayırt edilemez ya da ağ geride" (~%65); ağın eğitim ortamına özgü çok-yola ayarlı olması ağı burada klasiklerin altına çekebilir.
- **K1 (dar kanyon):** çok-yol yoğun, dedektörler zorlanır (G yüksek); ağ D > 0 ~%60, S >= 3 ~%35.
- **Kalibrasyon:** ağın cadde eşiğiyle yanlış tespit/harita hedef ortamda 2x'ten fazla kayar (kayma) ~%55 olasılıkla en az iki ortamda; A1'de yanlış alarm 0,01'in altına düşmesi
  (daha az çok-yol) en olası; M1/K1'de üstüne çıkma (ağın "yol benzeri" yapıları tepe sayması) olasılığı yüksek. Dedektörlerde oran ağdan daha az kayar (~%55).
- Genel: "ağ genelleniyor" (>= 4/5 ortamda D > 0, kayma yok) ~%15; "sınırlı" ~%60; "genelleme başarısız (çoğu ortamda ağ klasikten geride)" ~%25.

## İkincil analiz (ince ayar)

Zero-shot sonuçlar görüldükten sonra, ağın en çok geride kaldığı ortamda **küçük ince ayar** denenir (ağırlıklar yeni ağ olarak saklanır; zero-shot sonuçlar değişmez):
hedef ortamdan 500 yeni saldırısız 'ince' sahnesi (zero-shot test/kal sahnelerinden bağımsız, farklı tohum), cadde eğitim tarifi (BCE pos_weight 20, 64 satırlık kırpmalar), düşük öğrenme
hızı (3e-4), 2-3 tur, 8 tohumdan 3'ü (1, 2, 3). Ölçü: aynı test sahnelerinde D ve kalibrasyon. Yalnız zaman kalırsa yapılır; yapılmazsa sonuç dosyasında "yapılmadı" yazılır.
Dedektörlere hedef ortamda ayar verilmez (bu analiz adaletsizdir: ağ hedef verisi görür, dedektör görmez); bu yüzden karar kuralına girmez, yalnız "ince ayar zero-shot açığını kapatıyor mu" sorusunun cevabıdır.

## Sınırlar (önceden)

Beş ortam; her biri tek koridor; ortamların yapı ve malzemesi Sionna'nın hazır/kendi basit modelleri (gerçek ölçüm yok); tüm yüzeylerde ortak saçılma 0,3; sahne başına tek BS/yerleşim kuralı
(cadde ile aynı), tek bant 28 GHz, 16 anten; aynı eğitim ağları (tek mimari, cadde verisinde saldırısız eğitim); K1 ve A1 yapaydır (gerçek şehri temsil etmez; uç noktaları sınar);
gürültü gücü modu `sokak`'ta SNR kayması çok-yol farkıyla karışır (ikincil `kendi` modu bunu ayırmak içindir); kal ve test için 50'lik parçaların alt kümesi kullanılabilir
(zaman; ilk sürüm 500 + 500 sahne, zaman kalırsa 1000 + 1000'e tamamlanır), bu durumda aralıklar genişler ve SONUC16.md'de yazılır; eşik sahnesi sayısı (1000 harita) 0,01 hedefi için ~10 yanlış tepe demektir (kalibrasyon ölçüsünün kendi belirsizliği: 0,01 için ~%30 bağıl).
Rastgele olay ve tohum belirsizliği tam kapsanmaz.

## Sapmalar ve ek kayıtlar (deneyler sürerken eklendi; yukarıdaki ön kayıt metni değiştirilmedi, yalnız tek kelime yönü düzeltmesi yapıldı)

Bu bölüm M1 (Munich) ve E1 (Etoile) sonuçları görüldükten SONRA yazıldı; aşağıdakiler ön kayıt değil, açıkça sonradan alınmış kararlardır.
- **Sahne sayısı:** zaman nedeniyle (bir sahne ~10 sn CPU; her ortam 5 küme) ilk sürümde her ortamda 300 eşik + 300 test sahnesi (6 parça x 50) kullanıldı, 1000+1000 değil.
  Bunun sonucu: yeniden örnekleme aralıkları geniş ve eğik (0,01 hedefi 300 haritada ~3 yanlış tepe demek); karar kuralı (S) bu yüzden aşırı katı. Sonuçlar 'puan tahmini + aralık' olarak okunmalı.
- **A1'de gürültü modu:** cadde gürültüsüyle A1'in hedef tepe SNR'ı -1,3 dB çıktı (açık alanda araç yankısı caddeye göre ~7 dB zayıf); hiçbir dedektörün ölçülemeyeceği bir koşul olduğundan
  A1 için `kendi` (SNR eşlemeli) modu **ilk sırada** çalıştırıldı, `sokak` modu sonra eklendi. A1'in karar tablosu `kendi` ile okunur (bu, ön kayıttaki "karar yalnız sokak ile" kuralından sapmadır).
- **İnce ayar ortamı seçimi (sonradan):** zero-shot sonuçlarda ağın açıkça klasiklerin gerisine düştüğü ortam çıkmadı. İnce ayar için **F1** (Floransa) seçildi: en düşük SNR (8,9 dB),
  cadde eşiğiyle ağın yanlış alarm oranı en yüksek (1,7-2,6 x hedef) ve D en belirsiz. 500 yeni 'ince' sahne (tohum kökü farklı), 3 ağ tohumu (1-3), 4 tur, Adam 3e-4. Yalnız betimleyici.
- Çalıştırma 9 Aralık'ta kullanıcı tarafından geçici durduruldu; yarım parçalar yeniden hesaplandı (parça önbelleği, aynı tohumlar; sayılar değişmez).
