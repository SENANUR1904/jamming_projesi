# Deney 26 sonucu: darbeli karıştırıcı çelişkisi ve Doppler şeridi çöküşünün tanısı (H3-4, H4-2)

Tarih: 1 Ocak 2027. Ölçütler: `OLCUTLER26.md` (commit 64de388, 19:23:43'te GitHub'a gönderildi; koşu ondan sonra başladı). Kod: `deney26.py`, `serit26.py`, `karar26.py`. Ham çıktı: `cikti/d26/` (karar26.md/json, serit.md/json, skor_*.pkl).
Protokol: veri24 test sahnelerinin ilk 300'ü, donmuş 8 ağ, donmuş h10/h6 dedektörleri, eşikler deney 24 `kal` sahnelerinden. Hiçbir şey yeniden eğitilmedi/ayarlanmadı. Koşu hatasız bitti (parça S ≈ 10 dk, parça P 4288 sn). Bu deney tanısaldır; ağı iyileştirmez, yeni üstünlük iddiası sınamaz.

## Parça P: darbeli yapı taraması

**Yeniden üretim kontrolü (ön kayıtlı: ağ yanlış tespiti ≥ 0,3 ve D ≤ −20):** `darbeli_eski` ağ yanlış tespiti 0,96/harita, D = −48,7 → **sağlandı** (deney 24'teki çöküş bu sahne altkümesinde de var).

| koşul | ref (h10) | ref % | ağ % | D | %95 aralık | ağ yanlış tespit/harita (kal eşiği) | ağ yakalama % | ref yanlış tespit/harita | D (yalnız h6) |
|---|---|---|---|---|---|---|---|---|---|
| darbeli_eski | ay_amf | 50,8 | 2,1 | −48,7 | [−54,3, −42,0] | 0,964 | 63,9 | 0,167 | −41,9 |
| blok_0,10 | ay_kelly | 48,6 | 1,5 | −47,1 | [−51,8, −42,1] | 1,924 | 62,4 | 0,277 | −44,2 |
| blok_0,20 | ay_kelly | 54,3 | 2,0 | −52,2 | [−56,8, −46,4] | 0,782 | 62,4 | 0,110 | −46,1 |
| blok_0,30 | ay_mah | 52,3 | 4,5 | −47,8 | [−52,3, −35,5] | 0,236 | 61,9 | 0,083 | −46,1 |
| kapi_0,10 | ay_kelly | 58,2 | 61,5 | +3,3 | [−3,8, +10,4] | 0,013 | 61,4 | 0,010 | +8,4 |
| kapi_0,20 | ay_kelly | 57,8 | 57,3 | −0,5 | [−15,8, +10,4] | 0,020 | 62,8 | 0,013 | +4,1 |
| kapi_0,25 | ay_kelly | 56,0 | 53,4 | −2,6 | [−17,0, +5,5] | 0,022 | 60,1 | 0,013 | +0,0 |
| kapi_0,30 | ay_kelly | 58,0 | 56,8 | −1,2 | [−7,0, +11,3] | 0,022 | 60,8 | 0,010 | +6,4 |
| kapi_0,50 | ay_kelly | 56,0 | 59,7 | +3,7 | [−15,0, +10,2] | 0,017 | 63,0 | 0,017 | +9,6 |

**Karar (ön kayıtlı kurallar):**
- **"Yapı açıklıyor": EVET.** Eşleşen üç görev oranında D(kapı) − D(blok) = +50,4 / +51,8 / +46,6 (eşik 15) ve ağ yanlış tespit oranı blok/kapı 153,9× / 38,3× / 10,7× (eşik 5×); üçü de sağlandı (gereken ≥ 2).
- **"Görev oranı açıklıyor": HAYIR.** Blokta D yayılması (0,10–0,30) 5,2, kapıda 4,6; ikisi de 15'in altında. Yani görev oranı tek başına farkı açıklamıyor.

**Bunun anlamı:** deney 17'deki "darbe_25'te ağ +7,1 önde" ile Şekil 4a'daki "darbeli'de 20–28 puan geride" arasındaki çelişki, görev oranından değil **darbe yapısından** geliyor: tek bitişik sembol bloğunda ağ çöküyor (yanlış tespit 0,2–1,9/harita), aynı ortalama güçte periyodik kapıda çökmüyor (0,013–0,022/harita). Hakemin sorduğu aralık (%10–30) içinde bile blok/kapı ayrımı sonucu belirliyor. Bu, SONUC17'de "nedenini sınamadım, varsayım" dediğim hipotezin sınanmış halidir.

**Dürüst sınırlar:**
- Kapıda ağ, h10 referansına (ayarlı dedektörler) göre **önde değil**: D = −2,6…+3,7, aralıkların hepsi 0'ı içeriyor (300 sahne; aralıklar ±6–8 puan, kapı_0,20/0,25/0,50'de daha geniş). Deney 17'deki +7,1 bu sahnelerde tekrarlanmadı (kapi_0,25: −2,6, ağ yanlış tespiti 0,022). Yalnız klasik havuzda (h6) D +0,0…+9,6, yani klasik dedektörlere karşı üstünlük korunuyor ama küçülüyor. Bu deneyde kapı koşulları "ağ önde" diye raporlanamaz.
- Blokta yalnız ağ değil, referans dedektörler de kal eşiğinde yanlış tespit üstünde (0,08–0,28/harita > 0,02); ama ağ 3–7× daha kötü ve D yine −48 civarı.
- "Yapı" = blok/kapı çifti (tasarım gereği başka şeyler de birlikte değişiyor: anlık güç, süre). Hangisinin tam mekanizma olduğu (ör. ağın zaman ekseninde kenar/süreklilik duyarlılığı, ortalama çıkarma) bu deneyde ayrıştırılmadı.
- Tek sahne tipi, tek bant, 16 anten.

