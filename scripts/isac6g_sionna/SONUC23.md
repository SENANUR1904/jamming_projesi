# Hesap maliyeti: GPU gecikmesi ve bellek ölçümü (SONUC23)

Tarih: 1 Ocak 2027. Protokol ve beklentiler: `OLCUTLER23.md` (ölçümden önce yazıldı; yürütme notları sonradan). Kod: `maliyet23.py`, `adaptif2_gpu.py`. Ham çıktı: `cikti/d23/maliyet23.json/.log` (ikinci, **nihai** koşu) ve `maliyet23_kosu1.*` (ilk koşu).
Hakem maddeleri: H4-3 (GPU gecikme ve bellek), H2 küçük 8 (süre/FLOPs).

**Ortam:** RTX 4060 Laptop GPU (8 GB), Intel 16 mantıksal işlemci, torch 2.5.1+cu124, fp32, makine boş (CPU yükü %4), Windows. "Harita" = bir sahne (256 x 64 hücre, 16 anten), ham karmaşık menzil-Doppler girdisinden aynı boyda istatistik haritasına kadar. GPU süreleri sahne başına; veri aktarımı belirtilenlerde dahil.
**Uyarı:** sayılar bu uygulamaya aittir (numpy/scipy ve benim yazdığım GPU kodu; optimize edilmiş değil), algoritmik alt sınır değildir. GPU'da CUDA bağlamının kendi belleği (yaklaşık yüzlerce MB) ve sürücü ek yükü bellek sayılarına dahil değildir. Tek GPU, tek makine, iki ayrı koşu.

## Sonuçlar (nihai koşu; parantez içinde ilk koşu)

### Ağ (`ag_genel`: 37.857 parametre = 0,14 MB fp32, ~6,2e8 MAC ≈ 1,2 GFLOP/harita)

