# Yeni bozucu türleriyle dayanıklılık testi: sonuç (9 Aralık 2026)

Ön kayıt: [OLCUTLER17.md](OLCUTLER17.md) (deneyden önce yazıldı, sonradan değiştirilmedi). Kod: `uret17.py` (bozucu üretimi), `deney17.py` (ana, zero-shot), `karisik17.py` (ikincil), `karar17.py` (tablolar), `zincir17.sh`.
Ham sonuç: `cikti/d17/temel.json` (ana), `cikti/d17/karisik.json` (ikincil), tablolar `cikti/d17/karar.md`, günlükler `cikti/d17/*.log`.
Düzen deney14/SONUC14 ile aynı: veri3 cadde f28, 16 anten, 1000 eşik sahnesi (saldırısız) + 1000 test sahnesi/koşul, aynı 8 tohumlu ağ (`ag_genel`, yalnız saldırısız eğitilmiş, **yeniden eğitim yok**),
aynı dondurulmuş ayarlı dedektörler (d11 + d14), eşit yanlış tespit 0,01/harita, D = ağ (8 tohum ort.) - havuzdaki en iyi dedektör, %95 yeniden örnekleme aralığı (1000), ana havuz h14 (6 eski klasik + 4 ayarlı uyarlanabilir + 4 ayarlı klasik).

## Bozucu üretimi ve güç eşitleme (nasıl)

