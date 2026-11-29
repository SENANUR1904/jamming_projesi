# ISAC yenilik taraması: bilinmeyen jamming tespiti, haberleşme + algılama görüşleri

Tarih: 2026-11-26. Kapsam: 2020-2026. Araçlar: arXiv API, OpenAlex API, WebSearch, GitHub, açık erişimli PDF'ler.

**Doğrulama düzeyi:** [A] arXiv özeti/metni (veya açık tam metin) okundu · [O] yalnız OpenAlex kaydı/özeti · [S] yalnız arama özeti ya da başlık · [R] kod deposu / veri kaydı sayfası okundu (kod çalıştırılmadı).

## 0. Hüküm (özet)

"ISAC'ta haberleşme ve algılama gözlemlerini birleştirip jamming/saldırı tespit etmek" **genel fikir olarak yeni değil**. "Bilinmeyen saldırı" boyutu eklendiğinde de ciddi bir yakın komşu var: **Secure-ISAC** adlı açık kod deposu (15 Eylül 2026). Bu aramalarda **bulunamayan** şey daha dar: aynı çerçevelerden eşli haberleşme-alıcısı ve range-Doppler gözlemleriyle, saldırı ailesi dışarıda bırakılarak, "bir görüşün kaçırdığını diğeri yakalıyor mu" sorusunu **ölçen ve yayımlanmış** bir çalışma. Yenilik düzeyi: orta; "ilk" ifadesi kullanılmamalı.

## 1. K1-K5 yenilik durumu

| Kod | İddia | Durum | Gerekçe |
|---|---|---|---|
| K1 | ISAC'ta jamming tespiti | **ÇAKIŞIYOR** | Arcangeloni 2024; Meftah 2025/2026; Li 2024; JamSAC (Kaya 2026); Xu 2024; Krayani 2023 |
| K2 | Bilinmeyen / açık-küme | **KISMEN** | Yalnız-normal ISAC tespiti var (Arcangeloni; Krayani; Shui). Bouzabia 2024 [O] önceden bilgi gerektirmeden bilinmeyen jamming'den öznitelik çıkardığını söylüyor. Secure-ISAC kodunda held-out sınıf + novelty dedektörü var. ISAC'ta saldırı ailesi dışarıda bırakma sonucu raporlayan yayımlanmış çalışma bu aramalarda bulunamadı |
| K3 | İki görüşün birleştirilmesi | **KISMEN** (geniş biçimde söylenirse ÇAKIŞIYOR) | Meftah (SCF + TFD, parametre düzeyinde); Krayani (RF + yörünge); Iqbal 2026 [O] (haberleşme + algılama çapraz korelasyonu); Secure-ISAC (haberleşme + radar + kamera artıkları); Keskin (çapraz kontrol önerisi). Bilinmeyen saldırıda görüşlerin tamamlayıcılığını ölçen yayımlanmış çalışma bu aramalarda bulunamadı |
| K4 | Aile hold-out + yalnız-normal eşik kalibrasyonu | **KISMEN** | ISAC dışında var (CITADEL; projedeki 03 klasörü). Secure-ISAC kodunda `--held-out` ve benign-yalnız Clopper-Pearson eşiği var. ISAC için yayımlanmış sonuç bu aramalarda bulunamadı |
| K5 | Açık veri / üreteç | **KISMEN** | ISAC-FedNet veri seti (öznitelik vektörü, 5 saldırı); Secure-ISAC üreteci; isac-wall-pilot (yalnız replay). Eşli ham I/Q + range-Doppler + jamming aileleri veren açık üreteç bu aramalarda bulunamadı |

## 2. En yakın çalışmalar (ayrıntı)

