# Başarısız ağların kaydı ve yeniden eğitimin gerekçesi (H3-8)

Tarih: 1 Ocak 2027. Hakem cümlesi: *"Hangi ağların 'başarısız' olduğunu ve neden yeniden eğitildiğini de açıklayın."*
Kaynak: eğitim günlükleri (`cikti/*/*.log`, "deneme" satırları), `deney2.py`, `onar2.py`, SONUC2/19/20, OLCUTLER12/13/19/20 ve aşağıdaki denetim (`denetim26.py`). Yeni ağ eğitilmedi.
**Tür:** kayıt ve keşifsel denetim. Sayılar dosyalardan okundu; günlükte bulunmayan bir eğitim varsa bu kayıtta yoktur (sınırlılıklar bölümüne bak).

## 1. Özet

- Eğitilen ağların (aşağıdaki envanter: en az 93 eğitim) **yalnız ikisi "başarısız" sayıldı ve yeniden eğitildi**: deney 2'de `f28_4_3 ag_genel` (4 anten) ve deney 19'da `B tohum 3`. İkisi de farklı bir **başlangıç tohumuyla**, aynı tarif ve aynı eğitim verisiyle bir kez yeniden eğitildi; eski sonuçlar saklandı.
- **Manşet ağlar (`ag_genel`, 16 anten, 28 GHz, tohum 1–8) hiç yeniden eğitilmedi**; 8'i de eğitim günlüğünde "deneme 0"dır. Bu kayıtta yer alan hiçbir yeniden eğitim manşet sonucun (deney 3, 8, 11, 15, 22, 24) ağlarını etkilemedi.
- Her iki başarısızlık, eğitimde önceden yazılmış çöküş kuralının **yakalamadığı** türdendi ve **sonuçlar görüldükten sonra** fark edildi; yeniden eğitme kararı bu yüzden sonradan alınmış bir karardır (bölüm 3).

## 2. Envanter (eğitim günlüklerinden)

