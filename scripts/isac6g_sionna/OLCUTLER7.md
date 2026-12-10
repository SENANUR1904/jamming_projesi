# Tek baz istasyonu: bütün kampüs yolları aynı direkten (veri üretilmeden önce yazıldı, 6 Aralık 2026)

**Neden.** Kullanıcı isteği: kampüste tek bir baz istasyonu olsun, her şey ondan ölçülsün, yer seçimi bana bırakıldı.

**Bu yazılırken görülenler.** SONUC1-6'nın tümü (kampüsteki beş yolda, yol üstü 10 m antenle ağ hiçbirinde önde değildi);
yalnız geometriye dayanan görüş taraması; yol başına 6 sahnelik yankı gücü ve süre denemesi. Bu direkten hiçbir
dedektör çalıştırılmadı.

**İstasyon.** Direk küresel (-84, 180), yerden 35 m, açık arazide. Kural: yükseklik <= 35 m, her sınama yolunun en az %60'ı
doğrudan görülsün, bunlar arasında yol noktalarına ortanca uzaklık en küçük (15 m aralıklı tarama). Doğrudan görülen
kısım (5 m aralıklı nokta): R1 %100, R2 %60, R3 %70, R4 %73, R5 %100; ortanca uzaklık 298 m, en çok 571 m. Hiçbir aday
konum bütün yolların tamamını görmüyor. Direkte her yola dönük 16 elemanlı bir panel vardır (çok sektörlü istasyon);
paneller aynı anda çalışmaz, birbirine karışmaz kabul edilir.

**Sahne.** R1-R5, önceki deneylerdeki kesitler; araçlar, hız aralığı, 0-3 hedef, karıştırma biçimleri aynı. 28 GHz.
Sahne başına 16 milyon ışın (uzaktaki araca yeterli yol düşsün diye). Yalnız Doppler'i sıfır olmayan yollar saklanır;
durağan yollar ortalama çıkarmada tam olarak silindiğinden sonuç değişmez.

**Gürültü.** Cadde sahnesindeki kuralın aynısı (4 antende ortanca hedef tepe SNR'ı 14 dB), bu senaryonun ayrı çekilen
yol başına 50 sahnesinden, beş yol birlikte; tek değer. Bu, caddedekinden daha güçlü bir istasyon (daha yüksek bağlantı
bütçesi) varsaymaktır; fark dB olarak raporlanır. Betimleyici olarak, saldırısız koşulda cadde gürültüsüyle klasik
yakalama da verilir.

**Dedektörler.** Kayıtlı cadde ağları `ag_genel` (tohum 1-3, yeniden eğitim yok) ve altı klasik dedektör. Yol başına
1000 yeni eşik + 1000 yeni test sahnesi; koşullar: saldırısız, geniş bant, kısmi bant, ton.

**Ölçüt.**
- D = ağın yakalaması (3 tohum ortalaması) - o yolda test verisinde en iyi klasik, eşit yanlış tespit 0,01/harita, puan;
  %95 yeniden örnekleme aralığı.
- Yol "ölçülebilir": en iyi klasik yakalama, saldırısız eşik sahnelerinde 0,1 noktasında en az %20.
- S (yol başına): dört koşulun en az 3'ünde D >= 5 ve alt sınır > 0.
- Karar (ölçülebilir yollar): hiçbiri geçmezse "üstünlük tek istasyon senaryosunda yok"; hepsi geçerse "var"; arada ise
  "yola bağlı". Ölçülemeyen yollar ayrıca bildirilir, karara girmez.

**Betimleyici.** 0,03 ve 0,1 noktaları, eşik sahnelerinden sabit eşik, G, mutlak yakalama, hareketli yol sayısı.

**Beklentim.** Hiçbir yolun S'yi geçmesini beklemiyorum.

**Sınırlar.** Tek kampüs modeli, tek bant, bütün yüzeyler beton, ağaç yok. Çevrimsel önek süresini aşan gecikmelerin
yol açacağı semboller arası girişim modellenmez (önceki deneylerde de modellenmedi; burada uzaklıklar daha büyük).

**6 Aralık, sonradan:** deney, kullanıcı istemediği için veri üretiminin başında (yalnız gürültü ayar sahneleri) durduruldu. Hiçbir dedektör asıl veride çalıştırılmadı; sonuç yok.