### 2.1 Secure-ISAC (kod deposu) [R] — en kritik
https://github.com/yifanzhang369/Secure-ISAC
- Oluşturma 2026-09-15; tek commit. README: monostatik OFDM-ISAC alıcısı; haberleşme, radar ve kamera özellikleri; altı sınıf (haberleşme/algılama x dinleme/jamming/spoofing); DeepSense 6G sahneleri veya sentetik; isteğe bağlı LLM ajanı.
- `scripts/build_dataset.py --held-out`: seçilen sınıf eğitim ve kalibrasyondan çıkarılıp yalnız testte tutuluyor. `reasoning/openset.py`: Mahalanobis + evidential + "tespit edildi ama adlandırılamadı". `reasoning/detector.py`: yanlış alarm yalnız benign çerçevelerde Clopper-Pearson ile sınırlanıyor. `perception/residual.py`: kipler arası artıklar.
- Depoda lisans, sonuç, eğitilmiş ağırlık ve makale yok; README makalelerin dahil edilmediğini söylüyor. Bağlı bir yayın bu aramalarda bulunamadı. Gönderilmiş bir makale olabileceği **benim çıkarımımdır**.
- Bizden farkı (okunan dosyalara göre): kamera ve dinleme sınıfları var; sınıflar kaba (aile içi çeşit yok); haberleşme görüşü kanal kestiriminden azimut-gecikme haritaları + skaler özellikler (ham I/Q girişi görmedim; dosyaların tamamı okunmadı); novelty gömmesi etiketli saldırılarla eğitilen bir ağdan geliyor.
- Örtüşme: K1 yüksek, K2 yüksek, K3 yüksek, K4 yüksek, K5 orta.

### 2.2 Yayımlanmış çalışmalar

