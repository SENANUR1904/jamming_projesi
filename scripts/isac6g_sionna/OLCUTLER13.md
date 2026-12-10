# Mimari duyarlılığı: ikinci ve üçüncü ağ mimarisi (hiçbiri eğitilmeden/çalıştırılmadan önce yazıldı, 8 Aralık 2026)

**Neden.** "Tek mimari" itirazı: cadde sahnesindeki ağ üstünlüğü (SONUC3, SONUC8) yalnız küçük bir evrişimli ağla gösterildi; bulgu o
mimariye özgü olabilir. Burada aynı girdi, aynı veri, aynı eğitim tarifi ve aynı değerlendirme ile iki farklı mimari eklenir.
Değiştirilen tek şey ağın yapısıdır.

## Mimariler (kodu: `mimari13.py`; hepsi dairesel dolgulu, girdi ve çıktı aynı: 1 kanallı log-güç haritası -> 1 kanallı logit haritası)

| Ağ | Yapı | Parametre | Girdideki ampirik alıcı alan |
|---|---|---|---|
| Temel (`ikinci.ag_kur`, kayıtlı `ag_genel`) | 5x5 + 4 x 3x3 (genişleme 1,2,4,8,1), 32 kanal, 5 evrişim | 37 857 | 35 x 35 |
| (A) Artık (ResNet tarzı) | 5x5 giriş + 4 artık blok (her blok iki 3x3 evrişim, genişleme 1,2,4,1; çıkış = ReLU(x + F(x))), 24 kanal, 1x1 baş; 9 evrişim; BatchNorm yok (temel ağda da yok) | 42 313 (1,12 kat) | 37 x 37 |
| (B) U-Net | 3 düzey kodlayıcı-çözücü: kanallar 12/24/48, düzey başına iki 3x3 evrişim, MaxPool 2, en yakın komşu 2x yukarı örnekleme + atlama bağlantısı, 1x1 baş; 14 evrişim | 66 457 (1,76 kat) | 44 x 44 |

Parametreler temel ağın 1-2 katı aralığında tutuldu ki bir sonuç "daha büyük ağ" etkisine bağlanmasın. Alıcı alanlar da benzer
tutuldu (35-44). Girdi: `ag_genel` (genel beyazlatma, `p.girdi`: log + harita ortancasını çıkar), `deney2`/`deney8` ile aynı ön işleme.

## Eğitim (aynı tarif, `egit13.py`; `deney2.egit` ile aynı adımlar)

