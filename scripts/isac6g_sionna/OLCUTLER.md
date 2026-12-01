# Sionna RT ile sınama: ölçütler (deneyden önce yazıldı, 1 Aralık 2026)

**Ortam.** Sionna RT 2.2.0 (ışın izleme), kullanıcının `sionna-rt-venv` ortamı. Üretilen veri **benzetimdir**, ölçüm değil.

**Yapılabilirlik denemesi (ölçütlerden önce):** hazır sokak sahnesinde, baz istasyonu yankısında hareketli arabalar doğru
menzil ve radyal hızda tepe verdi (hepsine aynı 12 m/s verilmişti). Dedektör karşılaştırması henüz **yapılmadı**.

**Kurgu.** Hedefler: sahnede rastgele yer ve hızda 0-3 araba. Durağan çevre: binalar ve zemin. Jammer: sahneye konan ikinci
bir verici; sinyali baz istasyonuna **çok yollu** gelir (önceki benzetimde tek yönden geliyordu). Altı jamming türü ve
dedektörler (iki ön işlem, CA-CFAR, güçlendirilmiş klasik, ağ) önceki deneyle aynı. Algılama sembolleri 8 sembolde bir.
Ağ yalnız karıştırmasız sahnelerle eğitilir. 3 tohum. Eşik: normal veriden harita başına 0,1 yanlış tespit.

Güçlendirilmiş klasik dedektörler bu kez **baştan** ölçüte dahildir.

| No | Kontrol | Karar |
|---|---|---|
| G0 | Sahneler anlamlı mı: karıştırmasız, en iyi klasik yakalama %20-%90 arasında mı? | Değilse hedef gücü ayarlanır ve not edilir (dedektörler karşılaştırılmadan önce) |
| S0 | Karıştırmasız ağ >= aynı ön işlemli CA-CFAR - 5 puan | Hayır ise o ağ geçersiz |
| K1 | Ağ, en az 2 jamming türünde, eşit yanlış tespitte **güçlendirilmiş** klasikten >= 5 puan iyi ve normal eşikte yanlış tespiti klasiğin 2 katını (en az 0,2) aşmıyor | Evet: öğrenme katkı veriyor. Hayır: vermiyor |
| K2 | Bir sahnede eğitilen ağ, eğitimde görmediği ikinci sahnede aynı ön işlemli güçlendirilmiş klasiğin gerisine düşüyor mu (>= 5 puan)? | Bilgi: sahaya taşınabilirlik |

**Önceden beklentim:** K1 belirsiz (çok yollu jammer klasik uzamsal süzmeyi zorlar; ağa pay açılabilir de açılmayabilir de).
K2'de ağın üstünlüğü ikinci sahnede azalır.

## Uygulama notları (deney başlarken, 1 Aralık 2026)

- **Sahne:** Sionna'nın hazır "sokak kanyonu, arabalı" sahnesi; baz istasyonu 10 m yükseklikte, 28 GHz, 256 x 120 kHz, 4 elemanlı
  dizi, algılama sembolleri 8 sembolde bir (hız çözünürlüğü ~1,2 m/s). 8 araba her sahnede rastgele şeritte; 0-3 tanesi hareketli
  (5-18 m/s, şerit boyunca) ve hedeftir. Durağan çevre ortalama çıkarılarak tamamen bastırılır (donanım bozulması yok).
- **Hedef doğrusu:** arabanın merkezi (menzil hücresi, Doppler hücresi). Binalardan yansıyan hayalet yankılar hedef sayılmaz;
  bütün dedektörler için yanlış tespit olarak sayılır.
- **Gürültü düzeyi (G0):** yalnız hedef yankı gücüne bakılarak seçildi (ortanca hedef tepe SNR'ı ~14 dB), dedektörler görülmeden.
  Hızlı denetimde karıştırmasız en iyi klasik yakalama %70 (aralık içinde), düzeltme gerekmedi.
- **Sapma/kısıt:** eğitim için 3000 yankı geometrisi üretildi, her biri iki farklı gürültü çekimiyle kullanılır (6000 sahne).
  Saldırı sahneleri test geometrilerini yeniden kullanır (her karıştırma türü için farklı jammer konumu).
- **K2 (ikinci sahne):** henüz uygulanmadı; ana sonuçlar görüldükten sonra.
