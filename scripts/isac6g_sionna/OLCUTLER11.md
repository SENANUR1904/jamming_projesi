# Uyarlanabilir dedektörlerin adil ayarı (çalıştırılmadan önce yazıldı, 8 Aralık 2026)

**Neden.** SONUC8'de yalnız pencere boyutu ayarlanmıştı; üç uyarlanabilir dedektör (AMF, Kelly, ACE) en iyi eski klasikten çok zayıftı
(eşik sahnelerinde 0,01: AMF %28,6, Kelly %9,7, ACE %5,2; en iyi eski klasik %57,4). Olası hakem itirazı: "klasik taraf yeterince güçlü
değil / uyarlanabilir taraf eksik ayarlı." Bu deney, uyarlanabilir tarafa makul bir ayar uzayı ve klasik dedektörlerin kullandığı ön
işlemleri vererek itirazı kapatmayı ya da ayarlı sürümün de ağın gerisinde/önünde kaldığını göstermeyi amaçlar.
Kod: `adaptif2.py` (adaptif.py'den türetildi, ona dokunulmadı; kovaryans/özdeğer ayrışımından yük, dedektör, toplama ve son işlem
kombinasyonları ucuza türetilir; adaptif.py ile aynı ayarda sayılar örtüştü: korelasyon 1,0000, en büyük bağıl fark 3e-6).

## Ayar uzayı

