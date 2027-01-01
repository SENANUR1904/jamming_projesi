# Deney 27 sonucu: tam hat bootstrap'ı (eşik + ağ tohumu + sahne + referans seçimi) ve Bonferroni alt sınırı (H1-6, H2-4, H3-5)

Tarih: 1 Ocak 2027. Ölçütler: `OLCUTLER27.md` (commit a594276, 21:40'ta GitHub'a gönderildi; koşu 21:41'de başladı). Kod: `skor22.py`, `karar27.py` (hash'ler OLCUTLER27 §7 ile aynı). Ham çıktı: `cikti/d27/karar27_d22.md/json`, `karar27_d24.md/json`.
Tür: **keşifsel yeniden çözümleme** (deney 22 ve 24 verisi daha önce görülmüştü; yeni sahne/ağ/dedektör yok). Koşu hatasız bitti (toplam ≈ 11 dk; skor22 ≈ 9,5 dk, her karar27 ≈ 1 dk, B = 2000). Nokta tahminleri deney 22/24'ün temel.json/karar.json değerleriyle birebir aynı çıktı (fark ≤ 7e-15).
Önemli uyarı: veri3 (deney 22) geliştirme sürecinde çok kez görüldü; veri24 (deney 24) ise ayar ve ağ donduktan sonra üretilen taze veridir. İkisi aynı 8 ağı ve aynı dedektör ayarlarını kullanır.

## Karar (ön kayıtlı kurala göre: D ≥ 5 ve Bonferroni alt sınırı > 0; sabit eşikte yanlış tespit ≤ 0,02)

| Hücre | h10 S4 | h6 S4 |
|---|---|---|
| veri3 (d22), oracle eşit yanlış tespit (E1) | **0/4** | 4/4 |
| veri3 (d22), sabit eşik (E2) | **4/4** | 4/4 |
| veri24 (d24), oracle eşit yanlış tespit (E1) | **0/4** | 4/4 |
| veri24 (d24), sabit eşik (E2) | **0/4** | 4/4 |

- **"h10'a karşı üstünlük tam hat + düzeltmeyle doğrulandı" (dört hücrenin dördünde S4 ≥ 3): HAYIR.** Yalnız veri3 sabit eşikte sağlandı.
- **"h6'ya (klasik havuz) karşı üstünlük dayanıklı": EVET.** Dört hücrenin dördünde 4/4; tam hat aralığında ve Bonferroni alt sınırıyla bile ağ klasik dedektörlerden +11,6…+19,4 (veri3), +13,8…+19,3 (veri24) puan önde; Bonferroni alt sınırları +2,0…+15,7, hepsi > 0.

## h10 (ayarlı uyarlanabilir dedektörler dahil): D ve Bonferroni alt sınırı (ana 4 koşul)

| Veri, uç | test | genis_bant | kismi_bant | ton |
|---|---|---|---|---|
| veri3 E1 (oracle) | +2,0 (alt −4,2) | +3,0 (−0,9) | +1,7 (−3,8) | +2,4 (−3,3) |
| veri3 E2 (sabit eşik) | +5,0 (alt +0,4) | +5,4 (+0,3) | +6,1 (+1,2) | +5,7 (+0,8) |
| veri24 E1 (oracle) | +6,4 (−0,8) | +4,2 (−4,5) | +6,5 (−6,1) | +5,7 (−2,2) |
| veri24 E2 (sabit eşik) | +4,4 (−2,6) | +4,4 (−3,7) | +4,4 (−4,2) | +4,9 (−4,2) |

Yorum: 16 hücrenin **hepsinde D > 0** (+1,7…+6,5); ama yalnız veri3 sabit eşik satırı ölçütü sağlıyor, ve orada da D ≥ 5 çubuğu ince farkla geçiliyor (test +5,05; Bonferroni alt sınırları +0,3…+1,2). Aynı yöntem, taze veride (veri24) sabit eşikte +4,4…+4,9 veriyor (çubuğun hemen altında; Bonferroni alt sınırları −2,6…−4,2). Birlikte okununca ağın ayarlı dedektörlere üstünlüğü **yaklaşık +2 ile +6 puan arasında, sıfırdan istatistiksel olarak güvenle ayrılmayan, küçük bir fark**; 5 puan çubuğu keyfî olduğundan ve sonuç çubuğun iki yanında kaldığından "üstün" de "eşit" de denemez. Tohum başına D (E1): h10'da 64 tohum-koşul çiftinin (iki veri kümesi × 4 koşul × 8 tohum) 63'ünde > 0 (tek negatif: veri3 kismi_bant tohum 7, −2,4); h6'da 64'ünün 64'ünde > 0 (E1, betimleyici).

