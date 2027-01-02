# SONUC30 — Hakem maddeleri için küçük analizler: JSR tablosu, yanlış alarm eğrisi, katman içi eşit yanlış tespit

Ön kayıt: OLCUTLER30.md (ölçüt ve kod, sonuçtan önce GitHub'a gönderildi: fdf01bc, 2 Ocak 2027 13:44). Tür: **betimleyici / keşifsel**; yeni dedektör, ağ ya da yeniden eğitim yok; yeni üstünlük iddiası sınanmadı. Çıktılar: `cikti/d30/jsr30.md/json`, `cikti/d30/karar30.md/json`.

**Kod durumu (dürüst kayıt):**
- `karar30.py` (özet `6f6a164fe90c8dd6`) koşuda değişmedi.
- `jsr30.py` ön kayıttan sonra **bir kez** değişti: özet `af77e53f2efe25ed` → `ddd2f073c83b75e6` (commit e16e089, gücü sıfır hedefler ortancadan çıkarıldı; ayrıntı OLCUTLER30 "SONRADAN"). Düzeltme, yarım kalan koşu durdurulduktan ve hiçbir değer okunmadan önce yapıldı.
- Düzeltilmiş `jsr30.py` koşusunda tablo dosyaları (`jsr30.md/json`) **yazıldı**, ama betiğin son satırındaki ekrana yazdırma Windows konsol kodlamasında (`≥` karakteri) hata verdi (çıkış kodu 1). Sonuçları etkilemez; betik bunun için değiştirilmedi.
- "n (atlanan)": her ailede 300 sahneden hedefsizler (ön kayıtlı kural) çıkarıldı (kalan ≈ 226), bunlardan 6–8'i gücü sıfır hedefli olduğu için atlandı.

## Parça A — JSR tablosu (veri24 test sahneleri, ilk 300 sahne / aile)

Ortanca [%10, %90] dB; menzil-Doppler hücresi başına 16 antenin toplam gücü; JSR = karıştırıcı gücü / hedef tepe gücü (gürültüsüz yankı, hedef çevresi 3×3 en büyük hücre, gücü > 0 hedeflerin ortancası).

| aile | n (atlanan) | hedef tepe SNR | karıştırıcı ort. JNR | JSR_ort | JSR_tepe | JSR_tepe ≥ 0 dB | JSR_ort ≥ 0 dB |
|---|---|---|---|---|---|---|---|
| genis_bant | 220 (6) | 12,5 [0,9; 23,4] | 7,6 [0,7; 14,1] | −4,8 [−19,0; 8,6] | 5,4 [−9,0; 19,1] | %70 | %34 |
| kismi_bant | 220 (6) | 12,5 [0,9; 23,4] | 7,8 [−1,4; 15,0] | −4,2 [−20,4; 9,1] | 5,1 [−10,5; 18,7] | %69 | %31 |
| ton | 218 (8) | 12,5 [0,8; 23,5] | 5,8 [−8,4; 13,7] | −6,9 [−27,2; 7,0] | 0,1 [−20,2; 14,2] | %50 | %26 |
| darbeli | 220 (6) | 12,5 [0,9; 23,4] | 5,7 [−8,8; 15,2] | −7,8 [−24,3; 7,8] | 3,8 [−8,8; 19,1] | %64 | %26 |
| menzil_seridi | 220 (6) | 12,5 [0,9; 23,4] | −8,4 [−13,9; −1,3] | −20,5 [−34,2; −6,3] | 7,8 [−6,3; 21,6] | %80 | %4 |
| doppler_seridi | 220 (6) | 12,5 [0,9; 23,4] | −7,9 [−14,4; −1,0] | −20,4 [−33,9; −6,8] | 3,4 [−10,2; 15,9] | %63 | %4 |

Okuma (betimleyici):
- Karıştırıcının **harita ortalaması** geniş/kısmi/ton/darbeli ailelerde hedef tepesinin ortancada altında (−8…−4 dB), ama en güçlü karıştırıcı hücresi çoğu sahnede hedef tepesinden **güçlü** (JSR_tepe ≥ 0 dB: %50–80).
- Şerit ailelerinde ortalama JNR çok düşük (−8 dB) ve ortalama JSR −20 dB; buna rağmen en güçlü hücre %63–80 sahnede hedefi aşıyor. Yani enerji birkaç hücrede/çizgide yoğun; tek bir "JSR" değeri bu ailelerde yanıltıcıdır, **JSR_tepe ve JSR_ort birlikte** verilmelidir.
- Hedef SNR'ının kendisi geniş (%10–%90: 0,9…23,4 dB).
- Sınır: bu, harita düzeyinde ölçüdür. Hakemin "JSR"si anten girişinde ya da darbe sıkıştırma öncesi olabilir; makalede tanım açıkça yazılmalı.

**Beklenti puanı (yazılı olasılıklar):** (i) şeritlerde JSR_tepe geniş banttan ≥ 10 dB yüksek (%75) → **tutmadı** (menzil +2,4, Doppler −2,0 dB); (ii) geniş bant JSR_tepe ortancası < 0 dB (%60) → **tutmadı** (+5,4); (iii) kısmi bant JSR_ort geniş banttan yüksek değil (%70) → **tutmadı, sınırda** (−4,2 > −4,8, fark 0,6 dB). Üç beklentim de yanlış çıktı.

## Parça B — yanlış alarm eğrisi (D = ağ − en iyi havuz dedektörü, oracle eşit yanlış tespit, puan)

FA = 0,01 noktası deney 24 E1 ile **birebir** aynı (kodda denetlendi).

h10 (klasik + ayarlı), ana 4 koşul (test / genis_bant / kismi_bant / ton):

| veri | FA 0,003 (gürültülü, ≈3 olay) | FA 0,01 | FA 0,03 | FA 0,1 |
|---|---|---|---|---|
| veri24 | −0,6 / −8,1 / −6,8 / +0,8 | +6,4 / +4,2 / +6,5 / +5,7 | +1,8 / +1,2 / +0,1 / +0,7 | +0,7 / −0,2 / −0,0 / −0,2 |
| veri3 | +1,8 / +7,7 / −1,2 / +5,4 | +2,0 / +3,0 / +1,7 / +2,4 | +0,3 / −0,6 / −0,3 / +0,5 | +0,3 / −1,1 / −1,0 / −0,6 |

h6 (yalnız klasik): veri24 +13,8…+19,2 (0,01), +8,0…+10,1 (0,03), +2,7…+3,0 (0,1); veri3 +11,7…+18,3, +6,3…+10,3, +0,5…+2,3. Yani klasik CFAR'lara üstünlük her FA noktasında ≥ 0 ve sıkı noktada büyük; gevşedikçe kapanıyor.

Ön kayıtlı kararlar:
- **B1: "ayarlı dedektörlerin ayarlandığı (0,03) noktada üstünlük (D ≥ 5) yok" → SAĞLANDI** (8 hücrenin hepsinde D < 5; en büyük +1,8). Beklentim %85 idi, tuttu.
- **B2: "üstünlük eşik gevşedikçe azalıyor" (ort. D(0,01) − D(0,1) ≥ 3, iki veri kümesinde) → HAYIR**: veri24 +5,6, veri3 +2,8 (eşiğin hemen altında). Beklentim %75 idi, **tutmadı**. Yön aynı (azalıyor), ama ön kayıtlı eşik iki veri kümesinde sağlanmadı.
- D(0,003) ≥ D(0,01) (ana 4 koşul ortalaması, iki veri kümesinde; beklenti %55) → **tutmadı**: veri24 ortalama −3,7 (D(0,01) +5,7), veri3 +3,4 (D(0,01) +2,3) → yalnız birinde. Bu noktanın aralıkları ± 10–20 puan; yorumlanamaz.

**Anlamı:** ağın ayarlı dedektörlere üstünlüğü yalnızca en sıkı yanlış alarm noktasında (≤ 0,01) ve yalnızca h10 ortalamasının birkaç puanı kadar var; ayarlı dedektörlerin ayarlandığı 0,03'te ve gevşek noktalarda yok (−1,1…+1,8). Bu, hakem 1 ve 3'ün "0,03'te ayarlanıp 0,01'de karşılaştırılıyor" itirazına karşı **lehimize değil**: ayarlı dedektörler 0,01'de yeniden ayarlanmış olsa da (deney 22) üstünlük tek bir noktaya bağlı. Makalede eğri olduğu gibi verilmeli ve iddia "sıkı yanlış alarm noktasında, bir dedektör ailesinin yanında küçük üstünlük" şeklinde daraltılmalı.

## Parça C — G′ (hayalet katmanı içinde eşit yanlış tespit; ikincil, keşifsel)

Test koşulu, h10, FA = 0,03 (birincil): D yok / D var / fark [%95]: veri24 −2,1 / +5,6 / **+7,7 [+2,8; +11,6]**; veri3 −1,9 / +2,4 / **+4,3 [+0,9; +10,2]**.

- **Ön kayıtlı karar: BELİRSİZ** (veri3 farkı 5'in altında ve alt sınırı 0'dan büyük; "açıklıyor" için her iki veri kümesinde ≥ 5 gerekirdi; "reddedildi" için her ikisinde üst sınır < 5). Beklentim %55 "belirsiz" idi, tuttu. Deney 28'in birleşik kararı ("karışık") **değişmez**.
- Betimleyici olarak: 32 hücrenin (FA 0,03 ve 0,1; 4 koşul; iki veri kümesi; h10 ve h6) hepsinde fark > 0; h10'da 16 hücrenin 16'sında alt sınır > 0 (en küçüğü +0,5, veri24 kısmi bant FA 0,03).
- **Hayalet olmayan sahnelerde D negatif** (h10: −1,4…−3,6 puan; ağ ayarlı dedektörlerin gerisinde), **hayaletli sahnelerde pozitif** (+1,2…+5,7). Yani ağın eşit yanlış tespitte kazancı hayaletli sahnelerden geliyor, hayalet olmayan sahnede ağ geride.
- Uyarı: katman içi olay sayısı düşük (özellikle 0,03'te); G′ varyantı G'nin sonucu görüldükten sonra seçildi, ikincildir.

## Genel okuma

1. **Lehimize değil:** ağın ayarlı klasik/uyarlanabilir dedektörlere üstünlüğü (D) yalnızca FA ≤ 0,01'de var, 0,03 ve üzerinde yok; klasik CFAR'lara üstünlük büyük ve her noktada pozitif.
2. **Mekanizma (yönü destekliyor):** ağın kazancı hayaletli sahnelerde toplanıyor; hayalet yokken ağ ayarlı dedektörlerin 2–4 puan altında. Bu, deney 28 (hayalet yanlış tepeleri) ile aynı yönde, ama G′ ön kayıtlı ölçütü iki veri kümesinde sağlamadı ("belirsiz").
3. **JSR:** hakem 2'nin istediği tablo var; şerit ailelerinde tek sayı yanıltıcı olduğundan JSR_ort ve JSR_tepe birlikte verilmeli.
4. Hiçbir sonuç "üstünlük doğrulandı" diye okunmaz; bu deney betimleyicidir.

## Beklenti puan tablosu (deneyci olarak yazdığım olasılıklar)

| Beklenti | Olasılık | Sonuç |
|---|---|---|
| A(i) şeritler geniş banttan ≥ 10 dB yüksek JSR_tepe | %75 | tutmadı |
| A(ii) geniş bant JSR_tepe < 0 dB | %60 | tutmadı |
| A(iii) kısmi bant JSR_ort geniş banttan yüksek değil | %70 | tutmadı (sınırda, +0,6 dB) |
| B1 0,03'te üstünlük yok | %85 | tuttu |
| B2 üstünlük gevşedikçe azalıyor (≥ 3, iki veri) | %75 | tutmadı (+5,6 / +2,8) |
| B D(0,003) ≥ D(0,01) | %55 | tutmadı |
| C belirsiz | %55 | tuttu |
