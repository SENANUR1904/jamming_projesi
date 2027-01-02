# SONUC18 — Gerçek ölçülmüş radar verisinde hat doğrulaması (JKU 77 GHz FMCW)

Ön kayıt: OLCUTLER18.md (dedektörler çalıştırılmadan önce yazıldı; yaya etiket kuralı da dedektörlerden önce eklendi). Kod: gercek18.py. Ham çıktılar: cikti/d18/ (sonuc.json, rapor.log, etiket/, tmp/).
Veri: Rienessl ve Feger, Zenodo 21933926 (CC BY 4.0). Kullanılan dosyalar: meas_0_ref, meas_1_ref_corner, meas_2_int_A, meas_6_int_D, meas_3_int_A_pedestrian + documentation.pdf, processing.py (toplam ~1,78 GB; repo dışında: C:\Users\Nurhat\veri_jku\).
Ağ ve dedektör ayarları dondurulmuştur; gerçek veride hiçbir şey eğitilmedi/ayarlanmadı. Bu bir **hat doğrulaması**dır (FMCW, 77 GHz, gerçek değerli ADC), OFDM-ISAC'ın ölçümle doğrulaması değildir.

## Ne yapıldı
Ham ADC (512 örnek x 128 çırpı x 16 anten x 100 çerçeve, iki istasyon) -> yüksek geçiren -> menzil FFT (ilk 256 bin) -> durağan yankı bastırma -> 64 çırpılık iki yarı -> Doppler FFT -> 256x64x16 küp.
Her ölçüm/istasyon için 200 harita (100 çerçeve x 2 yarı). 14 dedektör (6 eski klasik + 4 ayarlı uyarlanabilir + 4 ayarlı klasik) ve cadde sahnesinde eğitilmiş 8 ağ tohumu aynen uygulandı.

## Bölüm 1 — girişim altında yanlış alarm (etiketsiz; birincil)
Eşik: meas_0_ref (girişimsiz) 400 haritasından, her dedektör/tohum için harita başına 0,01 yanlış tespit. Aynı eşik diğer ölçümlerde (durağan sahne, hareketli hedef beklenmez) uygulandı. Harita başına yanlış tespit (iki istasyon ortalaması, 400 harita):

| Ölçüm | Ağ (8 tohum ort. [min-maks]) | Havuz (14 dedektör) ort. / ortanca / en kötü | Ayarlı AMF |
|---|---|---|---|
| ref (eşiğin alındığı ölçüm) | 0,010 [0,010-0,010] | 0,010 / 0,010 / 0,010 | 0,010 |
| ref_kose (girişimsiz, köşe yansıtıcılı) | 0,013 [0,007-0,020] | 0,009 / 0,008 / 0,020 | 0,010 |
| A (girişim A) | 0,013 [0,005-0,033] | 0,001 / 0,000 / 0,005 | 0,003 |
| D (girişim D) | 0,027 [0,000-0,130] | 0,004 / 0,002 / 0,015 | 0,000 |

Okuma: gerçek FMCW girişimi altında (A ve D) havuzdaki hiçbir dedektörün yanlış alarmı hedefin 1,5 katını geçmedi (en kötüsü 0,015; çoğu hedefin altında, yani muhafazakâr; girişimsiz köşe yansıtıcılı ölçümde en kötüsü 0,020); ağ ortalamada A'da 1,3 kat, D'de 2,7 kat, ama D'de tek bir tohum 13 kata (0,13) çıktı.
Ağ eşiği, havuzdan daha çok kaymıştır; ağın tohumlar arası dağılımı geniştir. Bu, benzetimdeki hızlı chirp bulgusuyla (ağın kalibrasyonu daha kırılgan) aynı yöndedir. İki istasyon ayrı ayrı: A 0,018 / 0,008, D 0,024 / 0,030 (aralık geniş; bkz. rapor.log). Sınır: eşik 400 haritada ~4 yanlış tepeye dayanır, her değer çok gürültülüdür.

## Bölüm 2 — yürüyen kişi (sözde etiket; ikincil)
Etiket: girişim izi örnekleri kırpılarak (yalnız etiket için) bulunan tutarlı hareketli tepe; İstasyon 1'de 20 çerçeve (menzil bini 139 -> 178), İstasyon 2'de 18 çerçeve (119 -> 85). Etiketli aralıktaki etiketsiz çerçeveler dışarıda; ölçüm 36-40 hedefli harita içerir.
Standart (kırpmasız) haritalarda yakalama (hedef +-2 hücre):

| Ölçü | İst. 1 ağ | İst. 1 havuz | İst. 2 ağ | İst. 2 havuz |
|---|---|---|---|---|
| Eşit yanlış tespit 0,01 (ölçümün kendi eşiği) | %16,9 | en iyi %0,0 (tek_genel; ortanca 0) | %4,5 | en iyi %8,3 (ay_mah) |
| Eşit yanlış tespit 0,03 (ek, sonradan) | %29,4 | en iyi %2,5 | %9,7 | en iyi %13,9 |
| Eşit yanlış tespit 0,1 (ek) | %47,8 | en iyi %15,0 (ay_kelly) | %53,5 | en iyi %66,7 |
| Eşit yanlış tespit 0,2 (ek) | %61,3 | en iyi %62,5 | %67,0 | en iyi %86,1 |
| Referans eşiği: yakalama / yanlış tespit | %12,5 / 0,022 | AMF %47,5 / 0,194; komsu_satir_sutun %40,0 / 0,222 | %6,9 / 0,023 | AMF %52,8 / 0,126; komsu_satir_sutun %61,1 / 0,121 |