Dört dedektör ailesi, **her biri ayrı ayarlanır** (ayar sonrası 6 klasik + 4 ayarlı uyarlanabilir = 10'lu havuz):
AMF, Kelly GLRT, ACE (açı taramalı) ve "mah" = yönlendirme vektörü kullanmayan uyarlanabilir Mahalanobis (x^H R^-1 x, yerel R). "mah"
eklenmesinin sebebi: hedef yankısı çok yollu olduğundan tek düzlem dalga varsayımı (açı taraması) zayıf kalabilir; bu, uyarlanabilir
tarafa yönlendirme-bağımsız bir seçenek verir. Klasik taraf da zaten anten toplamlı (yönlendirmesiz) enerji kullanır.

| Parametre | Değerler | Not |
|---|---|---|
| ön işlem `on` | ham, genel (genel beyazlatma), satir_sutun (menzil satırı + Doppler sütunu beyazlatma) | Klasik dedektörlerin ön işlemleriyle aynı (genel, satir_sutun). Dönüşüm yönlendirme vektörlerine de uygulanır. |
| pencere/koruma | (9,5), (13,5), (17,9) | Koruma penceresi, merkez hücreyi ve halkayı kovaryans kestiriminden dışlar (SONUC8'dekiyle aynı üç seçenek). |
| köşegen yükleme | 1e-3, 1e-2, 1e-1, 1 (iz(R)/A ile çarpılır) | 1 = neredeyse yalnız yükleme (yarı-uyarlanabilir). |
| açı toplama `topla` | max, ort (ortalama) | Yalnız AMF/Kelly/ACE için. |
| son işlem `son` | yok, k3 (3x3 ağırlıklı komşu toplamı; klasik "komsu" ile aynı çekirdek), k3c (k3 + CA-CFAR 15/7) | Hücreler arası enerji sızıntısı için; klasik dedektörlere verilenle aynı. |
| açı ızgarası `aci` | 16, 32, 64 (sin theta nokta sayısı) | İkinci aşamada taranır. |

## Ayar verisi ve yöntem (yalnız eğitim sahneleri)

Veri: veri2 cadde, `egitim` parçaları (ağların eğitim kümesinden; değerlendirme/kal/test sahneleri ve veri3 hiç kullanılmaz). Dört ana koşul
(saldırısız, geniş bant, kısmi bant, ton), karıştırıcı kanalları veri2 `jammer` dosyalarından, gürültü/dalga biçimi tohumu 21 (SONUC8 ayarıyla aynı).

- **Aşama 1:** `egitim_000-001` (koşul başına 100 sahne). Tüm ızgara, `aci = 32`: 3 ön işlem x 3 pencere x 4 yükleme x
  (AMF/Kelly/ACE x {max, ort} + mah) x 3 son işlem = 756 ayar. Her ailede puana göre en iyi **2** ayar ikinci aşamaya geçer.
- **Aşama 2:** **taze** eğitim sahneleri `egitim_004-007` (koşul başına 200 sahne; aşama 1'de görülmedi, seçim yanlılığını azaltır).
  Geçen 2 ayar x açı ızgarası {32, 16, 64} (mah için yalnız 2 ayar). Aile başına puana göre en iyi tek ayar **dondurulur**.
  Aynı sahnelerde (bağlam için) 6 klasik dedektör ve SONUC8'deki ayar (ham, 9/5, yükleme 1e-2, 32, max, son işlem yok) da ölçülür.

**Seçim ölçütü (önceden):** puan = dört ana koşulda, her koşulun **kendi sahnelerinden** ayarlanan eşikle, harita başına **0,03** yanlış tespitte
hedef yakalamanın (%) aritmetik ortalaması (ayar8.py ile aynı mantık: eşik, o koşulun yanlış tepelerinin ilgili sıradaki en büyüğü;
"yanlış tepe" hedefe 2 hücreden uzak yerel tepelerdir). En yüksek puanlı seçilir; eşitlikte (<=0,5 puan) listedeki ilk (daha az maliyetli).
Seçim sonrası **hiçbir şey değiştirilmez**; seçilen ayarlar `cikti/d11/ayar_secilen.json`'a yazılır, değerlendirme (deney11.py) bunu okur.

## Değerlendirme (donmuş ayarla)

SONUC8 temel düzeniyle aynı: veri3 cadde f28, 16 anten, cadde gürültüsü, aynı 8 tohumlu ağ (`ag_genel`, yeniden eğitim yok), eşik sahneleri
1000 ("kal"), test 1000; koşullar: saldırısız, geniş bant, kısmi bant, ton. Havuzlar: h6 (6 klasik; SONUC3/8'i yeniden üretir) ve h10 (6 klasik +
4 ayarlı uyarlanabilir). D = 8 tohum ortalama ağ yakalaması - havuzdaki en iyi dedektör (eşik sahnelerindeki 0,01 eşiğiyle, 1000 örnek
yeniden örnekleme %95 aralığı); S = ana 4 koşulun en az 3'ünde D >= 5 ve alt sınır > 0; G = havuzdaki en iyi dedektörün eşik sahnelerinde
0,1 ve 0,01 noktaları arasındaki yakalama düşüşü. (Betimleyici üç koşul - darbeli, menzil şeridi, Doppler şeridi - bu deneyde çalıştırılmaz,
zaman; SONUC8'de h6 için zaten var.)

**Karar kuralı (SONUC8 Karar B ile aynı):** h10'da S >= 3 -> "üstünlük ayarlı uyarlanabilir klasik karşısında da korunuyor" (itiraz,
bu ayar uzayı için kapanır); 1-2 -> "kısmen"; 0 -> "ortadan kalkıyor". Ek olarak: ayarlı uyarlanabilir dedektör bir koşulda havuzdaki en iyiyse
bu açıkça yazılır (ayarın işe yaradığı anlamına gelir).

## Beklentim (yazılırken, düşük-orta güvenle)

- Ayar, SONUC8'deki uyarlanabilir sayıları belirgin yükseltir; en çok yarar yönlendirmesiz "mah" ve satir_sutun/genel ön işlemde + son işlem k3/k3c'de
  görülür (açı taramalı AMF/Kelly/ACE, tek düzlem dalga varsayımıyla zayıf kalır). Eşik sahnelerinde en iyi ayarlı uyarlanabilir %40-55 aralığında,
  yani en iyi eski klasiğin (%57,4) hafif gerisinde ya da eşit; en iyi eski klasiği **aşmasını beklemiyorum** (~%25 olasılık).
- Karar B: "korunuyor" (S 3/4 ya da 4/4; ~%70 güven). 6'lı ve 10'lu havuzda S'nin değişmemesi olası; D'nin 1-5 puan küçülmesi mümkün.
- G: h10'da, ayarlı bir dedektör eski klasikten daha az düşüyorsa küçülebilir; ana beklenti h6'daki 14,8 civarı kalmasıdır.
- Beklenti tutmazsa (ayarlı dedektör en iyi klasiği geçerse, D < 5 çıkarsa) bu açıkça yazılır.

## Sınırlar (önceden)

Ayar yalnız cadde sahnesi eğitim sahnelerinden (aşama 1: 100, aşama 2: 200 sahne/koşul; her koşulda yüzlerce hedef, yakalama oranının standart hatası ~3 puan) yapılır;
ayar uzayı tam çarpım değil, iki aşamalı (aşama 1'de açı ızgarası 32'ye sabit, ikinci aşamada yalnız ilk ikiyle taranır). Uyarlanabilir dedektörler
için daha geniş uzay (kovaryans kestiriminde güçlü hücre atma, çok darbeli özel yapılar, diyagonal olmayan yükleme biçimleri) denenmez; klasik dedektörler
SONUC1-3'teki ayarlarıyla kalır (bu deneyde yeniden ayarlanmaz). Tek cadde sahnesi, tek frekans (28 GHz), 16 anten.
