# Deney 22: uyarlanabilir dedektörlerin 0,01 noktasında yeniden ayarı (SONUC)

Tarih: 1 Ocak 2027. Ölçütler: `OLCUTLER22.md` (koşu başlamadan yazıldı; yürütme notları ve ayar sonuçları orada, değerlendirme sonucu görülmeden eklendi).
Kod: `uret22.py` (eğitim sahnelerinin yeniden üretimi), `ayar22.py` (aşama 1, 2, kenar turu), `deney22.py` (değerlendirme), `karar22.py` (özet). Ham çıktı: `cikti/d22/` (`ayar_a1/a2/a3.json`, `ayar_secilen.json`, `ayar_son.json`, `temel.json`, `karar22.txt`).
Hakem maddeleri: H1-2, H2-1, H3-1, H4-1 (tek ortak yanıt).

## Ne yapıldı

1. **Ayar** (yalnız eğitim sahneleri, tohum 21, 4 ana koşul, seçim ölçütü harita başına **0,01** yanlış tespitte ortalama yakalama): 1.890 ayarlık aşama 1 (eski 756), aile başına en iyi 2 ayar taze sahnelerde aşama 2'ye (açı 32/64/128), sonra kenar kuralı gereği tek bir genişletme turu. Toplam ~3 saat (aşama 1 ~55 dk, aşama 2 ~1,5 saat, ek tur ~20 dk).
2. **Değerlendirme** (donmuş ayarlar, veri3 cadde f28, 16 anten, 8 tohumlu `ag_genel`, 1000 eşik + 1000 test sahnesi, 1529 hedef): **7 koşul** (4 ana + darbeli, menzil şeridi, Doppler şeridi), D = ağın 8 tohum ortalaması - havuzdaki en iyi dedektör, eşit yanlış tespit 0,01/harita, 1000 örnek yeniden örnekleme %95 aralığı. ~3,8 saat.

**Sapmalar ve dürüstlük notları**
- `veri2` eğitim sahneleri yeniden üretildi; **birebir aynı değil** (Sionna ışın örneklemesi aynı tohumla aynı yolları vermiyor). Eski ızgarayla ortak 756 ayarın 0,03 puanı arasında ortalama fark +0,02, std 0,51, korelasyon 1,000: istatistiksel olarak denk. Değerlendirme verisi (veri3) hiç yeniden üretilmedi; klasik dedektörlerin değerlendirme sayıları SONUC11 ile **tıpatıp aynı** (örn. tek_genel 40,9/70,0).
- Eşitlikte "en ucuz" kuralı kodda önceden tanımlı sırayla işletildi (ayrıntı OLCUTLER22 not 4). ACE ve mah'ta yükleme 1e-4 ile 1e-3 (ek turda 1e-5) aynı sonucu verdi; listedeki ilk (1e-4) alındı.
- Ayar yalnız **4 ana koşulda** yapıldı; darbeli, menzil şeridi ve Doppler şeridi ayara girmedi (değerlendirmeye 7 koşul olarak girdi).
- Aralıklar yalnızca **sahne yeniden örneklemesini** kapsar (eşik ve tohum belirsizliği yok; ağ 8 tohumun ortalaması).

## Seçilen ayarlar (donduruldu)

| Aile | Ön işlem | Pencere/koruma | Yükleme | Açı | Toplama | Son işlem | Eski (SONUC11) |
|---|---|---|---|---|---|---|---|
| AMF | genel | 25/9 | 1,0 | 32 | max | k3c | genel 17/9, 1e-3, açı 64 |
| Kelly | ham | 25/9 | 0,1 | 32 | max | k3c | ham 17/9, 1e-2, açı 32 |
| ACE | satir_sutun | 33/13 | 1e-4 | 32 | max | k3c | satir_sutun 17/9, 1,0 |
| mah | ham | 33/13 | 1e-4 | - | - | k3c | ham 17/9, 1e-2 |

