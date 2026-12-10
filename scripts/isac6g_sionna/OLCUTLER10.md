# Hayalet yankı mı, hedef gücü mü? Eşit tepe SNR'ında ayrıştırma (hiçbir değerlendirme çalışmadan önce yazıldı, 8 Aralık 2026)

**Neden.** SONUC8 Ek-A: ışın derinliği 1 sahnesinde (veri8/d1) klasik dedektörün eşik kaybı G 14,8 -> 0,3 oldu, ama aynı anda hedef tepe
SNR ortancası da 11,3 -> 0,4 dB düştü (hedef yankısı zayıfladı). Yani "hayalet (çok yollu) yankı hedefi gömüyor" açıklaması hedef gücü
değişiminden ayrılamadı. Bu deney ikisini ayırır.

**Bu yazılırken görülenler.** SONUC8 ve OLCUTLER8 tümü; cikti/d8/d1.json ve cikti/d8/temel.json'daki özet sayılar (G, klasik yakalamalar,
tepe SNR: veri3 11,284 dB, d1 0,412 dB; d1'de G 0,3, veri3'te G 14,8, ağ üstünlüğü veri3'te +11,7...+18,3, d1'de -0,7...-1,2). Bu deneyin
koşullarından hiçbirinin sonucu görülmedi; hiçbir değerlendirme çalıştırılmadı.

## Yöntem

Ortak: 28 GHz, 16 anten, kayıtlı `ag_genel` ağları tohum 1-3 (yeniden eğitim YOK), 6 klasik dedektör havuzu, 1000 "kal" (eşik) + 1000 "test" sahnesi,
koşullar yalnız ana dört (saldırısız, geniş bant, kısmi bant, ton; darbeli/şerit koşulları bu deneyde yok), eşit yanlış tespit 0,01/harita, gürültü/
karıştırıcı çekimleri deney8 ile birebir aynı tohumlarla (yalnız gürültü ölçeği değişir, yani her sahnede aynı gerçekleşimler).

Gürültü ölçeği: `sahne_rd` içinde gürültü, girişim ve karıştırıcı gücü hepsi `sigma2`'ye göre ölçeklenir (yalnız yankı H sabit). Bu yüzden `sigma2`'yi
değiştirmek, "hedef (ve yankıları) hepsi aynı oranda güçlenir/zayıflar, gürültü-benzeri her şey sabit oranda kalır" demektir; karıştırıcı oranı (JNR)
değişmez. İki koşul:

- **Koşul A (hayaletsiz, hedef güçlü):** veri8/d1 (derinlik 1), `sigma2_A = sigma2 / 10^(Δ/10)`.
- **Koşul B (karşı kontrol; hayaletli, hedef zayıf):** veri3 (derinlik 3), `sigma2_B = sigma2 * 10^(Δ/10)`.

