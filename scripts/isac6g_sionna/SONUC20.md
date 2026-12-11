# SONUC20 — kalibrasyon, hiperparametre, dikkat ağı, çok bantlı/çok antenli eğitim (11 Aralık 2026)

Ön kayıt: [OLCUTLER20.md](OLCUTLER20.md) (ağlar eğitilmeden / yeni koşullarda dedektör çalıştırılmadan önce yazıldı). Kod: `karisik20.py`, `zincir20.sh`.
Ham sonuç ve günlükler: `cikti/d20/` (`sonuc.json`, `karar.md`, `kalibrasyon.json`, `kalibrasyon.md`, `secilen.json`, `egit.log`, `ARM_TOHUM.json` her ağ için). Test koşulları: deney 19'un 12 koşulu + 6 yeni koşul.

## Ön kayıttan sapmalar ve notlar

1. Dikkat ağının parametre sayısı ön kayıtta "~100–150 bin" yazmıştı; ağı kurup saydığımda **155.425** çıktı. Metin eğitimden önce düzeltildi (OLCUTLER20.md'de 155.425 yazıyor). Mimari değişmedi.
2. Değerlendirme bir kez, 18 koşulun 13'ü bittiğinde elle durduruldu (sonuç dosyası en sonda yazıldığı için bu kısmi koşu atıldı) ve baştan çalıştırıldı; sonuçlar yalnız tam koşudan. Hiçbir ayar değişmedi.
3. Çöküş kontrolü (çıktı sd ≤ 1e-4 ya da sahnelerin ≥ %20'sinde maksimum aynı hücre) 24 ağın hiçbirinde tetiklenmedi; yeniden eğitim yok.
4. Test koşulları hiçbir seçimde kullanılmadı: H20 ve TR20 ayarı yalnız doğrulama (`pd_val`) ile seçildi.
5. **Önemli yöntem notu:** Taban kol T20 (11000 sahne, 3 tohum) tohum kararsızlığından etkilendi (aşağıda). Ön kayıtlı karar kuralları K = kol − T20 üzerine kurulu olduğundan, T20'nin tohum kayıpları K'yi şişiriyor. Etiketler ön kayda göre verildi; bu etkiyi ayrıca raporluyorum, etiketleri değiştirmedim.

## Kısa sonuç (ön kayıtlı etiketler)

| Parça | Etiket | Sayı |
|---|---|---|
| K (kalibrasyon) | **M1 ve M2 düzeltmiyor** | T20 için ort D +7,4 → −18,8 (M1) ve −50,5 (M2); sağlıklı koşul sayısı 8 → 8 ve 7 |
| H (hiperparametre) | **Yararsız / gürültü düzeyinde** (sınırda) | 12 koşulda ort K = +2,89 (eşik +3), K>0 olan 11/12 |
| TR (dikkat) | **Denk** | ort K = +2,28, K>0 olan 3/12 |
| D (çeşitli veri) | **Kısmen** | yeni 6 koşulda K≥5 olan 2/6; 12 ana koşulda ort K = −2,01 |

Etiketlerin göstermediği, bence en önemli üç şey:
- **Anten sayısı:** 16 antenle eğitilmiş ağlar 8 antende (28 GHz) en iyi klasik dedektörün **11–18 puan altında** kalıyor; çok antenli eğitim (D20) bunu **+11…+13 puana** çevirdi.
- **Dikkat ağı daha kararlı** ve kalibrasyonu en iyi (11/12 koşulda sağlıklı).
- **Çeşitli veri darbeli karıştırıcıda ağı bozdu** (2/3 tohum çöktü).

## 1) Parça K — kalibrasyon

Yöntemler: M0 (olduğu gibi), M1 (harita başı sağlam z-skoru), M2 (satır+sütun ortancası çıkar + M1). Eşik her yöntemde saldırısız `kal` sahnelerinden alındı. "Sağlıklı": kal eşiğiyle harita başına yanlış tespit 0,005–0,02. D, h14 havuzuna göre; 12 koşul, 3 tohum.

| Kol | Yöntem | sağlıklı koşul /12 | en kötü oran | ort D |
|---|---|---|---|---|
| B | M0 | 7 | 1740,7 | −2,9 |
| B | M1 | 9 | 10000 (sınır) | −25,5 |
| B | M2 | 9 | 30,0 | −55,2 |
| T | M0 | 10 | 3,8 | +9,2 |
| T | M1 | 5 | 163,1 | −22,6 |
| T | M2 | 10 | 10,0 | −55,8 |
| T20 | M0 | 8 | 9,2 | +7,4 |
| T20 | M1 | 8 | 10000 (sınır) | −18,8 |
| T20 | M2 | 7 | 10,0 | −50,5 |
| H20 | M0 | 10 | 3,3 | +10,3 |
| H20 | M1 | 6 | 10000 (sınır) | −15,4 |
| H20 | M2 | 10 | 3,0 | −51,6 |
| TR20 | M0 | 11 | 2,3 | +9,7 |
| TR20 | M1 | 10 | 184,9 | −50,6 |
| TR20 | M2 | 8 | 15,0 | −52,9 |

**Karar (T20):** M1: sağlıklı 8 → 8, ort D +7,4 → −18,8 ⇒ düzeltmez. M2: 8 → 7, +7,4 → −50,5 ⇒ düzeltmez.
**Okuma:** Harita başı normalleştirme, ağın zaten bastırdığı koşullarda yanlış alarmı düzeltmek yerine hedef tepesini de ezdi (M2'de D yaklaşık −50). Ayrıca darbeli koşulda M1 yanlış tespiti çok artırdı (T ağı: 0,016 → 1,63). Bu basit son işlemler kalibrasyon sorununu çözmüyor.
**M0'da (düz eşik) en iyi kalibrasyon dikkat ağında (TR20, 11/12 sağlıklı)**; B (saldırısız eğitim) 7/12 ve en kötü oran 1740 kat (karıştırıcı altında eşik tamamen kayıyor). T20'nin düşük sayısı (8/12) büyük ölçüde darbeli ve Doppler şeridi koşullarındaki tohum kayıplarından geliyor.

## 2) Parça H — hiperparametre

Aşama 1 (tohum 1, doğrulama `pd_val`, %): taban 68,55 | c1 lr 1e-3: 69,57 | c2 lr 1e-2: 71,16 | c3 pos_weight 5: 70,51 | c4 pos_weight 50: 63,84 | c5 24 tur: 60,65 | **c6 genişlik 48 (84.433 parametre): 69,20** | **c7 parti 32: 71,74**.
Seçim kuralı (c0 + 2,0) → **c7 seçildi (+3,2)**; H20 = parti 32, diğerleri taban.
**Gürültü uyarısı:** T20'nin kendi üç tohumu `pd_val` 68,6 / 71,0 / 65,0 (yayılım ~6 puan); H20'nin tohumları 71,7 / 71,4 / 61,8. Aşama 1'deki 3,2 puanlık fark tohum yayılımından küçük. Seçilen ayar "iyi" değil, "aşama-1 tohumunda şanslı" olabilir.

Test (12 ana koşul, K = H20 − T20): ort **+2,89**, K>0 olan **11/12** ⇒ ön kayıt kuralı (ort ≥ 3 **ve** ≥ 8 koşulda K>0) ortalamadan 0,11 puan kaçtı ⇒ **"yararsız / gürültü düzeyinde"**.
Ortalamayı üç kararsız koşul (darbeli +13,3; chirp_hizli +11,0; doppler_seridi +5,3) çekiyor: bunlar T20'nin tohum kayıpları. Bu üçü çıkarılınca 9 koşulda ort K = **+0,55** (8/9 pozitif ama küçük). H20'nin gerçek avantajı ortalama doğrulukta değil, **tohumlar arası kararlılıkta** olabilir (darbeli koşulda yakalama tohumlara göre H20 67,0 / 67,3 / 68,2; T20 65,5 / 44,1 / 52,9) ama 3 tohumla bunu iddia etmeyeceğim.
Ortalama D(h14): H20 +10,3 (12 koşul), T20 +7,4, T +9,2.

## 3) Parça TR — eksenel dikkat ağı

155.425 parametre (temel ağın ~4 katı). lr seçimi doğrulamayla: 1e-3 → 62,97; **3e-3 → 68,62** (3e-3 seçildi). Eğitim ~4,6 dk/ağ (temel ağ ~8 dk). 3 tohum `pd_val` 68,6 / 67,0 / 69,8.
Test: ort K (TR20 − T20) = **+2,28**, K>0 olan **3/12** ⇒ ön kayıt etiketi **"denk"**. Kararsız üç koşul çıkarılınca 9 koşulda ort K = **−0,61** (hiçbirinde pozitif değil; en kötüsü ton −1,3) ⇒ temiz koşullarda dikkat ağı evrişimli ağdan **hafif geride** (≈ −1 puan), kararsız koşullarda öndedir ve **tohumlar arasında çok tutarlı**:
doppler_seridi: 64,7 / 64,6 / 65,1; chirp_hizli: 66,8 / 65,3 / 67,8; darbeli: 63,1 / 64,0 / 66,0.
Ortalama D(h14): TR20 +9,7 (12 koşul).
**Yeni ortamlarda:** 28 GHz/8 anten, tek ortamda eğitilmiş ağlara göre belirgin iyi: saldırısız D −0,7 (T20 −10,8), genis_bant +1,5 (−10,4), darbeli +4,6 (−5,3); K = +10,0 / +11,9 / +9,9. Dikkat ağı anten sayısı değişimine evrişimli ağdan daha iyi genelliyor, ama D20 kadar iyi değil (D20 D = +13,2 / +11,3).
Sınır: kırpma 128 satır (temel 64), kapasite eşleşmesi yok; bu yüzden "dikkat daha iyi" değil, "farklı ve daha kararlı" denmeli.

## 4) Parça D — çok bantlı, çok antenli eğitim

Eğitim: 12000 sahne, 6 ortam karışımı (28 GHz/16 ×2, 7 GHz/16 ×2, 28 GHz/8, 7 GHz/8). 3 tohum `pd_val` 67,7 / 65,0 / 60,4.
Yeni 6 koşul (h6 havuzu; K = D20 − T20): f7_16/saldırısız +0,1; f7_16/genis_bant +0,2; **f7_16/darbeli −25,9**; **f28_8/saldırısız +24,0**; **f28_8/genis_bant +21,7**; f28_8/darbeli −0,3. K≥5 olan 2/6; 12 ana koşulda ort K = **−2,01** (≥ −3) ⇒ ön kayıt etiketi **"kısmen"**.
**Okuma:**
- **28 GHz/8 anten:** T, T20 ve H20 en iyi klasik dedektörün 11–18 puan altında (saldırısız D: −13,7 / −10,8 / −17,5); D20 **+13,2**. Bu, "bir antenle eğitip başka antene götürme" sorununun gerçek olduğunu ve çok antenli eğitimin onu kapattığını gösteriyor (3 tohumda da: 66,2 / 69,3 / 64,2 yakalama).
- **7 GHz/16 anten:** tek ortamlı eğitim zaten genelliyor (D ≈ +19…+21, D20 ile fark ≈ 0); bant için çeşitlilik gerekmiyor.
- **Darbeli karıştırıcıda D20 bozuldu:** darbeli −21,9, f7_16/darbeli −16,5, doppler_seridi −11,0; darbeli yakalama tohumlara göre 13,8 / 12,8 / 61,8 (yanlış tespit 0,03–0,27/harita), yani 3 tohumdan 2'si çöktü. Çeşitli karışımda darbeli aile eğitimi tohuma çok bağlı. Ön kayıtlı etiket bu çöküşü ayrıca göstermiyor ("bedel yok" ölçütü yalnız ortalamaya bakıyor): 9 kararlı ana koşulda D20'nin ort K'si +0,47, yani bedel yok; bedel yalnız darbeli/Doppler şerit ailesinde.
- Kalan 6 yeni koşulun referansı h6 olduğundan D değerleri ana koşullarla doğrudan karşılaştırılamaz.

## Beklentiler ve sonuç

| Beklenti (ön kayıt) | Sonuç |
|---|---|
| K: M1/M2 düzeltir %50 | **Düzeltmedi** (iki yöntem de D'yi bozdu) |
| H: aşama 1'de ≥2 puan iyi konfigürasyon %45 | **Çıktı** (c7 +3,2; ama tohum yayılımı ~6) |
| H: H20 Karar H'yi geçer %20 | **Geçmedi** (2,89 < 3, sınırda) |
| TR: kötü %50 / denk %35 / iyi %15 | **Denk** |
| D: Karar D'yi geçer %25 | **"Kısmen"** (tam geçmedi: yeni koşullarda K≥5 yalnız 2/6) |
| D: tek ortam eğitimi zaten genelliyor %45 | **Kısmen doğru**: bant için evet, anten sayısı için hayır |
| Aile-dışı genelleme değişmez | Sınanmadı |

## Beklenmedik bulgular

1. En büyük etki anten sayısında çıktı; beklemiyordum. Daha önce "tek bant, tek anten" yalnız sınırlama diye yazılmıştı; bu deney anten sayısını bir **gerçek sınırlama** olarak ölçülebilir hâle getirdi.
2. Taban kol T20, T'den (12000 sahne) kötü çıktı (ort D +7,4 vs +9,2) ve yalnız tohum kayıplarından: veri azlığı (11000 vs 12000) mümkün ama 3 tohumla ayrıştırılamaz. Bu, deney 19'daki "tohum kararsızlığı yüksek" bulgusunu doğruluyor: yakalama bazen tek tohumda 25–40 puan düşüyor.
3. Hiperparametre taramasında "daha çok tur" (c5, 24 tur) ve "daha yüksek pos_weight" (c4) doğrulamada **kötüleşti** (60,7 ve 63,8): ağ küçük veriyle fazla eğitilince bozuluyor olabilir.

## Sınırlar

- 3 tohum; tohum kararsızlığı yüksek (T20, D20). K kararları tek tohum kaybına duyarlı.
- Taban kol kendi içinde kararsız; K = kol − T20 tanımı bu yüzden şişiyor (Not 5).
- Yeni ortamlarda referans yalnız h6; ayarlı dedektörler (h14) yok.
- Dikkat ağı kapasite eşleşmesiz ve farklı kırpma; D20 darbeli çöküşünün nedeni (veri karışımı mı, tarif mi) ayrıştırılmadı.
- Sahne türü çeşitliliği (sokak dışı) hiç sınanmadı.
- Hiperparametre taraması tek-tek-değişiklik ve tek tohum; birleşimler denenmedi.