Kenar kuralı: AMF yükleme 10, ACE/mah pencere 41/17 ve yükleme 1e-5 ek turda denendi; **hiçbir ayar değişmedi** (AMF yükleme 10: 58,0 < 60,5; ACE/mah 41/17: 40,8 / 51,7 < 44,6 / 53,1). Yani seçimler ızgara kenarında kalmadı; hakemin "kenarda" eleştirisi bu ızgarada geçerli değil. Aşama 2 (taze eğitim sahneleri) 0,01 puanı: yeni AMF 60,5, Kelly 59,6, ACE 44,6, mah 53,1; aynı sahnelerde eski seçimler 52,6 / 52,1 / 41,9 / 51,3; en iyi klasik 48,3.

## Değerlendirme sonuçları (h10/s8: 6 klasik + 4 yeniden ayarlı uyarlanabilir, ağ 8 tohum, 0,01)

| Koşul | En iyi referans | Referans % | Ağ % | **D** [%95 aralık] | SONUC11 D |
|---|---|---|---|---|---|
| saldırısız | ay_amf | 67,6 | 69,5 | **+2,0** [-2,2; +7,8] | +4,9 [+0,6; +9,7] |
| geniş bant | ay_amf | 61,7 | 64,7 | **+3,0** [+0,3; +9,9] | +8,8 [+3,2; +12,8] |
| kısmi bant | ay_amf | 62,0 | 63,7 | **+1,7** [-1,9; +6,2] | +5,5 [-0,2; +10,0] |
| ton | ay_amf | 63,4 | 65,8 | **+2,4** [-1,5; +5,9] | +5,3 [+0,8; +10,1] |
| darbeli | ay_amf | 49,5 | 2,3 | **-47,2** [-51,0; -44,6] | (ölçülmemişti) |
| menzil şeridi | komsu_satir_sutun | 56,2 | 33,3 | **-22,9** [-31,1; -16,0] | |
| Doppler şeridi | komsu_satir_sutun | 50,2 | 1,7 | **-48,5** [-51,1; -45,3] | |

- **Etiketsiz sayı (h10/s8): S4 = 0/4, S7 = 0/7** (D >= 5 ve alt sınır > 0 koşulu). SONUC11'de aynı ölçütle 2/4 idi. 3 örnekli alt küme (s3) için de 0/4 ve 0/7.
- **Yalnız klasik havuz (h6/s8):** S4 = 4/4, S7 = 4/7; D ana koşullarda +11,7 ... +18,3 (alt sınırlar +5,0 ... +14,1). Yani ağın **klasik dedektörlere** üstünlüğü korunuyor; çöken şey, **ayarlı uyarlanabilir** dedektörlere üstünlük.
- G (0,1 ile 0,01 arasında en iyi klasikteki düşüş): G_h6 = 14,8; ayarlı havuzla G_h10 = 10,2 (SONUC11: 8,8).
- Ayarlı uyarlanabilir dedektör, ana 4 koşulun **dördünde de** havuzdaki en iyi dedektör (ay_amf). Ayarlı AMF, en iyi klasiğe göre ana koşullarda 9,8 ... 15,3 puan önde. Yeniden ayar, AMF'yi SONUC11'deki ayara göre yaklaşık +3 ... +6 puan, Kelly'yi eşik sahnelerinde 53,2'den 61,4'e çıkardı.
- **Oracle eşitleme** (eşik her koşulun test etiketlerinden; etiketli, gerçekçi değil): 0,03'te ağ-ref farkı -0,6 ... +0,5, 0,1'de -1,1 ... +0,3 (ana 4 koşul): ağın avantajı kalmıyor.
- **Sabit eşik** (eşik yalnızca saldırısız "kal" sahnelerinden, 0,01): ana 4 koşulda ağ ayarlı AMF'nin +5,0 ... +6,1 puan önünde (yanlış tespit her ikisinde ~0,01/harita, ağ %70,0 - ay_amf %64,9 vb.). **Bu fark için güven aralığı hesaplanmadı** (tek sabit eşik ve yeniden örnekleme yapılmadı). Darbeli / menzil / Doppler'de sabit eşikte ağın yanlış tespiti 1,10 / 0,90 / 13,71 per harita (klasik 0,02-0,05), yani bu koşullarda sabit eşik D'si (+18,4 / +8,0 / +17,1) yanlış alarmı saymadan yüksek görünür ve **yorumlanamaz**.

## Ölçütlerle karşılaştırma (beklenti, yazıldığı gibi)

