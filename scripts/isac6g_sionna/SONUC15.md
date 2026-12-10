# Klasik CFAR'ı 0,01 ölçütüyle yeniden ayarlama + hesap maliyeti: sonuç (9 Aralık 2026)

Ön-kayıt: [OLCUTLER15.md](OLCUTLER15.md) (deneyden önce yazıldı). Kod: `ayar15.py`, `deney15.py`, `maliyet15.py`, `zincir15.sh`; ham sonuç `cikti/d15/`
(`ayar_a1.json`, `ayar_a2.json`, `ayar_secilen.json` (Y), `ayar_secilen_y0.json` (Y0), `temel.json`, `maliyet.json`, günlükler). d14 dosyalarına ve ana makale metnine dokunulmadı.
Kıyas düzeni SONUC8/11/14 ile aynı: veri3 cadde f28, 16 anten, aynı 8 tohumlu `ag_genel` (yeniden eğitim yok), eşik sahneleri 1000, test 1000.

## Kısa sonuç

1. **Seçim ölçütünü değerlendirme noktasına (0,01) çekmek, ağın üstünlüğünü değiştirmedi:** h15 havuzunda D, S ve G, h10 (ve h14) ile birebir aynı
   (D = +4,9 / +8,8 / +5,5 / +5,3 puan; S = 2/4 "kısmen"; G = 8,8). Her koşulda en iyi dedektör hâlâ ayarlı AMF'dir; yeni klasiklerin hiçbiri AMF'yi geçmedi.
2. 0,03/0,01 tutarsızlığı **yalnız CA ailesini** etkiledi: CA 0,03'te "genel beyazlatma 21/9" seçmişti (0,01'de %40,2), 0,01'de "satır-sütun beyazlatma 21/9" seçildi (%56,8).
   GO, SO ve OS ailelerinde 0,01 ölçütü **aynı ayarı** seçti (yani onların düşük yakalaması ayar noktasından değil, ailenin kendisinden/ayar uzayından geliyor).