Δ = `tepe_snr_db(veri3, sigma2) - tepe_snr_db(veri8/d1, sigma2)` (deney8'deki işlev, kal_000 parçası; kayıtlı değerlerle 11,284 - 0,412 = 10,872 dB;
çalışma anında yeniden hesaplanır ve bu değerden 0,05 dB'den fazla sapıyorsa durulur). Eşleşen ölçüt: **kal_000 parçası üzerinde hedef tepe SNR ortancası**.
Kalibrasyon sonrası tepe SNR (A için ~11,3 dB, B için ~0,4 dB) çıktıya yazılır. Betimleyici: tepe SNR dağılımının (kal_000-004) 10/25/50/75/90 yüzdelikleri iki
sahnede de verilir, çünkü ortancayı eşitlemek dağılımın şeklini eşitlemez. Karar yüzdeliklere bağlı değildir.

Ölçütler (hepsi 6'lı havuz, ağ tohum 1-3): G = en iyi klasiğin eşik sahnelerinde 0,1 ve 0,01 noktaları arasındaki yakalama düşüşü (puan); G için %95 aralığı
eşik sahneleri üzerinden 1000 yeniden örnekle (her örnekte en iyi klasik yeniden seçilir). D(0,01) = ağ (3 tohum ortalaması) - en iyi klasik, puan, test sahneleri
üzerinden 1000 yeniden örnekleme aralığı (deney8 ile aynı). S = ana dört koşulun en az kaçında D >= 5 ve alt sınır > 0.

Başvuru değerleri (yeniden hesaplanmaz, kayıtlıdır): veri3 orijinal gürültüde G = 14,8, D(0,01) = +12,4/+18,6/+16,2/+15,9 (3 tohum); d1 orijinal gürültüde
G = 0,3, D = -0,7/-1,2/-1,1/-1,1.

## Karar kuralı (G üzerinden; D kararı etkilemez)

G_A: koşul A'da, G_B: koşul B'de.

- **Destekleniyor** ("hayalet yankı hedefi eşit hedef gücünde de gömüyor"): G_A < 5 **ve** G_B >= 5. Hayaletleri kaldırmak eşit güçte G'yi sıfırlıyor,
  yalnız SNR'ı düşürmek sıfırlamıyor.
- **Koşullu destek (gerekli ama yeterli değil):** G_A < 5 ve G_B < 5. Hayalet olmadan G yok (güçlü hedefte bile), ama yalnız düşük SNR da G'yi söndürüyor;
  yani G için çok yollu yapı ve yeterli hedef gücü birlikte gerekiyor, "hedefi gömme" ayrı mekanizma olarak kanıtlanmış olmaz.
- **Karışık:** 5 <= G_A < 10 (G_B'den bağımsız); G'nin bir kısmı hayaletsiz de kalıyor.
- **Çürüyor:** G_A >= 10. G'nin büyük kısmı (>= 2/3) hayalet yankı kalksa da eşit hedef gücünde duruyor; kaynağı başka (örn. hedef gücü dağılımı, eşik-yakalama eğrisi).

Eşikler (5 ve 10) SONUC8'deki "G >= 5" kullanımından ve 14,8'in yaklaşık 2/3'ünden alındı; keyfidir, bu yüzden G_A'nın aralığı da bildirilir ve sınıra
(5 veya 10) yakınsa sonuç "sınırda" diye yazılır.

## Beklentilerim (sonuç görmeden)

- **G_A:** hedefler zaten yalnız doğrudan yankı; gürültü 10,9 dB düşünce 0,01 ile 0,1 arasındaki ~2,5 dB'lik eşik farkı, yakalama eğrisinin dik bölgesine denk
  gelen hedeflerin payı kadar kayıp yaratır. Kaba tahminim: **G_A yaklaşık 5, aralık 2-9**. Olasılık dağılımım kabaca: G_A < 5: %40, 5-10: %45, >= 10: %15.
  Tek en olası sınıf **"karışık"**, hemen ardından "koşullu destek/destekleniyor".
- **G_B:** hayalet yankılar da hedefle birlikte 10,9 dB zayıflar (yalnız H sabit gürültüye göre ölçeklenir), yanlış tepeleri üreten gücün çoğu gürültü sınırına iner.
  Tahminim **G_B < 5 (1-5)**, %65 olasılıkla. Yani "SNR tek başına G'yi büyük ölçüde sıfırlıyor" bekliyorum; bu durumda genel hüküm "koşullu destek" ya da "karışık" olur.
- **D(0,01):** ağlar veri3 gürültü ölçeğinde eğitilmiş; A'da gürültü ağın görmediği kadar düşük, B'de ağın görmediği kadar yüksek, yani dağılım dışı. A'da D'nin
  ~0 (-5...+5), S <= 1/4; B'de D'nin orijinal +12...+18'den belirgin küçülmesini, yön korunursa S <= 2/4 bekliyorum. **Düşük güven;** D yalnız betimleyici,
  ağ dağılım dışında kullanıldığı için karar vermez.

## Sınırlar (önceden)

Eşleştirme yalnız ortanca üzerinden ve yalnız kal_000 parçasıyla; dağılım şekli (özellikle çok zayıf hedeflerin payı) iki sahnede farklı kalabilir (d1'de hedeflerin
yaklaşık yarısı doğrudan yansımasız, güçsüz). Ağlar yeniden eğitilmedi: A ve B'de gürültü düzeyi eğitim dağılımının dışında (eğitimde sigma2 ±3 dB), D bu yüzden ağın
gerçek yeteneğini değil dağılım dışı davranışını da yansıtır. Tek cadde sahnesi, tek tohum kökü, gürültü gerçekleşimleri iki koşulda aynı (ölçek dışında). "Hayalet
yankı" derken kaldırılan şey derinlik 2-3 çok yollu bileşenlerin tümüdür (bina-araba-bina, bina duvarı vs.); bunların hangisinin etkili olduğu ayrıştırılmaz.
Koşulların tümü simüle edilmiş ışın izlemedir.

## Ek-1. Kalibrasyon duyarlılığı (hiçbir ağ/klasik değerlendirme çalışmadan, DUMAN denemesi ve yalnız tepe-gücü hesabı sırasında görüldü; aynı gün)

Hata arama (DUMAN, 1 parça) ve ardından yalnız tepe gücü hesaplayan bir yardımcı betik şunu gösterdi (DUMAN çıktısında koşul A için 50 sahnelik bir G ve D satırı görüldü: G 1,3, saldırısız D -1,8; yalnız hata-arama büyüklüğünde, sonuç sayılmaz, beklentilerimi bu yüzden değiştirmedim ama okunmuş olduğunu belirtirim):
**d1 sahnesinde hedeflerin yaklaşık %41'inin tepe gücü pratikte sıfır** (< -60 dB; veri3'te %10,5). Bu yüzden d1'in tepe SNR ortancası bir uçurumun kenarında:
kal_000 parçasında 0,4 dB, kal'ın tüm 20 parçasında (1529 hedef) **6,7 dB**; veri3'te 11,3 ve 11,6 dB. Yani kal_000'dan çıkan Δ = 10,87 dB, 20 parçalı Δ2 = 4,86 dB'den
yaklaşık 6 dB fazla; Δ ile yapılan koşul A'da d1 hedeflerinin gerçek ortancası ~17,6 dB, yani veri3'ün (11,6 dB) **üstünde** (fazla telafi). Koşul B ise veri3'ü 20 parçalı
ortancada ~0,7 dB'ye indirir; d1'in 20 parçalı ortancasından (6,7 dB) aşağıda (fazla düşürme).

Düzeltme (kural değişikliği DEĞİL, ek duyarlılık): istenen Δ = 10,87 dB koşulları **A ve B** olarak aynen çalıştırılır (ana, önceden yazılmış karar kuralı değişmez).
Buna ek olarak **A2 ve B2**: Δ2 = (veri3 ortancası) - (d1 ortancası), kal'ın 20 parçasının tümünde (11,557 - 6,693 = 4,863 dB; çalışmada yeniden hesaplanıp 0,05 dB içinde
doğrulanır), aynı kurulum. Karar kuralı (G_A, G_B, 5 ve 10 eşikleri) A2/B2 için de aynıdır, her çift ayrı sınıflanır. **Nihai hüküm:** iki çift (A,B) ve (A2,B2) aynı sınıfı
verirse o sınıf; vermezse "karışık (kalibrasyona duyarlı)". Sınıflar sırası: Çürüyor > Karışık > Koşullu destek > Destekleniyor; farklıysa yazılı olan hüküm "karışık/duyarlı"dır.

A2/B2 beklentim (sonuç görmeden): G_A2 yaklaşık 4-9 (hedefin gücü eşit, d1'de hâlâ %41 sıfır-güçlü hedef var, bu hedefler hiçbir eşikte görünmez ve G'yi
değiştirmez, yalnız tavanı düşürür); en olası sınıf "karışık". G_B2: veri3 ~0,7 dB ortanca, G_B2 < 5 (%60). A için (fazla telafi): G_A, G_A2'den küçük/eşit bekliyorum (daha
çok hedef eğrinin doygun kısmına çıkar); G_A < 5 %50. Bu iki ek beklenti de düşük güvenle.

Ek sınır: "ortanca eşleştirme" tek sayıyla dağılımı eşitlemeye çalışır; d1 ve veri3'ün tepe-gücü dağılımları şekil olarak farklı (d1: iki kümeli, yarıya yakını görünmez; veri3: tek
küme + ince kuyruk). Hiçbir ortanca seçimi bunu giderir; bu yüzden birden fazla Δ raporlanır.