Veri: `deney2.isle` ile üretilen "egitim" kümesi, tohum t = 1, 2, 3 (temel ağlarla **aynı sahneler**, 2 x 60 parça x 50 = 6000 sahne),
12 tur, Adam 3e-3, kosinüs çizelgesi, BCE (pos_weight 20), 64 satırlık kırpmalar (%70'i hedef çevresinden), toplu 64, kırpma
rastgeleliği tohum t (aynı kırpma dizisi). Tohum başına iki mimari; 3 tohum. CPU, 3 iş parçacığı.
Kayıp eğrisi: tur başı ortalama ve son toplu kaybı `cikti/d13/*_kayip.json` içinde.

**Çökme kontrolü.** Eğitim sonrası eğitim haritalarında: çıktı standart sapması > 1e-4 ve hedef hücre logiti - harita ortancası
ortalaması > 2,0 (eğitilmiş temel ağda bu ölçü 8,8 çıktı; bir hata arama koşusunda eğitilmemiş ağlarda -2 ile 0). Sağlanmazsa
deney2'deki gibi bir kez farklı başlangıç tohumuyla (t+30) yeniden eğitilir ve rapor edilir. Değerlendirmede karıştırmasız testte
yakalama 0 çıkarsa yine bildirilir (aynı kural). Eğitim kaybı eğrisi ve son kayıplar temel ağınkilerle (0,02-0,03) karşılaştırılır.

## Değerlendirme (`deney13.py`; `deney8.py` akışının aynısı)

Veri: veri3/f28, 16 anten, sokak sahnesi, cadde gürültü gücü (`deney2.gurultu_gucu("f28")`), eşik sahneleri "kal" 1000, test 1000;
`deney8.isle8` ile aynı sahne/gürültü/karıştırıcı kanalı üretimi (TOHUM_RT 9; karıştırıcı kanalları veri3'ten). Koşullar: saldırısız,
geniş bant, kısmi bant, ton (ana dört) + darbeli, menzil şeridi, Doppler şeridi (betimleyici). Havuz: 6 klasik (uyarlanabilir
yok; Ek-B sonucuna göre en iyi klasiği değiştirmedi). Ağlar: temel 1-3 (yeniden hesaplanır, SONUC8'in "h6/s3" satırlarını yeniden
üretmesi bir tutarlılık denetimi olarak beklenir), artık 1-3, U-Net 1-3. Eşit yanlış tespit 0,01/harita (eşik sahnelerinde),
aynı eşik ve yanlış alarm ölçüleri (0,03, 0,1, "kal" eşiği) betimleyici. D = ağ yakalaması (3 tohum ortalaması) - havuzdaki en iyi
klasik (puan); %95 yeniden örnekleme aralığı 1000 yeniden örnekleme, test sahneleri üzerinden (tohum belirsizliğini içermez).
G = en iyi klasiğin 0,1 ve 0,01 noktaları arası düşüşü (mimariden bağımsız, yalnız referans).

## Karar kuralı (deney verisi görülmeden önce)

- **S (her yeni mimari için ayrı):** ana dört koşulun en az 3'ünde D >= 5 ve aralığın alt sınırı > 0.
- **Temel ağla aynı yönde mi:** temel ağ için de aynı S hesaplanır (beklenen: 4/4; SONUC3/8'de +12,4/+18,6/+16,2/+15,9). Yeni
  mimari "aynı yönde" sayılır, ana dört koşulun hepsinde D işareti temel ağınkiyle aynıysa (hepsi pozitif). Büyüklük farkı
  (yeni D - temel D) betimleyici olarak verilir; ayrıca |fark| > 10 puan olan koşullar işaretlenir.
- **Genel karar:** iki yeni mimarinin ikisinde de S sağlanırsa "bulgu bu üç mimaride korunuyor (mimariden bağımsız görünüyor)";
  yalnız birinde sağlanırsa "kısmen"; hiçbirinde sağlanmazsa "bulgu temel mimariye özgü".

## Beklentim (deney verisi görülmeden)

- **Artık ağ:** temel ağa çok benzer kapasite ve alıcı alan: S sağlanır (4/4 ya da 3/4), D'ler temel ağın 6 puan içinde. Güven: orta-yüksek (~75%).
- **U-Net:** S sağlanır ama D ortalaması temel ağdan birkaç puan düşük (örnekleme-yukarı örnekleme tek hücreli hedeflerin konum
  hassasiyetini biraz bozabilir). Güven: orta (~60% S sağlanır). Ton ya da saldırısız koşulunda alt sınırın sıfırı geçmemesi
  en olası gevşeme noktasıdır (saldırısızda temel ağın bile aralığı geniş: +11,7 [+5,0;+18,4] 8 tohumla).
- Genel: "mimariden bağımsız" çıkma olasılığı ~50%; "kısmen" ~35%; "temel mimariye özgü" ~15%.

## Sınırlar (şimdiden)

Üç mimari de evrişimlidir; dikkat/Transformer tabanlı ağ yok. Mimari başına hiperparametre taraması yok (temel ağın lr/tur/kayıp
tarifi olduğu gibi aktarıldı), bu yeni mimarileri temel ağın tarifine "ayarlı" bırakır, yani yeni ağlar için olumsuz yönde taraflı olabilir. Her mimari
için 3 tohum; aralıklar yalnız test sahnesi örneklemesini kapsar. Tek sahne (sokak, 16 anten, 28 GHz). Eğitim BatchNorm'suz;
BatchNorm'lu ResNet denenmedi. Parametre sayısı eşitlenmedi, 1,12 ve 1,76 kat farkla bırakıldı (U-Net daha büyük).
Makine ortak olduğundan 3 iş parçacığı kullanıldı; bu yalnız süreyi etkiler, sonucu etkilemez.
