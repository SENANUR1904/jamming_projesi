# 6G ISAC'ta jamming/aldatma tespiti: teknik temel

Erişim tarihi: 26 Kasım 2026. Amaç: haberleşme + algılama gözlemlerini birlikte kullanan, bilinmeyen saldırı tespiti yapan, NumPy tabanlı (donanımsız) bir çalışma için fiziksel temel.

## 0. Güven etiketleri

| Etiket | Anlamı |
|---|---|
| **[K]** | Kaynak metni bu oturumda açılıp görüldü |
| **[İ]** | İkincil kaynak veya yalnız arama özeti / sayfa özeti görüldü |
| **[T]** | Benim türetmem veya fiziksel akıl yürütmem (kaynakta doğrudan yazmıyor) |
| **[S]** | Bu oturumda küçük NumPy denemesiyle sınandı (tek tohum, tek senaryo; istatistiksel sonuç değil) |
| **[D?]** | Doğrulanamadı |
| **[Ö]** | Tasarım önerisi / seçim |

Köşeli numaralar (örn. [3]) en alttaki kaynak listesine gider.

## 1. 6G çerçevesi

### 1.1 ITU-R M.2160 (IMT-2030) **[K]** [1]

- M.2160-0 (Kasım 2023) IMT-2030 çerçevesini tanımlar. **Integrated Sensing and Communication** altı kullanım senaryosundan biridir. Diğerleri: Immersive Communication, Hyper Reliable and Low-Latency Communication, Massive Communication, Ubiquitous Connectivity, AI and Communication (altılı liste ITU WP 5D sayfasında da görüldü [2] **[İ]**).
- ISAC senaryosu: bağlı cihazların yanında bağlı olmayan nesneler hakkında da uzamsal bilgi veren geniş alan algılama; range/velocity/angle estimation, object and presence detection, localization, imaging, mapping yetenekleri.
- "Sensing-related capabilities" ayrı bir yetenek maddesidir; accuracy, resolution, **detection rate, false alarm rate** ile ölçülebileceği yazar. Bizim P_d / P_fa metriklerimiz bu dile oturur.
- Güvenlik tanımı bilgi ve ağların gizlilik, bütünlük, erişilebilirliğini kapsar; örnek olarak siber saldırıları sayar. Belgede "jamming" sözcüğü metin aramasında çıkmadı. Yani "M.2160 jamming tespitini ister" **denmemeli**.
- IMT-2030 için sub-1 GHz'den 100 GHz üstüne kadar bantlar öngörülür; M.2160 tek bir 6G bandı seçmez.

### 1.2 Aday bantlar

- WRC-27 gündem maddesi 1.7 (Resolution 256, WRC-23) IMT için çalışılan aralıklar: **4.4–4.8 GHz** (Region 1 ve 3), **7.125–8.4 GHz** (veya parçaları), **14.8–15.35 GHz** [3] **[İ]**. Bunlar tahsis edilmiş değil, **inceleme altındaki aday** bantlardır.
- "FR3" literatürde çoğunlukla 7–24 GHz üst orta bant için kullanılır [4] **[İ]**. 3GPP Rel-19'da 7–24 GHz kanal modeli ve ISAC kanal modeli (TR 38.901 cl. 7.9) çalışmaları yapıldığı ikincil kaynakta geçiyor [4][5] **[İ]**; TR metni açılmadı.
- mmWave (28 GHz) ISAC makalelerinde yaygın bir örnek taşıyıcıdır [6][7].

### 1.3 Makalelerde kullanılan örnek OFDM parametreleri

| Kaynak | f_c | Δf | Bant genişliği | Diğer | Etiket |
|---|---|---|---|---|---|
| Ekin tutorial, çalışılmış örnek [6] | 28 GHz | 120 kHz | N=1024 → 122.88 MHz | M=112, T_sym≈8.92 µs (CP≈0.59 µs dahil) | **[K]** |
| Arcangeloni vd., ISAC jamming tespiti [7] | 28 GHz | 120 kHz | K=500 (K·Δf=60 MHz, [T]) | QPSK, MIMO 50×50 | **[K]** |
| 5G NR gNB monostatik UAV algılama [8] | 4 GHz | 30 kHz | 100 MHz | PRS, comb 2, TR 38.901 Rel-19 senaryosu | **[K]** |
| Yildirim vd., WLAN sensing saldırısı [10] | 5 GHz | 78 kHz (80 MHz/1024, [T]) | 80 MHz | CP=64 örnek, M=128; **bistatik** | **[K]** |
| Argyriou, sahte hedef tespiti [11] | 802.11 | 312.5 kHz | 20 MHz | M=10 | **[K]** |

"6G ISAC için standart parametre" diye bir küme **yoktur**; bunlar örnek değerlerdir.

## 2. Monostatik OFDM-ISAC işlem hattı