| Deney | Ağlar | Sayı | Yeniden eğitim (deneme > 0) |
|---|---|---|---|
| 1 | ilk Sionna sınaması (`deney_1–3.log`) | günlüklerde "deneme 0" | yok |
| 2 | f28 {4, 8, 16 anten} ve f7 {4, 16 anten} × tohum 1–3 × {ag_genel, ag_satir_sutun} | 30 | **1** (f28, 4 anten, tohum 3, ag_genel) |
| 5 | kampüs ağı tohum 1–3 × 2 varyant | 6 | yok |
| 8 | ag_genel, 16 anten, 28 GHz, tohum 4–8 (manşet ağları 4–8) | 5 | yok |
| 12 | A kolu tohum 1–3 | 3 | yok |
| 13 | artık ve U-Net mimarileri × tohum 1–3 | 6 | yok |
| 17 | yeni bozucu türleriyle eğitilen ağ, tohum 1–3 | 3 | yok |
| 19 | 5 kol × 3 tohum (B, T, L_darbeli, L_doppler, L_chirp) | 15 (+1 yeniden) | **1** (B tohum 3 → eğitim tohumu 33) |
| 20 | D20, H20, T20, TR20, TRa, TRb, c1 vb. (SONUC20.md: 24 ağ) | 24 | yok (denetim hiçbirinde tetiklenmedi) |
| 22, 24 | eğitim yok (deney 3–8'in 8 ağı aynen kullanıldı) | — | — |

Toplam: deney 1 hariç en az 30 + 6 + 5 + 3 + 6 + 3 + 16 + 24 = **93** eğitim; **2** başarısız/yeniden eğitilen.

## 3. İki başarısızlığın ayrıntısı

| | Deney 2: `f28_4_3 ag_genel` | Deney 19: `B tohum 3` |
|---|---|---|
| Ağ | 4 antenli giriş, ag_genel, tohum 3 | temel ağ (GPU'da eğitilen, 16 anten), tohum 3 |
| Belirti | saldırısız testte **yakalama 0,0 ve yanlış tespit 0,0** (ağ hep aynı değeri üretiyor); eski satır `f28_4_3.json.cokmus` | test/eşik sahnelerinin ~%70'inde **aynı değerde sabit bir "hayalet tepe"** (0,521) üretiyor, gerçek hedefler altında kalıyor, yakalama 0,0 |
| Ön kayıtlı kural yakaladı mı? | **Hayır.** Kodda (deney2.py) eğitim sonunda 20 eğitim haritasında çıktı sd > 1e-4 denetimi var; bu ağ onu geçmiş. | **Hayır.** Aynı sd ≤ 1e-4 denetimi; ağ eğitim haritalarında sağlıklı görünüyordu |
| Nasıl fark edildi | değerlendirme sonuçları görüldükten sonra (saldırısız testte 0 yakalama) | ilk koşunun tutarlılık denetimi başarısız oldu (ort. \|dD\| 19,6, eşik 3); tanı: 15 ağda "en sık maksimumun oranı" ölçüldü |
| Tanı ölçüsü | yakalama = 0 | en sık sahne-maksimumunun oranı: B3'te **0,70**, diğer 14 ağda **0,01–0,02** |
| Karar | aynı tarifle **farklı başlangıç** (`onar2.py`, dosya `f28_4_3_ag_genel_onarim.pt`) | **eğitim tohumu 33** ile bir kez yeniden (`egit_B3_yeniden.log`, hedef-ortanca logit +11,86, çıktı sd 3,47) |
| Karar ne zaman alındı | sonuçlar görüldükten sonra ("Sapmalar" bölümünde not) | sonuçlar görüldükten sonra ("bir kez yeniden dene" kuralının ruhuyla; SONUC19 "bu bir sapmadır" diyor) |
| Eski sonuç | saklı (`.cokmus`) | saklı (`sonuc_orijinal.json`, `karar_orijinal.md`, `egit_orijinal.log`, `B_3_orijinal.pt`) |
| Sonuca etkisi | yalnız 4 antenli satırlar; manşetle ilgisiz. 4 antenli ag_genel 0,01'de yakalama: 3 tohum ortalaması başarısızla **37,9**, yeniden eğitilmişle **56,6** (56,0 / 56,2 / 57,6) | deney 19 B kolunun ortalaması ilk koşuda 47,8'e düşmüştü; düzeltilmiş koşuda tutarlılık denetimi geçti (2,59 / 4,68) |

**Yeniden eğitimin yönü:** iki durumda da başarısız bir ağı sağlıklı bir ağla değiştirmek ağ lehine bir yönlü düzeltmedir. Bunu gizlemiyoruz: başarısız ağlar silinmedi, sayılar saklı ve yukarıda ortalamaya etkisi gösterildi. Yeniden eğitmeme seçeneği ağı haksız yere cezalandırırdı (donmuş bir ağ, eğitimin bir kusuru); ama kararı sonuçlara bakarak vermek yine de sonradan verilmiş bir karardır.

## 4. Çöküş denetimi, deney 20'den itibaren ön kayıtlı

Deney 20 ön kaydı (OLCUTLER20.md, satır 20): eğitim sonunda doğrulama sahnelerinde (a) çıktı sd ≤ 1e-4 **ya da** (b) sahnelerin ≥ %20'sinde harita maksimumu aynı hücrede ise ağ "ölü" sayılır ve tohum+30 ile bir kez yeniden eğitilir. (b) deney 19'daki arızadan sonra eklendi. 24 ağın hiçbirinde tetiklenmedi.

**Manşet ağlara geriye dönük denetim (`denetim26.py`, deney 24 test sahnelerinin ilk 200'ü):**

| tohum | çıktı sd | en sık maksimum oranı | sonuç |
|---|---|---|---|
| 1 | 1,73 | 0,015 | sağlıklı |
| 2 | 1,94 | 0,010 | sağlıklı |
| 3 | 2,18 | 0,010 | sağlıklı |
| 4 | 2,14 | 0,015 | sağlıklı |
| 5 | 2,09 | 0,020 | sağlıklı |
| 6 | 2,25 | 0,010 | sağlıklı |
| 7 | 1,74 | 0,010 | sağlıklı |
| 8 | 2,04 | 0,010 | sağlıklı |

Tohum başına karıştırıcısız yakalama (0,01 noktası) da bunu doğruluyor: deney 22'de 68,0–71,4, deney 24'te 63,1–70,5 (hiçbiri sıfıra yakın değil). Deney 24'te tohum 5'in yakalaması diğerlerinden belirgin düşük (test 63,1, ton 58,3; diğer tohumlarda 67–71 ve 61–66); bu bir çöküş değil, tohum değişkenliğidir ve 8 tohumun ortalamasına zaten dahildir.

## 5. "Başarısız" sayılmayan ama rapor edilmesi gereken ağ davranışları

Bunlar eğitim hatası değil, ağın kendi sınırlarıdır ve yeniden eğitilmediler:
- **Darbeli, menzil şeridi, Doppler şeridi:** ağ yalnız saldırısız veriyle eğitildi; bu koşullarda çöküyor (D −26 … −47, deney 22/24). Bunun eğitim kusuru değil tasarım sınırı olduğu ölçütlerde baştan yazılıydı.
- **Deney 20 D20:** çeşitli karıştırıcılı eğitim darbeli koşulda 3 tohumdan 2'sinde çöktü (yakalama 13,8 / 12,8 / 61,8). Yeniden eğitilmedi; sonuç olarak rapor edildi ve "tohuma çok bağlı" diye yazıldı.
- **`ag_satir_sutun` tohum kararsızlığı (deney 2):** 0,01 noktasında saldırısız test yakalaması tohumlar arasında 34,8–68,5 (f28_16: 54,5 / 65,3 / 68,5; f7_16: 34,8 / 66,3 / 66,1); ag_genel'de bu yayılma 71,2–73,9. Bunlar "başarısız" sayılmadı, ama satır-sütun varyantının tohum duyarlılığı yüksektir.

## 6. Hakem için önerilen açıklama (hocaya)

Bir tablo (bölüm 2) ve şu içerikte bir paragraf: "Toplam 93 eğitimden ikisi başarısız sayıldı (deney 2'de 4 antenli tohum 3, deney 19'da B tohum 3). Eğitim sonunda çıktı sapmasına bakan denetim ikisini de yakalamadı; biri sonuçlar görüldükten sonra, diğeri tutarlılık denetimi başarısız olunca fark edildi. İkisi de aynı tarif ve veriyle farklı başlangıç tohumuyla bir kez yeniden eğitildi; başarısız ağların sonuçları saklı ve rapor edilmiştir. Manşetteki 8 ağın hiçbiri yeniden eğitilmemiştir. Deney 20'den itibaren eğitim sonrası denetim (sd ≤ 1e-4 ya da sahnelerin ≥ %20'sinde aynı maksimum hücre) ön kayıtlıdır; manşet ağlara geriye dönük uygulandığında hiçbiri 'ölü' çıkmadı (en sık maksimum oranı 0,010–0,020)."

## 7. Sınırlılıklar

- Envanter eğitim günlüklerinden ve SONUC dosyalarından çıkarıldı; günlüğü bulunmayan veya silinmiş bir eğitim varsa burada yoktur. Deney 1'in günlüklerinde eğitim sayısını ayrıca saymadım.
- Geriye dönük denetim yalnız manşet 8 ağa uygulandı (önbellekteki ön işlenmiş veri varken); diğer deneylerin ağlarında (farklı anten sayısı, mimari, girdi) aynı denetim yeniden çalıştırılmadı. Onlar için güvence eğitim günlüklerindeki denetim ve deney sonuçlarındaki tohum tutarlılığıdır.
- f28_4_3'ün çöküşünün nedeni incelenmedi (ilk başlangıç tohumunun kötü olduğu dışında kanıt yok); B3'ünki de (kötü başlangıç ya da GPU eğitim farkı) ayrıştırılmadı.
