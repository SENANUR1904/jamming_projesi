# Deney 28 — Hayalet / yan kulak / karıştırıcı ayrımı (H1-5, H2-10, H3-6, H4-2)

**Durum: ÖLÇÜTLER YAZILDI, ANALİZ VE KOŞU HENÜZ ÇALIŞTIRILMADI.** Bu dosya sonuçlar görülmeden yazıldı ve GitHub'a gönderilecek (sunucu zamanı üçüncü taraf damgasıdır). Sonradan yapılan her değişiklik "SONRADAN" başlığı altında tarih ve nedenle eklenir.
**Tür:** mekanizma (tanısal) deney; yeni üstünlük iddiası sınanmaz. Ağ/ayar/eşik yeniden seçilmez. Parça G mevcut skorların yeniden çözümlemesidir (veri24 ve veri3 daha önce görüldü); parça F veri24 sahnelerinin aynı tohumlarla yeniden skorlanmasıdır (deney 24 ile aynı gürültü çekimi), yanlış tepelerin konumu ve sınıfı kaydedilir.

## 1. Hakem cümleleri

- **H1-5 / H3-6:** *"Bina kaynaklı hayalet yankılar yanlış tespit olarak etiketleniyor; CNN sahneye özgü hayalet bastırmayı öğrenmiş olabilir ve bu yalnız sokakta görülen kazancı açıklayabilir; hayalet-sayısı analizi ya da hayaletsiz etiketlerle bir ablasyon ekleyin."*
- **H2-10 / H4-2:** *"Yarar karıştırıcıyla ilgili olmayabilir: CNN karıştırıcısızda da önde ve yayılım derinliği 1'e indirilince üstünlüğü kayboluyor; bu, çok yollu hayaletleri daha iyi ele aldığını düşündürür. Hayaletleri, yan kulakları ve karıştırıcıyı ayıran bir sınama gerekir; yoksa başlık ve iddialar yeniden çerçevelenmeli."*

## 2. Önceki çalışmalar (yeniden yapılmaz)

- Deney 8 (derinlik 1 ve 3) ve deney 10 (hayalet yankı / hedef gücü ayrıştırması): sokakta klasik dedektörün eşik sıkılaştırınca kaybı (G) derinlik 1'de ≈ 0; hedef tepe SNR'ı eşitlense de G sıfırlanmıyor (SONUC10: "SNR tek başına G'yi sıfırlıyor" çürüdü). Bu, hayaletli (çok yollu) sahnenin gerekli olduğunu, ama ağın hayaletleri bastırdığını göstermez (ağın D'si derinlik 1'de ayrıca ölçülmedi).
- Deney 16: başka ortamlar; ağın D'si açık alanda ≤ 0 (SONUC16).
- Deney 24: `test` (karıştırıcısız) koşulunda ağ ayarlı AMF'nin +6,4 puan önünde; karıştırıcılı koşullarda +4,2…+6,5; yani üstünlük karıştırıcıya özgü görünmüyor (ayrıca raporlanacak).

## 3. Ölçüler ve tanımlar