### 2.1 Model **[K]** [6] (eş değer biçim [7][11])

n = alt taşıyıcı (0..N−1), m = OFDM sembolü (0..M−1), T = CP dahil sembol süresi, X[n,m] bilinen gönderilen sembol.

```
Y[n,m] = Σ_p α_p X[n,m] · exp(-j2π n Δf τ_p) · exp(+j2π f_D,p m T) + Z[n,m]
τ_p = 2 R_p / c            f_D,p = 2 v_p / λ   (v>0: yaklaşan, işaret kuralı [T])

D[n,m] = Y[n,m] / X[n,m]                       (reciprocal filtering)
RD[p,q] = | Σ_m Σ_n D[n,m] e^{+j2πnp/N} e^{-j2πmq/M} |²     (n'de IDFT, m'de DFT)
```

Köken: Sturm ve arkadaşlarının OFDM radar işleme çalışması (C. Sturm, E. Pancera, T. Zwick, W. Wiesbeck, IEEE Radar Conf. 2009) [6]'nın kaynakçasında bu zincir için atıflanıyor. Özgün makale ve Sturm & Wiesbeck 2011 **açılmadı** (**[D?]**: içerikleri).

Model varsayımları: gecikme CP içinde; Doppler kaynaklı ICI ihmal edilebilir; tutarlı CPI; |X[n,m]| ≠ 0. Küçük |X| gürültüyü büyütür (16/64-QAM'de önemli; QPSK'de yok) [6].

### 2.2 Çözünürlük ve belirsizlik sınırları **[K]** [6][5]

| Büyüklük | Formül |
|---|---|
| Bant genişliği | B = N Δf |
| Mesafe çözünürlüğü | ΔR = c / (2B) |
| Mesafe periyodiklik sınırı | R_unamb = c / (2 Δf) |
| CP kaynaklı doğrudan işlenebilir mesafe | R_CP = c T_CP / 2 |
| Hız çözünürlüğü | Δv = λ / (2 M T) |
| Azami belirsiz olmayan hız | \|v\| < λ / (4 T) |
| Yalnız comb-K referans işaretiyle algılama | R_max = c / (2 K Δf); T yerine referans tekrar periyodu |

R_unamb ile R_CP aynı şey değildir: ikincisi genellikle çok daha küçüktür. Ayrıca ICI için f_D ≪ Δf gerekir **[T]**.

[6]'nın örneği: ΔR≈1.22 m, R_unamb≈1.25 km, R_CP≈88 m, Δv≈5.4 m/s, |v|<300 m/s.

### 2.3 Tek antenle ne gözlenir, ne gözlenmez **[T]**

| Gözlenir | Gözlenmez / yapılamaz |
|---|---|
| Mesafe (gecikme), radyal hız (Doppler), genlik/faz, gürültü tabanı, zaman-frekans enerji deseni | Açı (AoA/AoD), 2B/3B konum, teğetsel hız |
| Çerçeveler arası iz tutarlılığı | Jammer yönü, uzamsal süzme/nulling, beamforming |
| Pilot/boş RE artıkları | Aynı (R,v) hücresindeki gerçek ve sahte hedefi uzamsal olarak ayırma |

Not: 28 GHz'de tek anten link bütçesi açısından gerçekçi değildir (pratikte dizi + beamforming). Simülasyonda link bütçesi yerine **RE başına SNR/JSR** doğrudan dB olarak verilmeli **[Ö]**. Monostatik algılama ayrıca full-duplex self-interference bastırma gerektirir [6][9].

## 3. Saldırı modelleri ve fiziksel imzalar

### 3.1 Sistem geometrisi (açıkça sabitlenmeli) **[Ö]**

```
              d_BU (uzak UE, downlink)
  [gNB: Tx + algılama Rx] ───────────────► [UE: haberleşme Rx]
        │  ▲                                     ▲
        │  └── hedef yankısı (iki yönlü, R)       │
        └───── [Jammer J] ───────────────────────┘
              d_J (gNB'ye)          d_JU (UE'ye)
```

```
Algılama:      Y_s[n,m] = hedefler(X) + clutter(X) + SI(X) + H_Js ⊙ J + Z_s
Haberleşme:    Y_c[n,m] = H_c ⊙ X + H_Jc ⊙ J + Z_c
```

- Haberleşme **downlink** varsayılır. Haberleşme uplink olsaydı iki "görüş" aynı alıcıda (gNB) olurdu; bu başka bir problemdir.
- UE'nin özniteliklerinin gNB'de birleştirilmesi için UE'den geri bildirim gerekir (gecikme, nicemleme). Simülasyon bunu ücretsiz sayar; makalede varsayım olarak yazılmalı **[T]**.

### 3.2 Neden aynı jammer iki alıcıda çok farklı görünür? **[T]**

