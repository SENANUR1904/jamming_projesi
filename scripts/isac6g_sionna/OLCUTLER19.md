# Tam karışık eğitim ve bir-aile-dışarıda sınaması (çalıştırılmadan önce yazıldı, 10 Aralık 2026)

**Neden.** Ağ (`ag_genel`) yalnız saldırısız veriyle eğitilince üç eski zayıf koşulda (darbeli, menzil şeridi, Doppler şeridi) klasiğin çok gerisinde
ve kalibrasyonsuz kalıyor (SONUC13: D -42 / -13 / -47; normal eşikte 0,36-12,8 yanlış tespit/harita). İki karıştırmalı eğitim denendi, ikisi de bu üç koşulu **eğitimde içermedi**:
- Deney 12, kol A: eğitimde yalnız {geniş bant, ton}; zayıf üç koşulda giderilme yok (SONUC12).
- Deney 17, ikincil: eğitimde yalnız beş yeni tür; kalibrasyon yalnız chirp_hizli'de düzeldi (SONUC17).
Deney 12'nin **A2 kolu (bir aile dışarıda) hiç çalıştırılmadı.** Bu deney ikisini kapatır: (i) bilinen tüm bozucu aileleri eğitimde görülünce zayıflık kapanıyor mu (dağılım içi);
(ii) bir aile eğitimden çıkarılınca ağ o aileye genelleşiyor mu (asıl soru; "görüldüğü için çözüldü" ile "dayanıklı" ayrı şeylerdir).
Hiçbir sayı bu yazılırken yeni görülmedi; bilinenler SONUC8, 12, 13, 14, 17'dir.

## Ortak düzen

