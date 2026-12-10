# Klasik CFAR ayarı, seçim ölçütü değerlendirme noktasıyla aynı (0,01) + hesap maliyeti (çalıştırılmadan önce yazıldı, 9 Aralık 2026)

## Neden

Deney 14'te (OLCUTLER14.md) klasik CFAR ailelerini (CA/GO/SO/OS) yalnız eğitim sahnelerinde ayarladım, ama **seçim ölçütü harita başına 0,03 yanlış tespitteki
yakalamaydı; değerlendirme ve karar ölçütü ise 0,01'de.** Sonuç: ayarlı klasikler eşik sahnelerinde 0,01'de yalnız %32-43 yakaladı (ay_ca 40,2; ay_go 42,6; ay_so 32,2; ay_os 37,1),
eski en iyi klasik (komsu_satir_sutun) %57,4, ayarlı AMF %64,0. Hakem itirazı: "ayar bir işletim noktasında (0,03), değerlendirme başka noktada (0,01) yapıldı; klasikler
yanlış noktada ayarlandı, bu yüzden zayıf kaldı." Bu deney itirazı kapatmak için süreci **seçim ölçütü = değerlendirme noktası (0,01)** yaparak tekrarlar.
d14 dosyalarına dokunulmaz (yeni dosyalar: `ayar15.py`, `deney15.py`, `maliyet15.py`; çıktı `cikti/d15/`).

Not (dürüstlük): uyarlanabilir dedektörler (AMF vb.) d11'de de 0,03'te seçilmişti (`ayar11.py` FA=0,03). Bu deney onları **yeniden ayarlamaz** (görev klasiklerle sınırlı; ayar11 aşama 2 yeniden
çalıştırılırsa ~1,7 saat). Yalnız d11'in kayıtlı aşama-2 sonuçlarından, seçilen ayarın 0,01 puanında da en iyi aday olup olmadığına bakılır (yeni hesap yok); sonuç SONUC15'te "sınır" olarak yazılır.

## Yöntem (ayar14 ile aynı düzen; fark: ölçüt 0,01 ve sahne sayıları)

Ayar uzayı, ön işlem, pencere, komşu, tip, 120 ayar, veri (veri2 `egitim`, veri2 `jammer`, tohum 21, dört ana koşul) **ayar14 ile aynıdır.** Seçim ölçütü:
dört ana koşulda, her koşulun kendi sahnelerinden ayarlanan eşikle, harita başına **0,01** yanlış tespitte hedef yakalamanın (%) aritmetik ortalaması; seçimden sonra hiçbir şey değiştirilmez.
d14 aşama-1 ara sonuçları (egitim_000-001, 120 ayar; ayar tohumundan bağımsız, aynı sahneler/ayarlar) FA'dan bağımsız olduğundan `cikti/d14/ayar_tmp`ten kopyalanıp yeniden kullanılır; ranking 0,01'de yeniden yapılır.

**Beklenen sorun ve önlem.** 0,01 noktasında eşik, 100 sahnede "2. en büyük yanlış tepe"dir: tek ayar puanı çok gürültülü (standart hata ~4-5 puan) ve aşama 1'de 3 finalist iyi ayarı kaçırabilir. Bu yüzden
(gerekçeli, ön-kayıtlı) iki değişiklik **birincil** protokolde yapılır:

