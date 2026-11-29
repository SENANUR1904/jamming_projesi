# INCELEME 08a: ISAC yenilik taraması, tam metni indirilen çalışmalar

Okuma notu: Hepsi `pdftotext` çıktısından, hedefli bölümlerle okundu; hiçbiri baştan sona okunmadı (`kismi`). Metinlerde talimat benzeri içerik için yapılan anahtar kelime taramasında eşleşme çıkmadı. Aynı klasördeki ITU M.2160, Ekin ISAC tutorial ve `ISAC_TEKNIK_TEMEL.md` bu taramaya ait değil, burada incelenmedi.

### 1. Federated learning empowered reliable jamming detection in the context of heterogeneous wireless ad-hoc networks (Meftah, 2026, ÉTS tezi) — `2026_meftah_fl-jamming-detection-isac-thesis.pdf`
- **Tür:** yöntem (doktora tezi; Bölüm 6 = ISAC çift tehdit jamming, IEEE Systems Journal 2026 makalesine karşılık gelir)
- **Problem ve hedef:** SAG-ISAC ağında hem UE haberleşmesini hem UAV algılamasını hedefleyen "dual-threat" jammer'ın dağıtık tespiti.
- **Veri / sinyal:** Simülasyon (MATLAB), toplam 50,000 dalga biçimi, %80/%20. UE'ler SCF, UAV'ler TFD temsili; girdi (124, 62, 1). Kamuya açık veri/kod: metinde bulunamadı.
- **Jammer türleri ve güç aralığı:** Algılamada darbe-hizası kaydırılmış taklit sinyal; haberleşmede veri sembolüne ölçekli girişim. Meşru sinyale benzerlik α ∈ [0, 1]. SJNR ekseni şekillerde (-20 dB'den başlıyor).
- **Yöntem:** ReFDRL: yerel ViT (≈8.18×10^5 parametre), federe birleştirme, TFD/SCF dallarının ağırlıkları DQL ile. İkili (jammed/unjammed) denetimli. Her cihaz kendi görüşüyle karar verir; birleşme model parametresi düzeyinde.
- **Ana sonuçlar:** Yalnız-SCF algılama jamming'inde zayıf, yalnız-TFD haberleşmede tutarsız, birleşik model daha iyi (Şek. 6.6; sayılar düz metinde okunaksız). Karşılaştırmalar: ISAC-VAE (Arcangeloni), ISAC-GAN, ISAC-AIRS (Şek. 6.9-6.10).
- **Açık-küme / bilinmeyen saldırı:** hayır (Bölüm 6'da). Yazar 7.2.2'de açıkça gelecek iş yazıyor: "Open-set recognition could also be investigated to enable the model to identify signals".
- **5G/6G unsurları:** ISAC, NTN/HAPS/UAV, MIMO beamforming, federe öğrenme.
- **Sınırlılıklar:** Yazar: yalnız simülasyon, gerçek deney gerekli. Bizim gözlem: aynı olayın iki görüşü eşlenmiyor; yanlış alarm kalibrasyonu yok (ROC/FPR raporu var).
- **Bizim projeyle ilişkisi:** rakip (K1, K3). Farkımız: aynı karede eşli iki görüş, bilinmeyen aile, yalnız normal ile eğitim ve kalibrasyon.
- **Okuma:** kısmi (6.2, 6.3.3, 6.3.6, 6.5, 7.2) · güven: yüksek

### 2. Integrated Sensing and Communication for Joint GPS Spoofing and Jamming Detection in Vehicular V2X Networks (Krayani ve ark., 2023) — `2023_krayani_isac-gps-spoofing-jamming-detection-v2x.pdf`
- **Tür:** yöntem
- **Problem ve hedef:** RSU'da V2I bağlantısına jamming ve GPS spoofing'in birlikte tespiti.
- **Veri / sinyal:** Simülasyon; araç yörüngeleri Lankershim veri kümesinden, N = 2 araç; RF sinyali + konum/yörünge. "Algılama" radar yankısı değil, konum/yörünge bilgisi.
- **Jammer türleri ve güç aralığı:** Jammer gücü 20-40 dBm.
- **Yöntem:** Coupled GDBN; normal durumda öğrenilen RF-yörünge ilişkisi, IM-MJPF ile tahmin-gözlem sapması (anomali işaretleri).
- **Ana sonuçlar:** Jammer tespit olasılığı "near 1"; spoofer yüksek tespit, sıfır yanlış alarm (Şek. 12-13; tablo yok).
- **Açık-küme:** kısmi (normalden sapma temelli; saldırı sınıfı dışarıda bırakma deneyi yok).
- **5G/6G unsurları:** ISAC, V2X, 6G.
- **Sınırlılıklar:** Yazar: iki araçtan fazlası, farklı kanal/modülasyon gelecek iş.
- **İlişki:** benzer (K3: iki gözlem akışının ortak modellenmesi; normal-only). Fark: radar range-Doppler yok.
- **Okuma:** kısmi · güven: orta

### 3. Multi-Domain Security for 6G ISAC: Challenges and Opportunities in Transportation (Keskin ve ark., 2025; arXiv 2511.16316) — `2025_keskin_multi-domain-security-6g-isac.pdf`
- **Tür:** derleme/vizyon
- **Problem ve hedef:** ISAC'a özgü güvenlik açıkları ve alanlar arası (siber-fiziksel, PHY, protokol) savunma çerçevesi.
- **Veri / sinyal:** İki küçük vaka çalışması (PLA+kriptografi; anahtar üretimi), jamming tespiti deneyi yok.
- **Jammer türleri:** Genel olarak spoofing/jamming/pilot contamination.
- **Yöntem / sonuç:** Mevcut ISAC ölçümleriyle çapraz kontrol önerisi; örn. Doppler'den çıkarılan hız ile bildirilen yörüngenin çelişmesi. PLA vaka çalışmasında beklenen karmaşıklık HLA-only'nin yaklaşık %50'si.
- **Açık-küme:** hayır.
- **5G/6G:** ISAC, RIS, 6G.
- **Sınırlılık:** Çapraz kontrol kavramsal; deneysel doğrulama yok (jamming için).
- **İlişki:** destekleyici (K3 fikri kavramsal olarak zaten yazılmış).
- **Okuma:** kısmi · güven: orta

### 4. Out-of-Distribution Detection in Wireless Multimodal Foundation Models for 6G ISAC (Farzanullah ve ark., 2026; arXiv 2607.21455) — `2026_farzanullah_ood-detection-wireless-fm-isac.pdf`
- **Tür:** yöntem
- **Problem ve hedef:** Kablosuz çok-kipli temel modelde ortam kayması (OOD) tespiti. Saldırı/jamming konusu değil.
- **Veri:** DeepVerse6G simülasyonu; ID = O1 (otoyol), OOD = Carla-Town1; kipler: kamera + CSI.
- **Yöntem:** Baz istasyonu prototipleri, sıcaklık ölçekli skor.
- **Ana sonuçlar:** AUROC 0.8824, FPR95 ≈ 0.46; ablasyonda CSI-only AUROC ≈ 0.67, image-only ≈ 0.83, birleşik daha iyi.
- **Açık-küme:** kısmi (ortam OOD).
- **5G/6G:** ISAC, AI-native, temel model.
- **İlişki:** yöntem ödünç (iki kipte ablasyon + FPR95 raporlama).
- **Okuma:** kısmi · güven: orta

### 5. Analysis and Detection of RIS-based Spoofing in ISAC (Shui, Chou, Saad, Chen, 2025; arXiv 2508.18100) — `2025_shui_ris-spoofing-detection-isac.pdf`
- **Tür:** yöntem (saldırı analizi + savunma)
- **Problem:** Kötücül RIS'in RSU algılamasını (Doppler, AoD) aldatması ve sahte yörüngenin tespiti.
- **Veri:** Simülasyon; 28 GHz, Nt = Nr = 32; yörünge kümesi.
- **Yöntem:** STL tabanlı nöro-sembolik tespit; yalnız normal yörüngelerden (one-class), kümeleme ile sözde etiket.
- **Ana sonuçlar:** %74.17 doğruluk; derin kümeleme kıyasına göre %53.34 iyileşme.
- **Açık-küme:** kısmi (saldırı verisiz öğrenme; tek saldırı ailesi).
- **5G/6G:** ISAC, RIS, mmWave.
- **İlişki:** benzer (normal-only, algılama aldatması); haberleşme görüşüyle birleştirme yok.
- **Okuma:** kısmi · güven: orta

### 6. Physical Sensing Verification for Cognitive ISAC against UAV Spoofing via Digital Twins (Natanzi, Tang, 2026; arXiv 2611.08658) — `2026_natanzi_physical-sensing-verification-isac-spoofing.pdf`
- **Tür:** yöntem
- **Problem:** Replay/relay ile sahte drone; dijital ikizin öngördüğü duvar yankısıyla doğrulama.
- **Veri:** Ray-tracing; 12 kalibrasyon, 24 tutulan geometri; kod: github.com/CLIS-WPI/isac-wall-pilot.
- **Yöntem:** Ön-kayıtlı (pre-registered) eşik protokolü.
- **Ana sonuçlar:** Aktif prob: gerçek hedef %99.8, replay kabulü %5.3 (sınır %5; INCONCLUSIVE). Pasif alıcı kontrolü: tüm tutulan gerçek hedefler kabul, replay kabulü yok; eşiksiz AUC 1.000.
- **Açık-küme:** hayır.
- **Sınırlılıklar:** Çoklu/dizili relay, kötücül RIS, hareketli hedef, haberleşme kullanıcıları modellenmemiş.
- **İlişki:** destekleyici; ön-kayıt ve geometri bazlı güven aralığı örnek alınabilir.
- **Okuma:** kısmi · güven: yüksek

### 7. Integrating Communication, Sensing, and Security: Progress and Prospects of PLS in ISAC Systems (Aman ve ark., 2025; arXiv 2505.05090) — `2025_aman_pls-isac-survey.pdf`
- **Tür:** derleme
- **Kapsam:** ISAC PHY güvenliği; gizlilik, örtülülük, sensing spoofing.
- **Bildirilen boşluk:** Algılamaya aktif saldırılar için "development of robust and flexible sensing mechanisms that can combat such active attacks"; ML bölümünde haberleşme veya algılama verisinde AE/kümeleme ile anomali tespiti öneriliyor ve farklı ISAC yapılandırmalarına genelleme sorunu belirtiliyor.
- **Açık-küme:** hayır.
- **İlişki:** arka plan.
- **Okuma:** kısmi (Bölüm IV) · güven: orta

### 8. Security in the Era of Perceptive Networks (Thapa, Nepal, 2026; arXiv 2601.01455) — `2026_thapa_isac-security-taxonomy.pdf`
- **Tür:** derleme
- **Kapsam:** ISAC tehdit/savunma taksonomisi.
- **İlgili içerik:** Range-Doppler haritası ve CSI üzerinde CNN ile anomali tespitini savunma olarak anıyor; açık problemlerde RF anomali dedektörleri için sertifikalı dayanıklılık.
- **Açık-küme:** hayır.
- **İlişki:** arka plan.
- **Okuma:** kısmi · güven: orta

## Bu grubun genel gözlemleri
1. ISAC'ta jamming/spoofing tespiti yeni bir konu başlığı değil.
2. Haberleşme + algılama temsillerinin birlikte kullanımı en az Meftah (SCF+TFD) ve Krayani'de (RF+yörünge) var.
3. İncelenen tam metinlerde saldırı ailesi dışarıda bırakma deneyi görülmedi.
4. Yalnız-normal öğrenme Krayani ve Shui'de (ve 03 klasöründeki Arcangeloni'de) var.
5. Yanlış alarm kalibrasyonu en titiz biçimde Natanzi'de (ön-kayıt); ancak o eşiklerin bir kısmı saldırı kalibrasyon verisini de kullanıyor.
6. Kip birleştirmenin kazancı Farzanullah'ta ablasyonla gösterilmiş (saldırı değil, ortam kayması).
7. Hepsi simülasyon; ISAC jamming için donanım kanıtı bu grupta yok.
8. Meftah tezi open-set tanımayı gelecek iş olarak bırakıyor.
