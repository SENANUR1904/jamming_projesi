# Deney 31 — Hayalet açıklamasının dayanıklılığı: tanım eşiği taraması ve veri3 yinelemesi (iş 12; H1-5, H3-6, H2-10, H4-2)

**Durum: ÖLÇÜTLER YAZILDI, KOŞU HENÜZ ÇALIŞTIRILMADI.** Bu dosya sonuçlar görülmeden yazıldı ve GitHub'a gönderilecek (sunucu zamanı üçüncü taraf damgasıdır). Sonradan yapılan her değişiklik "SONRADAN" başlığı altında, tarihiyle eklenir.
**Tür:** doğrulayıcı-tanısal. Deney 28'in parça F bulgusunu ("hayalet yanlış tepeler sayılmayınca ağın üstünlüğü +6,4 → −1,1; Δ = +7,5") iki yönden sınar: (1) hayalet tanımının eşikleri keyfîydi ve hiç taranmamıştı; (2) bulgu yalnız veri24'te vardı. Yeni ağ, yeni dedektör, yeniden eğitim ya da yeniden ayarlama yok; ağlar ve ayarlar donmuş. Sahneler (veri24 ve veri3) zaten görüldü; bu yüzden bu deney **yeni bir üstünlük iddiası sınamaz**, yalnız deney 28 açıklamasının tanıma ve veri kümesine ne kadar bağlı olduğunu ölçer.

## 1. Hakem cümleleri ve deney 28'den kalan açık noktalar

- **H1-5 / H3-6:** *"Bina kaynaklı hayalet yankılar yanlış tespit olarak etiketleniyor; CNN sahneye özgü hayalet bastırmayı öğrenmiş olabilir…"*; **H2-10 / H4-2:** *"Yarar karıştırıcıyla ilgili olmayabilir… hayaletleri, yan kulakları ve karıştırıcıyı ayıran bir sınama gerekir."*
- SONUC28 yorum 3: *"Sınıf sınırları (3–6 hücre, 0 dB, ±1) ön kayıtlıdır ama keyfîdir; kenar duyarlılığı sınanmadı."* SONUC28 yorum 5: tek veri kümesi (veri24).
- **Yapılmayanlar (bu dosyada açıkça):** (a) yol düzeyinde hayalet etiketi (Sionna ışın izleme kanalı üretimi; ayrı ortam, bu deneyin dışında), (b) hayalet-maskeli yeniden eğitim (iş 16), (c) ±1 hücre komşuluğu değişikliği (gürültüsüz harita 3×3 yerel maksimumla kaydediliyor; komşuluk taranamaz; sınırlılık), (d) karıştırıcılı koşullar (yalnız `test`, karıştırıcısız: süre).

## 2. Yöntem

**Yeniden skorlama (`deney31.py`, özet `2d3172efd56fb874`):** `deney28.py`'nin aynısı (sahne üretimi, gürültü çekimi, 10 dedektör, 8 donmuş ağ, 3×3 yerel maksimum tepe tanımı, hedef = ±2 hücre); tek fark: her yanlış tepe için sınıf yerine **sürekli özellikler** kaydedilir: `tm` (en yakın hedefe Chebyshev uzaklığı) ve `ev` (gürültüsüz, karıştırıcısız yankı haritasının tepe hücresindeki 3×3 maksimum SNR'ı, dB). Sınıflar çözümlemede her eşik için yeniden kurulur.
- **veri24:** `TOHUM_RT = 24` (deney 24/28 ile aynı), koşul `test`, 1000 sahne.
- **veri3:** `TOHUM_RT = 9` (deney 22 ile aynı), koşul `test`, 1000 sahne.
- Her ikisinde de 8 donmuş ağ tohumu (`donmus/d2/`), `cikti/d22/ayar_son.json` ayarları.