Hedef yankısı iki yönlüdür (güç ∝ σ/R⁴; [7] denklem 8), jammer sinyali tek yönlüdür (∝ 1/d²). İzotropik antenlerle, aynı alıcı anten kazancında:

```
Algılamada:     J/S_s = (EIRP_J / EIRP_gNB) · 4π R⁴ / (σ d_J²)
Haberleşmede:   J/S_c = (EIRP_J / EIRP_gNB) · (d_BU / d_JU)²
```

Örnek: R=50 m, σ=1 m², d_J=50 m → J/S_s, EIRP oranından **≈45 dB yukarıdadır**. Jammer gNB'den 20 dB zayıf ve d_JU=d_BU ise: J/S_s ≈ +25 dB, J/S_c = −20 dB. Algılama bozulurken haberleşme neredeyse etkilenmez. Karşılığında 2B FFT, yankıya (gürültü jammer'ına değil) 10·log10(N·M) tutarlı işlem kazancı verir (N=1024, M=224 için ≈53.6 dB).

Sonuç: J/S_s ve J/S_c **bağımsız rastgele değil, geometriden** üretilmeli.

### 3.3 Saldırı kataloğu

#### A1. Barrage / algılamayı boğan gürültü
- Model: J[n,m] ~ CN(0, σ_J²), tüm bant, sürekli. Tanım: tam bant sürekli AWGN [12] **[K]**; "constant jamming" [13][14] **[K]**.
- Haberleşme: SINR düşer; EVM/BER ve boş RE enerjisi artar (yalnız UE'ye ulaşıyorsa).
- RD haritası: taban σ_J² ile yükselir, tepe/taban oranı düşer, zayıf hedef kaybolur. **[S]**: RE başına gürültüye göre 10 dB'lik jammer → taban +10.4 dB.
- Tek antenle NumPy: evet, tam.

#### A2. Aldatıcı sahte hedef: replay / DRFM benzeri (gecikme)
- Model: J[n,m] = β · X[n,m] · exp(−j2π n Δf τ_f) [7] **[K]**. DRFM: sinyali örnekleyip saklayan ve yeniden çalan sistem [7][15].
- Nedensellik **[T]**: jammer önce sinyali alıp sonra yayarsa görünen mesafe R_ghost = d_J + c·τ_proc/2 ≥ d_J. Sembolleri önceden bilen (pilot/standart eğitim dizisi) saldırgan için bu sınır geçerli olmayabilir. Rastgele veri sembolleri bilinemez; replay gerekir.
- Haberleşme: jammer UE'ye de ulaşıyorsa ek bir çok yollu bileşen gibidir. Gecikme CP içinde ve ek frekans kayması yoksa pilot tabanlı eşitleyici büyük ölçüde soğurur **[T]**. **[S]**: −10.5 dB'lik ek yol, 200 ns → EVM %8.0 → %9.1 (basit doğrusal interpolasyonlu kestirimci). Jammer yalnız radara yönelmişse UE etkilenmez; [15] bunu açıkça varsayar **[K]**.
- RD haritası: τ_f konumunda gerçek hedefe benzeyen yeni tepe. Taban yükselmez.
- Tek anten: üretilebilir. **Ayırt edilmesi ise temelde zor**: tam tutarlı replay bir gerçek hedefle aynı matematiğe sahiptir **[T]**.
- Literatürdeki ipuçları: [7] monostatik MIMO-OFDM'de yankı üzerinde VAE; P_fa=0.05'te P_d=0.93, SJR=27 dB'de; jammer daha zayıfladıkça başarım düşüyor; Doppler modellenmemiş **[K]**. [11] sahte hedefin Doppler ötesi **artık CFO** taşıdığını kullanıp GLRT uyguluyor **[K]** (iddia burada yeniden üretilmedi).

#### A3. Doppler / hız aldatma
- Model: J[n,m] = β · X[n,m] · exp(−j2πnΔfτ_f) · exp(+j2π f_J m T) [10] (yapay gecikme + Doppler) **[K]**.
- Haberleşme: UE'ye ulaşıyorsa zamanla değişen ek yol; EVM artışı f_J'nin pilot zaman aralığına oranına bağlı. **[S]**: −10.5 dB, 500 Hz → EVM %10.8; 3.7 kHz → %26.7 (kanal slot içinde sabit sayıldı; daha iyi kestirimci bunu azaltır). Gerçek UE hareketliliğiyle karışır **[T]**.
- RD: istenen (R, v) noktasında hareketli sahte hedef.
- Ek imza **[T]**: çerçeveler arası mesafe değişimi ΔR/Δt ile ölçülen Doppler hızı tutarsız olabilir. Dikkatli saldırgan bunu tutarlı yapabilir.
- Daha gelişmiş (kapsam dışı): jammer ile alıcının zaman/frekans senkronunu ele geçirme (bistatik) [10]; tam çerçeve kör replay ile sahte hedef/hedef gizleme [16] (**[İ]**, sayfa 403 verdi).

#### A4. Pilot-farkında / senkron-kontrol hizalı haberleşme jamming'i
- Model: J[n,m] yalnız (n,m) ∈ P (pilot RE'leri) üzerinde sıfır değil. [12]'de: hedef kullanıcının her slotta sabit bir sembolünde her ikinci alt taşıyıcı **[K]**. Varyant: pilot nulling (pilot RE'lerinde alınan enerjiyi sıfırlamaya çalışma) [13] (Clancy 2011'i aktarır) **[K]**; faz bilgisi gerektirdiğinden sim'de idealize olur **[T]**.
- Senkron/kontrol: 5G NR PSS/SSS ve kontrol kanalları hedeflenebilir; sahte PSS/SSS yaymak gürültü basmaktan verimli olabilir [17] **[K]**.
- Haberleşme: kanal kestirimi bozulur; az enerjiyle büyük EVM. **[S]**: RE'lerin %3.6'sını kaplayan pilot jamming → EVM %160 (barrage, tüm RE'lerde 10 dB daha zayıf güçle %56; güçler eşit olmadığından birebir kıyas değildir).
- RD **[T]**: algılama tüm gridi kullanıyorsa ve jammer gNB'ye de ulaşıyorsa etkisi RE oranı kadar seyreltilir (küçük taban artışı); algılama yalnız pilot/referans RE kullanıyorsa güçlü etkilenir. Jammer yalnız UE civarındaysa RD'de **hiçbir iz yok**.
- Tek anten: pilot jamming kolay. PSS/SSS ve senkron saldırıları zaman uzayı + senkron zinciri ister; yalnız frekans-uzayı simülasyonunda **temsil edilemez**.

#### A5. Reaktif jamming
- Model: J[n,m] = g[m] · W[n,m]; g[m]=1 yalnız jammer etkinlik algıladıysa (enerji/preamble), tepki gecikmesi sonrasında. Tanım [14][13] **[K]**: kanal boşken susar, iletim sezince yayar; tespiti daha zor olabilir.
- Haberleşme: sembol bazlı, patlamalı SINR düşüşü; ilk semboller temiz kalır.
- RD: yalnız aktif sembollerde artan gürültü → ortalamada taban artışı, görev oranına bağlı. Sembol bazlı artık enerjisinde basamak **[T]**.
- Not **[T]**: gNB sürekli yayın yapıyorsa "reaktif" ile "sürekli" aynılaşır. TDD/aralıklı trafik (boş slotlar) modellenmeli. Mikrosaniye düzeyi tepki gerçekte zordur [18] **[İ]**.
- Tek anten: evet (sembol çözünürlüğünde idealize).

#### A6. Ton ve süpürme (mevcut proje türlerinin ISAC karşılığı)
- Model: ton j(t)=A e^{j(2πf_J t+φ)}; süpürme: dar bantlı sinyalin merkez frekansı zamanla taranır [12] **[K]**, [13] **[K]**. OFDM'e dahil etmek için zaman örneklerini üretip sembol başına FFT almak gerekir (grid dışı ton sızıntısı böyle görünür).
- Haberleşme: ton → birkaç alt taşıyıcıda EVM/boş RE enerjisi; süpürme → zaman-frekans diyagonal çizgi.
- RD **(önemli ve sezgiye aykırı)**: reciprocal filtering rastgele X'e böldüğü için, veri sembolleriyle algılamada ton enerjisi haritaya **yayılır ve gürültü tabanı gibi görünür**. **[S]**: aynı toplam güçte ton ve barrage tabanı ≈10.4–10.6 dB yükseltti. Semboller her m'de aynı (tekrarlı pilot) ve ton fazı tutarlıysa taban değişmez, **sabit Doppler'de sırt** oluşur. Yani yalnız RD haritasından ton/barrage ayrımı yapılamayabilir; FFT öncesi alt taşıyıcı bazlı artık enerji gerekir.
- Tek anten: evet.

### 3.4 Görünürlük tablosu **[T]** (jammer konumu = kime güç ulaştırdığı)

Gösterim: ✔ belirgin, ~ zayıf/koşullu, ✘ görünmez.

| Saldırı | Jammer yalnız gNB'yi etkiliyor | Jammer yalnız UE'yi etkiliyor | İkisini de |
|---|---|---|---|
| A1 barrage | Alg ✔ / Hab ✘ | Alg ✘ / Hab ✔ | ✔ / ✔ |
| A2 gecikmeli sahte hedef | Alg ~ (tepe görünür ama gerçekten ayırmak zor) / Hab ✘ | anlamsız (radarda hayalet oluşmaz) | Alg ~ / Hab ✘~ (CP içinde soğurulur) |
| A3 Doppler aldatma | Alg ~ / Hab ✘ | anlamsız | Alg ~ / Hab ~ |
| A4 pilot-aware | Alg ~ / Hab ✘ | Alg ✘ / Hab ✔ | Alg ~ / Hab ✔ |
| A5 reaktif gürültü | Alg ✔ (görev oranına bağlı) / Hab ✘ | Alg ✘ / Hab ✔ | ✔ / ✔ |
| A6 ton/süpürme | Alg ~✔ (tabana yayılır) / Hab ✘ | Alg ✘ / Hab ✔ | ~✔ / ✔ |

"Yalnız X'i etkiliyor" = yönlü anten, büyük mesafe farkı veya engelleme. Tam sıfır değil, gürültü altı demektir.

### 3.5 "İki görüş birbirini tamamlar" hipotezi: dürüst değerlendirme **[T]**

**Makul olduğu yerler**
1. **Kapsama tamamlayıcılığı** (VEYA mantığı): gNB'ye yönelik saldırı yalnız algılamada, UE'ye yönelik saldırı yalnız haberleşmede görünür. Birleşik sistem tek görüşlü sistemlerin kaçırdığını yakalar. Bu neredeyse tanım gereği doğrudur; tek başına güçlü bir bilimsel bulgu değildir.
2. **Zamansal eş-oluşum** (gerçek sinerji adayı): jammer iki alıcıya da ulaşıyorsa (A1, A5, A6) iki tarafta zayıf ama eşzamanlı sapmalar birlikte daha güvenilir kanıt olur.
3. **Neden ayrımı / yanlış alarm azaltma**: UE'de EVM artışı var, gNB'de taban ve yankı tutarlıysa fading/hareket/engelleme veya UE yakını girişim olabilir. Bu ayrım ancak **zararsız anomaliler** de simüle edilirse sınanabilir.

**Şüpheli olduğu yerler**
1. Tam tutarlı gecikmeli replay (A2): tek antende gerçek hedeften ayırt edilemez; UE tarafı da makul bir çok yol görür. Birleştirme **mucize yaratmaz**.
2. UE kanalı ile gNB RD haritasının geometrik karşılaştırması: UE yolu bistatik, gNB monostatik; konum/açı bilinmeden hedefler eşlenemez. "UE'deki yankılar radardakiyle tutmalı" iddiası tek antende savunulmamalı.
3. Güç asimetrisi (3.2): algılama haberleşmeden çok daha kırılgan; çoğu senaryoda tek görüş baskın olabilir ve birleşik model tek görüşten **anlamlı iyi çıkmayabilir**, hatta skor birleştirme zayıf görüşün gürültüsü yüzünden kötüleşebilir.
4. Simülasyonda kazanç "kendi kendini doğrulayabilir": iki görüşün J/S'leri bağımsız çekilirse veya jammer'a yapay imza (ör. CFO) eklenirse sonuç varsayımın yansıması olur.

Önerilen hipotez ifadesi: "Birleştirme her saldırıda daha iyidir" yerine **"Saldırı türü ve konumu önceden bilinmediğinde, iki görüşlü dedektör aynı P_fa'da en kötü durum P_d'sini tek görüşlülere göre yükseltir."** Olumsuz sonuç da raporlanabilir olmalı.

## 4. Öznitelikler ve birleştirme **[Ö]**

Alıcı gerçek hayatta veri sembollerini bilmez. Haberleşme öznitelikleri yalnız **pilot, boş RE ve decision-directed** büyüklüklerden hesaplanmalı; gerçek X ile EVM hesaplamak etiket sızıntısına benzer.

### Haberleşme görüşü (UE)
| Öznitelik | Tanım | Yakalaması beklenen |
|---|---|---|
| Boş RE enerjisi | ort. \|Y_c[n,m]\|², (n,m)∈boş küme | A1, A5, A6 (veri üstünde bağımsız girişim) |
| Pilot artığı | ort. \|Y_p − Ĥ X_p\|² (kestirim pilotlarından ayrı tutulan pilotlarda) | A4, A1 |
| Decision-directed EVM | √(ort. \|X̂−dec(X̂)\|²) | genel; düşük SNR'de doygunlaşır |
| Alt taşıyıcı / sembol bazlı artığın max/medyanı, kurtosis | zaman-frekans yoğunlaşması | A6, A5, A4 |
| Pilot/boş-RE enerji oranı | pilot hizalı enerji | A4 |
| Gecikme profili: etkin tap sayısı, delay spread, çerçeveler arası kanal değişimi | IFFT(Ĥ) | A2, A3 (zayıf) |

Boş (sessiz) RE kullanan jamming tespiti örneği: pseudo-random subcarrier blanking + GLRT [19] **[İ]** (özet). Sabit boş konumlar akıllı jammer tarafından öğrenilebilir.

### Algılama görüşü (gNB)
| Öznitelik | Tanım | Yakalaması beklenen |
|---|---|---|
| RD gürültü tabanı | medyan(RD) dB | A1, A5, A6 |
| Tepe/taban oranı | max − medyan (dB) | maskeleme |
| CFAR tepe sayısı, yeni/kaybolan tepe | CA/OS-CFAR | A2, A3, maskeleme |
| Hedef tutarlılığı | \|ΔR/Δt − v_Doppler\|, genlik sıçraması, iz sürekliliği | A2, A3 |
| Alt taşıyıcı ve sembol bazlı artık enerji (varyans/kurtosis) | D − (tespit edilen tepelerin yeniden sentezi) | A6, A5, A4 |
| Sessiz RE/sembol enerjisi | gNB'nin yaymadığı RE'ler (self-interference de yoktur) | A1, A5, A6 |
| RD entropisi | normalize RD | genel |

### Birleştirme
1. **Ortak vektör (early fusion):** iki öznitelik vektörü ölçeklenip birleştirilir → tek Isolation Forest / one-class SVM / autoencoder.
2. **Skor birleştirme (late fusion):** her görüşte ayrı dedektör; skorlar temiz doğrulama kümesinde p-değerine çevrilir; min-p (VEYA benzeri), toplam veya Fisher. Fisher bağımsızlık varsayar; ortak çevre yüzünden bu bozulabilir.
3. **Denetimli üst katman** (Random Forest, lojistik regresyon): yalnız "bilinen saldırı" referansı olarak; bilinmeyen saldırı iddiası **leave-one-attack-out** ile sınanmalı.

Eşik her yöntem için aynı hedef P_fa'da, yalnız temiz doğrulama verisiyle seçilmeli.

## 5. Araçlar ve veri

| Araç / veri | Durum | Not |
|---|---|---|
| **Sionna 2.2.0** | PyPI: 29 Eylül 2026, Python ≥3.11, Apache-2.0 [20] **[İ]** (sayfa özeti) | v2.2.0 ISAC desteği ekledi: Sionna RT'de RCS modülü, TR 38.901 hedef modelleri, RCSSolver; `sionna.phy.isac` modülü [21]. PHY modülü sayfa özetine göre şimdilik **yardımcı fonksiyonlar** (steering_vectors, angular_delay_doppler_spectrum, çizim). Hazır jamming/dedektör yok (görülmedi) |
| **OpenISAC** | github.com/zhouzhiwen2000/OpenISAC [22] **[K]** (makale) | Gerçek zamanlı OFDM-ISAC, C++ + Python, SDR odaklı; donanımsız projede referans kod olarak |
| **OFDMA spectrum anomaly dataset** (Schösser vd.) | Zenodo 10.5281/zenodo.24004707, CC BY 4.0, ≈27.3 GB, v2 6 Kasım 2026 [23]; kod: github.com/akdd11/ofdma-spectrum-anomalies-simulation [12] | 20 000 örnek spektrogram, 21 dağıtık algılayıcı, 5 jammer (barrage, sweep, random-hop tone, deceptive, pilot). **Radar yankısı / RD verisi değil**; haberleşme spektrum izleme |
| messolonghi-isac-dataset | GitHub [24] **[İ]** | Bistatik ISAC range-Doppler yamaları; arama özetine göre jamming etiketi yok |
| **Açık ISAC jamming veri seti** (eşli haberleşme + RD) | **Bulunamadı** | İki arama ile bulunamaması "yoktur" kanıtı değildir |

Öneri: çekirdek simülatörü NumPy ile kendiniz yazın (≈200 satır); Sionna'yı yalnız ileride kanal gerçekçiliği için ekleyin. Yerel ortamda Python 3.12.1 / NumPy 1.26.4 görüldü.

## 6. Küçük deneme tasarımı **[Ö]**

### 6.1 Dalga biçimi (Profil P1, [6]'ya dayalı)
| Parametre | Değer |
|---|---|
| f_c / Δf / N | 28 GHz / 120 kHz / 1024 (B=122.88 MHz) |
| T / T_CP | 8.92 µs / 0.59 µs |
| M (CPI) | 224 ≈ 2 ms (öneri; [6]'da 112) |
| ΔR / R_CP / R_unamb | 1.22 m / 88 m / 1249 m |
| Δv / \|v\|max | 2.68 m/s / 300 m/s |
| İşlem kazancı | ≈53.6 dB |
| Modülasyon | 16-QAM veri, QPSK pilot |
| Pilot | her slotta (14 sembol) 2 sembol, her 4. alt taşıyıcı (basitleştirilmiş, NR DMRS değil) |
| Sessiz RE | RE'lerin ~%1–2'si, sözde rastgele |

Sağlamlık için **P2** (alt/FR3'e yakın): [8]'deki Δf=30 kHz, B=100 MHz; f_c'yi 7.8 GHz seçmek (aday aralık içinde) bir tasarım seçimidir, [8] 4 GHz kullanır.

### 6.2 Senaryo dağılımları
- Hedef: 1–3 adet, R∈[10, 80] m (CP içinde), v∈[−30, 30] m/s, rastgele faz; RE başına yankı SNR [−25, −5] dB.
- Clutter: 3–6 statik saçıcı (v≈0); artık self-interference: sıfır mesafede güçlü statik tepe ([7] benzer biçimde modeller).
- UE: 3 tap'lı kanal (CP içinde), Doppler 0–1 kHz, SNR [10, 30] dB.
- Jammer: konum geometriden (d_J, d_JU ∈ [10, 200] m), tek EIRP; J/S_s ve J/S_c 3.2'deki formüllerle; ayrıca "yalnız gNB / yalnız UE / ikisi" maskeleri.
- Saldırılar: A1, A2, A3, A4, A5 (görev oranı 0.1–0.7), A6 (ton, süpürme).
- **Zararsız anomaliler** (yanlış alarm testi): yeni gerçek hedef, UE engellenmesi (−10…−20 dB), yüksek UE Doppler'ı, SNR kayması, clutter değişimi.

### 6.3 Protokol
- Eğitim: 3000 temiz CPI (zararsız çeşitlilik dahil); doğrulama: 1000 temiz (eşik); test: sınıf başına 500. Her koşu 5 farklı tohum. (Sayılar öneridir, güç analizi yapılmadı.)
- Modeller: yalnız-hab, yalnız-alg, early fusion, late fusion (min-p ve toplam). Isolation Forest (mevcut projeyle süreklilik) + basit eşik tabanı (yalnız taban/EVM).
- Metrikler: AUROC, P_d @ P_fa=0.01 ve 0.05, J/S ve konum bazında kırılım, **en kötü saldırı P_d'si**, güven aralığı.
- Çerçeve dizisi: tutarlılık öznitelikleri için senaryo başına ardışık 10 CPI; eğitim/test bölmesi **senaryo bazında**.
- İlk akıl sağlığı testleri: tepe doğru (R,v) binlerinde mi; J=0 iken taban N0 ile uyumlu mu; A1 taban artışı 10·log10(1+JNR) mi.

## 7. Sınırlar: simülasyon neyi temsil etmiyor

- Self-interference ve sızıntı: ideal veya tek statik tepe; gerçekte ADC doyumu, faz gürültüsü [9].
- Senkronizasyon: CFO, zaman kayması, sampling offset genellikle sıfır; oysa bistatik saldırılarda kritik [10][11].
- Donanım: PA doğrusalsızlığı, PAPR, IQ dengesizliği, DC offset, nicemleme ([12] bazılarını modeller).
- Kanal: nokta hedef, basit RCS ve clutter; ray tracing / TR 38.901 değil; mikro-Doppler yok.
- Tek anten: açı yok; gerçek 28 GHz sistemler yönlüdür, jammer etkisi beam yönüne çok bağlıdır.
- CP dışı gecikme ve ICI frekans-uzayı modelde yok; 3.3'teki >CP senaryoları iyimser/yanlış olur.
- PHY/MAC: kodlama, HARQ, zamanlama, geri bildirim yok.
- "Bilinmeyen saldırı" iddiası yalnız simüle edilen aileler dışında bırakma testi kadar geçerlidir; gerçek dünyaya genellenemez.

### Hukuk ve etik
- Proje **yalnız simülasyon** olmalı; hava üzerinden karıştırma yayını yapılmamalı. SDR'ye geçilirse kablolu/ekranlı ortam ve yetkili izin gerekir **[Ö]**.
- TCK m.124 haberleşmenin hukuka aykırı engellenmesini cezalandırır (kişiler arası: altı aydan iki yıla kadar hapis veya adli para cezası) [25] **[İ]** (hukuk bürosu sitesinden; resmi metin açılamadı).
- BTK sayfasına göre başka kullanıcıların haberleşmesini kasten bozmak yaptırıma tabidir, bazı bantlar önceden izin ister [26] **[İ]**.
- 5809 sayılı Kanun'da jammer cihazlarına özgü madde: **[D?]**. Bu bölüm hukuki görüş değildir.

## 8. Doğrulanamayanlar / açık noktalar

1. Sturm & Wiesbeck (2011) ve Sturm vd. (2009) metinleri açılmadı; formüller [6][5]'ten.
2. [6] ve [5] güncel arXiv ön baskı/derlemeleridir (hakem durumu doğrulanmadı).
3. WRC-27 bant listesi ITU belgesinden değil, ikincil siteden [3].
4. TR 38.901 cl. 7.9 ve Rel-20 6G çalışma maddeleri: 3GPP metni açılmadı.
5. Sionna 2.2.0 yalnız sürüm/PyPI sayfası özetiyle; kurulup denenmedi.
6. Blind full-frame replay [16] ve Chrysanidis–Liu–Argyriou (IEEE Access 2024) replay çalışması yalnız arama özeti (sayfalar 403 verdi).
7. [7], [11] başarım sayıları yazarların iddiasıdır; yeniden üretilmedi.
8. Açık, eşli haberleşme+algılama ISAC jamming veri seti bulunamadı.
9. İki görüş birleştirmenin kazancı için literatürde doğrudan kanıt **görmedim**; "ilk çalışma" iddiası için sistematik tarama gerekir.
10. 3.2, 3.4, 3.5 türetme/yorumdur; **[S]** sayıları tek tohumlu küçük denemelerdir.

## Kaynaklar

1. ITU-R M.2160-0 (11/2023): https://www.itu.int/dms_pubrec/itu-r/rec/m/R-REC-M.2160-0-202311-I!!PDF-E.pdf (yerel: `2023_itu_m2160-imt2030-framework.pdf`)
2. ITU WP 5D IMT-2030 sayfası: https://www.itu.int/en/ITU-R/study-groups/rsg5/rwp5d/imt-2030/pages/default.aspx
3. ComSoc Technology Blog, WRC-27 AI 1.7: https://techblog.comsoc.org/2026/10/19/imt-2030-6g-spectrum-sharing-the-roles-of-wrc-27-ntia-and-itu-r-wp-5d/
4. Tutorial on 3GPP Rel-19 channel modeling for FR3: https://arxiv.org/abs/2602.07623
5. ISAC in 3GPP: Evolution Toward 6G: https://arxiv.org/abs/2608.15283
6. S. Ekin, ISAC tutorial: https://arxiv.org/abs/2609.22314 (yerel: `2026_ekin_isac-tutorial_arxiv2609.22314.pdf`)
7. Arcangeloni, Testi, Giorgetti, Jamming detection in MIMO-OFDM ISAC using VAE: https://arxiv.org/abs/2410.01632
8. Evaluation of gNB monostatic sensing for UAV use case: https://arxiv.org/abs/2604.02205
9. Zeng vd., OFDM waveform for monostatic ISAC in 6G: https://arxiv.org/abs/2603.12641
10. Yildirim vd., OFDM-based JCAS under attack: https://arxiv.org/abs/2501.06798 (ilgili: https://arxiv.org/abs/2401.01101)
11. Argyriou, False target detection in OFDM JRC: https://arxiv.org/abs/2303.14782
12. Schösser vd., Spectrum anomaly detection in OFDMA: https://arxiv.org/abs/2606.02102 (bu çalışmada arXiv HTML okundu; projede `../01_mevcut_kaynakca_ve_derlemeler/2026_schosser_spectrum-anomaly-ofdma-dataset.pdf` adlı bir dosya da var, sürüm eşleşmesi kontrol edilmedi)
13. Pirayesh & Zeng, Jamming/anti-jamming survey (yerel: `../01_mevcut_kaynakca_ve_derlemeler/2022_pirayesh_jamming-anti-jamming-survey.pdf`)
14. Xu vd. 2005, Feasibility of launching and detecting jamming attacks (yerel: `../01_mevcut_kaynakca_ve_derlemeler/2005_xu_feasibility-jamming-attacks.pdf`)
15. Waveform and filter design for ISAC against SDMJ: https://arxiv.org/abs/2503.15158
16. Bartoletti vd., Blind full-frame replay attacks on OFDM ISAC: https://art.torvergata.it/retrieve/677a067f-fa6f-472e-9ebb-22c1c57beff1/main-final.pdf
17. Lichtman vd., 5G NR jamming/spoofing assessment: https://arxiv.org/abs/1803.03845
18. Selective reactive jamming of 5G NR uplink (STORM-RJ): https://arxiv.org/abs/2606.14465
19. Subcarrier blanking + GLRT jamming detection: https://arxiv.org/abs/2106.07970
20. https://pypi.org/project/sionna/
21. https://github.com/NVlabs/sionna/releases/tag/v2.2.0
22. OpenISAC: https://arxiv.org/abs/2601.03535
23. https://doi.org/10.5281/zenodo.24004707
24. https://github.com/vlaxose/messolonghi-isac-dataset
25. TCK m.124 metni (ikincil): https://av-saimincekas.com/kanunlar-tr/tck/turk-ceza-kanunu-madde-124/
26. BTK spektrum yönetimi genel bilgiler: https://www.btk.gov.tr/en/spectrum-management-general-information

Ek bağlam (güvenlik derlemesi): https://arxiv.org/abs/2511.16316
