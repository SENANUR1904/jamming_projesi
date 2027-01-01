# Hesap maliyeti ölçümü: GPU gecikmesi ve bellek (ölçüm protokolü; ölçümden önce yazıldı)

Tarih: 1 Ocak 2027. Hakem maddeleri: H4-3 (GPU gecikme ve bellek), H2 küçük 8 (süre/FLOPs tablosu). Kullanıcı isteğiyle ve 4060 GPU'nun kullanımına izinle başlatıldı.
Bu bir **ölçümdür, karar ölçütü yoktur**; sonuç ne çıkarsa yazılır. Eski CPU ölçümü: SONUC15.md (GPU yoktu).

## Ne ölçülecek (makine boşken, CPU yükü < %25 doğrulanır; yük kaydedilir)

Donanım: RTX 4060 Laptop (8 GB), 16 mantıksal işlemcili Intel CPU, torch 2.5.1+cu124, fp32. "Harita" = bir sahne (256 x 64 hücre, 16 anten).

- **G1 ağ çekirdeği GPU** (`ag_genel`, girdi GPU'da): küme 1, 8, 32; CUDA olaylarıyla süre; ısınma 30, ölçüm 200; harita başına ms (ortalama, ortanca, %95); en yüksek GPU belleği (`max_memory_allocated`, ağırlıklar dahil) ve ayrılmış bellek (`max_memory_reserved`).
- **G2 ağ hattı GPU, uçtan uca (küme 1):** (a) mevcut kodla (CPU numpy genel beyazlatma + aktarım + GPU ağ), (b) **GPU'da yazılmış genel beyazlatma + log + medyan + ağ** (girdi ham karmaşık RD). (a) ile (b) çıktılarının farkı raporlanır (aynı olmalı, fp32 toleransı içinde).
- **G3 donmuş uyarlanabilir dedektörler GPU (`ayar_son.json`: AMF, Kelly, ACE, mah), küme 1:** `adaptif2.py`'nin aygıt-bilinçli kopyası (`adaptif2_gpu.py`, hesap aynı); CPU sürümüyle aynı çıktıyı verdiği 2 sahnede doğrulanır (göreli fark ve en büyük tepe konumu). Süre: ısınma 3, ölçüm 20; en yüksek bellek.
- **C1 CPU karşılaştırması** (aynı makine, aynı gün, tek iş parçacığı, `OMP_NUM_THREADS=1`): ağ hattı, genel beyazlatma + CA-CFAR 15/7 hattı, komsu_satir_sutun, dört donmuş uyarlanabilir dedektör (ısınma 2, ölçüm 6-15). CPU en yüksek bellek (psutil RSS farkı, yaklaşık).
- **Parametre ve MAC:** `maliyet15.py` ile aynı çözümsel yöntem (yaklaşık; donanım sayacı yok).

**Ölçülmeyecekler:** enerji, fp16/TensorRT, başka GPU, küme > 32, CUDA graph optimizasyonu. Uygulama hızı koda bağlıdır (numpy/scipy ve benim yazdığım GPU kodu en iyi optimize edilmiş değildir); bu yüzden sayılar "bu uygulamada" diye yazılır, algoritmik üst sınır olarak değil.

## Beklentim (ölçümden önce, düşük güven)

- G1 ağ çekirdeği, küme 1: **1-4 ms/harita**; küme 32: **0,2-1 ms/harita**. En yüksek GPU belleği: küme 1'de **20-150 MB** (etkinleştirme haritaları küçük: 32 kanal x 256 x 64 x 4 B ~ 2 MB/katman).
- G2(b) GPU'da uçtan uca: **2-8 ms**; G2(a) (ön işlem CPU'da) ~ **60-90 ms** (ön işlem baskın, SONUC15'te 58 ms).
- G3 AMF/Kelly/ACE GPU: **50 ms - 1 s/harita** (16384 adet 16x16 karmaşık özayrışım); GPU CPU'dan hızlı beklenir ama ağ hattının en az **10 kat** yavaşı. mah benzer.
- C1 CPU: ağ hattı ~100 ms, genel beyazlatma + CA ~63 ms (SONUC15 ile ±%20 uyum beklenir); donmuş AMF'ler CPU'da ~1-4 s (pencere 25/33 kutu toplamı O(1) olduğundan eskisine yakın).
- Bu ölçümler ağın *çalışma* maliyetinin ayarlı AMF'den çok küçük olduğunu, ayar maliyetinin (1.890 ayarlık arama) ise ağda eğitim maliyeti (zaten SONUC15/ maliyet verisinde) olduğunu gösterecek; ama ağın CFAR'dan daha pahalı olduğu da değişmeyecek.

## Çıktı
`cikti/d23/maliyet23.json`, `cikti/d23/maliyet23.log`, `SONUC23.md` (Markdown tablo: ad, aygıt, küme, ms (ortalama ± std, ortanca), bellek, parametre, yaklaşık FLOP). Makaleye yazılacak cümleler SONUC23.md'de önerilir, metin hoca tarafından yazılır. Commit/push yalnız istenirse.

## Yürütme notları (1 Ocak 2027; ölçüm sırasında, sonuçlar görüldükten sonra yazıldı)

1. **Ekleme (G4):** ilk koşuda klasik hat yalnız CPU'da ölçülmüştü (ağ GPU'da, CFAR CPU'da: cihaz uyumsuz kıyas). İlk koşunun sonuçları görüldükten sonra "genel beyazlatma + CA-CFAR 15/7" hattı da GPU'da yazılıp (`maliyet23.py`, G4; CPU çıktısıyla doğrulandı) aynı koşulda ölçüldü. İlk koşu `maliyet23_kosu1.*` olarak saklandı, tüm sayılar aşağıdaki SONUC23'te iki koşulla birlikte verilir.
2. **Değişiklik:** C1 için "CPU en yüksek bellek" ölçülmedi (süreç başına güvenilir ölçüm yok); yalnız GPU belleği ve çözümsel büyüklükler raporlanır.
3. GPU'da en yüksek **ayrılmış** bellek satırı (`max_memory_reserved`), aynı süreçte önceki küme-32 ölçümünün önbelleğinden kalan değeri gösterir; güvenilir olan en yüksek **ayrılan** (allocated) bellektir.