## Parça S: Doppler şeridi çöküşü şeride yerel mi

(300 sahne, 8 tohum ort.; F = karıştırıcısız, S = şerit, FN = karıştırıcısız + oyuk, SN = şerit + oyuk. Oyuk: şerit hücresi ±2 sütun gürültü düzeyinde doldurulur; oracle bir karşı-olgudur.)

| biçim | yanlış alarm/harita | şerit ±2 hücrede % | şerit ±6 hücrede % | hedef yakalama, şerit ±2 dışı % | hedef yakalama, şerit ±2 içi % (n=45) |
|---|---|---|---|---|---|
| F | 0,014 | 11,8 | 14,7 | 68,5 | 74,2 |
| S | 14,332 | 99,9 | 99,9 | 58,1 | 60,8 |
| FN | 0,100 (0,09996) | 81,7 | 85,4 | 67,8 | 16,9 |
| SN | 0,109 | 83,1 | 86,6 | 68,0 | 17,2 |

Tohum başına yanlış alarm (S): 4,2–20,5/harita; SN: 0,023–0,38; F: 0,01–0,02.

**Karar (ön kayıtlı):** "şeride yerel" için üç koşul: S'de ≥ %60 şerit ±2'de (99,9 ✓), SN ≤ 0,5/harita (0,109 ✓), SN − FN ≤ 0,2 (0,009 ✓) → **şeride yerel: EVET.** "Şerit hedefe de vuruyor" ölçütü (şerit içi hedefler dışındakinden ≥ 10 puan düşük): S'de 60,8 (içi) vs 58,1 (dışı) → **HAYIR**; ama şerit varken şerit dışındaki hedeflerin de yakalaması 68,5'ten 58,1'e düşüyor (yaklaşık −10 puan, genel bir düşüş; yerel değil).

**Bunun anlamı:** Doppler şeridinde ağın 14 yanlış alarm/harita üretmesi şeridin kendi sütunlarında toplanıyor (%99,9 ±2 hücrede). Şerit hücresi oracle olarak doldurulunca yanlış alarm 0,109'a iniyor (kontrol ölçümü olan FN ile aynı düzey). Yani çöküş yaygın bir bozulma değil, şeride bağlı; bu, "şerit hücresini tanıyıp yok sayan/maskeleyen bir ön adım ya da o sütunlara karşı eğitilmiş bir ağ" gibi bir çözümün mantıklı olduğunu gösterir, ama bu deney çözümü göstermez: oyuk şerit yerini bilir (oracle) ve bedeli var: şerit yakınındaki hedefler kaybolur (yakalama 17%).

**Dürüst sınırlar:** oyuğun kendi etkisi var (FN 0,100 ≈ jam-free 0,014'ün 7 katı; ön kayıtlı "artefakt ≥ 0,1" eşiği 0,09996 ile tam sınırda, kesin bir karar vermiyorum). Şerit modeli basit (tek Doppler hücresi, dd ∈ [3, 31]). Parça S'de ağ dışındaki dedektörlere bakılmadı. Bu deney şerit altındaki klasik dedektörlerin nasıl davrandığını söylemez (deney 24 Tablo A'da zaten görülüyor: yalnız menzil/Doppler'de komşu_satır_sütun ve ayarlı dedektörler yanlış tespit ≤ 0,02 tutabiliyor).

## Beklenti–sonuç karşılaştırması (ön kayıtlı yüzdeler)

| Beklenti | Olasılık | Sonuç |
|---|---|---|
| P: yapı açıklar | %75 | tuttu |
| P: görev oranı açıklar | %10 | tutmadı (yayılma 5,2) |
| P: hiçbiri | %15 | tutmadı |
| P: yeniden üretim sağlanır | %90 | tuttu |
| P: kapi_0,25 ağ yanlış tespiti ≤ 0,05 | %70 | tuttu (0,022) |
| S: şeride yerel | %80 | tuttu |
| S: yaygın | %10 | tutmadı |
| S: oyuk kontrolde artefakt (FN ≥ 0,1) | %60 | sınırda (0,09996); sayılmıyor |

(Parça S beklentileri hata arama izleniminden sonra yazılmıştı; kör değil. Parça P sayılarına çalıştırmadan önce bakılmadı.)

## Makaleye etkisi (hoca için)

1. Şekil 4a (darbeli, −20…−28 puan) ve Tablo 3 (darbe_25, +7,1) arasındaki çelişki açıklanabilir: iki model aynı şey değil (bitişik blok ↔ periyodik kapı); çöküş blok yapısına bağlı. Makalede "pulsed" tek sonuçla anılmamalı; iki yapı ayrı verilmeli.
2. Periyodik kapıda ağın ayarlı dedektörlere üstünlüğü bu deneyde doğrulanmadı (D ≈ 0 ± 7); "darbe_25 +7,1 önde" cümlesi güçlü iddia olarak kullanılmamalı.
3. Doppler şeridi kaybı "incelenmedi" değil: yanlış alarmlar şeride yerel (deney 26, parça S). Ağın bu koşulu dağıtılabilir biçimde çözdüğü iddia edilmemeli; çözüm ayrı ve yeni bir deneydir.