| Ölçüm | Aygıt | Küme | Süre (ms, ort ± std) | Harita başına | En yüksek GPU belleği (ayrılan) |
|---|---|---|---|---|---|
| G1 ağ çekirdeği (girdi GPU'da) | GPU | 1 | 0,63 ± 0,04 (0,74 ± 0,26) | 0,63 ms | 7 MB |
| G1 ağ çekirdeği | GPU | 8 | 2,90 ± 0,15 (2,95) | 0,36 ms | 92 MB |
| G1 ağ çekirdeği | GPU | 32 | 19,4 ± 0,1 (19,5) | 0,61 ms | 365 MB |
| G2b **uçtan uca, GPU'da ön işlem + ağ** (ham karmaşık RD girdisi, sonuç CPU'ya) | GPU | 1 | **3,06 ± 0,60** (4,32 ± 0,89) | 3,1 ms (~330 harita/s) | **24 MB** |
| G2a uçtan uca, CPU'da ön işlem + aktarım + GPU ağ | GPU | 1 | 24,4 ± 1,8 (26,2) | 24,4 ms | 9 MB |
| ağ hattı (CPU'da ön işlem + ağ) | CPU, 1 iş parçacığı | 1 | 34,7 ± 0,8 (35,6) | 34,7 ms | - |

G2a ile G2b çıktıları en büyük mutlak fark 3,8e-6 (çıktı aralığı 10) ile aynı: GPU'da yazılan ön işlem doğru. Küme 32'nin harita başına süresi küme 8'den yüksek (0,61 > 0,36 ms): bu GPU'da bu kümede evrişim çekirdeği seçimi/bellek sınırı; kesin nedeni araştırmadım.

### Klasik ve ayarlı uyarlanabilir dedektörler (aynı girdi, aynı koşul)

| Hat | GPU (ms, ort ± std) | GPU en yüksek bellek | CPU, 1 iş parçacığı (ms) |
|---|---|---|---|
| genel beyazlatma + CA-CFAR 15/7 (G4) | **2,74 ± 1,04** | 24 MB | 22,2 ± 0,9 (22,3) |
| komsu_satir_sutun (SS-beyaz + 3x3 + CA 15/7) | ölçülmedi (GPU kodu yok) | - | 54,6 ± 5,9 (56,2) |
| ayarlı AMF (genel, 25/9, açı 32) | 38,3 ± 6,9 (39,0) | 247 MB | 644 ± 9 (647) |
| ayarlı Kelly (ham, 25/9, açı 32) | 35,8 ± 1,5 (35,2) | 247 MB | 640 ± 8 (635) |
| ayarlı ACE (satir_sutun, 33/13, açı 32) | 40,1 ± 3,6 (38,0) | 254 MB | 713 ± 8 (707) |
| ayarlı mah (ham, 33/13) | 31,8 ± 1,4 (32,2) | 253 MB | 602 ± 7 (598) |

GPU uyarlanabilir dedektörlerin çıktısı CPU sürümüyle doğrulandı (göreli en büyük fark 5e-7 ... 9e-7, en büyük tepe aynı konumda, 2 sahne). GPU CA-CFAR çıktısı CPU ile göreli fark 2e-7.

## Ne diyor (yalnız ölçülenler)

- **GPU'da ağ hattı uçtan uca ~3 ms/harita (ilk koşuda 4,3) ve ~24 MB en yüksek bellek.** Ağ yalnız 0,14 MB parametre; çıkarım sırasında en yüksek bellek etkinleştirme haritalarından geliyor.
- **GPU'da ağ, klasik CA-CFAR hattından çok yavaş değil:** 3,1 ms (ağ) / 2,7 ms (CA-CFAR), aynı ön işlem (genel beyazlatma) ortak. CPU'da aynı kıyas 34,7 / 22,2 ms (**1,6 kat**, SONUC15'teki 1,7 kat ile tutarlı).
- **Ayarlı AMF/Kelly/ACE/mah GPU'da ağ hattından ~10-13 kat yavaş** (31,8-40,1 ms; ilk koşuda 7-9 kat, çünkü ilk koşuda G2b 4,3 ms çıktı) ve **~10 kat daha çok GPU belleği** (247-254 MB / 24 MB). CPU'da ~17-21 kat (600-713 ms / 34,7 ms). Yani ağın **ayarlı uyarlanabilir dedektöre göre çalışma maliyeti belirgin biçimde düşük**; ağın CFAR'a göre maliyeti ise GPU'da yaklaşık aynı, CPU'da 1,6 kat.
- GPU, CPU'ya göre ağ hattını ~11 kat (34,7 -> 3,1 ms), AMF'yi ~17 kat (644 -> 38 ms) hızlandırıyor.
- SONUC15'teki CPU sayıları (ağ hattı 106 ms, AMF ~2 s) **yüklü makinede (%67)** alınmıştı; bu sayılar boş makinede ~3 kat düşük. Oranlar tutarlı (ağ/CA 1,7 -> 1,6; AMF/ağ ~20 -> 17-21), mutlak değerler değil. Makalede mutlak süreler yeni ölçümle güncellenmeli.

## Beklentilerle karşılaştırma (OLCUTLER23'te yazılan)

| Beklenti | Gerçekleşen |
|---|---|
| G1 küme 1: 1-4 ms | **0,63 ms** (beklenenden hızlı) |
| G1 küme 32: 0,2-1 ms/harita | 0,61 ms (içinde) |
| G1 küme 1 bellek 20-150 MB | **7 MB** ayrılan (22 MB ayrılmış): beklenenden düşük |
| G2b 2-8 ms | 3,1 ms (ilk koşuda 4,3): içinde |
| G2a 60-90 ms | **24 ms**: beklenenden hızlı (ön işlem artık boş makinede ~20 ms) |
| G3 AMF 50 ms - 1 s | **32-40 ms**: beklenenden hızlı |
| G3, ağ hattının en az 10 kat yavaşı | 10-13 kat (nihai koşu), 7-9 kat (ilk koşu): sınırda; "en az 10 kat" iki koşuda tutarlı değil |
| C1 ağ hattı ~100 ms, CA ~63 ms | 34,7 ve 22,2 ms (makine yükü farkı; oran aynı) |
| C1 donmuş AMF'ler 1-4 s | 0,6-0,7 s |

Birkaç beklentim (mutlak süreler) fazla kötümserdi; bunun ana sebebi SONUC15'in yüklü makinede ölçülmüş olması ve GPU'nun bu iş yüküne iyi uymasıydı.

## Makale için (metni hoca yazar; öneri cümleler, yalnız ölçüme dayalı)

- "RTX 4060 dizüstü GPU'da, ham karmaşık menzil-Doppler girdisinden aynı boyda haritaya kadar ağ hattı harita başına yaklaşık 3-4 ms'de çalışmakta ve çıkarım sırasında en fazla yaklaşık 24 MB GPU belleği ayırmaktadır (ağ parametreleri 0,14 MB). Aynı ön işleme sahip CA-CFAR hattı yaklaşık 2,7 ms'dir."
- "Ayarlı uyarlanabilir dedektörler aynı GPU'da harita başına 32-40 ms ve yaklaşık 250 MB bellek gerektirmiştir (tek iş parçacıklı CPU'da 0,6-0,7 s)."
- Sınırlılık: "Ölçümler tek makine ve tek GPU üzerinde, numpy/PyTorch uygulamalarıyla yapılmıştır; optimize edilmiş bir uygulama süreleri değiştirebilir. Enerji, fp16 ve TensorRT ölçülmemiştir. Ayarlı dedektörlerin ayar maliyeti (1.890 ayarlık arama, ~3 saat) ve ağın eğitim maliyeti bu tabloda yoktur."
- Eski CPU sayılarını (SONUC15, yüklü makine) bu yenileriyle değiştirmek gerekir; makaledeki "GPU'da süre ölçülmedi" cümlesi artık geçersiz.

## Sınırlılıklar
- Tek GPU, tek makine; iki koşu (ikisi de boş makine). GPU saat hızı/güç modu sabitlenmedi (dizüstü GPU); G2b'nin iki koşu arasındaki farkı (4,3 / 3,1 ms) bunu gösteriyor.
- GPU'da yalnız CA-CFAR ve uyarlanabilir dedektörler için kod var; komsu_satir_sutun ve diğer CFAR türleri (GO/SO/OS) GPU'da ölçülmedi.
- AMF GPU kodu benim yazdığım, optimize edilmemiş bir sürüm; daha iyi bir uygulama farkı küçültebilir.
- Enerji, fp16, TensorRT, 32'den büyük küme ve CPU belleği ölçülmedi.

## Komut
`OMP_NUM_THREADS=1 python -X utf8 maliyet23.py` (torch-gpu ortamı). Commit/push yapılmadı.