**Hayalet ölçüsü (gürültüsüz kanal H'den, dedektör sonucu olmadan):** her sahnede karıştırıcısız, gürültüsüz menzil-Doppler haritası aynı pipeline ile (ortalama çıkarma, pencere, FFT) oluşturulur; hücre SNR'ı = 16 anten gücü toplamı / (16 · σ²_nominal) (dB). **Hedef dışı deterministik yankı hücresi** = hedeflerin ±2 hücre (menzil ve Doppler, sarmalı) korumasının dışında SNR ≥ 0 dB olan hücre. Bu hücreler çok yollu yankıları (hayalet) ve hedef dışı diğer deterministik yansımaları içerir; bu dosyada kısaca "hayalet" denir (ayrıştırılmaz; sınırlılık).
*Yapılabilirlik denetimi (açık beyan):* kod yazılırken ilk 150 veri24 test sahnesinde yalnız bu ölçünün dağılımına bakıldı (dedektör/ağ sonucuna bakılmadı): sahnelerin ~%27'sinde en az bir hücre ≥ 0 dB, ~%15'inde ≥ 6 dB. Katmanlama bu dağılıma göre kuruldu.

### Parça G — sahne düzeyinde hayalet katmanlaması (mevcut skorlar)

- Veri: deney 24 (veri24) ve deney 22 (veri3) test sahneleri; dört ana koşul; havuz h10 ve h6. Katman: **hayalet var** (≥ 1 hücre SNR ≥ 0 dB) ve **yok**.
- Her koşulda ve havuzda, referans nokta tahminine göre en iyi dedektör; her dedektörün eşiği **tüm** sahnelerde 0,01 yanlış tespit/harita veren oracle eşik (eşit yanlış tespit); yakalama ve yanlış tespit/harita katmana göre hesaplanır. D_katman = ağ (8 tohum ortalaması) − referans. B = 2000 sahne yeniden örnekleme (her çekimde eşikler yeniden; referans ve tohumlar sabit), tohum 28028.
- **Birincil karar:** `test` koşulu, h10, iki veri kümesi. **"Hayalet varlığı ağ üstünlüğünü açıklıyor"** ⇔ iki veri kümesinde de D_var − D_yok ≥ 5 puan **ve** yüzdelik-1,25 alt sınırı > 0. **"Reddedildi"** ⇔ iki veri kümesinde de farkın %95 üst sınırı < 5. Aksi halde "belirsiz/karışık".
- Betimleyici: hedef tepe SNR ortancası katmana göre (karıştırıcı etkeni: hayaletli sahnelerde hedef daha güçlü/zayıf mı); diğer koşullar ve h6.

### Parça F — yanlış tepe bileşimi ve hayalet-dışı etiketlerle D (yeni skorlama)

- Veri: veri24, deney 24 ile **aynı** sahneler ve gürültü çekimi (`TOHUM_RT = 24`); koşullar `test` ve `genis_bant`; 8 donmuş ağ, 10 dedektör (donmuş ayarlar). Tepe tanımı deney 3'ten (3×3 yerel maksimum; hedef = ±2 hücre) **aynı**; her yanlış tepeye sınıf eklenir:
  - **hedef yakını (sınıf 1):** en yakın hedefe Chebyshev uzaklığı 3–6 hücre (yan kulak / sızıntı bölgesi);
  - **hayalet (sınıf 2):** hedefe uzaklığı > 6 ve tepenin ±1 hücrelik komşuluğunda gürültüsüz yankı SNR ≥ 0 dB;
  - **diğer (sınıf 0):** geri kalan (gürültü, girişim, karıştırıcı kalıntısı).
- **Yeniden üretim denetimi:** deney 24'ün `skor_test.pkl` / `skor_genis_bant.pkl` dosyalarındaki ilk 200 yanlış tepe skoru birebir aynı çıkmalıdır; farklıysa raporlanır ve F sonucu yorumlanırken belirtilir.
- **Bileşim:** her yöntemin kendi oracle eşiğinde (0,01/harita) eşik üstü yanlış tepelerin sınıf payı (ağ için 8 tohum toplamı).
- **Üç etiketleme altında D:** `tüm` (her yanlış tepe sayılır; deney 24 ile aynı), `hayalet_yok` (sınıf 2 yanlış tepeler sayılmaz), `hayalet_ve_yakin_yok` (sınıf 1 ve 2 sayılmaz). Her etiketlemede eşikler o etiketlemeyle 0,01/harita verecek biçimde yeniden seçilir; referans her çekimde yeniden seçilir; B = 2000, sahne yeniden örnekleme, tohum 28029. Δ = D(tüm) − D(etiketleme), eşli (aynı çekim).
- **Birincil karar (`test`, h10):** **"Hayalet yanlış tepelerinin bastırılması ağ üstünlüğünü açıklıyor"** ⇔ Δ(hayalet_yok) ≥ 4 puan **ve** %95 alt sınırı > 0. **"Reddedildi"** ⇔ Δ'nın %95 üst sınırı < 4. Aksi halde "belirsiz".
- İkincil (karar vermez): `genis_bant`, h6, `hayalet_ve_yakin_yok`, `genis_bant` ile `test` bileşim karşılaştırması (karıştırıcı kalıntısının "diğer" payındaki izi).

## 4. Birleşik yorum kuralı (ön kayıtlı)

| G (birincil) | F (birincil) | Yorum |
|---|---|---|
| açıklıyor | açıklıyor | "Ağın karıştırıcısız üstünlüğü büyük ölçüde hayalet bastırmadan geliyor; makale iddiası 'çok yollu ortamda hayalet kaynaklı yanlış tepeleri bastırma' biçiminde yeniden çerçevelenmeli." |
| reddedildi | reddedildi | "Hayalet bastırma üstünlüğü açıklamıyor; üstünlüğün kaynağı ölçülen bu ayrımla belirlenemedi." |
| diğer bileşimler | | "Sonuç karışık; iki parçanın ayrı sonuçları ayrı yazılır, birleşik iddia kurulmaz." |

## 5. Önceden yazılmış beklentiler (F ve G sayılarını görmeden, 1 Ocak 2027; kör değil, SONUC8/10/24'ü biliyorum)

| Beklenti | Olasılık |
|---|---|
| Yeniden üretim denetimi: ilk 200 yanlış tepe skoru birebir aynı (tüm yöntemler, ≥ %99 sahne) | %85 |
| `test`'te AMF'nin oracle eşiğinde eşik üstü yanlış tepelerin ≥ %30'u "hayalet" sınıfı | %50 |
| `test`'te ağın hayalet payı AMF'ninkinden düşük | %60 |
| F birincil: açıklıyor %40 · reddedildi %30 · belirsiz %30 | |
| G birincil: açıklıyor %25 · reddedildi %30 · belirsiz/karışık %45 | |
| Hayalet katmanında (var) hedef tepe SNR ortancası yok katmanından farklı (≥ 3 dB) | %40 |

## 6. Yasaklar ve sapma kuralı

- Bu dosya push edildikten sonra katman tanımı, sınıf tanımı, eşikler (0 dB, ±2, 6, ±1), B, tohumlar ve koşul kümesi değiştirilmez. Kod hatası çıkarsa yalnız koda dokunulur ve "SONRADAN"da not edilir.
- Sonuç ne olursa olsun tam tablo raporlanır.

## 7. Sınırlılıklar (önceden)

- "Hayalet" burada "hedef dışı ≥ 0 dB deterministik yankı" demektir; çok yollu hayaletler ile diğer hedef dışı yansımalar ayrıştırılamaz; 0 dB'nin altındaki zayıf hayaletler (sahnelerin çoğunda hedef dışı tüm yankılar gürültünün altındadır) yakalanmaz. Bu ölçü, hayaletin etkisini **alt sınır** düzeyinde yakalar.
- Hayalet-dışı etiketleme karşı-olgusal bir yeniden etiketlemedir; hayaletsiz simülasyon değildir (o, derinlik 1 olarak deney 8/10'da var). Ağ hayaletleri "yanlış" diye etiketlenmiş eğitim haritalarından öğrenmiş olabilir; eğitim etiketleri bu deneyde değiştirilmez (ağ yeniden eğitilmez).
- Tek sahne tipi (cadde), tek bant, 16 anten. Parça F yalnız veri24 (1000 sahne): 0,01/harita noktasında ~10 olay; bileşim yüzdeleri gürültülüdür (ayrıca ham sayılar verilir). Parça G'de hayalet katmanı ~%25 sahne; katman içi yakalama güven aralıkları geniş olabilir.
- Katmanlama sahne düzeyindedir; aynı sahnedeki hedefin hayaletten etkilenip etkilenmediği hedef düzeyinde ayrılmaz.

## 8. Kod özetleri (yayım anındaki sürüm; SHA-256 ilk 16 hane)

| Dosya | SHA-256 |
|---|---|
| `deney28.py` | 26d77d084a5d2616 |
| `ozellik28.py` | 424711865af20ee7 |
| `karar28.py` | a709e8cad68e1fcf |

Hata arama: `DUMAN=1 deney28.py` (eski veri3, 1 parça, `test`, 3 ağ) hatasız bitti (131 sn); `karar28.py duman` (parça F) hatasız çalıştı; `ozellik28.py duman` hatasız çalıştı; parça G yolu, eski veri3'ün 50 sahnesiyle (B = 3) çökmeden çalıştı. Bu koşuların hiçbirinde sayılara bakılmadı. Gerçek veri24/veri3 üzerinde hayalet özellikleri (`ozellik28.py`), F skorlaması ve G çözümlemesi henüz çalıştırılmadı.
Tahmini süre: `ozellik28.py` birkaç dk; `deney28.py` ≈ 1–1,5 sa (2 koşul × 1000 sahne, 10 dedektör + 8 ağ, 3 işçi); `karar28.py` birkaç on dk.

## SONRADAN (2 Ocak 2027, koşu sonrası notlar)

- Koşu 23:48'de başladı (commit dd87c46 push'u 23:48:11'de, koşu ondan sonra). `ozellik28.py` ≈ 1 dk, `deney28.py` 3294 sn, `karar28.py` birkaç dk. Kod ve ölçütlere koşu sonrası dokunulmadı.
- Sonuç ve beklenti karşılaştırması `SONUC28.md`'de. G birincil "reddedildi", F birincil "açıklıyor"; birleşik kural gereği birleşik iddia kurulmadı. Yorum bölümü ön kayıtlı değildir.
