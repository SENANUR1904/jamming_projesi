# Deney 27 — Tam hat bootstrap'ı (eşik + ağ tohumu + sahne + referans seçimi) ve çoklu karşılaştırma düzeltmesi (H1-6, H2-4, H3-5)

**Durum: ÖLÇÜTLER YAZILDI, ANALİZ HENÜZ ÇALIŞTIRILMADI.** Bu dosya analiz sayıları görülmeden yazıldı ve GitHub'a gönderilecek (sunucu zamanı üçüncü taraf damgasıdır). Sonradan yapılan her değişiklik "SONRADAN" başlığı altında tarih ve nedenle eklenir.
**Tür:** keşifsel yeniden çözümleme (deney 22 ve 24 verisi daha önce görüldü; yeni sahne/ağ/dedektör yok). Karar kuralları çözümlemeden önce yazıldığı için kurallara bağlıdır, ama "doğrulayıcı" değildir. Hiçbir ağ/ayar/eşik yeniden seçilmez.

## 1. Hakem cümleleri

- **H1-6 / H2-4 (istatistiksel dayanak):** *"0,01 yanlış tespit/harita noktasında istatistiksel dayanak zayıf (1000 haritada ~10 yanlış tepe, 3 tohum; aralıklar eşik ve başlangıç belirsizliğini dışarıda bırakıyor). Eşik ve tohum değişkenliğini aralıklara katın ya da tam hat üzerinde bootstrap kullanın."*
- **H3-5:** *"Daha çok harita kullanın, sahneye göre yeniden örnekleyin, tüm belirsizlik kaynaklarını katın ve çoklu karşılaştırmayı ele alın."*

## 2. Zaten yapılmış olan ve bu deneyin eklediği

Deney 24'ün E2 ucu (sabit eşik) zaten kal sahneleri + test sahneleri + ağ tohumlarını birlikte yeniden örneklemişti; E1 ucu (oracle) yalnız test sahnelerini. 8 tohum, 1000 + 1000 sahne (veri24). Eksik olanlar ve bu deneyde yapılacaklar:

1. **Her iki uçta da** (oracle E1 ve sabit eşik E2) tek bir bootstrap çekiminde kal sahneleri, test sahneleri, ağ tohumları **ve referans dedektörün seçimi** birlikte değişir. Önceki çözümlemelerde referans, nokta tahminine göre seçilip aralıkta sabit tutuluyordu (ağ lehine hafif yanlılık, OLCUTLER24 §4'te yazıldı); burada her çekimde yeniden seçilir.
2. **Çoklu karşılaştırma:** dört ana koşuldan oluşan aile için Bonferroni: alt sınır = D'nin bootstrap dağılımının **yüzdelik 0,625'i** (tek yanlı, aile düzeyi %2,5). (OLCUTLER24'teki yüzdelik 1,25, iki uç noktalı ailenin düzeltmesiydi; koşulların çokluğunu kapsamıyordu.)
3. **Deney 22 (veri3) verisi de aynı çözümlemeye sokulur** (`skor22.py`: deney 22'nin önbellekteki sahne başı dedektör skorları + donmuş 8 ağın çıkarımı). Böylece iki bağımsız sahne kümesi (veri3, veri24) aynı yöntemle raporlanır.
4. **Tohum başına D** (betimleyici) ve **yanlış tespit kalibrasyonu** için tam Poisson %95 aralıkları.
5. Bootstrap ortalaması − nokta tahmini ("sapma") raporlanır: referans seçiminin iyimserliğinin büyüklüğü.

**Yine kapsam dışı (sınırlılık):** ayarlı uyarlanabilir dedektörlerin ayar belirsizliği (ayarlar eğitim sahnelerinde yapıldı, donmuş; yeniden ayarlama bootstrap'a girmez), ağın eğitim verisi belirsizliği (yalnız 8 tohum; tohum yeniden örneklemesi var, veri yeniden örneklemesi yok), ortam belirsizliği (tek cadde sahnesi).

## 3. Veri ve yöntem

- **Girdi:** `cikti/d24/skor_*.pkl` (deney 24, veri24, 1000 kal + 1000 test/koşul), `cikti/d22/skor_*.pkl` (`skor22.py` ile; deney 22, veri3, 1000 kal + 1000 test/koşul). Koşullar: 7 (4 ana + darbeli, menzil şeridi, Doppler şeridi). Havuzlar: h10 (6 klasik + 4 ayarlı), h6.
- **Bootstrap (B = 2000, tohum 27027):** her çekimde `kal` sahneleri (n=1000), her koşulun test sahneleri (n=1000, koşullar arası bağımsız) ve ağ tohumları (8'den yerine koymayla 8) yeniden çekilir; çekim içinde: (E1) eşik = yeniden örneklenmiş test sahnelerinde 0,01 yanlış tespit/harita veren etiketli eşik, (E2) eşik = yeniden örneklenmiş kal sahnelerinde 0,01/harita; referans = her çekimde aynı kuralla yeniden seçilir (E1: pd en yüksek; E2: kal eşiğinde yanlış tespiti ≤ 0,02/harita olanlar arasında pd en yüksek, yoksa tüm havuz).
- **Nokta tahmini** (çekimsiz) deney 24/22'nin karar dosyalarındaki E1 değerleriyle **aynı olmalıdır**; kod bunu çalışırken `temel.json` ile karşılaştırıp basar (E1 için; ayrıca hata arama koşusunda E2 de karar24 ile kontrol edildi, fark 1e-14).
- **Yüzdelikler:** %95 aralık (2,5–97,5), yüzdelik 1,25, **yüzdelik 0,625 (birincil alt sınır)**.

## 4. Karar kuralı (ön kayıtlı)

Bir koşul **"sağlandı"** ⇔ D ≥ 5 puan **ve** D'nin yüzdelik-0,625 alt sınırı > 0; E2'de ek olarak ağın ve referansın test sahnelerinde sabit eşikle yanlış tespiti ≤ 0,02/harita.
`S4` = dört ana koşuldan (test, genis_bant, kismi_bant, ton) sağlanan sayı; `S7` = yedi koşuldan.
Her hücre (veri kümesi × havuz × uç nokta) için S4 raporlanır. Yorum kuralları:
- **"h10'a karşı üstünlük tam hat + düzeltmeyle doğrulandı"** ⇔ S4 ≥ 3 dört hücrede de (veri3 ve veri24; E1 ve E2). Aksi halde "doğrulanmadı" ve hücre hücre S4 yazılır.
- **"h6'ya karşı (klasik havuz) üstünlük dayanıklı"** ⇔ aynı kural h6 için.
- Sonuç ne olursa olsun tam tablo (2 veri kümesi × 2 havuz × 2 uç nokta × 7 koşul) raporlanır; seçici alt küme yoktur.

**Beklentiler (veriyi bu analizle görmeden, 1 Ocak 2027; deney 22/24 sonuçlarını biliyorum, kör değil):**
| Beklenti | Olasılık |
|---|---|
| h10'da dört hücrenin dördünde S4 = 0 | %85 |
| h6'da E1'de iki veri kümesinde de S4 = 4/4 | %75 |
| h6'da E2'de iki veri kümesinde de S4 = 4/4 | %60 |
| h10 hücrelerinde ortalama sapma (bootstrap − nokta) negatif | %80 |
| Karıştırıcısız testte ağın kal eşiğiyle ortalama yanlış tespiti ≤ 0,02/harita (iki veri kümesinde) | %80 |

## 5. Yasaklar ve sapma kuralı

- Bu dosya push edildikten sonra kurallar, yüzdelik, B, tohum ve koşul kümesi değiştirilmez. Kod hatası çıkarsa yalnız koda dokunulur ve "SONRADAN" başlığında not edilir.
- Sonuç ne olursa olsun tam tablo raporlanır. Bu analiz, deney 22/24'ün önceden kayıtlı kararlarını (başarısız) değiştirmez; yalnız aralıkları genişletir/sıkılaştırır.

## 6. Sınırlılıklar (önceden)

- Aralıklar ayar ve eğitim verisi belirsizliğini içermez (§2). Yalnız tek sahne tipi, tek bant, 16 anten.
- Her çekimde referansın yeniden seçilmesi, referans seçimini test sahnelerinin kendisinde yapar (deney 3–24'ün protokolüyle aynı); bağımsız bir seçim kümesi kullanılmaz. Bu, referans lehine hafif bir yanlılık bırakabilir (ağın D'sini küçültür); yön belirtilmiştir.
- Bonferroni muhafazakârdır (koşullar ilişkili).
- İki veri kümesi aynı 8 ağı ve aynı dedektör ayarlarını kullanır; "iki bağımsız doğrulama" sayılmamalı, yalnız sahne bağımsızdır.

## 7. Kod özetleri (yayım anındaki sürüm; SHA-256 ilk 16 hane)

| Dosya | SHA-256 |
|---|---|
| `skor22.py` | e0fc0ba5b90233bf |
| `karar27.py` | 6bcfd3315631b007 |

Hata arama: `karar27.py d24_duman` (eski veri3'ten küçük altküme, B = 20) hatasız bitti; çıktıdaki sayılara bakılmadı, yalnız nokta tahminlerinin karar24/temel.json ile birebir aynı olduğu (fark ≤ 1e-14) kontrol edildi. `skor22.py` henüz çalıştırılmadı (dönüştürme adımı; D sayıları içermez).
Tahmini süre: skor22 ≈ 10–20 dk, karar27 her veri kümesi için birkaç on dakika.

## SONRADAN (1 Ocak 2027, koşu sonrası notlar)

- Koşu 21:41'de başladı (commit a594276 push'u 21:40:59'da, koşu ondan sonra); skor22 ≈ 9,5 dk, karar27 (her veri kümesi) ≈ 1 dk. Kod ve ölçütlere koşu sonrası dokunulmadı.
- Sonuç ve beklenti karşılaştırması `SONUC27.md`'de. İki beklenti tutmadı (h10'da tüm hücrelerde S4 = 0; E2'de negatif sapma).