Hepsi (256 alt taşıyıcı x 64 sembol) ızgarasında bir karmaşık işaret; yalnız sinyal modeli. Izgara ortalama gücü **tam 1'e** normalleştirilir, sonra eski koşullardaki gibi
`gürültü gücü x 10^(JNR/10)` (JNR sahne başına U(0,15) dB) ile ölçeklenir ve jammer->baz kanalıyla çarpılır (veri3 `jammer_*.npz`; kanal aynı, alt taşıyıcıya bağlı). Yani **toplam (ızgara ortalaması) bozucu gücü eski geniş bant/kısmi bant/ton ile aynı dağılımdadır;**
türler yalnız gücün zaman-frekansta dağılımı ve faz yapısıyla ayrışır. Bunun bedeli: gücü kısa süreye/dar banda toplayan türlerde anlık güç ortalamanın katlarıdır (darbe_25'te açık sembollerde 4x; yavaş chirp'te bir sembolde bandın ~1/17'sinde ~17x), yani türler "eşit zorlukta" değildir.
Türler: `chirp_yavas` (testere dişi FM, 16 sembolde bir tam tarama), `chirp_hizli` (0,5 sembolde bir tarama), `darbe_50` / `darbe_25` (periyodik açık/kapalı geniş bant gürültü, görev oranı 0,5 / 0,25, periyot U(6,10) sembol),
`tepkili` (radar yankısının hareketli bileşeninin frekans profilini "dinleyip" en çok yankı enerjisi taşıyan %10-30'luk banda, dinleme gecikmesiyle sembol 6-19'dan sonra gürültü bindirir; sahte hedef/DRFM yok). Ayrıntı: OLCUTLER17.md ve `uret17.py`.
Chirp için zaman tanımlı örnek dizisi üretilip her sembolde döngüsel önek atılarak FFT alındı (alıcının yaptığı gibi). Önce gerçek bir ızgara kontrolü yapıldı: ızgara ortalama gücü 1,00 (5 türde); yavaş chirp'te enerjinin %99'u hücrelerin %10'unda.

## Ana sonuç (zero-shot; ağ 8 tohum; h14 havuzu)

D(0,01) = ağ - havuzun en iyisi, puan [%95 aralık]. Etiket kuralı (ön kayıt): "ağ önde" = D >= 5 ve alt sınır > 0; "ağ geride" = üst sınır < 0; aksi "başa baş".

| Koşul | en iyi dedektör (yakalama %) | ağ (%) | **D [aralık]** | etiket | ağ yanlış tespit/harita (kal eşiğiyle; 8 tohum ort., min-maks) | en iyi dedektörün yanlış tespit/harita |
|---|---|---|---|---|---|---|
| chirp_yavas | ayarlı AMF (57,7) | 61,9 | **+4,1 [-1,4; +11,2]** | başa baş | 0,016 (0,004-0,027) | 0,010 |
| chirp_hizli | ayarlı AMF (58,7) | 54,3 | **-4,4 [-10,4; +4,3]** | başa baş | **0,076 (0,014-0,189)** | 0,010 |
| darbe_50 | ayarlı AMF (57,3) | 63,6 | **+6,3 [+1,6; +11,5]** | ağ önde | 0,012 (0,005-0,020) | 0,011 |
| darbe_25 | ayarlı AMF (57,0) | 64,2 | **+7,1 [+2,0; +11,8]** | ağ önde | 0,011 (0,004-0,016) | 0,013 |
| tepkili | ayarlı AMF (56,7) | 66,1 | **+9,4 [+4,3; +13,5]** | ağ önde | 0,010 (0,004-0,015) | 0,014 |

**S = 3/5.** OLCUTLER17 kuralı: S >= 3 -> "üstünlük görülmemiş bozucu türlerinde de büyük ölçüde korunuyor (zero-shot)"; ama etiket tablosu tek başına yanıltıcı olur, çünkü: (i) "ağ önde" üç koşulda D 6-9 puan, aralıklar geniş (alt sınırlar +1,6...+4,3);
(ii) iki chirp koşulunda üstünlük **yok** (yavaşta +4,1 ve alt sınır -1,4; hızlıda nokta tahmini ağ aleyhine -4,4, aralık sıfırı kapsıyor); (iii) "ağ geride" etiketi çıkmadı, fakat chirp_hizli'de nokta tahmini negatif ve ağın kalibrasyonu çöküyor (aşağıda).
Her koşulda havuzun en iyisi **ayarlı AMF** (eski 6 klasik ya da ayarlı klasik CFAR değil); h6'ya göre D çok büyük (+7,5...+15,9), yani eski klasiğe göre üstünlük her türde var, ayarlı AMF'ye göre küçük. Karşılaştırma (aynı düzen, eski dört koşul, SONUC14): saldırısız +4,9, geniş bant +8,8, kısmi bant +5,5, ton +5,3. Yeni türlerdeki D (-4,4...+9,4) eski dört koşulun aralığıyla örtüşüyor; tepkili'de daha büyük (+9,4), chirp_hizli'de belirgin olarak daha kötü.

### Diğer havuzlar ve eşit yanlış tespit noktaları (D, puan; 8 tohum)

| Koşul | h6 D(0,01) | h10 = h14 D(0,01) | h14 D(0,03) | h14 D(0,1) | h14 D(kal eşiği)* |
|---|---|---|---|---|---|
| chirp_yavas | +15,9 [+8,8; +25,1] | +4,1 [-1,4; +11,2] | +2,1 | -0,5 | +6,0 |
| chirp_hizli | +7,5 [+0,5; +15,2] | -4,4 [-10,4; +4,3] | -3,0 | -3,3 | +5,3 |
| darbe_50 | +14,5 [+11,6; +17,6] | +6,3 [+1,6; +11,5] | +0,7 | -0,1 | +4,9 |
| darbe_25 | +14,3 [+10,6; +20,3] | +7,1 [+2,0; +11,8] | +2,3 | +1,2 | +6,0 |
| tepkili | +15,9 [+11,6; +22,4] | +9,4 [+4,3; +13,5] | +2,0 | +0,7 | +5,4 |

\* Kal-eşiği ölçüsü yanlış tespiti serbest bırakır (ağın yanlış tespiti hedeften kayıyorsa, örn. chirp_hizli'de 0,076, yakalama şişer); bu sütun kalibrasyon kaymasıyla birlikte okunmalı, karar ölçüsü değildir.
Üstünlük eşik gevşedikçe eriyor (0,1'de -3,3...+1,2): eski dört koşulda da aynı örüntü (SONUC8/13/14).

### Kalibrasyon kayması ve G

- **Kalibrasyon (saldırısız eşik sahnelerinden alınan, hedef 0,01 olan sabit eşikle test yanlış tespiti/harita; 0,005-0,02 "sağlıklı"):** ağ darbe_50 (0,012), darbe_25 (0,011), tepkili (0,010) sağlıklı; chirp_yavas ortalamada 0,016 ama tohum aralığı 0,004-0,027 (sağlıklı sınırı aşan tohum var); **chirp_hizli'de belirgin kayma: ortalama 0,076, tohumlar 0,014-0,189** (hedefin 7-19 katı; tohum başına 0,189 / 0,020 / 0,072 / 0,120 / 0,014 / 0,082 / 0,075 / 0,037: 8 tohumdan 6'sı 0,02'nin açıkça üstünde, biri tam 0,020; chirp_yavas'ta 2 tohum 0,02'nin üstünde: 0,023 ve 0,027).
  Ayarlı AMF her yeni türde 0,010-0,014 (sağlıklı). Eski altı klasikten `komsu_satir_sutun` iki chirp koşulunda 0,22 (hedefin 22 katı; eşit-yanlış-tespit ölçüsü bunu gizler ama kalibrasyonlu kullanımda işe yaramaz); `ay_go` 0,024-0,039 (chirp). Ağ için tek tohum-aralığı genişliği (özellikle chirp_hizli'de yakalama 48-61 %) sonucu tohuma bağımlı kılıyor.
- **G** = havuzdaki en iyi dedektörün test sahnelerinde 0,1 -> 0,01 yakalama düşüşü (ağın aynı düşüşü): chirp_yavas 9,0 (4,3), chirp_hizli 8,6 (9,7), darbe_50 11,4 (5,0), darbe_25 10,7 (4,8), tepkili 12,8 (4,1). Ağın düşüşü, chirp_hizli dışında, dedektörün yarısı kadar; yani ağın üstünlüğü sıkı eşikte daha belirgin (SONUC8'deki G örüntüsü yeni türlerde de var; chirp_hizli istisna).

### Tek dedektör özeti (yakalama %, eşit yanlış tespit 0,01; tam tablo `cikti/d17/karar.md`)

Ayarlı AMF 56,7-58,7; ayarlı mah 49,3-55,0; ayarlı Kelly 49-50; en iyi eski klasik `komsu_satir_sutun` 34-35 (chirp) ve 49-50 (darbe, tepkili) yakalama (chirp'te yanlış tespit/harita 0,22 ile kalibrasyonsuz); ayarlı klasik CFAR'lar (CA/GO/SO/OS) 23-43. Ağ 54,3-66,1.

## Beklentilerle karşılaştırma (OLCUTLER17'deki beklentilerim)

| Beklenti | Sonuç |
|---|---|
| chirp_yavas "ağ önde" ~%45 | Etiket: başa baş (D +4,1, alt sınır -1,4); beklenen aralık içinde, eşiği ıskaladı |
| chirp_hizli "ağ önde" ~%55 ("geniş bant gibi") | **Tutmadı:** D -4,4 (başa baş, nokta tahmini ağ aleyhine) ve kalibrasyon çöküşü (0,076). Yapılı (deterministik) tarama geniş bant gürültüden farklı davrandı. |
| darbe_50 "ağ önde" ~%25 (kalibrasyon kayar) | **Tutmadı (ağ lehine yanlışım):** ağ önde (+6,3), kalibrasyon sağlıklı (0,012). |
| darbe_25 "ağ önde" ~%10, yanlış tespit hedefin kat kat üstünde | **Tutmadı, en büyük yanılgım:** ağ önde (+7,1), yanlış tespit 0,011. Eski "darbeli" (ardışık sembol bloğu, SONUC13) koşulundaki çöküş yeni periyodik kapıda yok. Nedenini sınamadım; kapı yapısının (blok yerine periyodik, daha çok sembole yayılı) ya da ortalama çıkarma/pencerelemenin etkisi olabilir. Bu bir açıklama değil, varsayım. |
| tepkili "ağ önde" ~%50 (D ~ kısmi bant, +5) | Tuttu (ağ önde), D beklenenden büyük (+9,4). |
| S ~ 1,9; S >= 3 ~%30, 1-2 ~%50, 0 ~%20 | **S = 3** (olasılığı en düşük görmediğim ama %30'luk daldan); beklentim ağın dayanıklılığını olduğundan düşük tahmin etmiş. |
| En az bir koşulda "ağ geride" ~%50 | Çıkmadı (chirp_hizli'de nokta tahmini negatif ama aralık sıfırı kapsıyor). |
| Kalibrasyon: darbeli türlerde ~%80 kayma | **Tutmadı:** darbeli türlerde sağlıklı; kayma chirp_hizli'de (beklentim ~%30'du). |
| G(havuz) 8-15 | Tuttu (8,6-12,8). |

## Ana sonucun sınırları ve sapmalar

- **Sapma (süreç):** koşu bir kez dışarıdan durduruldu (kullanıcı); işlem sonlandı, biten parçalar `cikti/d17/deney_tmp` önbelleğinden yeniden kullanıldı ve koşu aynı komutla yeniden başlatıldı. Kontrol: ilk üç koşulun (chirp_yavas, chirp_hizli, darbe_50) yeniden hesaplanmış satırları durdurmadan önceki koşuyla **bire bir aynı** (`temel_ilk3.json` ile 138 satır karşılaştırıldı, fark 0); yarım kalan darbe_25 (12/20 parça önbellekteydi) ve tepkili sıfırdan/önbellekten tamamlandı. Ön kayıt değiştirilmedi. Bir duman denemesi (1 parça) ön kayıttan sonra yapıldı, sayıları kullanılmadı.
- Ağ ve dedektör ayarları hiç değiştirilmedi; ama **türlerin parametreleri (tarama periyotları 16 ve 0,5 sembol; görev oranları 0,5 ve 0,25; tepkili genişlik/gecikme aralıkları) bu deneyden önce, bakmadan seçildi ve sonradan ayarlanmadı.** Başka parametre değerleri başka sonuç verebilir (özellikle tarama periyodu: yalnız iki değer denendi, 0,5 sembolde ağ bozuluyor, 16'da bozulmuyor; arası bilinmiyor).
- D aralıkları yalnız test sahnesi örneklemesini kapsar (yakalama standart hatası ~1,5 puan, D için ~3), tohum belirsizliğini kapsamaz; chirp_hizli'de ağın tohumlar arası yakalaması 48-61 %.
- Beş türün sahneleri aynı 1000 `test` haritası üzerine kurulu (gürültü çekimi türlere göre bağımsız, hedefler/çevre ortak); türler arası fark bu yüzden tam bağımsız sayılmaz.
- Eşit-güç (ızgara ortalaması) eşitlemesi, anlık güçte türler arası büyük farklar yaratır; "türden bağımsız dayanıklılık" iddiası yerine "bu beş parametrik ailede sonuç" denmeli.
- Karar etiketinin eşiği (5 puan, alt sınır > 0) sınırda: chirp_yavas +4,1 (alt sınır -1,4) "başa baş", darbe_50 +6,3 (alt sınır +1,6) "önde"; iki durum arasındaki farkın kendisi gürültü sınırı içinde.
- Tek sahne (cadde), 28 GHz, 16 anten; bozucu gerçek donanımı temsil etme iddiası taşımaz, tepkili yalnız bant seçimi yaklaşığıdır (sahte hedef yok).

## Makale için kısa özet (sayılarla)

Eğitimde ve ayarda görülmemiş beş bozucu koşulunda (zero-shot), ağın eşit yanlış tespit 0,01'de ayarlı AMF'ye göre farkı: yavaş chirp +4,1 [-1,4; +11,2], hızlı chirp -4,4 [-10,4; +4,3], darbe %50 +6,3 [+1,6; +11,5], darbe %25 +7,1 [+2,0; +11,8], tepkili +9,4 [+4,3; +13,5] puan.
Üstünlük 3/5 türde sürüyor, chirp türlerinde yok; hızlı chirp'te ağın yanlış tespiti hedefin 7,6 katına çıkıyor (kalibrasyon bozuluyor), diğer dört türde 0,010-0,016. Sonuç, eski dört koşuldaki küçük (+5...+9) üstünlükle aynı büyüklükte ama türe bağlıdır.

## İkincil analiz (ana sonuç DEĞİLDİR): yeni türleri de içeren karışık eğitim

Ağ aynı mimari ve tarifle (deney2.egit, 12 tur) **3 tohumla (1, 2, 3) yeniden eğitildi**; eğitim sahneleri veri2 `egitim` (6000 sahne: 2951 saldırısız, 3049 yeni türlerden: chirp_yavas 642, chirp_hizli 619, darbe_50 609, darbe_25 581, tepkili 598),
bozucu kanalları veri2 `jammer` (test için kullanılan veri3 kanallarından ayrı; her kanal dosyası parçalar arasında 3 kez yeniden kullanıldı). Eğitim sorunsuz (3 tohumda son tur kaybı 0,028-0,029, çökme yok, deneme 0; ~66 dk/tohum, 1 iş parçacığı). Değerlendirme: aynı test/eşik sahneleri, aynı sabit h14 dedektörleri.
**Yanlılık uyarısı:** karışık ağ yeni türleri görmüş (aynı üreteçten, dağılım içi), dedektörler ise görmemiş/yeni türe ayarlanmamış; yani bu karşılaştırma ağ lehine yanlıdır. Eski üç bozucu türü (geniş bant, kısmi bant, ton) karışık eğitimde de yoktur.
D, 3 tohum ortalaması, havuz h14, eşit yanlış tespit 0,01, [%95 aralık]; temel ağ = aynı tohumlar 1-3 (kayıtlı ağlar):

| Koşul | en iyi dedektör (yakalama %) | temel ağ D [aralık] (yakalama) | **karışık ağ D [aralık]** (yakalama) | karışık etiket | yt/harita temel -> karışık |
|---|---|---|---|---|---|
| chirp_yavas | ayarlı AMF (57,7) | +4,9 [+0,6; +11,4] (62,6) | **+6,7 [+2,8; +12,6]** (64,4) | ağ önde | 0,016 -> 0,005 |
| chirp_hizli | ayarlı AMF (58,7) | -3,5 [-8,4; +5,0] (55,1) | **+3,3 [-1,3; +9,8]** (62,0) | başa baş | **0,094 -> 0,008** |
| darbe_50 | ayarlı AMF (57,3) | +5,8 [+0,5; +11,2] (63,1) | **+6,8 [-5,5; +12,0]** (64,1) | başa baş | 0,012 -> 0,008 |
| darbe_25 | ayarlı AMF (57,0) | +6,7 [+1,9; +11,5] (63,7) | **+5,3 [-1,3; +9,5]** (62,3) | başa baş | 0,012 -> 0,009 |
| tepkili | ayarlı AMF (56,7) | +9,2 [+4,1; +13,5] (65,9) | **+8,8 [+3,1; +12,8]** (65,4) | ağ önde | 0,010 -> 0,007 |
| *eski:* saldırısız | ayarlı AMF (64,7) | +5,6 [+1,4; +10,4] (70,2) | +5,1 [-1,1; +9,9] (69,8) | başa baş | 0,010 -> 0,008 |
| *eski:* geniş bant | ayarlı AMF (55,9) | +9,1 [+3,5; +13,2] (65,0) | +9,0 [+2,9; +12,9] (64,8) | ağ önde | 0,005 -> 0,006 |
| *eski:* kısmi bant | ayarlı AMF (58,2) | +5,5 [+0,1; +10,0] (63,7) | +5,9 [-0,0; +10,4] (64,1) | başa baş | 0,011 -> 0,007 |
| *eski:* ton | ayarlı AMF (60,5) | +5,0 [+1,2; +9,9] (65,6) | +5,6 [+1,7; +10,1] (66,1) | ağ önde | 0,011 -> 0,007 |

Okuma (dürüst): (1) **Karışık eğitimin asıl faydası kalibrasyonda ve yalnız chirp_hizli'de**: yanlış tespit/harita 0,094 -> 0,008 ve yakalama +6,9 puan; D -3,5'ten +3,3'e çıkıyor ama aralık sıfırı hâlâ kapsıyor. (2) Diğer dört yeni türde yakalama değişimi -1,4...+1,8 puan, yani **karışık eğitim burada anlamlı bir kazanç sağlamadı**
(temel ağ zaten önde ya da başa baş). (3) Eski dört koşulda (karışık ağ bu türleri görmedi) fark -0,5...+0,5 puan: eski koşullarda kayıp ya da kazanç yok. (4) 3 tohumla etiketler kenarda (örn. darbe_50 +6,8 ama alt sınır -5,5; tohum belirsizliği büyük, bu aralık yalnız sahne örneklemesi + 3 tohumun yakalama dağılımını yansıtıyor); 3 tohumlu D değerleri, 8 tohumlu ana tablodan 1 puan kadar sapıyor (ör. chirp_hizli temel -3,5 / -4,4).
Karışık ağ, ana sonucun kalıcı zayıf noktasını (hızlı chirp'te kalibrasyon kayması) kapatıyor görünüyor; bu, "eğitimde görülen türde sorun çözülür" demektir, zero-shot dayanıklılık kanıtı değildir.
Beklentimle: "karışık eğitim >= 4/5 yeni koşulda ağ önde (~%65)" **tutmadı** (2/5: chirp_yavas, tepkili; ayrıca darbe_25'te klasiği geçmesi ~%50 beklentisi de tutmadı: +5,3 [-1,3; +9,5]); "eski dört koşulda temel ağa yakın (±3 puan)" **tuttu** (en büyük fark 0,5).
Sınırlar: yalnız 3 tohum; eğitim ve test türleri aynı üreteçten; karışık eğitim dedektörlere uygulanmadı (dedektörler yeni türlere ayarlanmadı); eğitim verisindeki bozucu kanalları veri2'den (parça başına 3 kez yeniden kullanıldı).
Kod/çıktı: `karisik17.py`, `cikti/d17/karisik.json`, ağlar `cikti/d17/karisik_{1,2,3}.pt`, eğitim verisi `cikti/d17/karisik_egitim.npz` (~390 MB, silinebilir; `karisik17.py veri` ile yeniden üretilir).
