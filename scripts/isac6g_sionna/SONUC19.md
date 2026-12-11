# Tam karışık eğitim ve bir-aile-dışarıda sınaması: sonuç (10 Aralık 2026)

Ön kayıt: [OLCUTLER19.md](OLCUTLER19.md) (çalıştırmadan önce yazıldı; ölçütler sonradan değiştirilmedi). Kod: `karisik19.py` (veri, eğitim, koşul önbelleği, değerlendirme, karar özeti), `zincir19.sh`.
Ham sonuç `cikti/d19/sonuc.json`, özet `cikti/d19/karar.md`, günlükler `cikti/d19/*.log`; **ilk koşunun (arızalı B tohumu 3 ile) sonuçları** `sonuc_orijinal.json`, `karar_orijinal.md`, `egit_orijinal.log`, ağ `B_3_orijinal.pt` olarak saklıdır.
Düzen: veri3 cadde f28, 16 anten, 1000 eşik + 1000 test sahnesi/koşul, harita başına 0,01 yanlış tespit, D = ağ (3 tohum ort.) - havuz h14'ün en iyisi, %95 aralık 1000 yeniden örnekleme.
Havuz h14 **12 koşulun hepsinde** hesaplandı (zayıf üç koşul için yeni hesaplandı; h6 yedeğine gerek kalmadı). Eğitim ve ağ çıkarımı CUDA'da (RTX 4060), 12000 sahne, 12 tur, tohum 1-3.

## Önkayıttan sapma (açıkça)

