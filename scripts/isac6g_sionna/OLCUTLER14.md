# Klasik CFAR'ın adil ayarı (çalıştırılmadan önce yazıldı, 8 Aralık 2026)

**Neden.** SONUC11'de uyarlanabilir dedektörlere (AMF, Kelly, ACE, Mahalanobis) yalnız eğitim sahnelerinde geniş bir ayar uzayı verildi; ayarlı AMF
eşik sahnelerinde 0,01 noktasında %64,0 yakaladı (eski altı klasik: en iyi %57,4) ve ağın üstünlüğü 12-18 puandan 4,9-8,8 puana indi (8 tohum, S 2/4).
Klasik CFAR'lar ise eski sabit pencerelerle (11/5, 15/7, 21/9) bırakıldı, yani **ayar bütçesi uyarlanabilir tarafa verildi, klasik tarafa verilmedi.**
Olası hakem itirazı: "klasik taraf eşit emekle ayarlanmadı." Bu deney, klasik CFAR ailelerine aynı yöntemle (yalnız eğitim sahneleri, iki aşama,
önceden yazılmış ölçüt) ayar bütçesi vererek itirazı kapatmayı ya da ağın üstünlüğünün bu durumda da kaldığını/kalmadığını göstermeyi amaçlar.
İki sonuç da bildirilir; üstünlüğün küçülmesi ya da kaybolması makaleye aynı açıklıkla yazılır.