- **Aşama 1: egitim_000-003** (koşul başına 200 sahne; 000-001 d14'ten kopya, 002-003 yeni hesap), aile başına en iyi **4** ayar finalist.
- **Aşama 2: egitim_004-015** (koşul başına 600 sahne, taze), finalistlerden en yüksek 0,01 puanlı **dondurulur** (`ayar_secilen.json`, **birincil seçim "Y"**).

Ölçüt değişimiyle örneklem büyütmesini ayırmak için ikinci, **aynı protokolle d14**: aşama 1'de yalnız egitim_000-001 (100 sahne) sıralaması, aile başına en iyi **3**, aşama 2'de yalnız egitim_004-007
(ilk 200 sahne), puan 0,01, seçim "Y0" (`ayar_secilen_y0.json`). Y0 finalistleri birincil aşama-2 kümesine eklenir (sahneler zaten hesaplanır), yani ek hesap yok. Üç seçim değerlendirilir:
**E** = d14 (0,03; ay_ca ... ay_os), **Y0** = yalnız ölçüt değişti, **Y** = ölçüt + daha çok sahne (birincil).

## Değerlendirme (donmuş ayarlarla, deney14 ile aynı)

Düzen aynı: veri3 cadde f28, 16 anten, 8 tohumlu `ag_genel` (yeniden eğitim yok), eşik sahneleri 1000 ("kal"), test 1000, koşullar saldırısız, geniş bant, kısmi bant, ton.
d11/d14 sahne parçaları yeniden kullanılır (cikti/d14/deney_tmp'den 14 dedektör: 6 eski + 4 ayarlı uyarlanabilir + E'nin 4'ü); yalnız Y ve Y0 ayarlarından d14'te olmayanlar yeni hesaplanır.
Havuzlar: h6, h10 (SONUC11), h14 (h10 + E), **h15 (h10 + Y; karar havuzu)**, h15s (h10 + Y0), hepsi (h10 + E + Y + Y0).
D = 8 tohum ort. ağ yakalaması - havuzdaki en iyi dedektör (referans: test sahnelerinde 0,01'de en iyi; eşik test sahnelerinin kendisinden "eşit yanlış tespit"), 1000 örnek yeniden örnekleme %95 aralığı
(tohum 12345); S = ana 4 koşuldan >= 3'ünde D >= 5 ve alt sınır > 0; G = havuzdaki en iyi dedektörün eşik sahnelerinde 0,1 ve 0,01 yakalaması farkı.
Ek olarak (eşik sahnelerinden aktarılan eşikle) tek tek dedektör yakalaması 0,01/0,03/0,1 ve test yanlış tespit/harita denetimi.

**Karar kuralı (h15, 8 tohum; SONUC8/11/14 ile aynı):** S >= 3 -> "üstünlük ayarlı klasik (0,01'de ayarlı) ve ayarlı uyarlanabilir havuzu karşısında korunuyor"; S 1-2 -> "kısmen"; 0 -> "ortadan kalkıyor".
Ek: h15'te koşul başına en iyi dedektör hangisi; D'nin h10/h14'e göre değişimi; Y/Y0/E tek başına yakalaması; Y ve Y0 aynı mı.

## Beklentim (yazılırken)

- Y/Y0 ayarları E'den en az iki ailede farklı çıkar (~%75). Ayarlı klasiklerin eşik sahnelerinde 0,01 yakalaması E'ye göre **artar**: aile başına +3-10 puan (E: %32-43 -> Y %42-52). Tüm ailelerin ortalaması artar (~%85).
- Y'den en iyi ayarlı klasiğin eski en iyi klasiği (%57,4) **aşması** ~%15, ayarlı AMF'yi (%64,0) aşması ~%4. En çok CA ya da GO'nun iyi çıkmasını bekliyorum (d14 aşama-2 sıralamasına benzer).
- Y ile Y0'ın tek başına eşik-sahnesi yakalaması 0-4 puan farklı; ikisinin aynı ayarı seçme olasılığı aile başına ~%50. 600 sahne seçimi kesin yapmaz; seçim gürültüsü ~2-3 puan kalır.
- h15'te D, h10 ile **aynı** çıkar (referans yine her koşulda ayarlı AMF, ~%85): yani D = +4,9 / +8,8 / +5,5 / +5,3, S 2/4 "kısmen", G 8,8. Karar "kısmen" ~%75, "korunuyor" ~%12 (yalnız bir ayarlı klasik AMF'yi geçerse
  referans değişir ve D küçülür), "ortadan kalkıyor" ~%13 (S 0).
- Aşağıdakilerin çelişmesi durumunda açıkça yazılır: (i) ayarlı klasik AMF'yi geçerse, (ii) Y ortalaması E'den düşük çıkarsa, (iii) h15 kararı h10'dan farklı çıkarsa.

## Sınırlar (önceden)

Ayar uzayı sonlu (kenarda seçim olabilir: pencere 31/11, tip, rütbe); OS rütbesi yalnız iki değer; GO/SO yalnız menzil ekseni yarılarıyla; 2 kat sık örnekleme ayarlanmadı; değerlendirmede referans seçimi test sahnelerinin
kendisiyle yapıldığından klasik tarafa lehte iyimser (D'yi küçültür, ağ aleyhine); tek cadde sahnesi, 28 GHz, 16 anten; ağlar yeniden eğitilmedi; betimleyici üç koşul çalıştırılmadı;
uyarlanabilir taraf 0,01'de yeniden ayarlanmadı (yukarıdaki not). Karşılaştırma tablosunda E ve Y aynı eşik sahnelerinde, aynı ağlarla ölçülür; yine de Y aşama 2'sinde 3 kat çok sahne vardır.

## Görev 2: hesap maliyeti (`maliyet15.py`)

Ağ (`ag_genel`, 5 evrişim katmanı + 1x1 baş, 32 kanal) ile CFAR/AMF ailelerinin **harita başına** (bir menzil-Doppler haritası, N x M, 16 anten, ham RD girdisinden başlayarak çıktı haritasına kadar) çıkarım süresi:
Ağ hattı = genel beyazlatma + log/medyan normalleştirme + evrişimli ağ; klasik hat = ön işlem + CFAR; uyarlanabilir hat = yerel kovaryans + özayrışım + açı taraması + son işlem.
Ölçüm: aynı 5 gerçek test sahnesinden RD, 3 ısınma, 15 tekrar, ortalama +- std (ms); CPU 1 iş parçacığı (birincil) ve 4 iş parçacığı; GPU yalnız torch CUDA derlemesi varsa. Parametre sayısı: ağ için gerçek sayım,
klasik için ayar sayısı (pencere/rütbe gibi, öğrenilen parametre yok). FLOP/MAC: ağ için katman formülüyle çözümsel MAC; CFAR ve AMF için **çözümsel, yaklaşık** MAC/FLOP (varsayımlar yazılır; özayrışım maliyeti için sabit tahmini kabul edilir).
Beklenti: (i) ağın CPU'da tek harita çıkarımı CFAR'dan 2-3 mertebe ve genel beyazlatma + CA-CFAR hattından en az 10 kat pahalı (~%90); (ii) ayarlı AMF (özayrışım) ağdan da pahalı CPU'da (~%70);
(iii) bu torch kurulumu CPU-only olabilir (`torch 2.5.1+cpu`); öyleyse GPU **ölçülmez** ve ağın GPU'da hızlı olacağı iddiası ölçüme dayanmaz, yalnız çözümsel işlemden yorum yapılır (~%90 CPU-only çıkacak).
Dürüstlük kuralı: ağ CFAR'dan daha çok işlem ve parametre içerir; bu açıkça yazılır, "hızlı" denmez ölçüm olmadan.
