# OLCUTLER18 — Gerçek ölçülmüş radar verisinde hat doğrulaması (JKU 77 GHz FMCW) — ÖN KAYIT

Yazıldığı an: 9 Aralık 2026, **hiçbir dedektör gerçek veride çalıştırılmadan önce**. Veri: Rienessl ve Feger, "77-GHz FMCW Radar Network ADC Data under Various Interference
Scenarios at Parking Lot", Zenodo 21933926, CC BY 4.0 (yerel kopya: C:\Users\Nurhat\veri_jku\, repo dışı). Kullanılan dosyalar: meas_0_ref (girişimsiz, köşe yansıtıcısız),
meas_1_ref_corner (girişimsiz), meas_2_int_A, meas_6_int_D (girişimli, durağan sahne), meas_3_int_A_pedestrian (girişim A + yürüyen kişi).
Kod: `gercek18.py` (veri hazırlama + değerlendirme). Sonuç: `SONUC18.md`.

## Amaç ve iddianın sınırı
Makaledeki hattın (menzil-Doppler haritası, aynı 16 antenli genel beyazlatma girdisi, benzetimde eğitilmiş ağ, dondurulmuş ayarlı dedektörler) **ölçülmüş bir radar verisinde de
çalışıp çalışmadığını** görmek. Bu bir **hat doğrulaması**dır, "OFDM-ISAC'ın ölçümle doğrulanması" **değildir**: veri 77 GHz FMCW, gerçek değerli (I/Q yok) ADC, 16 alıcılı ULA; benzetim 28 GHz OFDM.
Ağ ve dedektör ayarları **hiç değiştirilmez, yeniden eğitilmez, gerçek veride ayarlanmaz**. Karıştırma türü olarak gerçek veride yalnız FMCW radar-radar girişimi vardır (senaryo A ve D).

## Veri hazırlama (sabit; sonuç görmeden)
Her istasyon (1, 2), her çerçeve (100), her 64'lük çırpı yarısı (çırpı 0--63 ve 64--127) bir "harita"dır (400 harita/ölçüm/istasyon çiftinde, istasyon başına 200).
İşlem: yüksek geçiren [1,-1] (hızlı zamanda) -> Hann(512) -> FFT -> ilk 256 bin (tek yan bant) -> yavaş zamanda ortalamayı çıkar (durağan yankı bastırma;
benzetimdeki `D - D.mean(1)` ile aynı) -> Hann(64) -> FFT (64 Doppler) -> küp (256 menzil x 64 Doppler x 16 anten). Küp, benzetimdeki `sahne_rd` çıktısıyla aynı yapıdadır;
`k.onisle` (genel beyazlatma) ve dedektör haritaları aynen kullanılır. Ölçek/gürültü gücü eşlemesi yapılmaz (genel beyazlatma ölçekten bağımsızdır, CFAR zaten bağımsızdır).
Menzil bin aralığı ~0,15 m, 256 bin ~38 m (belge parametrelerinden); Doppler ekseninde 64 çırpıyla hız çözünürlüğü ~0,9 m/s.

## Dedektörler (dondurulmuş)
Havuz h14: 6 eski klasik + 4 ayarlı uyarlanabilir (cikti/d11/ayar_secilen.json) + 4 ayarlı klasik CFAR (cikti/d14/ayar_secilen.json; d15 seçimi de ikincil olarak raporlanır). Ağ: `ag_genel`, 8 tohum (cadde sahnesinde, yalnız
karıştırmasız eğitilmiş). Değerlendirme ölçüsü benzetimdeki ile aynı: tepe = 3x3 yerel maksimum; yanlış tespit = hedef olmayan tepe; eşik = referans veride harita başına 0,01 yanlış tespit.

## Bölüm 1 (etiketsiz, birincil): girişim altında yanlış alarm kalibrasyonu
Eşik, **meas_0_ref** (girişimsiz) haritalarından harita başına 0,01 yanlış tespit olacak biçimde her dedektör ve her ağ tohumu için alınır (400 harita, ~4 yanlış tepe: gürültülü bir eşik; bu bir sınırdır).
Aynı eşik **meas_1_ref_corner** (girişimsiz, kontrol), **meas_2_int_A** ve **meas_6_int_D** (girişimli) üzerinde uygulanır. Bu üç ölçümde sahne durağandır; durağan yankı bastırıldıktan sonra
hareketli hedef beklenmez, dolayısıyla eşiği aşan her tepe "yanlış alarm" sayılır (rüzgâr/yaprak gibi gerçek küçük hareketler sınırdır). Raporlanan: dedektör başına harita başına yanlış tespit ve hedefe (0,01) oranı;
ağ (8 tohum ortalaması ve aralığı) ile havuzun en iyisi ve ortancası. Karar ölçütü yok (betimleyici), ama aşağıdaki beklentiler yazılıdır.