Kod: `cfar14.py` (ayarlanabilir CFAR haritaları; eski `guclu_klasik.py`'ye dokunulmadı), `ayar14.py` (ayar), `deney14.py` (değerlendirme).
Hepsi yeni dosyalardır; mevcut dosyalara ve ağlara dokunulmaz.

## Ayar uzayı

Dört klasik aile, **her biri ayrı ayarlanır**: CA-CFAR (hücre ortalaması), GO-CFAR (menzil ekseninde öndeki/arkadaki referans yarılarının büyüğü),
SO-CFAR (aynı, küçüğü) ve OS-CFAR (sıralı istatistik; rütbe %50 ya da %75 bir ayardır). Her ayar:

| Parametre | Değerler | Not |
|---|---|---|
| ön işlem `on` | ham (anten toplamı güç), genel (genel beyazlatma), satir_sutun (menzil satırı + Doppler sütunu beyazlatma) | Ayarlı uyarlanabilirlerle aynı üç ön işlem. |
| pencere/koruma | (11,5), (15,7), (21,9), (31,11) | Eski pencereleri (11/5, 15/7, 21/9) ve bir büyüğünü içerir. |
| komşu toplamı `komsu` | yok, 3x3 ağırlıklı (eski "komsu" ile aynı çekirdek) | CFAR'dan önce uygulanır. |
| tip | CA, GO, SO, OS50, OS75 | OS ailesi: OS50 ve OS75 aynı aile, en iyisi seçilir. |

Toplam 3 x 4 x 2 x 5 = 120 ayar. Pencereler sarmalıdır (wrap); referans hücre sayıları: kare pencere eksi koruma karesi (GO/SO'da yarılar eşit).
Eski 6 klasik dedektör (tek/komsu/ikikat x genel/satir_sutun) havuzda aynen kalır (2 kat sık örnekleme ayarlanmadı; "ikikat" dedektörleri zaten havuzda).

## Ayar verisi ve yöntem (ayar11 ile aynı düzen; yalnız eğitim sahneleri)

Veri: veri2 cadde `egitim` parçaları (değerlendirme/kal/test sahneleri ve veri3 hiç kullanılmaz); dört ana koşul (saldırısız, geniş bant, kısmi bant, ton),
karıştırıcı kanalları veri2 `jammer`, gürültü/dalga tohumu 21 (ayar11 ile aynı).

- **Aşama 1:** `egitim_000-001` (koşul başına 100 sahne), 120 ayarın hepsi. Her ailede en iyi **3** ayar ikinci aşamaya geçer.
- **Aşama 2:** taze `egitim_004-007` (koşul başına 200 sahne). Her ailede 3 finalistten puanı en yüksek olan **dondurulur** (cikti/d14/ayar_secilen.json).
  Bağlam için eski 6 klasiğin puanı da yazılır.

**Seçim ölçütü (önceden):** dört ana koşulda, her koşulun kendi sahnelerinden ayarlanan eşikle, harita başına **0,03** yanlış tespitte hedef yakalamanın (%)
aritmetik ortalaması; eşitlikte (<=0,5 puan) listedeki ilk. Seçimden sonra hiçbir şey değiştirilmez.

## Değerlendirme (donmuş ayarlarla)

SONUC11 düzeniyle aynı: veri3 cadde f28, 16 anten, cadde gürültüsü, aynı 8 tohumlu ağ (`ag_genel`, yeniden eğitim yok), eşik sahneleri 1000 ("kal"), test 1000,
koşullar saldırısız, geniş bant, kısmi bant, ton. **d11'in sahne ve dedektör sonuçları (aynı tohumlu aynı sahneler) yeniden kullanılır**, yalnız dört ayarlı klasik eklenir.
Havuzlar: h6 (eski 6 klasik), h10 (h6 + 4 ayarlı uyarlanabilir; SONUC11'i yeniden üretir), **h14 (h10 + 4 ayarlı klasik).**
D = 8 tohum ortalama ağ yakalaması - havuzdaki en iyi dedektör (0,01 eşiği eşik sahnelerinden, 1000 örnek yeniden örnekleme %95 aralığı); S = ana 4 koşulun
en az 3'ünde D >= 5 ve alt sınır > 0; G = havuzdaki en iyi dedektörün eşik sahnelerinde 0,1 ve 0,01 noktaları arasındaki yakalama düşüşü.

**Karar kuralı (h14 için; SONUC8 Karar B ve SONUC11 ile aynı):** S >= 3 -> "üstünlük ayarlı klasik ve ayarlı uyarlanabilir havuzu karşısında da korunuyor";
1-2 -> "kısmen"; 0 -> "ortadan kalkıyor". Ek olarak yazılır: h14'te en iyi dedektör hangisi (koşul başına), D'nin h10'a göre değişimi, ayarlı klasik dedektörlerin
tek başına 0,01/0,1 yakalaması.

## Beklentim (yazılırken, düşük-orta güvenle)

- Ayar klasik dedektörleri iyileştirir (büyük pencere, komşu toplamı, OS/GO); en iyi ayarlı klasik eşik sahnelerinde 0,01 noktasında **%58-64** (eski en iyi %57,4),
  yani ayarlı AMF'ye (%64,0) yakın ya da hafif altı. En iyi ayarlı klasiğin AMF'yi **aşmasını** ~%30 olasılıkla bekliyorum.
- h14'te D, h10'daki değerlerden 0-3 puan küçülür. Karar: "kısmen" (S 1-2) ~%50, "ortadan kalkıyor" (S 0) ~%30, "korunuyor" (S >= 3) ~%20.
- G(h14) 7-9 puan (h10'daki 8,8'e yakın).
- Tohum aralıkları geniş kalacağından (alt sınır) kararın sınırda çıkmasını bekliyorum.

## Sınırlar (önceden)

Ayar uzayı sonludur ve bu uzayın kenarında seçim çıkabilir (pencere 31/11, tip, rütbe); OS rütbesi yalnız iki değerli; GO/SO yalnız menzil ekseni yarılarıyla; 2 kat sık
örnekleme ayarlanmadı; ayar kümesi küçük (aşama 2'de koşul başına 200 sahne, standart hata ~3 puan, finalist farkları gürültü sınırında olabilir); tek cadde sahnesi,
28 GHz, 16 anten; ağlar yeniden eğitilmedi; betimleyici üç koşul (darbeli, menzil/Doppler şeridi) çalıştırılmaz.
