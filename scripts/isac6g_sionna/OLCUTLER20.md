# Deney 20 — ölçütler (ÖN KAYIT; sonuçlar görülmeden, ağlar eğitilmeden / yeni koşullarda dedektör çalıştırılmadan yazıldı)

Tarih: 10 Aralık 2026. Kod: `karisik20.py` (deney 19'un `karisik19.py`'sini kullanır). Kullanıcı isteği: "deney 19 sonrası kalan dört zayıflığı da dene". Dört parça:

| Parça | Soru | Eğitim gerekir mi |
|---|---|---|
| K (kalibrasyon) | Eşik farklı koşullarda tutuyor mu; harita başı normalleştirme tutuşu düzeltir mi? | Hayır (var olan ağlar) |
| H (hiperparametre) | Eğitim tarifini ayarlamak ağı iyileştirir mi? | Evet |
| TR (dikkat) | Dikkat (transformer) tabanlı ağ evrişimli ağdan iyi mi? | Evet |
| D (çeşitli veri) | Çok bantlı + çok antenli eğitim, tek bant/tek anten eğitimine göre fark yaratır mı? | Evet |

**Dürüst sınırlar (önceden):** (i) Sahne türü çeşitliliği (sokak dışı) eğitim için üretilmedi: Sionna ışın izleme ile eğitimlik (binlerce sahne) yeni ortam verisi bu deneyin süresine sığmıyor; D parçası yalnız **bant (7/28 GHz) ve anten sayısı (8/16)** çeşitliliğini sınar. (ii) Yeni bant/anten koşullarında yalnız **6 eski klasik dedektör havuzu (h6)** vardır; ayarlı dedektörler (h14) yalnız 28 GHz / 16 anten ana koşullarında hesaplanır. (iii) Kapasite eşleştirmesi yok: dikkat ağı daha büyüktür.

## Ortak düzen