D(0,01), ağ - havuz en iyisi, blok yeniden örnekleme (10 çerçeve): İstasyon 1 +16,9 [+4,1; +31,5]; İstasyon 2 -3,8 [-17,5; +26,1] puan. Havuzun en iyisi İstasyon 1'de %0'dır: 0,01 yanlış tespitte hiçbir klasik dedektör kişiyi yakalamamıştır,
olası neden (doğrulanmadı): kırpılmış haritalarda her çerçevede görülen sabit izler (Doppler +-23 ve +-52 bin civarında çizgiler, yerel ortancanın ~13 dB üstünde) standart haritalarda kişiden daha güçlü tepeler verebilir. Referans eşiğiyle klasikler kişiyi %15-61 yakalar, ama harita başına 0,06-0,24 yanlış tespit (hedefin 6-24 katı) bedeliyle; ağ yakalamada geridir (%7-13) ama yanlış tespiti ~0,02'dir.
0,2 yanlış tespit düzeyinde istasyonlara göre sonuç ters yönlüdür. Yani **tek bir yönlü üstünlük çıkmaz**; ağ sıkı yanlış alarmda İstasyon 1'de önde, İstasyon 2'de gerilerdedir, ve örneklem (20 çerçeve) çok küçüktür; etiket bir tahmindir.

## Beklentiler (OLCUTLER18)
| Beklenti | Sonuç |
|---|---|
| 1. Ağ yanlış tespiti A ve D'de >= 3x (%60) | **Tutmadı:** A 1,3x, D 2,7x (iki istasyon ortalaması); D'de tek tohum 13x. |
| 2. Havuzun en iyisi < 3x (%55) | Tuttu: havuzun hepsi < 2x (A ve D'de < 1,5x). |
| 3. Ağ, havuzun en iyisinden daha çok yanlış alarm verir (%60) | Tuttu (sayısal olarak; klasikler muhafazakâr). |
| 4. Referansta ağ <= 2x (%55) | Tuttu (1,0x, tohum aralığı dar). |
| 5. Yaya yakalamasında ağ havuzun en iyisinden düşük (%65) | **Karışık:** İst.1'de ağ önde (0,01'de), İst.2'de geride; referans eşiğiyle klasikler çok yakalar (6-24x yanlış alarmla). |
| 6. Genel: "üstünlük korunmaz, kalibrasyon bozulur" %55 / "korunur" %10 / "karar verilemez" %35 | **"Karar verilemez/karışık":** kalibrasyon kısmen bozuldu (D'de kırılgan, ortalamada 2,7x); üstünlük tek yönlü değil. |

## Sınırlar
Tek park alanı, tek oturum; FMCW 77 GHz, gerçek değerli ADC; hareketli hedef yalnız bir kayıtta ve etiketler sözde; eşik 400 harita (~4 yanlış tepe); girişim FMCW radar girişimidir (benzetimdeki bozucularla eşdeğer değil);
girişim kırpması yalnız etiket içindir; benzetim OFDM 28 GHz, ağ burada hiç görülmemiş bir veri tipinde sınanmıştır; İstasyon 2'de kişinin izi beklenmediği halde bulunmuştur (geometri belgede ayrıntılı değil).
Ek (0,03/0,1/0,2) yakalama noktaları sonradan eklenmiştir (betimleyici, karar ölçütü değil).

## SONRADAN (2 Ocak 2027): köşe yansıtıcılı kayıt hedef tespiti için kullanılmadı
Hakem 3 "köşe yansıtıcılı kayıt daha nesnel bir referans hedef verebilir" dedi. Veri setinin `documentation.pdf` dosyasına (Zenodo 21933926) bakıldı; yeni bir deney **yapılmadı**. Gerekçe:
- Yansıtıcı **durağan** ve İstasyon 2'nin önünde duruyor; menzili belgede sayısal olarak verilmemiş (yalnız şekilde). Hattımız durağan yankıyı bastırdığı için yansıtıcı hedef olarak görünmez; tespit ölçmek hattı değiştirmeyi (durağan bastırmayı kaldırmayı) gerektirir, bu da "dondurulmuş hat" koşulunu bozar ve ağı hiç görmediği sıfır-Doppler hedefle sınar.
- Belgeye göre İstasyon 2'de tek ve çift yön yankıları aynı pozitif frekanslara katlanıp üst üste biniyor; yansıtıcı tam o istasyonun önünde.
- Bu kayıt deney 18'de yalnız girişimsiz yanlış alarm kontrolü olarak kullanıldı (ağ 0,013, havuz 0,009, yukarıdaki tablo).
Ham veri yerelde silinmiş olduğundan, bu kararı değiştirecek bir çalışma ayrıca yeniden indirmeyi (~1,78 GB) gerektirir.