## Bölüm 2 (sözde etiketli, ikincil): yürüyen kişi
meas_3_int_A_pedestrian'da kişinin yeri için doğrudan etiket yoktur. Etiket, dedektörlerden bağımsız bir yolla, **aynı kayıtta girişimden bozulmamış örneklerden** üretilir: aşırı güçlü örnekler/çırpılar (girişim izi)
sıfırlanarak (kırpma) bir menzil-Doppler haritası kurulur, durağan yankı bastırılır ve çerçeveler arası tutarlı (menzil değişimi <=1,5 m/çerçeve, hız <= 3 m/s) en güçlü hareketli tepe etiket sayılır; tutarsız ya da zayıf çerçeveler dışarıda bırakılır.
Etiket kuralının ayrıntısı (eşikler), **yalnız etiket sinyaline bakılarak** ve dedektörler çalıştırılmadan önce `gercek18.py` içinde ve SONUC18.md'de yazılacaktır. Etiketin kendisi bir tahmindir ve hatalı olabilir; bu nedenle
yakalama oranı mutlak değil, dedektörler arası göreli karşılaştırma olarak okunur. Ölçü: aynı referans eşikleriyle etiketli hedefin (+-2 hücre) yakalanma oranı ve yanlış tespit/harita; çerçeve blokları (10'luk) üzerinden yeniden örnekleme aralığı.

## Beklentilerim ve olasılıkları (sonuç görmeden)
1. Ağın, girişimli ölçümlerde (A ve D) harita başına yanlış tespiti hedefin (0,01) en az 3 katı (>=0,03): **%60**. En az 10 katı: **%30**.
2. Havuzun en iyi dedektörünün (büyük olasılıkla ayarlı AMF ya da komşulu CFAR) yanlış tespiti hedefin 3 katının altında kalır: **%55**.
3. Ağ, girişimli ölçümlerde klasik havuzun en iyisinden daha fazla yanlış alarm verir (kalibrasyon bakımından kötü): **%60**.
4. Ağ referansta (girişimsiz, kontrol) eşikte 0,01'in iki katı içinde kalır: **%55** (veri tipi benzetimden farklı olduğundan referans bile kaymış olabilir).
5. Bölüm 2: ağın yürüyen kişiyi yakalama oranı havuzun en iyisinden **düşük**: **%65**; en az 5 puan yüksek: **%15**.
6. Genel yorum: "benzetimde kurulan hat ve ağ gerçek veriye değiştirilmeden taşındığında ağın üstünlüğü korunmaz; kalibrasyon bozulur": **%55**; "üstünlük korunur": **%10**; "ölçüt/etiket yetersizliğinden karar verilemez": **%35**.

## Karar kuralı (makaledeki cümle)
- Bölüm 1'de ağın yanlış tespiti girişimli ölçümlerde havuzun en iyisinden belirgin düşükse ve referansta hedefe yakınsa -> "kalibrasyon gerçek girişimde korunmuştur" (yalnız bu veri ve bu eşik için).
- Ağın yanlış tespiti >=3x hedef ve havuzun en iyisi <3x ise -> "gerçek girişimde ağ eşiği tutamamıştır".
- Diğer durumlar -> "ayırt edilemez/belirsiz".
- Bölüm 2 yalnız göreli ve sözde etiketli olduğundan karar vermez, bulguya eşlik eder.

## Sınırlar (önceden)
Tek park alanı, tek kayıt oturumu; FMCW ve gerçek değerli ADC (negatif frekanslar katlanır; İstasyon 2'de tek ve çift yön yankıları üst üste); durağan sahne (hareketli hedef yalnız bir kayıtta);
eşik 400 haritadan (~4 yanlış tepe); girişim FMCW radar girişimidir (benzetimdeki gürültü/darbe/akıllı karıştırıcıyla eşdeğer değil); etiketler zayıf; ağ eğitim dağılımı (OFDM 28 GHz) ile veri uyumsuzdur.

## Ek (aynı gün, dedektörler çalıştırılmadan ÖNCE yazıldı): Bölüm 2 etiket kuralı ve yaya ölçümü kararları
Yalnız ham sinyale bakılarak karar verilmiştir (dedektör çıktısına bakılmadı). Kod: `gercek18.py etiket yaya`.
- Gözlem: ham ADC gücü girişimle ilgili kısa, seyrek patlamalar içerir (örneklerin ~%3'ü). Bu örnekler (yüksek geçirenden sonra, 16 anten toplam gücü, örnek başına çırpılar arası ortancanın 6 katını aşanlar, +-2 örnek genişletilmiş)
  sıfırlanınca (kırpma) menzil-Doppler haritası temizlenir ve yürüyen kişinin izi görünür. **Bu kırpma yalnız etiket üretmek içindir; değerlendirilen dedektörlerin haritalarına uygulanmaz** (onlar standart işlemle, girişimli ham veriyle çalışır).
- Etiket: 128 çırpılık tam kırpılmış haritada, sıfır Doppler (|d|<=2 bin) ve ilk 25 menzil bini dışlanıp en güçlü tepe; yerel ortancanın (40--200. bin) >= 15 dB üstünde; çerçevelerin >= %30'unda aynı yerde (+-2) görülen tepe "sabit/girişim izi" sayılıp dışlanır;
  en az bir komşu etiketli çerçeveyle (+-3 çerçeve) <= 8 menzil bini süreklilik. Etiket 64 çırpılık haritalara dönüştürülür (Doppler/2, mod 64); her iki yarı da aynı etiketi alır.
- Sonuç (etiketleme çıktısı): İstasyon 1'de 20 çerçeve (19--48; menzil bini 139 -> 178, Doppler +3 bin), İstasyon 2'de 18 çerçeve (16--42; menzil bini 119 -> 85, Doppler -3 bin); izler düzgün tek yönlü ve tutarlıdır.
- Etiketli aralığın (ilk--son etiketli çerçeve) içinde etiketsiz kalan çerçeveler **belirsiz** sayılır ve ne yakalama ne yanlış tespit hesabına girer. Aralık dışındaki çerçeveler (kişi yok) yanlış tespit için kullanılır.
- Tolerans: etiketli hücrenin +-2 menzil ve +-2 Doppler hücresi içinde (benzetimdeki gibi).
- Sınır: etiket, yürüyen kişiden başka (ör. ayna/ikincil yol) bir tepeyi seçmiş olabilir; kişinin gerçek konumu bilinmiyor. İstasyon 2'de kişinin görünmesi beklenmediği halde iz bulunmuştur (geometri belgede ayrıntılı değil); iki istasyon ayrı raporlanır.