- **B kolunda (temel ağ, GPU) tohum 3 arızalı çıktı.** Ağ, test/eşik sahnelerinin ~%70'inde aynı değerde (0,521) girdiden bağımsız bir tepe üretiyor ("hayalet tepe"); gerçek hedefler bunun altında kalıyor (hedef ort. -0,6) ve yakalama 0,0 çıkıyor. Eğitim haritalarında ağ sağlıklı görünüyordu (hedef-ortanca logit +8,9), bu yüzden **ön kayıtlı çökme denetimi (çıktı sapması <= 1e-4) yakalamadı.** İlk koşuda bu yüzden B'nin ortalaması 47,8'e düştü ve **tutarlılık denetimi başarısız oldu** (ort |dD| 19,6; eşik 3). Tanı: 15 ağın hepsinde "en sık sahne-maksimumunun oranı" ölçüldü; yalnız B tohum 3'te 0,70, diğer 14 ağda 0,01-0,02.
- **Yeniden eğitim:** B tohum 3, ön kaydın "bir kez yeniden dene" kuralının ruhuyla **eğitim tohumu 33** ile yeniden eğitildi (hedef-ortanca logit +11,86, çıktı sd 3,47); T ve L kolları değişmedi. Ön kayıtta bu arıza türü (sabit çıktı değil, sabit sahte tepe) öngörülmemişti; yeniden eğitim kararı sonuçlar görüldükten sonra verildi. Bu bir sapmadır; orijinal koşunun sayıları da saklıdır. Aşağıdaki tüm sayılar **düzeltilmiş koşuya** aittir.
- Düzeltmeden sonra **tutarlılık denetimi geçti:** B (GPU) ile kayıtlı CPU ağları arasında ort |dD| = 2,59, en büyük 4,68 (eşikler 3 ve 6). Not: B, CPU ağından ana dört koşulda +1,8...+3,8 puan iyi (12000 sahneyle, GPU'da eğitildi; CPU ağı 6000 sahneyle). Bu fark eğitim miktarına ve/ya donanıma bağlıdır, karışık eğitime değil: K'ler B'ye göre verilir.

## Ana tablo: D(0,01) [%95] / kal-eşiği yanlış tespit/harita (3 tohum ort.; havuz h14)

| Koşul | havuz en iyi (yak %) | B (temel) | **T (tam karışık)** | L_darbeli | L_doppler | L_chirp |
|---|---|---|---|---|---|---|
| saldırısız | ayarlı AMF (64,7) | +7,4 [+3,1; +12,4] / 0,015 | +6,8 [+2,4; +11,5] / 0,018 | +7,8 / 0,014 | +8,0 / 0,012 | +7,7 / 0,014 |
| geniş bant | ayarlı AMF (55,9) | +11,5 / 0,010 | +11,0 [+4,1; +14,9] / 0,011 | +11,9 / 0,008 | +11,8 / 0,006 | +11,7 / 0,007 |
| kısmi bant | ayarlı AMF (58,2) | +9,2 / 0,016 | +8,3 [+2,5; +12,9] / 0,013 | +10,0 / 0,011 | +9,7 / 0,011 | +9,4 / 0,013 |
| ton | ayarlı AMF (60,5) | +8,8 / 0,015 | +8,5 [+5,2; +14,2] / 0,012 | +8,7 / 0,012 | +9,8 / 0,006 | +9,5 / 0,008 |
| **darbeli** | ayarlı AMF (51,4) | -36,9 [-40,0; -32,6] / 1,118 | **+11,3 [+7,1; +16,2] / 0,016** | *+3,9 [-4,1; +12,2] / 0,048* | -4,9 [-8,9; -1,5] / 0,264 | -1,6 [-8,0; +4,8] / 0,049 |
| **menzil şeridi** | komşu_satır_sütun (56,2) | -22,9 [-30,6; -17,5] / 0,886 | **+11,2 [+5,6; +14,8] / 0,014** | +11,5 / 0,020 | -9,4 [-20,6; +7,0] / 0,042 | -19,7 [-31,6; -12,0] / 0,068 |
| **Doppler şeridi** | komşu_satır_sütun (50,2) | -46,7 [-49,2; -43,3] / 17,407 | **+10,8 [+2,6; +13,8] / 0,038** | +12,1 / 0,049 | *-16,5 [-19,1; -11,7] / 1,571* | +9,3 / 0,033 |
| chirp yavaş | ayarlı AMF (57,7) | +5,6 / 0,035 | +7,4 [+3,1; +13,9] / 0,016 | +7,5 / 0,020 | +8,5 / 0,012 | +7,4 / 0,022 |
| chirp hızlı | ayarlı AMF (58,7) | -3,0 / 0,090 | +4,7 [-3,1; +11,7] / 0,036 | +2,5 / 0,042 | +0,3 / 0,048 | *-0,4 [-8,5; +10,0] / 0,066* |
| darbe %50 | ayarlı AMF (57,3) | +10,5 / 0,012 | +10,3 / 0,009 | +10,4 / 0,011 | +10,2 / 0,009 | +10,2 / 0,008 |
| darbe %25 | ayarlı AMF (57,0) | +10,0 / 0,018 | +8,9 [+0,9; +14,2] / 0,016 | +10,2 / 0,013 | +10,4 / 0,011 | +9,6 / 0,015 |
| tepkili | ayarlı AMF (56,7) | +11,6 / 0,016 | +11,7 / 0,010 | +12,0 / 0,013 | +12,4 / 0,009 | +12,0 / 0,009 |

(italik: ilgili L kolunda **eğitimden çıkarılmış** aile. Kayıtlı CPU temel ağı, aynı koşullarda: darbeli -48,2 (yt 1,005), menzil şeridi -12,6 (0,364), Doppler şeridi -47,3 (12,805); h6 havuzuyla -42,1 / -12,6 / -47,3, SONUC13 ile aynı.)

## Karar (OLCUTLER19 kuralı)

- **P1 (T, zayıf üç koşul): "kapandı" sayısı c = 2** (darbeli, menzil şeridi) -> **"kısmen".** Üç koşulda da T havuzun en iyisini ~11 puan geçiyor (+11,3, +11,2, +10,8; etiket "ağ önde"); Doppler şeridi kalibrasyon ölçütüne takılıyor (yanlış tespit/harita 0,038; hedefin 3,8 katı; tohum aralığı 0,018-0,069). Yani yakalama açısından üçü de kapanıyor, "kapandı" etiketi kalibrasyon şartı yüzünden 2/3.
- **P2 (T, ana dört): maliyet yok.** K (T - B) = -0,6, -0,5, -0,9, -0,3 (ort -0,6; hiçbiri -6'nın altında). Yeni beş koşulda T de B de aynı düzeyde (K -1,1...+7,7; en büyük kazanç chirp hızlı +7,7).
- **P3 (bir-aile-dışarıda): g = 0/3 -> "genelleme yok, kapanma yalnız görülen ailelerde".**
  - L_darbeli / darbeli: D +3,9 [-4,1; +12,2], yanlış tespit 0,048 (tohum 0,024-0,079); yakalama tohum başına 43,9 / 57,0 / 65,0; T'de +11,3.
  - L_doppler / Doppler şeridi: D -16,5 [-19,1; -11,7], yanlış tespit 1,571 (0,896-2,581); yakalama 52,0 / 27,4 / 21,9. Kalibrasyon CPU temel ağından (12,8) ve B'den (17,4) kat kat iyi ama hâlâ hedefin ~160 katı.
  - L_chirp / chirp hızlı: D -0,4 [-8,5; +10,0], yanlış tespit 0,066 (B: 0,090; CPU temel: 0,094); T'de +4,7 (o da "kapandı" değil, yt 0,036).
  - "Kısmen" (K >= 10 ve sağlıklı kalibrasyon) olan çıkarılmış aile yok. Eğitimde görülmeyen ailede yanlış tespit temel ağa göre düşüyor (darbeli 1,1 -> 0,05; Doppler 17 -> 1,6; hızlı chirp 0,09 -> 0,07) ama sağlıklı aralığın (0,02) dışında kalıyor.

## Beklentilerle karşılaştırma (OLCUTLER19)

| Beklenti | Sonuç |
|---|---|
| Tutarlılık geçer (~%75) | İlk koşuda **geçmedi** (arızalı B tohumu); düzeltmeden sonra **geçti** (2,59 / 4,68). |
| P1: c = 3 / 1-2 / 0 = %50 / %35 / %15 | **c = 2 ("kısmen"):** %35'lik dal. D açısından üçü de kapandı (+11), kalibrasyon yalnız Doppler şeridinde sınırı (0,02) aştı. |
| P2 maliyet yok (~%70) | **Tuttu** (K ort -0,6). |
| P3: g = 0 / 1 / 2-3 = %35 / %40 / %25 | **g = 0:** %35'lik dal. L_darbeli "kapandı" ~%25, L_doppler ~%20, L_chirp ~%45 beklenmişti; üçü de çıkmadı. |
| Çıkarılan ailede yanlış tespit hâlâ hedefin çok üstünde (ima edilen) | Doğru, ama temel ağa göre 1,4-23 kat düşük (darbeli 23, Doppler şeridi 11, chirp hızlı 1,4 kat). |

## Beklenmeyen bulgular

- **T, ana dört koşulda B'den iyi değil** (K ≈ -0,6): karışık eğitimin saldırısız/ana koşullara yararı yok. T, kayıtlı CPU ağından ana dört koşulda +1,2...+3,4 puan iyi görünür, ama aynı fark B için de var (B CPU ağından +1,8...+3,8 iyi); yani fark karışık eğitimden değil, daha çok eğitim verisi (12000 sahneye karşı 6000) ve/ya GPU eğitiminden geliyor.
- **Tohum kararsızlığı belirgin** (aile başına ~540 sahne): L_doppler'da menzil şeridi yakalaması 62,5 / 14,4 / 63,5 ve darbeli 58,2 / 15,5 / 65,6; L_chirp'te menzil şeridi 66,8 / 41,6 / 1,2. Eğitimde görülen ailelerde bile bazı tohumlar zayıf (L_doppler ve L_chirp'te menzil şeridi görülmüş aileydi ama D -9,4 ve -19,7). Bu, P3'ün "genelleme yok" sonucunu tohum belirsizliğiyle karıştırır (üç tohum az); aynı anda "görülen aile kapanır" iddiasını da T'nin 3 tohumu içinde sınırlar (T'de de zayıf bir tohum yok: darbeli 55,3 / 66,0 / 66,7 yakalama).
- B'nin tohum 3'ü ilk eğitimde sabit "hayalet tepe" üretti; benzer arıza öbür 14 ağda yok (oran 0,01-0,02), ama bu denetim ön kayıtlı çökme kuralına eklenmeli.

## Sınırlar

- Tek sahne (cadde), 28 GHz, 16 anten; bozucu aileleri parametrik sinyal modelleri; "görülmemiş aile" aynı üreteç ailesinden çıkarılmış bir ailedir (özellikle chirp hızlı/yavaş komşudur).
- 3 tohum; aralıklar yalnız test sahnesi örneklemesini kapsar. Aile başına ~540 eğitim sahnesi (L kollarında ~600); veri artırılsa sonuç değişebilir (denenmedi).
- Dedektörler (h14, dondurulmuş) yeni/zayıf ailelere ayarlanmadı, karışık eğitim yalnız ağa bilgi veriyor: karşılaştırma ağ lehine yanlıdır.
- B için eğitim miktarı (12000) kayıtlı CPU ağındakinden (6000) farklı; B ile CPU ağı arasında +1,8...+3,8 puan fark var.
- Ön kayıt sapması (B tohum 3) yukarıda; sonuçlar düzeltilmiş koşuyla verilmiştir, orijinal koşu saklıdır.