| Çalışma | Düzey | Ne yapıyor | K1 | K2 | K3 | K4 | K5 |
|---|---|---|---|---|---|---|---|
| Meftah, Bouzabia, Kaddoum ve ark., DRCN 2025 (doi:10.1109/DRCN65040.2025.11046058); IEEE Systems J. 2026 (doi:10.1109/JSYST.2026.3705671); [ÉTS tezi](https://espace.etsmtl.ca/id/eprint/4145/1/MEFTAH_Aida.pdf) | [A] tez Bölüm 6; makaleler [O] | ISAC çift tehdit jammer; UE'de SCF, UAV'de TFD; federe ViT, ikili denetimli | yüksek | düşük: open-set gelecek iş | yüksek-orta: iki temsil var, aynı olayın gözlem füzyonu değil | düşük | düşük |
| Bouzabia, Meftah, Kaddoum, IEEE Commun. Lett. 2024, [doi](https://doi.org/10.1109/lcomm.2024.3428973) | [O] | HJSAC-TNT'de akıllı jammer; TFD üzerinde ViT-LSTM-VAE, federe | yüksek | orta: bilinmeyen jamming ifadesi | düşük (tek temsil) | düşük/bilinmiyor | düşük |
| Krayani ve ark., WCNC 2023, [arXiv:2302.00576](https://arxiv.org/abs/2302.00576) | [A] | V2X'te RF + yörünge üzerinde coupled GDBN ile jammer ve GPS spoofer tespiti | yüksek | orta: normalden sapma | orta-yüksek: iki akış, radar RD yok | düşük | düşük |
| Iqbal, Janjua, Etemoğlu, Arslan, IEEE WCL 2026, [doi](https://doi.org/10.1109/lwc.2026.3654198) | [O] | Haberleşme ve algılama sinyallerinin çift çapraz korelasyonu ile spoofer tespiti | orta (spoofing) | düşük | yüksek-orta | düşük | düşük |
| Arcangeloni ve ark., [arXiv:2410.01632](https://arxiv.org/abs/2410.01632) | [A] | Jammer'sız yankıyla eğitilen VAE; tek aldatıcı jammer türü | yüksek | orta | düşük (yalnız algılama) | orta (Pfa'dan eşik; hold-out yok) | düşük |
| Kaya, Shah, Noor-A-Rahim, "Jammer-Aware Semantic-Adaptive ISAC...", IEEE OJCOMS 2026, [doi](https://doi.org/10.1109/ojcoms.2026.3746431) | [O] (PDF indirilemedi) | Ham I/Q'dan altı jamming mekanizması + güç kestirimi, karşı önlem seçimi | yüksek | düşük (özette yok) | düşük | düşük | bilinmiyor (özel veri seti) |
| Xu, Petrunin, Tsourdos, IEEE Radar Conf. 2024, [doi](https://doi.org/10.1109/radar58436.2024.10994104) | [O] | JRC radar yankısından CNN-LSTM ile akıllı gürültü jamming tespiti | yüksek | düşük | düşük | düşük | düşük |
| Li, Shi, Lu ve ark., Electronics Letters 2024, [doi](https://doi.org/10.1049/ell2.70009) | [O] | ISAC'ta reaktif takipçi jammer'ın çok düğümlü enerji tespiti | yüksek | düşük | düşük (düğüm işbirliği) | düşük | düşük |
| Karahan, Janjua, Yazıcı, 3ICT 2025, [doi](https://doi.org/10.1109/3ict68299.2025.11442106) | [O] | ISAC'ta sahte baz istasyonu; one-class SVM; özet %64.15 doğruluk bildiriyor | düşük (jamming değil) | orta | düşük | düşük | düşük |
| Shao-Di Wang ve ark., IEEE IoTJ 2025 (BCAD), [doi](https://doi.org/10.1109/jiot.2025.3632360) | [O] | Fizik tutarlılığı (açı, Doppler, faz) ile beam spoofing tespiti | orta | orta (imza gerektirmeyen doğrulama) | düşük | düşük | düşük |
| Wang, Lou, Zhou, Leung, IEEE Commun. Lett. 2025, [doi](https://doi.org/10.1109/lcomm.2025.3623773) | [O] | Kontrol + bistatik algılamayı hedefleyen cross-spoofing tespiti | orta | düşük | orta | düşük | düşük |
| Shui ve ark., [arXiv:2508.18100](https://arxiv.org/abs/2508.18100) | [A] | RIS algılama spoofing'i; yalnız normal yörüngeyle STL tespiti (%74.17) | orta | orta | düşük | düşük | düşük |
| Chou ve ark., [arXiv:2611.01881](https://arxiv.org/abs/2611.01881) | [A] | Eşlenmiş yankıdan denetimli RIS spoofing tespiti; görülmemiş RIS boyutlarına genelleme | orta | düşük | düşük | düşük | düşük |
| Natanzi, Tang, [arXiv:2611.08658](https://arxiv.org/abs/2611.08658) | [A] | Dijital ikiz duvar yankısıyla replay doğrulama; ön-kayıtlı eşikler | orta (replay) | düşük | düşük | orta | orta ([kod](https://github.com/CLIS-WPI/isac-wall-pilot)) |
| Li, Lazos, Li, IEEE CNS 2025, [doi](https://doi.org/10.1109/CNS66487.2025.11195027) | [O] | OFDM-ISAC sensing saldırıları + dalga biçimi rastgeleleştirme ile tespit; 28 GHz testbed | orta | düşük | düşük | düşük | düşük |
| Farzanullah ve ark., [arXiv:2607.21455](https://arxiv.org/abs/2607.21455) | [A] | Kamera + CSI temel modelinde ortam OOD (AUROC 0.8824) | düşük (saldırı değil) | orta | orta | düşük | düşük |
| Keskin ve ark., [arXiv:2511.16316](https://arxiv.org/abs/2511.16316) | [A] | ISAC ölçümleriyle çapraz kontrol vizyonu | orta | düşük | orta (kavramsal) | düşük | düşük |
| Polat, Yolcu, ISAC-FedNet Dataset, [Zenodo](https://zenodo.org/records/24146190) (2026-11-11) | [R] | Sionna RT, 96,000 sentetik öznitelik vektörü; Ghost Target, Target Masking, Pilot Spoofing, Broadband Jamming, False BS; CC BY 4.0; makalesi incelemede | orta | düşük | orta (aynı vektörde kanal/açı/Doppler; RD haritası kayıtta anılmıyor) | düşük | yüksek |
| Bouferroum ve ark. (CITADEL), [arXiv:2606.22939](https://arxiv.org/abs/2606.22939) | [A] | CSI ile bilinen + zero-day jamming (IIoT, ISAC değil) | düşük | yüksek | düşük | yüksek | bilinmiyor |

### 2.3 Saldırı tarafı (tehdit modeli için; savunma/tespit karşılaştırması değil)
- Bartoletti ve ark., IEEE JSAC 2026, [doi](https://doi.org/10.1109/jsac.2026.3671241) [O]; Palamà ve ark., ACM WiNTECH 2025, [doi](https://doi.org/10.1145/3737895.3768297) [O]: kör tam-çerçeve OFDM replay; özetlere göre haberleşmeyi bozmadan range-Doppler'da sahte hedef. **Haberleşme görüşünün kör kalabileceği durum için güçlü motivasyon.**
- Chrysanidis ve ark., IEEE Access 2024, [doi](https://doi.org/10.1109/access.2024.3359680) [O]: OFDM JRC'ye replay, ghost target.
- Yildirim ve ark., [arXiv:2401.01101](https://arxiv.org/abs/2401.01101), [arXiv:2501.06798](https://arxiv.org/abs/2501.06798) [A]: WLAN sensing'de aldatıcı jamming.
- Ma ve ark., IEEE WCL 2024, [doi](https://doi.org/10.1109/lwc.2024.3451534) [O]: sensing-resistant jamming (yön tespitini aldatıyor).

### 2.4 İkincil / yalnız kayıt düzeyinde
Ali ve ark. WCL 2025 (işbirlikli ISAC'ta spoofing, MCRLB) [O]; Li, Li, Guan TII 2026 (denizcilik ISAC'ta DoS saldırı tespiti) [O]; Prasad, Khilar, Wireless Pers. Commun. 2026 (UAV-ISAC IDS; özet yok) [S]; Aalto tezi 2026 (3GPP ISAC'ta jamming/spoofing açıkları) [O]; LiU tezi (OFDM-ISAC'ta aldatıcı jamming) [O]; Pacheco, Pedroso OJCOMS 2026 (pilot spoofing'e dayanıklılık) [O]; Obando ve ark. [arXiv:2603.11516](https://arxiv.org/abs/2603.11516) (jamming altında SCN dedektörü) [A].

### 2.5 Radar jamming tanıma (open-set) ve aktarım
Açık-küme radar aktif jamming tanıma kalabalık bir alan: Remote Sensing 2022 ([doi](https://doi.org/10.3390/rs14246220)) [O]; IEEE TAES 2025 (doi:10.1109/taes.2025.3573297) [O]; IEEE TAES 2026 (doi:10.1109/taes.2026.3700984) [O]; OSCJC, Defence Technology 2025 (doi:10.1016/j.dt.2025.07.021) [O]; Sen1-Jam ölçülmüş SAR veri seti ([Zenodo](https://doi.org/10.5281/zenodo.19222656)) [O]. Bunların ortak radar-haberleşme (OFDM-ISAC) dalga biçiminde haberleşme görüşüyle birleştirildiği bir çalışma bu aramalarda bulunamadı. Hakem "radar OSR yöntemlerini RD haritasına neden uygulamadınız" diye sorabilir.

## 3. Derlemelerde ve tezlerde açık problem ifadeleri
- Aman ve ark., [arXiv:2505.05090](https://arxiv.org/abs/2505.05090) [A], algılamaya aktif saldırılar için: "development of robust and flexible sensing mechanisms that can combat such active attacks".
- Meftah tezi, 7.2.2 [A]: "Open-set recognition could also be investigated to enable the model to identify signals".
- Aman ve ark. ayrıca ML modellerinin farklı ISAC yapılandırmalarına genellenmesinde güçlük olabileceğini yazıyor; Keskin ve ark. AI destekli ISAC için yeni tehdit modelleri istiyor.
- İncelenen derleme bölümlerinde "ISAC'ta bilinmeyen jamming tespiti açık problemdir" biçiminde doğrudan bir cümle bulunamadı (derlemeler baştan sona okunmadı).

## 4. Veri setleri ve açık kod
Secure-ISAC (lisanssız); ISAC-FedNet (CC BY 4.0); isac-wall-pilot; [messolonghi-isac-dataset](https://github.com/vlaxose/messolonghi-isac-dataset) [S] (RD yamaları, drone tespiti, jamming yok); GitHub araması "ISAC jamming" 3 depo (adlarına/açıklamalarına göre anti-jamming ve güvenli iletişim; içleri okunmadı), "ISAC spoofing" 1 depo döndürdü. Sionna ISAC modülleri yapı taşı sağlıyor (06 klasörü notu).

## 5. "İki görüşle bilinmeyen jamming tespiti" için dürüst hüküm
1. Fikir sezgisel olarak beklenen bir adım; hakem "füzyon zaten bilgi ekler" diyecektir. Katkı, füzyonun kendisi değil **ölçüm** olmalı.
2. Secure-ISAC aynı alanı kodla işgal ediyor. Makalesi çıkarsa K2-K4 iddiaları büyük ölçüde kapanabilir. Gönderim öncesi yeniden aranmalı ve makalede depo anılmalı. Lisansı olmadığı için kodu yeniden kullanılmamalı.
3. Savunulabilir dar cümle (öneri): "Eşli haberleşme-alıcısı ve range-Doppler gözlemlerinde, eşiği yalnız normal veriden kalibre edilen dedektörlerle, dışarıda bırakılan her saldırı ailesi için görüşlerin tamamlayıcılığını (kurtarma oranı) ortak yanlış alarm bütçesi altında ölçüyoruz."
4. Sonuç garantili değil: haberleşme-hedefli saldırılar yalnız haberleşme, algılama-hedefliler yalnız algılama görüşünde yakalanırsa füzyon basit bir VEYA kuralına iner. Bu da yayımlanabilir bir bulgu olabilir ama "bir görüş diğerini kurtarır" hipotezi baştan küçük bir pilotla sınanmalı.

## 6. Öneriler (benim değerlendirmem)
1. **Daralt ve ölçülebilir yap:** aile x görüş x JSR matrisi; "A kaçırdı, B yakaladı" ve "ikisi de kaçırdı" oranları, güven aralıklarıyla. Adil kıyas: tek görüş, VEYA (alfa bölünmüş), skor füzyonu, öznitelik füzyonu; hepsi aynı toplam yanlış alarmda.
2. **Tek görüşü bilerek aldatan saldırılar ekle:** tam-çerçeve replay (haberleşmeyi bozmayan), pilot-aware/reaktif düşük güçlü haberleşme jammer'ı (RD'de zayıf iz). Saldırgan geometrisini (açı, gecikme, ışın içi/dışı) süpür; monostatik BS'de uplink alımı ile yankının aynı yerde olup olmadığını açıkça modelle.
3. **Secure-ISAC'tan ayrış:** kamerasız, LLM'siz; etiketli saldırı gerektirmeyen (yalnız normal ile eğitilen) görüş dedektörleri; ham I/Q; aile içi çeşitli hold-out; lisanslı ve eşli I/Q + RD üreteci.

## 7. Hakemin soracağı 5 soru
1. İki görüş fiziksel olarak aynı yerde ve zamanda mı? Haberleşme alıcısı UE ise BS'deki algılama ile füzyon hangi bağlantı ve gecikmeyle yapılıyor?
2. Füzyonun kazancı daha fazla veri veya daha yüksek yanlış alarmdan mı geliyor? Aynı Pfa ve aynı gözlem süresinde tek görüşle farkı ne?
3. "Normal" dağılımı hedef sayısı, clutter, mobilite, SNR ve donanım bozulmaları değişince kalibrasyon tutuyor mu? Meşru girişim yanlış alarm üretiyor mu?
4. Saldırı aileleri gerçekten "bilinmeyen" mi? Hiperparametre, öznitelik ve eşik seçiminde saklanan aile sızdı mı? Aileler birbirine ne kadar benziyor?
5. Tümü simülasyonsa sonuçlar donanımda geçerli mi? Arcangeloni, Meftah, Secure-ISAC ve GLRT/CFAR gibi klasik taban çizgilerine göre ne kazanılıyor?

## 8. Denenen sorgular

**arXiv API** (`all:`/`abs:`/`ti:`/`au:` alanları): ISAC+jamming+detection; "integrated sensing and communication"+jamming+detection; ..+anomaly; "joint communication and sensing"+jamming; DFRC+jamming; ISAC+spoofing; ISAC+"open set"; ISAC+unknown+attack; ISAC+jammer+classification; ISAC+"anomaly detection"; "sensing-assisted"+"jamming detection"; "sensing-aided"+"attack detection"; jamming+"range-Doppler"; jamming+multi-modal+wireless; "radar jamming"+"open set"; "jamming recognition"+unknown+radar; joint radar communication+"jamming recognition"; ISAC+replay; ISAC+"ghost target"; ISAC+deceptive; ISAC+dataset+attack; ISAC+"out-of-distribution"; ISAC+intrusion; "sensing and communication"+"jamming detection"; ISAC+"attack detection"; jamming+"unknown jamming"; "open-set"+jamming; "zero-day"+jamming; radar+communication+jamming+anomaly; OTFS+jamming; "secure ISAC"+survey; agentic+ISAC+attack; "large language model"+ISAC+attack; multimodal/cross-modal+ISAC+attack; evidential+ISAC; conformal+ISAC+attack; DeepSense+jamming/spoofing; ISAC+"pilot spoofing"; ISAC+interference+anomaly/classification; "sensing-assisted"+"spoofing detection"; "integrated sensing and communication"+"unknown interference"; Jammer-Aware ISAC; "OFDM replay"; au:Meftah, au:Bouzabia, au:Krayani, au:Arcangeloni.

**OpenAlex** (2020+; serbest ve başlık/özet araması): integrated sensing and communication jamming detection; ISAC jamming recognition deep learning; ISAC spoofing attack detection; dual-function radar-communication jamming detection; sensing-assisted jamming detection; ISAC AND jamming AND detection; ISAC anomaly detection; ISAC jamming unknown/open set/zero day; radar jamming recognition open set; range-Doppler jamming open set; ISAC jamming dataset; jamming dual-modal/multimodal radar communication; ISAC false target/velocity deception/Doppler spoofing/noise jamming/one-class/replay attack; "sensing-aided"/"radar-aided" jamming; ISAC physical layer authentication spoofing; ISAC attack identification; OFDM radar jamming deep learning; smart jammer sensing and communication; ISAC pilot spoofing; 通感一体化 干扰. Ayrıca Arcangeloni 2024'e atıf yapan 5 kayıt tarandı.

**WebSearch:** ISAC comm+sensing fusion unknown jammer; ISAC unknown attack open-set jamming; range-Doppler + pilot joint attack detection; sensing-aided jamming detection radar echoes; 6G ISAC PLS survey open problems; GitHub ISAC jamming dataset code; radar jamming recognition JRC open-set; multi-view fusion ISAC leave-one-attack-out; Sionna ISAC attack dataset; multimodal agentic ISAC attack identification; ghost target replay countermeasure; unknown jamming ISAC (Çince terimlerle); UAV ISAC spectrogram + radar echo fusion; neuro-symbolic evidential ISAC attack identification; ISAC security survey anomaly detection.

**GitHub API:** "ISAC jamming", "ISAC spoofing".

## 9. Sınırlılıklar
- IEEE/ACM/Wiley/Elsevier tam metinleri okunmadı; [O] satırlarındaki "düşük/yok" yargıları yalnız özete dayanır.
- İndirilemeyen (açık erişimli görünmesine rağmen sunucu PDF vermedi): Kaya 2026 (OJCOMS), Bartoletti 2026 (JSAC), Palamà 2025 (ACM), Li 2024 (Electronics Letters). Aalto tez sayfası bot korumasıyla erişimi reddetti; aşılmadı. Zenodo doğrudan `curl` isteğine 403 verdi; kayıt sayfası WebFetch ile okundu.
- Google Scholar, CNKI, TechRxiv ve patentler sistematik taranmadı. WebSearch yalnız ABD dizini.
- PDF'ler hedefli bölümlerle okundu (`INCELEME_08a.md`, `matris_08a.json`). Secure-ISAC'ın yalnız bazı dosyaları okundu, kod çalıştırılmadı.
- 2026 sonu hızlı hareket eden bir dönem; "bulunamadı" ifadeleri yalnız bu sorgular ve bu tarih içindir.