**Sınıf kuralı (parametreli, `karar31.py` özeti `7aa96bb3c7ad4515`):** yanlış tepe hedefe > 2 hücre uzaktadır. **Hedef yakını:** 2 < tm ≤ R. **Hayalet:** tm > R ve ev ≥ G0. **Diğer:** geri kalan. Deney 28'de (G0, R) = (0 dB, 6).
**Izgara (önceden sabit):** G0 ∈ {−6, −3, 0, +3, +6} dB × R ∈ {4, 6, 8} hücre = **15 hücre** ("hayalet_yok" etiketlemesi: hayalet sınıfı yanlış tepeler sayılmaz). Ek, mesafeden bağımsız etiketleme **"deterministik_yok"**: ev ≥ G0 olan her yanlış tepe (tm > 2) sayılmaz; G0 ∈ {−6, −3, 0, +3, +6} → **5 hücre** (R'den bağımsız; hedef yakını yan kulakları da içerir).
**D ve Δ:** deney 28 parça F ile **aynı** yöntem: oracle eşit yanlış tespit (eşik test etiketli, 0,01/harita, eşik için sahne başına en çok 16 yanlış tepe), D = ağ (8 tohum ortalaması) − en iyi havuz dedektörü (referans her çekimde nokta tahminiyle yeniden seçilir); Δ = D(tüm) − D(etiketleme), eşli (aynı çekim); sahne yeniden örneklemesi B = 1000, tek çekimde tüm hücreler (eşli), tohum 31031 (veri24), 31032 (veri3). Havuzlar h10 (birincil) ve h6 (betimleyici).

## 3. Ön kayıtlı kararlar

- **R1 (eşik taraması, veri24, h10, hayalet_yok, 15 hücre):** "Δ ≥ 4 puan ve %95 alt sınır > 0" olan hücre sayısı **≥ 10** ⇔ **DAYANIKLI**; aksi halde **EŞİK DUYARLI**.
- **R2 (mesafeden bağımsız etiketleme, veri24, h10, deterministik_yok, 5 hücre):** aynı koşulu sağlayan hücre sayısı **≥ 4** ⇔ DAYANIKLI; aksi halde EŞİK DUYARLI.
- **R3 (veri3 yinelemesi, h10, hayalet_yok, birincil hücre G0 = 0 dB, R = 6):** Δ > 0 **ve** %95 alt sınır > 0 ⇔ **YÖNÜ DOĞRULUYOR**; bunun üstüne Δ ≥ 4 ⇔ **YÖNÜ VE BÜYÜKLÜĞÜ DOĞRULUYOR**; aksi halde **YİNELENMEDİ**. (Deney 22'de veri3'te D(tüm) yalnız ≈ +2 olduğundan Δ ≥ 4'ün sağlanması beklenmez; bu yüzden yön ve büyüklük ayrı kademeler.)
- **R4 (betimleyici, karar vermez):** veri3, 15 hücrede Δ > 0 ve alt sınır > 0 olan hücre sayısı; h6 sonuçları; D(etiketleme) işaretleri.
- **Birleşik yorum kuralı:** R1 DAYANIKLI **ve** R3 (yönü doğruluyor ya da daha iyisi) ⇒ *"hayalet bastırma açıklaması tanım eşiklerine ve ikinci veri kümesine karşı dayanıklı; yön ve büyüklük ayrı yazılır."* R1 DAYANIKLI, R3 YİNELENMEDİ ⇒ *"açıklama yalnız veri24'te dayanıklı; veri3'te yinelenmedi."* R1 EŞİK DUYARLI ⇒ *"hayalet açıklaması tanım eşiğine duyarlı; makalede kesin ifade kurulmaz"* (R2 ve R3 ayrıca yazılır). Hiçbir sonuç "ağ üstün" olarak okunmaz.

## 4. Denetimler (kodda, başarısızsa koşu durur ya da raporda belirtilir)

1. **Yeniden üretim:** her iki veri kümesinde ilk 200 yanlış tepe skoru, deney 24 (`cikti/d24/skor_test.pkl`) ve deney 22 (`cikti/d22/skor_test.pkl`) skorlarıyla birebir aynı olmalı (sahne oranı raporlanır; deney 28'de %100 çıkmıştı).
2. **Deney 28 ile tutarlılık (yalnız veri24):** (0 dB, R = 6) sınıfları `skor28_test.pkl`'deki sınıflarla %100 aynı olmalı; D(tüm), D(hayalet_yok) ve Δ noktaları `karar28.json` ile 1e-6 içinde aynı olmalı. Sağlanmazsa `karar31.py` durur (kod hatası işareti).
3. **Hata arama (sonuç kullanılmadı):** `DUMAN=1 deney31.py` (eski veri, 1 parça, 3 ağ; 128 sn) hatasız bitti; `karar31.py duman` (B = 20, 50 sahne) hatasız çalıştı. Kayıt biçimi (float32 / int8 / float16 / float32) kontrol edildi. Gerçek veride hiçbir sayıya bakılmadı.

## 5. Önceden yazılmış beklentiler (sayıları görmeden, 2 Ocak 2027; kör değil, SONUC28'i biliyorum)

| Beklenti | Olasılık |
|---|---|
| Denetim 1 ve 2 geçer (≥ %99; deney 28 ile birebir) | %90 |
| R1 DAYANIKLI (≥ 10/15) | %55 |
| R2 DAYANIKLI (≥ 4/5) | %65 |
| R3: yönü doğruluyor %55 · yönü ve büyüklüğü doğruluyor %20 · yinelenmedi %45 (ilk iki küme örtüşür: yönü doğrulayan toplam %55) | |
| En büyük G0 (+6 dB) hücrelerinde Δ, 0 dB hücrelerinden küçük (tanım sıkılaştıkça etiketlenen tepe azalıyor) | %80 |

## 6. Yasaklar ve sapma kuralı

- Bu dosya push edildikten sonra ızgara (G0, R), etiketleme tanımları, karar eşikleri (≥ 10/15, ≥ 4/5, Δ ≥ 4, alt sınır > 0), B, tohumlar ve koşul/veri kümeleri değiştirilmez. Kod hatası çıkarsa yalnız koda dokunulur ve "SONRADAN"da not edilir.
- Sonuç ne olursa olsun tüm 20 hücre (her veri kümesinde, h10 ve h6) raporlanır.

## 7. Sınırlılıklar (önceden)

- "Hayalet" yine "hedef dışı ≥ G0 dB deterministik yankı" demektir; çok yollu hayaletler ile diğer hedef dışı yansımalar ayrıştırılamaz. Bu ölçü karşı-olgusal yeniden etiketlemedir, hayaletsiz simülasyon ya da yol düzeyi etiket değildir.
- Ağın eğitim etiketleri (hayaletler "yanlış") değiştirilmez; sahneye özgü hayalet bastırma öğrenmiş olması ihtimali bu deneyle ayrıştırılmaz (iş 16).
- Yalnız `test` (karıştırıcısız) koşulu; karıştırıcılı koşullarda hayalet etkisi bu deneyde yoktur.
- Tek sahne tipi (cadde), tek bant, 16 anten. Her veri kümesinde 0,01/harita noktasında ≈ 10 olay (klasik dedektörler); aralıklar geniştir.
- 15 hücre birbirine bağlıdır (aynı skorlar); "≥ 10/15" bağımsız 15 sınama değildir, bir duyarlılık sayımıdır.

## 8. Çıktılar

`cikti/d31_veri24/skor31_test.pkl`, `cikti/d31_veri3/skor31_test.pkl`, `cikti/d31/karar31.md/json`. Sonuç: `SONUC31.md`; satır `DENEY_OZET_TABLOSU.md`'ye.