3. Yeni CA (%56,8), eski en iyi klasikle (komsu_satir_sutun, %57,4) pratikte **aynı** dedektör (aynı ön işlem + 3x3 komşu + CA, yalnız pencere 21/9 yerine 15/7): "ayarlı klasik" eski en iyi klasiği geçmedi, ona ulaştı.
4. **Hesap maliyeti:** ağ CFAR adımından çok daha pahalıdır (çekirdek: ağ 33,5 ms, CA-CFAR 0,55 ms, ~60 kat; GO/SO 10-20 kat; OS-CFAR 25-46 ms ağ ile aynı mertebe), 37.857 öğrenilen parametresi vardır (CFAR'da yok),
   haritada ~1,24 GFLOP işlem yapar (CFAR çekirdeği 0,7-15 MFLOP). **GPU ölçülemedi** (kurulu torch CPU-only). Ağ hattı ayarlı AMF'den ~20 kat ucuzdur; satır-sütun beyazlatmalı klasik hatla aynı mertebededir
   (ön işlem baskın). Ayrıntı aşağıda.

## 1) Seçilen ayarlar: eski (0,03) ve yeni (0,01) tek tabloda

E = d14 (ölçüt 0,03; aşama 1: 100 sahne/koşul, 3 finalist; aşama 2: 200 sahne/koşul). Y0 = yalnız ölçüt 0,01 (d14 protokolü, aynı sahne sayıları). **Y = birincil: ölçüt 0,01, aşama 1: 200 sahne/koşul (4 finalist), aşama 2: 600 sahne/koşul.**
"600 sahne puanı" = aşama-2 taze eğitim sahnelerinde (egitim_004-015) dört koşul ortalaması yakalama, kendi sahnelerinden eşik. Kal sütunları: eşik sahneleri (saldırısız, 1000 sahne, 1529 hedef), her dedektörün kendi eşik sahnelerinden eşik.

| Aile | Seçim | Ayar (ön işlem, pencere/koruma, tip, komşu) | 600 sahne puanı 0,01 | 600 sahne puanı 0,03 | kal 0,01 | kal 0,1 |
|---|---|---|---|---|---|---|
| CA | E (0,03) | genel, 21/9, CA, komşulu | 50,6 | 62,7 | 40,2 | 72,4 |
| CA | Y0 (0,01, d14 protokolü) | satır-sütun, 15/7, CA, komşulu | 51,2 | 54,2 | 57,4 | 67,4 |
| CA | **Y (0,01, birincil)** | satır-sütun, 21/9, CA, komşulu | 51,3 | 54,4 | **56,8** | 67,1 |
| GO | E = Y0 = Y | satır-sütun, 15/7, GO, komşulu | 44,8 | 52,7 | 42,6 | 66,3 |
| SO | E = Y | satır-sütun, 11/5, SO, komşulu | 34,9 | 50,1 | 32,2 | 66,1 |
| SO | Y0 | satır-sütun, 15/7, SO, komşulu | 34,7 | 49,6 | 32,8 | 66,4 |
| OS | E = Y0 = Y | satır-sütun, 11/5, OS75, komşulu | 37,8 | 50,4 | 37,1 | 66,1 |
| **dört ailenin ortalaması (kal 0,01)** | E / Y0 / Y | | | | **38,0 / 42,5 / 42,2** | 67,7 / 66,6 / 66,4 |

Bağlam (aynı 600 sahnede, 0,01): eski en iyi klasik komsu_satir_sutun 51,2, komsu_genel 50,3. Ayar uzayında CA için 0,01'de satır-sütun ön işlemi kazandı, 0,03'te genel; yani iki işletim noktasında ROC eğrileri kesişiyor: 0,03'teki seçim 0,01'de kötü (kal'da 40,2),
fakat aşama-2 sahnelerinde farkı küçük (50,6 vs 51,3). Kal'daki 16,6 puanlık fark eğitim sahnelerindeki 0,7 puanlık farktan çok büyük; sebebi seçimin kendisinden çok eğitim ile veri3 saldırısız sahneleri arasındaki dağılım farkı ve eşik örneklem gürültüsü olabilir (ayrı sınanmadı).
Aşama-1 gürültüsü: 100 sahnede 0,01 eşiği "2. en büyük yanlış tepe" olduğundan puanlar çok oynak (aynı CA ayarı, satır-sütun 15/7 komşulu, 100 sahnede %55,9, 200 sahnede %45,7); bu yüzden birincil protokolde sahne sayısı artırıldı. Y ile Y0 sonucu CA'da 0,6 puan, SO'da 0,6 puan farklı; GO ve OS'ta aynı.

## 2) Değerlendirme: eşik sahnelerinde tek tek dedektör (0,01 ve 0,1)

| Dedektör | 0,01 | 0,03 | 0,1 |
|---|---|---|---|
| en iyi eski klasik (komsu_satir_sutun) | 57,4 | 64,8 | 67,4 |
| ayarlı AMF (d11, ölçüt 0,03) | **64,0** | 70,2 | 72,1 |
| E CA / GO / SO / OS (d14) | 40,2 / 42,6 / 32,2 / 37,1 | 58,7 / 57,3 / 53,1 / 52,8 | 72,4 / 66,3 / 66,1 / 66,1 |
| **Y CA / GO / SO / OS** | **56,8** / 42,6 / 32,2 / 37,1 | 64,3 / 57,3 / 53,1 / 52,8 | 67,1 / 66,3 / 66,1 / 66,1 |
| Y0 CA / GO / SO / OS | 57,4 / 42,6 / 32,8 / 37,1 | 64,8 / 57,3 / 51,7 / 52,8 | 67,4 / 66,3 / 66,4 / 66,1 |
| ağ (8 tohum ortalaması) | **70,0** | - | 74,4 (SONUC11) |

Test koşullarında (eşik test sahnelerinin kendisinden, 0,01) yakalama: Y CA 63,7 / 45,8 / 43,1 / 49,8 (saldırısız / geniş bant / kısmi bant / ton); ayarlı AMF 64,7 / 55,9 / 58,2 / 60,5; E CA 44,3 / 37,5 / 36,7 / 40,0.
Yani saldırısızda yeni CA ayarlı AMF'ye 1 puan yaklaştı, **bozucu altında AMF'nin 10-15 puan gerisinde kaldı.** Eşik sahneleri (kal) saldırısız olduğundan 0,01'de AMF-CA farkını (64,0 - 56,8) küçük gösterir.
Yanlış alarm denetimi (kal eşiğiyle test yanlış tespit/harita, hedef 0,01): Y CA 0,003-0,004, yani eşik aktarımı korunuyor ama temkinli (hedefin altında).

## 3) D, S, G (h15 karar havuzu; ağ 8 tohum ort. - havuzdaki en iyi dedektör, 0,01; %95 yeniden örnekleme aralığı)

| Havuz | saldırısız | geniş bant | kısmi bant | ton | S | G |
|---|---|---|---|---|---|---|
| h6 (6 eski klasik) | +11,7 [+5,0; +18,4] | +18,3 [+14,1; +26,9] | +16,2 [+10,4; +23,7] | +16,2 [+12,2; +19,6] | 4/4 | 14,8 |
| h10 (h6 + 4 ayarlı uyarlanabilir) | +4,9 [+0,6; +9,7] | +8,8 [+3,2; +12,8] | +5,5 [-0,2; +10,0] | +5,3 [+0,8; +10,1] | 2/4 | 8,8 |
| h14 (h10 + E, ölçüt 0,03) | +4,9 [+0,6; +9,7] | +8,8 [+3,2; +12,8] | +5,5 [-0,2; +10,0] | +5,3 [+0,8; +10,1] | 2/4 | 8,8 |
| **h15 (h10 + Y, ölçüt 0,01): karar havuzu** | **+4,9 [+0,6; +9,7]** | **+8,8 [+3,2; +12,8]** | **+5,5 [-0,2; +10,0]** | **+5,3 [+0,8; +10,1]** | **2/4** | **8,8** |
| h15s (h10 + Y0) | +4,9 [+0,6; +9,7] | +8,8 [+3,2; +12,8] | +5,5 [-0,2; +10,0] | +5,3 [+0,8; +10,1] | 2/4 | 8,8 |
| hepsi (h10 + E + Y + Y0) | aynı | aynı | aynı | aynı | 2/4 | 8,8 |

h15'in dört koşulunda da referans (en iyi dedektör) ayarlı AMF: 64,7 / 55,9 / 58,2 / 60,5; ağ 69,5 / 64,7 / 63,7 / 65,8. 3 tohumla S 4/4 (kısmi bantta alt sınır +0,1), 8 tohumla S 2/4: **SONUC11'deki sınır durumu aynen sürüyor** (saldırısızda D 4,9 eşiğin 0,1 altında, kısmi bantta alt sınır -0,2).
G (0,1'den 0,01'e düşüş, eşik sahnelerinde): h6 14,8; h10 = h14 = h15 = 8,8 (AMF belirliyor). Yeni CA'nın tek başına düşüşü 67,1 -> 56,8 = 10,3 puan (E CA: 72,4 -> 40,2 = 32,2 puan); GO 23,7; SO 33,9; OS 29,0.

**Yalnız klasik (CFAR) havuz** (AMF ve diğer uyarlanabilirler olmadan, nokta tahmini, aralıksız): h6'da D = +11,7 / +18,3 / +16,2 / +16,2. h6 + Y'de saldırısızda Y CA referans olur (63,7) ve D = +5,9, ton'da +16,0; geniş ve kısmi bantta değişmez (komsu_genel 46,4 / 47,5 referans). Yani
0,01'de ayarlanmış klasik CFAR'lar, yalnız saldırısız koşulda ağa yaklaşıyor; bozucu altında 16-18 puan geride kalıyor. h6 + E'de hiç değişiklik yok.

**Karar (OLCUTLER15 kuralı, h15, 8 tohum): S = 2/4 -> "kısmen".** Ağın üstünlüğü ayarlı klasik (0,01'de ayarlı) ve ayarlı uyarlanabilir havuzu karşısında küçülür ama ortadan kalkmaz; sayılar SONUC11 ile aynıdır.
Hakem itirazına karşılık: "seçim ölçütü ile değerlendirme noktası arasındaki tutarsızlık" düzeltildiğinde kanıtlanabilir bir değişim yok; klasik ayarlar sonucu belirleyici biçimde değiştirmiyor.

## 4) Beklentiler tuttu mu?

| Ön-kayıtlı beklenti | Sonuç |
|---|---|
| Y/Y0 ayarları E'den en az iki ailede farklı (~%75) | **Kısmen:** Y yalnız CA'da farklı (1/4); Y0 CA ve SO'da (2/4). Birincil seçim için beklenti tutmadı. |
| Ayarlı klasiklerin kal 0,01 yakalaması E'ye göre aile başına +3-10 puan artar; ortalama artar (~%85) | **Kısmen tutmadı:** yalnız CA arttı (+16,6, beklenenin üstünde); GO/SO/OS'ta fark 0 (Y0'da SO +0,6). Ortalama 38,0 -> 42,2 (+4,2): "ortalama artar" tuttu. |
| Y'nin en iyi klasiği eski en iyi klasiği (57,4) aşar ~%15; AMF'yi (64,0) aşar ~%4 | **Aşmadı:** 56,8 (eşit, 0,6 geride); AMF'yi geçmedi. |
| En çok CA ya da GO iyi çıkar | CA evet (56,8), GO hayır (42,6). |
| Y ile Y0 aile başına ~%50 aynı ayarı seçer, tek başına farkları 0-4 puan | Tuttu: GO ve OS aynı (2/4), fark CA'da 0,6, SO'da 0,6 puan. |
| h15'te D = h10 (~%85); karar "kısmen" (~%75) | **Tuttu:** D, S, G birebir h10 ile aynı; karar "kısmen". |

Yani "klasikler yanlış noktada ayarlandığı için zayıf kaldı" varsayımı yalnız CA için doğruydu ve düzeltince CA eski en iyi klasik düzeyine çıktı; sonucun ağ lehine olan ana kısmı (ayarlı AMF'ye karşı +5-9 puan) değişmedi. Beklentide yanıldığım yer: GO/SO/OS'ta ölçüt değişikliğinin hiçbir etkisi olmaması.

## 5) Hesap maliyeti (`maliyet15.py`, `cikti/d15/maliyet.json`)

Harita = bir sahne (256 x 64 hücre, 16 anten, ham RD girdisi). Süre ham RD'den harita çıkana kadar; ısınma 2 çağrı, tekrar 15 (uyarlanabilir: 6) çağrı, 5 sahne dönüşümlü; ortalama +- standart sapma. CPU: Intel (Family 6 Model 154), 16 mantıksal çekirdek;
numpy/scipy tek iş parçacığı; torch 1 ve 4 iş parçacığı. **Uyarı:** ölçüm sırasında makine başka süreçlerce %67 meşgul idi (5 dk beklenmesine rağmen boşalmadı); bu yüzden mutlak süreler değişebilir. Tek iş parçacıklı satırlarda işlemci süresi (process_time) duvar süresine eşit çıktı
(tablodaki rakamlar duvar süresi; JSON'da ikisi de var), iki ayrı çalıştırma da (biri %79 yükle) aynı sıralamayı ve ~%10 içinde aynı değerleri verdi. **GPU:** `torch 2.5.1+cpu` (CUDA yok), RTX 4060 var ama bu kurulumla kullanılamadı; **GPU süresi ölçülmedi**; kurulum indirmek kural dışı olduğundan yapılmadı.
FLOP/MAC çözümsel ve yaklaşık (donanım sayacı yok; 1 MAC = 2 FLOP; karmaşık MAC = 4 gerçek MAC; AMF özayrışımı için ~18 A^3 MAC sabit tahmini; GO/SO/OS'taki işlem sayısı pencere kadar kabul edildi). Doğruluk ~2 kat.

| Dedektör (harita başına) | Süre CPU 1 iş parçacığı (ms, ort +- std) | 4 iş parçacığı (ms) | Parametre | Yaklaşık FLOP |
|---|---|---|---|---|
| **Ağ çekirdeği** (5 evrişim, 32 kanal + 1x1 baş; girdi hazır) | **33,5 +- 4,3** | 19,3 +- 1,6 (8'li kümede harita başına 18,7 +- 1,6) | **37.857** (öğrenilen) | 1,24e9 (6,18e8 MAC) |
| **Ağ hattı** (genel beyazlatma + log/medyan + ağ) | **106,1 +- 15,1** | 75,6 +- 10,0 | 37.857 | 1,30e9 |
| CFAR çekirdeği: 3x3 komşu + CA 21/9 (ön işlem hazır) | 0,55 +- 0,13 | - | 0 (5 ayar) | 6,9e5 |
| CFAR çekirdeği: komşu + CA 15/7 | 0,64 +- 0,12 | - | 0 | 6,9e5 |
| CFAR çekirdeği: komşu + GO 15/7 | 3,40 +- 0,51 | - | 0 | 1,5e7 |
| CFAR çekirdeği: komşu + SO 11/5 | 1,78 +- 0,29 | - | 0 | 8,4e6 |
| CFAR çekirdeği: komşu + OS75 11/5 | 25,0 +- 1,5 | - | 0 | 3,4e6 (karşılaştırma, MAC değil) |
| CFAR çekirdeği: komşu + OS75 15/7 | 46,2 +- 2,8 | - | 0 | 6,1e6 |
| Ön işlem: genel beyazlatma | 58,4 +- 9,5 | - | 0 | 6,9e7 |
| Ön işlem: satır-sütun beyazlatma | 168,9 +- 41,2 | - | 0 | 1,0e8 |
| Klasik hat: E CA (genel beyazlatma + komşu + CA 21/9) | 63,2 +- 13,2 | - | 0 | 7,0e7 |
| Klasik hat: eski en iyi komsu_satir_sutun (satır-sütun + komşu + CA 15/7) | 154,7 +- 24,5 | - | 0 | 1,0e8 |
| Klasik hat: Y CA / GO / SO / OS (hepsi satır-sütun) | 169,7 +- 23,1 / 174,7 +- 13,1 / 169,8 +- 27,5 / 193,5 +- 23,2 | - | 0 | 1,0-1,2e8 |
| Klasik hat: E GO / SO / OS | 169,5 +- 26,8 / 167,0 +- 33,5 / 186,6 +- 26,3 | - | 0 | 1,0-1,2e8 |
| Ayarlı AMF (genel, 17/9, 64 açı) | 2080 +- 157 | 1398 +- 110 | 0 (8 ayar) | ~5,1e9 (tahmin) |
| Ayarlı Kelly (ham, 17/9, 32 açı) | 1843 +- 89 | 1196 +- 57 | 0 | ~3,8e9 |
| Ayarlı ACE (satır-sütun, 17/9, 32 açı) | 1957 +- 126 | 1303 +- 34 | 0 | ~5,0e9 |
| Ayarlı Mahalanobis (ham, 17/9) | 1605 +- 88 | 1091 +- 80 | 0 | ~3,6e9 |
| Ağ, GPU | **ölçülemedi** (torch CPU-only) | | | |

Yorum (dürüst):
- **Ağ, CFAR adımından pahalıdır.** Çıkarım çekirdeğinde ağ ~33 ms iken CA-CFAR 0,6 ms (~60 kat, yaklaşık 1,8 mertebe), GO/SO 1,8-3,4 ms (10-20 kat); işlem sayısında ağ 1,2 GFLOP, CFAR çekirdeği 0,7-15 MFLOP (80-1800 kat). Ağın 37.857 parametresi vardır, CFAR'ın öğrenilen parametresi yoktur (yalnız 5 ayar).
  OS-CFAR (scipy `percentile_filter`) 25-46 ms ile ağ çekirdeğinin süresine yakındır; bu uygulama kaynaklı bir sonuçtur (daha iyi bir sıralı seçim kodu daha hızlı olabilir).
- **Uçtan uca fark çok daha küçüktür çünkü baskın maliyet ortak ön işlemdir.** Ağ hattı (106 ms) = genel beyazlatma 58 ms + ağ 33 ms + log/medyan vb. ~15 ms. Genel beyazlatma + CA hattı 63 ms (ağ 1,7 kat daha yavaş); satır-sütun beyazlatmalı klasik hatlar 155-195 ms ile ağ hattından **daha yavaştır**,
  çünkü satır-sütun beyazlatmanın numpy uygulaması pahalı (169 ms). Bu kıyas uygulamaya (numpy) bağlıdır, algoritmik üst sınır değildir; ön-kayıtlı "ağ hattı genel beyazlatma + CA hattından en az 10 kat pahalı" beklentisi **tutmadı** (1,7 kat).
  Ön-kayıttaki "CFAR'dan 2-3 mertebe" beklentisi çekirdek karşılaştırmasında 1,8 mertebe çıktı (kısmen tutmadı: sınırın biraz altı).
- **Ayarlı AMF ağdan çok daha pahalıdır:** hat başına ~2,1 s (1 iş parçacığı), ağ hattının ~20 katı, ağ çekirdeğinin ~60 katı (4 iş parçacığında 1,4 s; ölçeklenme zayıf). Özayrışım ve açı taraması baskın. Yani ağ, CFAR'dan pahalı ama en iyi ayarlı uyarlanabilir dedektörden ucuz ve ondan daha doğru.
- **Ağ GPU'da hızlı olabilir ama bunu ölçmedim**; elimdeki tek ölçüm CPU'dur. Çözümsel olarak ağ evrişimli olduğundan GPU'da sahne başına birkaç ms'ye inmesi beklenir, ama bu bir tahmindir ve makalede ölçüm olmadan "hızlı" denmemeli. Ön işlem (CPU numpy) ve veri aktarımı GPU'da da toplam süreyi belirleyebilir.
- Ağın maliyeti makalede şöyle yazılabilir: "harita başına 37,9 bin parametre, ~1,2 GFLOP, tek CPU çekirdeğinde ~34 ms (ön işlem hariç); CFAR çekirdeği ~1-3 ms (CA/GO/SO), AMF ~2 s." Ölçümler yüklü makinede alındığından süreleri "yaklaşık" yazın.

## 6) Sınırlar ve dürüst notlar

- **Uyarlanabilir taraf 0,01'de yeniden ayarlanmadı.** d11 aşama-2 kayıtlarından (yeni hesap yok): AMF için 0,01'de en iyi aday (açı 32) 53,3, seçilen (açı 64) 52,6; Kelly aynı seçim; ACE 43,4 vs seçilen 42,8; Mah 51,5 vs 51,3. Yani ölçüt değişse aday kümesi içinde fark en çok 0,7 puan olurdu (gürültü içinde), ama ayar11'in aşama-1 sıralaması ve finalist kümesi 0,03'e göre kurulduğundan 0,01'de başka bir ayar çıkma ihtimali dışlanmadı (ayar11 aşama 2 ~1,7 saat sürdüğünden yeniden çalıştırılmadı).
- Y'nin 600 sahnesi bile 0,01'de eşik gürültüsü bırakır (eşik 6. en büyük yanlış tepe); aile içi sıralamalar 1-2 puanlık farklarda güvenilir değil (ör. CA 21/9 ile 15/7 farkı 0,1 puan). GO ve SO için ayar uzayında diğer kenar bölgeleri denenmedi (pencere 31/11 ve 11/5'in ötesi, OS rütbesi yalnız 50/75).
- Eşik sahneleri saldırısız; ayar ise saldırısız ve üç saldırılı koşulun ortalamasıyla yapıldığından, kal sayıları (CA 56,8) ile test koşulu sayıları (saldırılı koşullarda 43-50) arasındaki fark gerçek: 0,01'deki "en iyi klasik" tek sayı koşula çok bağlı.
- D hesabında referans, test sahnelerinin kendisinden 0,01 eşikli en iyi dedektördür (klasik/AMF lehine iyimser; ağ aleyhine). Aralıklar yalnız sahne yeniden örneklemesidir (ağ eğitim tohumu belirsizliği ayrı: 8 tohumun 68,5-71,6 aralığı).
- Maliyet: ölçüm meşgul makinede (%67), numpy uygulamalarına bağlı (satır-sütun beyazlatma, percentile_filter); GPU yok; FLOP tahminleri kabaca (AMF ~2 kat belirsiz). AMF uygulaması da en iyi optimize edilmiş kod değil.
- Tek cadde sahnesi, 28 GHz, 16 anten; ağlar yeniden eğitilmedi; betimleyici üç koşul çalıştırılmadı.