## Bootstrap davranışı (sapma = bootstrap ortalaması − nokta tahmini)

- **E1 (oracle):** ortalama sapma h10'da veri3 −0,0, veri24 −1,0; h6'da −0,8 / −1,5. Referans seçimi iyimserliği küçük (0–2 puan) ve beklenen yönde.
- **E2 (sabit eşik):** h10'da veri3 +0,1, **veri24 +2,5** (yani çekimlerin ortalaması nokta tahmininden *yüksek*); h6'da +0,8 / +0,1. veri24 h10 E2 %95 aralıkları belirgin sağa çarpık (ör. test [+1,1, +21,1]). Olası neden (**varsayım, sınanmadı**): kal sahnelerinde 1000 haritada 10. en büyük skor eşiği çok gürültülü; yeniden örneklemede ağın eşiği bazı çekimlerde çok düşüyor ve yakalama şişiyor. Alt sınırlar yine de verilen karar kuralı için doğru uçtur.
- Kalibrasyon (karıştırıcısız test, kal eşiği, tam Poisson %95): hedef 0,01/harita = 10 olay / 1000 sahne, aralık [0,0048, 0,0184]. Ağ ortalaması veri3'te 0,0123, veri24'te 0,0184 (tohum başına 0,006–0,017 ve 0,008–0,029). Yani sabit eşikte ağın yanlış tespiti hedefin 1,2–1,8 katı; klasik dedektörlerde de benzer (veri24'te 0,008–0,024). Bu, "0,01 noktasında ~10 olay" sorununu (H1-6) somutlaştırır: tek tohumun yanlış tespit sayısı 6–29 arasında oynuyor.

## Beklenti–sonuç karşılaştırması (OLCUTLER27 §4)

| Beklenti | Olasılık | Sonuç |
|---|---|---|
| h10'da dört hücrenin dördünde S4 = 0 | %85 | **Tutmadı:** veri3 sabit eşikte S4 = 4/4. (Bunu SONUC22'de yazmıştım: aralıksız +5…+6; ölçütü tam hat aralığıyla sağlıyor olması beklentimde gözden kaçtı.) |
| h6'da E1'de iki veri kümesinde 4/4 | %75 | tuttu |
| h6'da E2'de iki veri kümesinde 4/4 | %60 | tuttu |
| h10 hücrelerinde ortalama sapma negatif | %80 | **Tutmadı:** E1'de ≈ 0…−1, E2'de 0…+2,5 |
| Karıştırıcısız testte ağın ortalama yanlış tespiti ≤ 0,02 (iki veri kümesi) | %80 | tuttu (0,012 ve 0,018) |

## Makaleye etkisi (hoca için)

1. **Ağın klasik CFAR/komşu dedektörlere üstünlüğü** ("h6") iki bağımsız sahne kümesinde, oracle ve sabit eşikte, tohum + eşik + sahne + referans seçimi belirsizlikleri ve Bonferroni düzeltmesiyle **ayakta**. Bu iddia güvenle yazılabilir (+11…+19 puan).
2. **Ayarlı uyarlanabilir dedektörlere (AMF/Kelly) üstünlük**, 16 hücrenin hepsinde pozitif ama +2…+6 puan; ön kayıtlı çubuk (D ≥ 5 ve alt sınır > 0) dört hücrenin yalnız birinde (veri3 sabit eşik, sınırda) sağlandı. Doğru ifade: "ağ ayarlı dedektörlerle aynı düzeyde ya da birkaç puan önde; ölçüm bu farkı güvenle doğrulayacak kadar keskin değil". "Doğrulandı" dilinden kaçınılmalı (deney 24 ön kayıtlı doğrulaması da başarısızdı).
3. Aralıklara artık eşik, tohum, sahne ve referans seçimi belirsizliği dahil (hakem H1-6, H3-5 yanıtı); aile düzeltmesi Bonferroni (dört ana koşul). Kalan dışarıda belirsizlikler: dedektör ayarlama, eğitim verisi, ortam (tek cadde sahnesi).
4. 0,01 noktasındaki tek tohum ölçümü çok gürültülü (6–29 yanlış tespit olayı / 1000 harita); tek tohum sonuçları makalede "nokta tahmini" diye sunulmamalı.
