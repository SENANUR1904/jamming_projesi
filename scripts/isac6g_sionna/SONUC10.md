# Hayalet yankı mı, hedef gücü mü? Eşit tepe SNR'ında ayrıştırma: sonuç (8 Aralık 2026)

Ölçütler: [OLCUTLER10.md](OLCUTLER10.md) (değerlendirmelerden önce yazıldı; Ek-1 duman koşusu sırasında görülen kalibrasyon sorunu yüzünden, yine hiçbir koşu sonucu görülmeden eklendi).
Çalıştırma: `deney10.py A|B|A2|B2` (zincir: `zincir10.sh`), karar: `karar10.py`; ham sonuç `cikti/d10/{A,B,A2,B2}.json`, karar çıktısı `cikti/d10/karar.log`.
Ağlar `ag_genel` tohum 1-3, yeniden eğitim yok; 6 klasik; 1000 kal + 1000 test sahnesi; eşit yanlış tespit 0,01; en çok 3 işçi.

## Ne yapıldı

d1 (derinlik 1, hayaletsiz) sahnesinde gürültü/girişim/karıştırıcı gücü düşürülerek hedef göreli gücü artırıldı; veri3'te (derinlik 3, hayaletli) tersi yapıldı. İki kalibrasyon:

- **A / B:** istenen Δ = 10,87 dB (kal_000 parçasındaki tepe SNR ortancaları: veri3 11,28, d1 0,41 dB).
- **A2 / B2:** Δ2 = 4,86 dB (kal'ın 20 parçasının tümünde ortancalar: veri3 11,56, d1 6,69 dB). Bu ek, Ek-1'de açıklanan kalibrasyon duyarlılığı yüzünden eklendi.

## Sonuç (ana tablo)

| Koşul | Δ | Tepe SNR ort. (kullanılan ölçü) | G [%95] | En iyi klasik 0,01 / 0,1 | D(0,01) saldırısız / geniş / kısmi / ton | S |
|---|---|---|---|---|---|---|
| veri3 orijinal (başvuru, deney8) | 0 | 11,3 | 14,8 | 57,4 / 72,2 | +12,4 / +18,6 / +16,2 / +15,9 | 4/4 |
| d1 orijinal (başvuru, deney8) | 0 | 0,4 | 0,3 | 53,1 / 53,4 | -0,7 / -1,2 / -1,1 / -1,1 | 0/4 |
| **A** d1, gürültü -10,87 dB | 10,87 | 11,3 (kal_000) | **0,1 [0,0; 0,3]** | 55,6 / 55,7 | -0,1 [-0,5;+0,2] / -0,1 [-0,3;+0,3] / -0,2 [-0,6;+0,2] / -0,2 [-0,6;+0,2] | 0/4 |
| **B** veri3, gürültü +10,87 dB | 10,87 | 0,4 (kal_000) | **8,1 [4,2; 10,2]** | 37,2 / 45,3 | +1,0 [-0,2;+8,4] / +2,6 [+1,1;+9,8] / +1,1 [-0,7;+5,2] / +1,7 [-0,1;+7,9] | 0/4 |
| **A2** d1, gürültü -4,86 dB | 4,86 | 11,6 (20 parça ort.) | **0,1 [0,0; 0,5]** | 54,8 / 54,9 | -0,2 [-1,1;+0,2] / -0,3 [-0,7;+0,1] / -0,8 [-1,8;-0,3] / -0,6 [-1,3;-0,0] | 0/4 |
| **B2** veri3, gürültü +4,86 dB | 4,86 | 6,7 (20 parça ort.) | **14,2 [12,0; 17,0]** | 49,9 / 64,1 | +8,2 [+5,5;+10,5] / +9,9 [+6,3;+21,3] / +10,5 [+2,8;+16,1] / +7,6 [+1,6;+17,8] | 4/4 |

(D, puan, ağ 3 tohum ortalaması - en iyi klasik; aralıklar test sahneleri üzerinden 1000 yeniden örnekleme. G aralığı kal sahneleri üzerinden 1000 yeniden örnekleme.)

## Karar (OLCUTLER10 kuralı)

- (A, B): G_A = 0,1 < 5 ve G_B = 8,1 >= 5 -> **destekleniyor**.
- (A2, B2): G_A2 = 0,1 < 5 ve G_B2 = 14,2 >= 5 -> **destekleniyor**.
- Nihai hüküm kuralla: **destekleniyor**: hayaletsiz sahnede tepe SNR'ı ortancası veri3 düzeyine (hatta üstüne) çıkarılınca bile G ~ 0 kalıyor; hayaletli sahnede tepe SNR'ı d1'in özgün düzeyine veya 6,7 dB'e indirilince G sıfırlanmıyor (8,1 ve 14,2). Yani "SNR tek başına G'yi sıfırlıyor" çürüdü.
- D bu karara girmez. Betimleyici: d1'de D ~ 0 (ağ ve klasik aynı tavanda); veri3'te gürültü artırılınca D küçülüyor (+1...+3 ve +8...+10) ve orijinal +12...+19'a dönmüyor; aşağıdaki "ağ dağılım dışı" notuna bakın.

## Ama bu karar tek başına yeterince temiz değil: iki ek bulgu

**1. Ek-1: d1'de hedeflerin ~%41'i sıfır güçlü** (tepe gücü < -60 dB; veri3'te %10,5; 20 kal parçasında 1529 hedef): d1'in "ortancası" bir uçurumun kenarında (kal_000'da 0,4 dB, 20 parçada 6,7 dB), tek sayıyla eşleştirme güvenilmez; A (Δ = 10,87) d1'i fazla telafi eder (A'da d1'in gerçek ortancası ~17,6 dB, veri3'ün üstünde). Bu sıfır-güçlü hedefler hiçbir koşulda görünmez ve yakalama tavanını ~%55'e düşürür; G'yi doğrudan değiştirmez.

**2. Hedef gücü dağılımının şekli de farklı (betimleyici, 20 parça, 1529 hedef; yüzde):**

| Koşul | < -20 dB | -20..0 | 0..5 | 5..10 | 10..15 | > 15 dB |
|---|---|---|---|---|---|---|
| veri3 | 13,1 | 7,8 | 9,0 | 14,7 | 17,2 | 38,1 |
| B2 (veri3 +4,86 dB gürültü) | 13,3 | 16,3 | 14,9 | 17,1 | 15,4 | 23,0 |
| B (veri3 +10,87 dB gürültü) | 15,2 | 32,3 | 17,0 | 15,1 | 9,5 | 10,9 |
| d1 | 44,0 | 1,4 | 2,7 | 10,8 | 13,7 | 27,3 |
| A2 (d1 -4,86 dB gürültü) | 43,9 | 0,6 | 1,0 | 2,9 | 10,7 | 41,0 |
| A (d1 -10,87 dB gürültü) | 43,7 | 0,4 | 0,3 | 0,9 | 1,9 | 52,8 |

d1'in hedefleri iki kümeli: yarıya yakını görünmez, kalanı güçlü; "sınırdaki" (-20..+10 dB) hedeflerin payı d1'de %1-5, veri3'te %31, B2'de %48. 0,1 ile 0,01 arasındaki eşik farkı en çok bu sınırdaki hedefleri kaybettirir. Dolayısıyla d1'de G'nin ~0 olmasının bir kısmı, hayaletin yokluğuna değil **sınırda hedef olmamasına** bağlı olabilir; ortanca eşleştirme bunu gidermez. (Hayalet yankıların kendisi de, bu sınırdaki hedefleri üreten çok yollu yolların bir bileşeni olabilir; bu iki etki bu veriden ayrılamaz.)

**3. Sonradan (post hoc, OLCUTLER10'da yok) doğrudan ölçüm: yanlış-tepe kuyruğu.** Hedef gücü dağılımından bağımsız olarak, kal sahnelerinde 0,1 ve 0,01 yanlış-tespit eşiklerinin oranı (dB; `esik10.py`, `cikti/d10/esik.json`), 6 klasik dedektör:

| Koşul | tek_genel | tek_satir_sutun | komsu_genel | komsu_satir_sutun | ikikat_genel | ikikat_satir_sutun |
|---|---|---|---|---|---|---|
| veri3 orijinal | 7,4 | 6,2 | 4,9 | 2,4 | 8,3 | 6,6 |
| B2 (veri3 +4,86 dB) | 6,6 | 3,3 | 2,7 | 0,8 | 6,6 | 4,1 |
| A2 (d1 -4,86 dB) | 0,4 | 0,7 | 0,2 | 0,7 | 0,4 | 0,8 |

d1'de yanlış-tepe kuyruğu çok dar (eşik 0,1'den 0,01'e yalnız 0,2-0,8 dB artıyor); veri3'te ise çok geniş (2-8 dB, çok yollu yankılar yanlış tepe olarak uzun kuyruk yapıyor). Bu, "çok yollu yapı klasik eşiği yükseltiyor" yarısını, hedef gücü dağılımına bağlı olmadan destekliyor. Çıkarım: kuyruk uzunluğu çok yolluluğa bağlı, bu doğrudan ölçüldü; ama bu kuyruğun hedefleri "gömdüğü" (yani G'yi doğurduğu) ancak sınırdaki hedefler varsa ortaya çıkar, bu da veri3'te var, d1'de yok. İkisi birlikte G'yi veriyor.

## Beklentilerime ne kadarı tuttu (OLCUTLER10'daki yazılı beklentiler)

| Beklenti (sonuç görmeden) | Gerçek | Uyum |
|---|---|---|
| G_A ~ 5 (2-9), tek en olası sınıf "karışık"; G_A < 5 olasılığı %40-50 | G_A = 0,1; G_A2 = 0,1 | **Sınıf yönünden (G_A < 5) tuttu, büyüklük yönünden tutmadı**: beklenenden çok daha küçük, aralığımın bile altında. "Karışık" sınıf tuttu denemez. |
| G_B < 5 (1-5), %65 | G_B = 8,1; G_B2 = 14,2 | **Tutmadı** (ikisi de >= 5). Hayaletlerin de hedefle birlikte zayıflayıp G'yi söndüreceği düşüncem yanlıştı: eşik kuyruğu çok yolluluktan geliyor, ve hedef sınırdayken zaten kayıp var. |
| Genel hüküm: "karışık" ya da "koşullu destek" | "Destekleniyor" (iki çiftte de) | **Tutmadı.** |
| D(A) ~ 0, S <= 1/4 | D -0,1...-0,8, S 0/4 | Tuttu. |
| D(B) orijinal +12...+18'den belirgin küçülür, S <= 2/4 | B: +1...+3, S 0/4; B2: +8...+10, S 4/4 | B için tuttu; B2 için "S <= 2/4" tutmadı (4/4) ama D orijinalden küçük (+7,6...+10,5 < +12,4...+18,6). |
| A için G_A < G_A2 veya eşit; G_A < 5 %50 | G_A = G_A2 = 0,1 | Tuttu (eşit). |
| A2'de G_A2 4-9; G_B2 < 5 (%60) | 0,1 ve 14,2 | **İkisi de tutmadı.** |

Özet: sınıflandırma beklentim (karışık/koşullu) tutmadı; veri, beklediğimden **daha net** ve G_B için beklediğimin **tersi** çıktı. Bu, "tahmin tuttu" diye yazılamaz.

## Sınırlar

- Tek cadde sahnesi, tek tohum kökü, 8 araba; derinlik 1 ile 3 dışında ara sahne yok. "Hayalet" derinlik 2-3 yollarının tümüdür; bina-araba-bina ile bina duvarı ayrıştırılmadı.
- Eşleştirme ortancadan; dağılım şekli farklı (yukarıdaki tablo). Bu yüzden "eşit hedef gücünde" ifadesi yalnız **ortanca** için doğrudur; sınırdaki hedef payı eşitlenmedi. Hedef gücünü dağılım düzeyinde eşitleyen koşul (örn. d1'de sınırdaki hedefleri çoğaltmak) yapılmadı.
- Gürültü ölçeği hedef gücünü ölçekler ama JNR sabit kalır; gürültü gücü ağın eğitim aralığının (±3 dB) dışına çıkıyor (A, B, A2, B2): D değerleri ağın gerçek yeteneğini değil dağılım dışı davranışını da yansıtır, yalnız betimleyicidir. Özellikle B'deki küçük D (+1...+3), ağın düşük SNR'a yeniden eğitilmediği için bir sınırdır.
- Üstteki 3. bulgu (yanlış-tepe kuyruğu) sonradan eklendi, önceden yazılmış ölçüt değildir; yön için bilgi verir ama karar kuralına bağlı değildir.
- Karar kuralı eşikleri (5, 10) keyfidir; G_A = 0,1 sınırlardan çok uzak, G_B = 8,1 ve 14,2 için aralıkların alt sınırı 4,2 ve 12,0: B'nin alt sınırı 5'in altına iniyor (yani B tek başına sınırda), B2 sağlam.
- Her şey simüle edilmiş ışın izleme (Sionna RT) verisidir.

## Makale için önerilen paragraf (Türkçe)

"Cadde sahnesinde klasik dedektörün eşik sıkılaştırınca (yanlış tespit 0,1'den 0,01'e) yitirdiği hedef payı yaklaşık 15 puandır. Bu kaybın çok yollu (hayalet) yankılardan geldiğini sınamak için, yalnız doğrudan yansımanın bulunduğu sahnede gürültü gücünü hedef tepe SNR ortancası çok yollu sahneyle eşitlenecek biçimde düşürdük (iki farklı kalibrasyonla); kayıp 0,1 puana indi. Buna karşılık çok yollu sahnede gürültüyü artırıp hedef SNR'ını düşürmek kaybı sıfırlamadı (8,1 ve 14,2 puan), yani SNR'ın tek başına etkisi yetmiyor. Doğrudan ölçülen yanlış-tepe kuyruğu da aynı yönde: çok yollu sahnede 0,1 ve 0,01 eşikleri arasındaki fark 2-8 dB, doğrudan yansımalı sahnede 0,2-0,8 dB. Bu bulgular, eşit ortanca hedef gücünde çok yollu yapının klasik eşik kaybının gerekli koşulu olduğunu destekler. Ancak doğrudan yansımalı sahnede hedeflerin yaklaşık %41'i sıfır güçlü ve sınırdaki (-20..+10 dB) hedef payı çok düşüktür; bu nedenle kaybın bir kısmı hedef gücü dağılımının şeklinden de kaynaklanabilir ve bu iki etki bu veriden ayrılamadı."
