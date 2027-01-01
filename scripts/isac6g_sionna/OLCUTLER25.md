# Deney 25 — Yöntem başına tek, dağıtılabilir yapılandırma ve oracle / sabit eşik ayrımı (H2-2, H3-3)

**Tür: KEŞİFSEL YENİDEN ÇÖZÜMLEME (doğrulayıcı değil).** Veri: deney 24'ün ham sahne başı skorları (`cikti/d24/skor_*.pkl`); bu veri görüldü (SONUC24.md). Bu dosyadaki kurallar, bu çözümlemenin ilk sayısı hesaplanmadan önce yazıldı.
Hiçbir yeni sahne, ağ ya da dedektör çalıştırılmaz. Sonuçlar "önceden yazılmış karar ölçütü karşılandı" diye değil, hakemin istediği tablolar olarak sunulur.

## Hakem istekleri

- **H2-2:** "Eşit yanlış tespit eşikleri her test koşulunun etiketleriyle yeniden ayarlanıyor; bu bir oracle ayarıdır. Hangi manşet sayıların buna dayandığını belirtin ve sabit eşik sonuçlarını yanında verin."
- **H3-3:** "Tek yapılandırma hem FA kontrolü hem CNN üstünlüğü sağlamıyor. Bazı yerlerde her koşul için en iyi seçenek test verisiyle seçilmiş. Yöntem başına, tüm koşullarda tek, dağıtılabilir bir yapılandırma raporlayın."

## Tanımlar

- **Yöntem ailesi:** tek (tek_*), komşu (komsu_*), ikikat (ikikat_*) CFAR aileleri (her biri genel ya da satır-sütun beyazlatmayla), ayarlı uyarlanabilir dedektörler (ay_amf, ay_kelly, ay_ace, ay_mah; her biri zaten tek, donmuş ayarlı) ve ağ (`ag_genel`, 8 tohum).
- **Sabit, dağıtılabilir nokta:** eşik yalnız karıştırıcısız `kal` sahnelerinden, 0,01 yanlış tespit/harita ile belirlenir ve tüm koşullarda (7) aynen uygulanır. Koşul başına eşik ayarı yoktur.
- **Yöntem başına tek yapılandırma:** her CFAR ailesi için genel / satır-sütun beyazlatma arasından, **yalnız `kal` sahnelerindeki yakalamaya** (0,01 noktası, karıştırıcısız) göre bir tane seçilir. Seçim test sahnelerine ve karıştırıcılı koşullara bakılmadan yapılır. Ayarlı dedektörler ve ağ zaten tek yapılandırmadır (deney 22'de eğitim sahnelerinde seçildi / eğitim veri2'de).
- **Tek referans dedektör:** h6 ve h10 havuzları için, `kal` sahnelerindeki yakalaması (0,01) en yüksek olan dedektör; bütün koşullarda aynı referans kullanılır. (Deney 24'te referans her koşul için test yakalamasına göre seçilmişti; bu, H3-3'ün eleştirdiği türdendi.)

## Üretilecek tablolar

1. **Tablo A — hepsi sabit eşikte:** 10 dedektör + ağ × 7 koşul: sabit eşikte yakalama % ve yanlış tespit/harita (tam hat %95 aralığı: kal, test sahneleri ve ağ tohumları yeniden örneklenir; B = 1000, tohum 25025).
2. **Tablo B — tek referansla fark:** D_sabit = ağ − tek referans (h6 ve h10 için ayrı), 7 koşul, tam hat %95 aralığı ve yüzdelik-1,25 alt sınırı; ağın yanlış tespiti ve referansın yanlış tespiti yanında. D ≥ 5 ve alt sınır > 0 ve ağın yanlış tespiti ≤ 0,02/harita "sağlandı" olarak işaretlenir (betimleyici; deney 24 E2 ile aynı kural). Ağın ya da referansın yanlış tespiti > 0,02/harita olan hücre **"geçersiz"** işaretlenir ve sayıma katılmaz.
3. **Tablo C — oracle ile sabit yan yana:** deney 24'ün E1 (oracle, koşul başına en iyi referans) ve E2 (sabit eşik, koşul başına en iyi referans) sonuçları ile Tablo B (sabit eşik, tek referans) D değerleri. Amaç: manşet sayılarının hangi eşik türüne ve hangi referans seçimine dayandığını görmek.
4. **Tablo D — eşik türü haritası:** her deneyin (1–24) manşet sayısının eşit yanlış tespit (oracle) mi sabit eşik mi olduğu; bu, mevcut SONUC/OLCUTLER dosyalarından okunarak elle yazılır (ayrı dosya: `ESIK_TURU_TABLOSU.md`).

## Sınırlılıklar (önceden)

- Yeniden çözümleme, deney 24 verisine dayanır (veri24); deney 22'nin ham skorları kaydedilmediği için oraya uygulanmaz.
- Tek referans ve aile içi seçim `kal` sahnelerindeki örnek içi yakalamaya göre yapılır (eşik ve seçim aynı sahnelerden); bu, tüm adaylar için aynı küçük iyimserliktir ve sıralamayı bozmaz ama mutlak yakalama değerlerini hafifçe şişirebilir. Aralıklar referans seçiminin belirsizliğini içermez.
- `kal` karıştırıcısız olduğundan seçilen tek yapılandırma karıştırıcı altında kötü olabilir; bu, dağıtılabilir ayarın doğal sonucudur ve öyle raporlanır.
- Ağın `ag_satir_sutun` varyantı deney 24'te değerlendirilmedi; "satır-sütun beyazlatma ağın üstünlüğünü kaldırıyor" gözlemi bu çözümlemede yalnız klasik dedektörler için incelenebilir, ağ için değil.
