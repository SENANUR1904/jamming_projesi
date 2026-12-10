# Uyarlanabilir dedektörlerin adil ayarı: sonuç (8 Aralık 2026)

Ölçütler: [OLCUTLER11.md](OLCUTLER11.md) (ayar ve değerlendirme çalıştırılmadan önce yazıldı). Kod: `adaptif2.py`, `ayar11.py`, `deney11.py`, `karar11.py`;
ham sonuç `cikti/d11/` (`ayar_a1.json`, `ayar_a2.json`, `ayar_secilen.json`, `temel.json`, günlükler). Kıyas düzeni SONUC8 temel ile aynı: veri3 cadde f28,
16 anten, aynı 8 tohumlu ağ (`ag_genel`, yeniden eğitim yok), eşik sahneleri 1000, test 1000, eşit yanlış tespit 0,01/harita. Betimleyici üç koşul (darbeli, menzil şeridi,
Doppler şeridi) bu deneyde çalıştırılmadı (zaman; h6 için SONUC8'de var).

**Ayar yalnız eğitim sahnelerinde yapıldı:** aşama 1 veri2 `egitim_000-001`, aşama 2 veri2 `egitim_004-007` (karıştırıcı kanalları veri2 `jammer`); veri3 `kal`/`test`
sahneleri ve veri3 karıştırıcı kanalları ayar için hiç yüklenmedi (kodda ayar yolu yalnız `d.veri_yolu(..., "egitim", c)` ve veri2 jammer'dır). Seçilen ayarlar
değerlendirmeden önce dondurulup `ayar_secilen.json`'a yazıldı.

## Seçilen ayar (her aile ayrı, aşama 2 taze eğitim sahnelerinde en yüksek puan)

Puan = dört ana koşulda ortalama yakalama, harita başına 0,03 yanlış tespit (koşulun kendi sahnelerinden eşik).

| Aile | ön işlem | pencere/koruma | yükleme | açı ızgarası | açı toplama | son işlem | puan (0,03) | puan (0,01) |
|---|---|---|---|---|---|---|---|---|
| AMF | genel beyazlatma | 17/9 | 1e-3 | 64 | max | k3c | 63,9 | 52,6 |
| Kelly | ham | 17/9 | 1e-2 | 32 | max | k3c | 62,2 | 51,6 |
| ACE | satır-sütun | 17/9 | 1 | 32 | max | k3c | 49,6 | 42,8 |
| mah (yönlendirmesiz Mahalanobis) | ham | 17/9 | 1e-2 | - | - | k3c | 60,0 | 51,3 |

Aynı aşama-2 sahnelerinde bağlam (0,03): en iyi eski klasik komsu_genel 55,2; SONUC8'deki ayar (ham, 9/5, yükleme 1e-2, 32, max, son işlem yok): AMF 46,9, Kelly 37,2, ACE 26,3.
Aşama 1 (756 ayar, 100 sahne/koşul) örüntüsü: kazanan hep k3c (3x3 komşu toplamı + CA-CFAR) son işlemi ve en büyük pencere (17/9); yükleme (1e-3..1) ve ön işlem (ham/genel) neredeyse
etkisiz (üst sıradaki ayarlar 62-63 puanda bir plato); açı toplamada max, ort'tan genelde iyi; satır-sütun ön işlemi yalnız ACE'de kazandı. Açı ızgarası 16 belirgin kötü (-2..-20 puan), 32 ile 64 yakın.

## Değerlendirme: uyarlanabilirlerin tek başına yakalaması (eşik sahneleri, eşit yanlış tespit)

| Dedektör | 0,01 | 0,1 |
|---|---|---|
| en iyi eski klasik (komsu_satir_sutun / komsu_genel) | 57,4 / 50,4 | 67,4 / 72,2 |
| **ayarlı AMF** | **64,0** | 72,1 |
| ayarlı Kelly | 53,2 | 72,8 |
| ayarlı mah | 59,6 | 68,6 |
| ayarlı ACE | 37,9 | 68,3 |
| ağ (8 tohum ort.) | 70,0 | 74,4 |

(SONUC8: AMF %28,6, Kelly %9,7, ACE %5,2 -> ayar AMF'yi +35 puan, Kelly'yi +44 puan, ACE'yi +33 puan artırdı.) Test koşullarında 0,01'de ayarlı AMF: saldırısız 64,7, geniş bant 55,9, kısmi bant 58,2, ton 60,5;
en iyi eski klasik 57,8 / 46,4 / 47,5 / 49,7 (yani ayarlı AMF dört koşulun hepsinde en iyi eski klasiği 7-12 puan aşıyor). Ağ: 69,5 / 64,7 / 63,7 / 65,8.
Yanlış alarm denetimi (eşik sahnesi eşiğiyle test yanlış tespit/harita; hedef 0,01): ayarlı dört dedektörde 0,002-0,014, yani eşik aktarımı sağlıklı.

## D ve G

D(0,01) = 8 tohum ağ ortalaması - havuzdaki en iyi dedektör, puan [%95 yeniden örnekleme aralığı]:

| Havuz | saldırısız | geniş bant | kısmi bant | ton | S (>=3 koşulda D>=5 ve alt sınır>0) | G |
|---|---|---|---|---|---|---|
| h6 (6 klasik; SONUC8'i yeniden üretir) | +11,7 [+5,0; +18,4] | +18,3 [+14,1; +26,9] | +16,2 [+10,4; +23,7] | +16,2 [+12,2; +19,6] | 4/4 | 14,8 |
| **h10 (6 klasik + 4 ayarlı)** | **+4,9 [+0,6; +9,7]** | **+8,8 [+3,2; +12,8]** | **+5,5 [-0,2; +10,0]** | **+5,3 [+0,8; +10,1]** | **2/4** | **8,8** |

h10'da referans her koşulda ayarlı AMF. 3 tohumla aynı tablo: +5,6 / +9,1 / +5,5 / +5,0, S 4/4 (kısmi bant alt sınırı +0,1); 8 tohumla S 2/4, çünkü saldırısızda D 4,9 (eşik 5'in 0,1 altında) ve kısmi bantta alt sınır -0,2.
Diğer eşit yanlış tespit noktaları (h10, 8 tohum): 0,03'te +3,1 / +2,4 / +2,1 / +3,5; 0,1'de +1,3 / +0,1 / +1,1 / +1,2; kal-eşiği ölçüsüyle +5,5 / +5,6 / +6,1 / +6,6.
G: h6'da 14,8 (SONUC8 ile aynı), h10'da 8,8; yani en iyi dedektör eşiği 0,1'den 0,01'e sıkılaştırınca kaybı, ayarlı AMF ile 14,8'den 8,8'e düşüyor.

## Karar (OLCUTLER11 kuralı: h10, 8 tohum)

**S = 2/4 -> "kısmen": ağın üstünlüğü ayarlı uyarlanabilir klasik karşısında küçülüyor ama ortadan kalkmıyor.** Yön dört koşulda da ağ lehine (aralıklar çoğunlukla sıfırın üstünde, tek istisna kısmi bant -0,2),
ancak büyüklük 12-18 puandan 5-9 puana iniyor; ağın 5 puanlık ölçütü 3 koşulda tam sağlanmıyor. Sınıra çok yakın bir karar (3 tohumla "korunuyor" çıkıyor); makalede "ağ, ayarlı uyarlanabilir
klasikten eşit yanlış tespit 0,01'de 5-9 puan önde, aralıklar sıfıra yakın" diye sayılarla yazılmalı, kategori etiketine yaslanılmamalı. Ayrıca ayarlı AMF 0,1 noktasında ağla başa baş (72,1 / 74,4; fark +1,3).
Hakem itirazına karşılığı: itiraz haklıydı ve kapandı; uyarlanabilir taraf ayarlanınca eski klasik tarafın tamamını geçti ve G'nin yarıdan çoğunu açıkladı (ama ağı geçmedi).

## Beklentilerle özet (OLCUTLER11'deki beklentim)

| Beklenti | Sonuç |
|---|---|
| Ayarlı en iyi uyarlanabilir eşik sahnelerinde %40-55, en iyi eski klasiğin (%57,4) hafif gerisinde ya da eşit; aşmaz (~%25 olasılık) | **Tutmadı:** ayarlı AMF %64,0 ile eski klasiği 6,6 puan aştı; dört test koşulunda da aştı (7-12 puan). Yalnız Kelly (53,2) ve ACE (37,9) beklenen aralıkta/altında. |
| Karar B "korunuyor" (S 3/4 ya da 4/4; ~%70 güven) | **Tutmadı (8 tohumla S 2/4 "kısmen")**; 3 tohumla tuttu. Yön tuttu, büyüklük beklediğimden çok küçüldü. |
| Yönlendirmesiz "mah" ve ön işlemin en çok yarar sağlaması | **Kısmen tutmadı:** en iyi aile açı taramalı AMF çıktı (mah ikinci), ön işlem (ham/genel/satır-sütun) neredeyse etkisiz; asıl kazanç son işlemden (k3c) ve büyük pencereden geldi. Tek düzlem dalga varsayımının zararlı olduğu beklentisi de doğrulanmadı. |
| G h10'da küçülebilir | Tuttu: 14,8 -> 8,8. |

## Sınırlar

- **Seçimler ızgara kenarında:** dört ailenin hepsi en büyük pencereyi (17/9), AMF en ince açı ızgarasını (64) ve en küçük yüklemeyi (1e-3) seçti; daha büyük pencere/ızgara denenmedi (önceden yazılmış uzay). Ayarlı taraf daha da iyileşebilir, D daha da küçülebilir.
- **Klasik taraf bu deneyde yeniden ayarlanmadı** (CFAR pencereleri 11/5, 15/7, 21/9 sabit; SONUC1-3'teki ayar). Uyarlanabilir tarafın kazancının bir kısmı büyük pencere ve CFAR'lı son işlemden geliyor; klasik tarafa aynı bütçeyle ayar verilirse fark değişebilir. Yani "adil" kıyas yalnız uyarlanabilir taraf için tamamlandı.
- Ayar sahneleri sınırlı (aşama 1: 100, aşama 2: 200 sahne/koşul; yakalama oranı standart hatası ~3 puan); aşama 1'de üst sıradaki ayarlar plato oluşturduğundan, seçilen tek ayarın "en iyi" olması gürültü sınırı içinde.
- Karar sınırda: S 2/4 (8 tohum) ile 4/4 (3 tohum) arasında; D değerleri 4,9-8,8 ve aralıkları geniş.
- Tek cadde sahnesi, 28 GHz, 16 anten; betimleyici üç koşul çalıştırılmadı; ağlar yeniden eğitilmedi.
- Uyarlanabilir dedektörün makul bir "ayarlanmış" sürümü tanımı keyfi bir uzaya bağlı (kovaryansta güçlü hücre atma, diyagonal olmayan yükleme vb. denenmedi).