- Değerlendirme (deney14/17 ile aynı): `veri3/f28`, 16 anten, 1000 eşik ("kal", saldırısız) + 1000 test sahnesi/koşul; harita başına **0,01** yanlış tespit; D = ağ (3 tohum ort.) - havuzun en iyisi; %95 aralık 1000 yeniden örnekleme (sahne düzeyi); K = D(ağ X) - D(temel GPU) eşleşik.
- **Koşullar (12):** saldırısız, geniş bant, kısmi bant, ton (ana dört); darbeli, menzil şeridi, Doppler şeridi (zayıf üç); chirp_yavas, chirp_hizli, darbe_50, darbe_25, tepkili (yeni beş).
- **Havuz:** ana ölçü h14 (6 eski klasik + 4 ayarlı uyarlanabilir + 4 ayarlı klasik; ayarlar d11/d14'ten **dondurulmuş**). Dört ana ve beş yeni koşulda h14 önbellekten gelir. Zayıf üç koşulda h14 henüz hesaplanmadı; hesaplanır (aynı kod, aynı ayar).
  **Önceden belirlenmiş yedek:** bu hesap tutarsız ya da çok pahalı (>8 saat) çıkarsa zayıf üç koşul h6 havuzuyla raporlanır ve bu açıkça yazılır (karar kuralı aşağıda aynı kalır).
- Eğitim: `ikinci.ag_kur` ağı, `deney2.egit` tarifi (12 tur, Adam 3e-3), **tohumlar 1, 2, 3**, çökme denetimi (eğitimden sonra saldırısız haritada çıktı sd <= 1e-4 ise tohum+30 ile bir kez yeniden). **Fark yalnız donanım:** eğitim ve ağ çıkarımı CUDA'da (RTX 4060), klasik dedektörler CPU'da. Eğitim sahneleri veri2 `egitim` (3000 temel sahne x **4 yeniden gürültü/karıştırma çekimi = 12000 sahne**), karıştırıcı kanalları veri2 `jammer` (test kanalları veri3'ten, ayrık). Değerlendirme sahneleri eğitimde ve ayarda kullanılmaz.
- **GPU belirlenimciliği:** `cudnn.benchmark=False`, `cudnn.deterministic=True`; yine de CPU eğitimiyle bire bir aynı sayı beklenmez (aşağıda tutarlılık denetimi).

## Kollar (hepsi 3 tohum; toplam 15 eğitim)

| Kol | Eğitim verisi (12000 sahne) |
|---|---|
| **B (temel, GPU)** | 12000 sahnenin hepsi saldırısız. Karşılaştırma ağı (kayıtlı CPU ağlarının GPU karşılığı). |
| **T (tam karışık)** | ~%50 saldırısız, ~%50 on bir aileden eşit olasılıkla (geniş bant, kısmi bant, ton, darbeli, menzil şeridi, Doppler şeridi, chirp_yavas, chirp_hizli, darbe_50, darbe_25, tepkili): aile başına ~540 sahne. Eski altı aile `deney2.sahne_rd`, yeni beş aile `uret17.sahne_rd17` ile; JNR U(0,15) dB (eski/yeni koşullarla aynı tanım). |
| **L_darbeli** | T'nin aynısı, **darbeli çıkarılmış** (on aile). |
| **L_doppler** | T'nin aynısı, **Doppler şeridi çıkarılmış**. |
| **L_chirp** | T'nin aynısı, **chirp_hizli çıkarılmış** (chirp_yavas içeride kalır: komşu aile; bu sınama kolaylaştırır, yazılır). |

Aile başına sahne sayısı kollar arasında değil, T içinde ~540; L kollarında çıkarılan ailenin payı öbür ailelere dağılır (~600). Saldırısız oran hep %50.

## Tutarlılık denetimi (karardan önce)

B (GPU) ile kayıtlı CPU ağlarının (tohum 1-3; SONUC13/14/17'deki temel) D değerleri ana dört ve yeni beş koşulda karşılaştırılır. **Donanım farkı yok sayılır** eğer ortalama |D(B) - D(CPU)| <= 3 puan ve hiçbir koşulda > 6 puan.
Aksi halde rapor B'yi "donanım etkisiyle değişen temel" diye işaretler ve **tüm K'ler yalnız B'ye göre** yorumlanır (CPU sayılarıyla karıştırılmaz). Her iki durumda da karar B'ye göredir.

## Ölçüler ve etiketler (koşul ve kol başına)

Kalibrasyon: kal eşiğiyle test yanlış tespiti/harita; 0,005-0,02 "sağlıklı" (SONUC13/17 ile aynı), dışı "kayma". Her koşulda ağın (3 tohum ort., min-maks) ve havuz en iyisinin yt'si yazılır.
- **"kapandı":** D >= 0 (nokta) **ve** kalibrasyon sağlıklı.
- **"kısmen":** kapandı değil, ama K >= 10 (B'ye göre) **ve** kalibrasyon sağlıklı.
- **"kapanmadı":** diğerleri.
Ek (karara girmez): D(0,03), D(0,1); eşit yanlış tespitte D; G (0,1 -> 0,01 düşüşü); tohum başına yakalama; kal-eşiği ölçüsü (yalnız kalibrasyonla birlikte okunur).

## Karar kuralı

- **P1 (dağılım içi, T):** zayıf üç koşulda "kapandı" sayısı c. c = 3 -> "tüm aileler görülünce zayıflık kapanıyor"; c = 1-2 -> "kısmen"; c = 0 -> "karışık eğitim yeterli değil (eğitimde görülse bile)". Yeni beş koşul da aynı etiketlerle yazılır, S'ye girmez.
- **P2 (ana dörde maliyet, T):** dört ana koşulun ortalama K'sı >= -3 ve hiçbiri < -6 ise "maliyet yok"; aksi halde "maliyetli" ve nerede olduğu yazılır.
- **P3 (genelleme, asıl ölçü):** her L kolunda çıkarılan ailenin etiketi ("kapandı/kısmen/kapanmadı"). g = "kapandı" sayısı (3 üzerinden). g >= 2 -> "çok aileli eğitim görülmemiş aileye de genelliyor"; g = 1 -> "aileye bağlı"; g = 0 -> "genelleme yok, kapanma yalnız görülen ailelerde". "Kısmen" sonuçları ayrıca adıyla yazılır, g'ye girmez.
- Makaleye yalnız **P1+P3 birlikte** girerse anlamlıdır: P1 tek başına "görüldüğü için çözüldü" demektir ve zero-shot dayanıklılık iddiasına dönüştürülmez.

## Beklentilerim (yazılırken)

| Ölçü | Beklenti | Olasılık |
|---|---|---|
| Tutarlılık: B ile CPU temel arası ort. |ΔD| <= 3 | tutar | ~%75 |
| P1: c = 3 / 1-2 / 0 | zayıf üç koşulda T eğitimde gördüğünden; AMF'nin şerit koşullarında güçlü olması riski | %50 / %35 / %15 |
| P2: "maliyet yok" | çeşitlilik ana dörtte küçük kayıp yapabilir (deney 12 A: yok, 17: yok) | ~%70 |
| P3: g = 0 / 1 / 2-3 | görülmemiş tek aile; en olası genelleme chirp_hizli (geniş bant + chirp_yavas içeride) | %35 / %40 / %25 |
| L_darbeli "kapandı" | blok yapı eğitimde yok; darbe_50/25 (periyodik) içeride ama farklı | ~%25 |
| L_doppler "kapandı" | tek Doppler çizgisi; Doppler yapısı başka ailede yok | ~%20 |
| L_chirp "kapandı" | chirp_yavas ve geniş bant içeride | ~%45 |

## Sınırlar (önceden)

- Tek sahne (cadde), 28 GHz, 16 anten; on bir aile hepsi parametrik sinyal modeli, gerçek bozucuyu temsil etme iddiası yok; "görülmemiş" aile aynı üreteç ailesinden **çıkarılmış** bir ailedir (gerçekten alakasız bir tür değil). Komşu aileler (örn. chirp_yavas/chirp_hizli) genellemeyi kolaylaştırır.
- Üç çıkarma kolu (11 aileden); öbür aileler çıkarılmadı; her çıkarma tek tohum kümesi (3 tohum), aralıklar yalnız sahne örneklemesini kapsar, tohum belirsizliğini kapsamaz.
- Aile başına ~540 sahne; yetersiz olursa sonuç "veri azlığı" ile karışabilir; bu dış kontrolsüz (aile başına sahneyi artıran ek kol yok).
- Dedektörler yeni türlere/zayıf ailelere özel ayarlanmadı (h14 dondurulmuş); karışık eğitim ağa bilgi verirken dedektöre vermez: karşılaştırma ağ lehine yanlıdır, yazılır.
- Eğitim miktarı B/T/L'de eşit (12000 sahne) ama CPU'daki kayıtlı ağlardan (6000) farklı: B bu yüzden ayrı eğitilir.
- GPU ile CPU sayıları bire bir aynı değildir; tutarlılık denetimi yukarıda.
- Makine ortak olabilir; eğitim tek GPU'da sıralı, klasik hesaplar en çok 4 işçi süreç.