- **Eğitim verisi (T20):** `cikti/d19/egitim_T.npz` (12000 sahne, 11 aile + %50 saldırısız). **Parçaya göre bölme:** eğitim = parça c < 55 (11000 sahne), **doğrulama = c ≥ 55 (1000 sahne; temel kanalları hiç eğitilmemiş)**. Sahne sırası (t*60 + c)*50 + i. Doğrulama yalnız ayar/seçim içindir; **test koşulları (12 koşul, deney 19) hiçbir seçimde kullanılmaz.**
- **Doğrulama ölçüsü `pd_val`:** doğrulama sahnelerinde (karışık: saldırısız + 11 aile) harita başına 0,01 yanlış tespitte hedef yakalama (%), eşik doğrulamanın kendisinden.
- **Test:** deney 19'un 12 koşulu (4 ana + 3 zayıf + 5 yeni), aynı sahne önbelleği (`cikti/d19/kosul_onbellek`), aynı eşik sahneleri, havuz h14 (referans = koşul başına en iyi dedektör), aynı bootstrap (1000, rng 12345), 3 tohum (1,2,3) ortalaması.
- **D ve K tanımları** deney 19'daki gibi (D = ağ − havuz; K = karşılaştırılan − taban). Bu deneyde **taban kol T20'dir** (aynı veri, aynı tarif), B'ye göre değil; T20'nin T'ye (12000 sahne) göre farkı "veri miktarı" etkisi olarak ayrıca raporlanır.
- **Çöküş kontrolü (deney 19'da eksikti, şimdi ön kayıtlı):** eğitim sonunda doğrulama sahnelerinde (a) çıktı sd ≤ 1e-4 **ya da** (b) sahnelerin ≥ %20'sinde harita maksimumu **aynı hücrede** ise ağ "ölü" sayılır ve tohum+30 ile bir kez yeniden eğitilir; her yeniden eğitim raporlanır.
- Donanım: GPU (CUDA, cudnn deterministik). Eğitim tarifi (taban): Adam lr 3e-3, kosinüs, 12 tur, BCE pos_weight 20, parti 64, 64 satırlık kırpma, genişlik 32.

## Parça K — kalibrasyon (eğitimsiz)

Ağlar: B, T, T20 (ve eğitilebildikçe H20, TR20). Mantık: eşik saldırısız `kal` sahnelerinden 0,01/harita için seçilir; saldırı altında yanlış tespit kayıyor mu?

Yöntemler (ağ logit haritası S üzerinde, eğitimsiz son işlem):
- **M0:** S olduğu gibi (deney 19).
- **M1:** harita başı sağlam normalleştirme: z = (S − ortanca(S)) / (1,4826·MAD(S)).
- **M2:** satır ve sütun ortancası çıkarıldıktan sonra M1 (şerit türü karıştırıcıları bastırır).

Eşik her yöntemde `kal` sahnelerinden (aynı yöntemle) alınır. Ölçüt: 12 koşulun her birinde `yt_kal` (kal eşiğiyle harita başına yanlış tespit; 3 tohum ort.); "sağlıklı" 0,005–0,02. Özet: sağlıklı koşul sayısı (/12), en kötü oran maks(yt/0,01 , 0,01/yt). Ayrıca D(0,01) (h14) değişimi.

**Karar K:** bir M yöntemi **kalibrasyonu düzeltir** ⇔ T20 için sağlıklı koşul sayısı M0'a göre ≥ +2 artar **ve** 12 koşulda ortalama D, M0'a göre en çok 3 puan düşer. Aksi halde "düzeltmez".

## Parça H — hiperparametre taraması

Aşama 1 (tohum 1, T20 verisinin eğitim kısmı, her biri bir değişiklik, doğrulama `pd_val`):
c0 taban; c1 lr 1e-3; c2 lr 1e-2; c3 pos_weight 5; c4 pos_weight 50; c5 24 tur; c6 genişlik 48; c7 parti 32.
(c0, T20'nin 1. tohumudur.) **Seçim kuralı:** en yüksek `pd_val`'lı konfigürasyon, c0'dan **≥ 2,0 puan** iyiyse H20 olur (ayrıca ikinci bir birleşim denenmez); değilse "tarif zaten yeterli; ayar fayda sağlamadı" ve H20 kolu kurulmaz.
Aşama 2: H20 (kuruluysa) × 3 tohum, T20 × 3 tohum (c0, tohum 1 aşama 1'den), test 12 koşul.
**Karar H:** H20 yararlı ⇔ 12 koşulda ortalama K(H20 − T20) ≥ +3 ve en az 8 koşulda K > 0. Tohum yayılımı (T20'nin 3 tohum `pd_val` aralığı) rapora yazılır: seçim farkı bu aralıktan küçükse "ayar farkı gürültü düzeyinde" denir.

## Parça TR — eksenel dikkat ağı

Yapı: 5x5 evrişim gövdesi (32 kanal, dairesel dolgu) + 4x4 adımlı yama gömme (48 boyut) + 3 blok (her blok: dairesel 3x3 derinlemesine evrişimle konum bilgisi, **menzil ve Doppler eksenlerinde ayrı ayrı çok başlı dikkat** (4 baş), MLP x2, LayerNorm öncesi) + 4x yukarı örnekleme (devrik evrişim) + gövde atlama bağlantısı + 3x3 evrişim + 1x1 baş. Girdi ve kayıp taban ağla aynı. Parametre 155.425 (temel ağın 37.857 parametresinin ~4 katı; kapasite eşleşmesi yok).
Tarif: kırpma **128 satır** (dikkat için; test 256 satırlık tam harita), AdamW (ağırlık sönümü 1e-2), diğerleri taban. **lr, {1e-3, 3e-3} arasından tohum 1 ile `pd_val`'a göre seçilir** (iki deneme; başka ayar yapılmaz — "ayarsız" karşılaştırma).
**Karar TR:** TR20, T20'ye göre 12 koşulda ortalama K ≥ +3 ve ≥ 8 koşulda K>0 ⇒ "dikkat ağı daha iyi"; ortalama K ∈ (−3, +3) ⇒ "denk"; ≤ −3 ⇒ "kötü". Boyut kayması (64→128 satır eğitim, 256 test) not edilir.

## Parça D — çeşitli eğitim verisi (bant x anten)

D20 verisi: T20 ile **aynı aile karışımı** (%50 saldırısız, 11 aile), 12000 sahne, fakat parça (c,t) için ortam `(c + t) % 6` ile atanır: {0,1: 28 GHz/16 anten; 2,3: 7 GHz/16 anten; 4: 28 GHz/8 anten; 5: 7 GHz/8 anten}. Her ortamın gürültü gücü o bandın kuralıyla (`gurultu_gucu(bant)`). Aynı c≥55 doğrulama ayrımı. 3 tohum, taban tarif.
**Yeni test koşulları (yalnız h6 havuzu; 1000 test + 1000 eşik/kal sahnesi, her ortamın kendi `kal` eşiği, klasik dedektörlerin de kendi ortam eşiği):** ortam (7 GHz, 16 anten) ve (28 GHz, 8 anten) için {saldırısız, genis_bant, darbeli} = 6 koşul. (7 GHz/8 anten eğitimde var, testte yok: yalnız iki ortam sınanır.) Ayrıca D20, T20'nin 12 ana koşulunda sınanır (çeşitlilik bedeli).
**Karar D:** D20 yararlı ⇔ yeni 6 koşulda K(D20 − T20) ≥ +5 en az 3 koşulda **ve** 12 ana koşulda ortalama K ≥ −3 (bedel yok). Yeni koşullarda K ≥ +5 yalnız 1–2 koşulda ⇒ "kısmen"; hiçbirinde ⇒ "tek ortam eğitimi bu ortamlara zaten genelliyor". Ana koşullarda ortalama K < −3 ⇒ "çeşitlilik bedeli var".

## Beklentilerim (sonuçlar görülmeden; yanılmaya açık)

- K: M1 ya da M2'nin kalibrasyonu düzeltmesi **%50** (en güçlü aday M2; şerit karıştırıcılar için satır/sütun ortancası mantıklı; ama ağın zaten bastırdığı koşullarda kazanç küçük kalır).
- H: aşama 1'de c0'dan ≥2 puan iyi konfigürasyon çıkması **%45**; H20'nin Karar H'yi geçmesi **%20**.
- TR: "kötü" %50, "denk" %35, "daha iyi" %15 (küçük veri, tohum kararsızlığı, 64→128/256 kırpma kayması).
- D: D20 Karar D'yi geçmesi **%25**; "tek ortam eğitimi zaten genelliyor" %45; "çeşitlilik bedeli var" %15.
- Hiçbir parçada aile-dışı genelleme (deney 19'daki g=0/3) değişmez; bu deney onu sınamaz.

## Sonuç raporu kuralları

Her parça için ön kayıtlı etiket ve beklenti-sonuç karşılaştırması yazılır; ön kayıttan sapma olursa `SONUC20.md`'de "SAPMA" başlığıyla gerekçesiyle yazılır. Test koşulları bir kez görüldükten sonra konfigürasyon değiştirilmez. Sayılar 3 tohum ortalamasıdır; tohum bazlı yayılım (min–maks) verilir.