| Beklenti (düşük-orta güven) | Gerçekleşen |
|---|---|
| Ayarlı AMF 0,01'de +2-8 puan | **Doğru** (ana koşullarda yaklaşık +3 ... +6) |
| Ana 4 koşulda D 1-6 puan küçülür | **Doğru** (2,9; 5,8; 3,8; 2,9 puan küçüldü) |
| Bir koşulda alt sınır <= 0 olasılığı ~%50 | **Gerçekleşti** (3/4 koşulda alt sınır < 0: saldırısız -2,2; kısmi bant -1,9; ton -1,5; geniş bantta +0,3) |
| S4 >= 3 kalma ~%40 | **Gerçekleşmedi** (S4 = 0/4) |
| Darbeli ve Doppler şeridinde ağ geride | **Doğru** (-47,2 ve -48,5; menzil şeridi de -22,9) |
| S7 <= 4/7 | S7 = 0/7 (h10), 4/7 (h6) |
| Seçim yine en büyük pencerede kalırsa (~%50) kenar kuralı | AMF/Kelly 25'te kaldı; ACE ve mah 33/13; ek tur kenar sorununu kapattı |
| Kelly ve ACE ayarla ancak AMF'yi yakalar, geçmez (~%75) | **Doğru** (ay_amf ana 4 koşulun hepsinde en iyi; Kelly 61,4 ~ AMF 64,4 eşik sahnelerinde; ACE 41,9 ve mah 61,4 AMF'nin altında) |

Beklentimiz D'nin küçüleceğini söylüyordu ve küçüldü; ama küçülme, "korunuyor" sınırını (D >= 5, alt sınır > 0) geçirmeyecek kadar büyük oldu.

## Bunun anlamı (makale için)

1. **Hakemler haklıydı.** Uyarlanabilir dedektörler 0,03'te ayarlandığında ağın üstünlüğü ana koşullarda +4,9 ... +8,8 idi; 0,01'de geniş ızgarayla yeniden ayarlanınca **+1,7 ... +3,0**'a düştü ve üç koşulda aralık sıfırı kapsıyor. Kabul edilen karar ölçütüyle (S4) ağın üstünlüğü **ayarlı uyarlanabilir dedektörlere karşı ölçülemez** (S4 = 0/4).
2. **Klasik dedektörlere (CFAR ve komşu tabanlı) üstünlük ayakta** (h6: S4 = 4/4, D +11,7 ... +18,3) ve sabit eşikte ayarlı AMF'ye karşı da +5 ... +6 puan önde (aralıksız). Ama hakem eşit yanlış tespitle karşılaştırmayı kabul ettiği için başlık cümlesi bu olamaz.
3. Darbeli, menzil şeridi ve Doppler şeridinde ağ **klasik ve ayarlı dedektörlerin çok gerisinde** (Doppler şeridinde ağ %1,7; sabit eşikte 13,7 yanlış tespit/harita). Bu koşullar artık 7 koşullu tabloda dışarıda bırakılamaz; başlık/özet/sonuç daraltılmalı (H2-11).
4. Ayar bu sefer kenarda değil (ek tur gösterdi), yani "daha geniş ızgara daha çok kazandırır" itirazı bu ızgarada kapanıyor; ancak **ayar yalnız ana 4 koşulda yapıldı**, diğer 3 koşul için ayrı ayar yapılsaydı ayarlı dedektörlerin o koşullardaki yeri değişebilirdi (yapılmadı).

## Sınırlılıklar

- Aralıklar yalnızca sahne yeniden örneklemesi (ağ tohumu ortalaması sabit, eşik belirsizliği yok); tam hat bootstrap'ı ayrı iş (iş 7).
- Sabit eşik farkı için aralık yok.
- Tek ağ mimarisi (`ag_genel`), yeniden eğitim yok (ölçütlere göre).
- Eğitim sahneleri yeniden üretildi (birebir aynı değil), değerlendirme verisi değişmedi.
- "Ghost" (hayalet yankı) mekanizması bu deneyde ele alınmadı (iş 8).

## Komutlar

`uret22.py` (Sionna ortamı) -> `ayar22.py dogrula/dene/a1/a2/a3` -> `deney22.py` -> `karar22.py` (torch ortamı, `OMP_NUM_THREADS=1`). Commit/push yapılmadı.
