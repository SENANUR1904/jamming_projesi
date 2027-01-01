# Deney 26 — Darbeli karıştırıcı çelişkisi ve Doppler şeridi çöküşünün tanısı (H3-4, H4-2)

**Durum: ÖLÇÜTLER YAZILDI, DENEY HENÜZ ÇALIŞTIRILMADI.** Bu dosya, ölçülecek sahneler işlenmeden ve sayılar hesaplanmadan önce yazıldı ve GitHub'a gönderilecek (sunucu zamanı üçüncü taraf damgasıdır). Sonradan yapılan her değişiklik, "SONRADAN" başlığı altında tarih ve nedenle eklenir; yukarıdaki metin değiştirilmez.
**Tür:** tanısal (mekanizma) deney; yeni bir üstünlük iddiası sınanmaz. Hiçbir ağ/ayar/eşik yeniden seçilmez.

## 1. Hakem cümleleri

- **H3-4 / H4-2 (darbeli):** *"Darbeli sonuçlar çelişkili: 10–30% sembol karıştırıldığında CNN 20–28 puan geride (Şekil 4a), ama 0,25 görev oranında 7,1 puan önde (Tablo 3); bu aralıktadır. Açıklayın."*
- **H3-4 (Doppler şeridi):** *"24–40 puanlık Doppler şeridi kaybı 'incelenmedi'; açıklayın."*

## 2. Ön bilgi (sonuçlar görülmüş; tanı yapılacak çelişki)

- Eski "darbeli" (deney 2–24, Şekil 4a): **tek, bitişik bir sembol bloğu**, M = 64 sembolün %10–30'u (`deney.maske`: `m[:, (b+arange(kk))%M] = 1`). Izgara ortalama gücü sabit (JNR ~ U(0,15) dB), yani blokta güç 1/görev katı.
  Deney 24'te ağ bu koşulda yanlış tespiti **1,00/harita** (kal eşiğiyle), D = −45,4 (oracle); sabit eşikte "geçersiz".
- Yeni "darbe_25" (deney 17, Tablo 3): **periyodik kapı**, periyot U(6,10) sembol, görev oranı 0,25, aynı güç eşitleme. Ağ bu koşulda yanlış tespit 0,011, D = +7,1.
- İki model yalnız görev oranında değil **yapıda** (tek bitişik blok ↔ periyodik kapı) ve ortalama görev oranında (0,10–0,30, ort. 0,20 ↔ 0,25) farklı. Makaledeki "çelişki", bu farkın açıklanmamasından doğuyor olabilir; bunu ölçerek göstereceğiz.
- Doppler şeridi (`doppler_seridi`): tüm menzil hücrelerinde tek bir Doppler hücresinde (|d| ∈ [3, 31]) dar şerit; gücü gürültünün 10^(U(−15,0)/10) katı. Deney 24'te ağ yanlış tespiti 14,35/harita.
- **Hata arama koşusunun izlenimi (açık beyan):** parça S'yi eski veri3'ün 50 sahnesinde, 3 ağla hata arama amacıyla çalıştırdım (sayılar kullanılmaz). Gördüğüm şey: şeritli sahnede yanlış alarmlar 16,5/harita, tamamı şerit hücresinin ±2 hücresinde; oyuk (aşağıda) yanlış alarmı 0,2/harita'ya indiriyor; karıştırıcısız + oyuk kontrolü 0,17/harita. Yani parça S için tahminlerim **kör değil**. Aşağıdaki S tahminleri bu izlenimden sonra yazılmıştır ve öyle okunmalıdır. Parça P için hiçbir sayı görülmedi (hata arama koşusunun sayıları bakılmadı).

## 3. Parça P — Darbeli yapı taraması (ağ + h10 + h6, donmuş)

**Sahneler:** deney 24'ün test sahneleri (veri24, ilk 6 parça = 300 sahne/koşul), deney 24'ün `darbeli` koşulunun jammer→baz kanalları, yeni gürültü çekimi (`TOHUM_RT = 26`). Eşik sahneleri: deney 24 `kal` (aynı donmuş hat).
**Koşullar (9):** `darbeli_eski` (deney 24 ile aynı kod yolu; yeniden üretim kontrolü), `blok_{0,10; 0,20; 0,30}` (tek bitişik blok, sabit görev oranı), `kapi_{0,10; 0,20; 0,25; 0,30; 0,50}` (periyodik kapı, periyot U(6,10)). Güç eşitleme: ızgara ortalaması deney 2'deki tanımla aynı (JNR ~ U(0,15) dB), yalnız maske değişir.
**Ölçüler:** her koşulda (i) D = ağ (8 tohum) − en iyi h10 dedektörü, oracle eşit yanlış tespit 0,01/harita, %95 aralık (test sahneleri yeniden örneklenir, B = 1000, tohum 26026); (ii) ağın ve referansın yanlış tespiti ve yakalaması, kal eşiğiyle (sabit eşik); (iii) D (yalnız klasik h6).
**Kod:** `deney26.py` (sahne üretimi + skorlama), `karar26.py` (karar).

**Karar kuralları (ön kayıtlı):**
- **"Yapı açıklıyor"** ⇔ eşleşen üç görev oranında (0,10; 0,20; 0,30) D(kapı) − D(blok) ≥ 15 puan ve ağın kal eşiğiyle yanlış tespit oranı (blok/kapı) ≥ 5× olan görev oranı sayısı ≥ 2.
- **"Görev oranı açıklıyor"** ⇔ blokta D'nin 0,10–0,30 arasındaki yayılması (max − min) ≥ 15 ve kapıda < 15.
- Hiçbiri sağlanmazsa: "iki açıklama da ölçütü karşılamadı; çelişkinin nedeni burada belirlenemedi".
- Yeniden üretim kontrolü (karar değil): `darbeli_eski` koşulunda ağın yanlış tespiti ≥ 0,3/harita ve D ≤ −20 ise deney 24 yeniden üretilmiş sayılır; değilse bu deneyin kurulumu deney 24'ten farklıdır (rapor edilir).
- Bağlantı (karar değil): `kapi_0,25`'te ağın yanlış tespiti ve D, deney 17 `darbe_25` ile (0,011; +7,1) karşılaştırılır; deney 17'de ayarlı dedektör havuzu (h14) farklıydı, bu yüzden D yalnız yön kontrolüdür.

**Beklentiler (Parça P, kör):** yapı açıklıyor %75; görev oranı açıklıyor %10; hiçbiri %15. `darbeli_eski` yeniden üretimi %90. `kapi_0,25`'te ağ yanlış tespiti ≤ 0,05 %70.

## 4. Parça S — Doppler şeridinde ağın yanlış alarmları nerede? (yalnız ağ, donmuş)

**Sahneler:** aynı 300 sahne dört biçimde (eşleşmiş gürültü, aynı rng akışı): **F** karıştırıcısız, **S** Doppler şeridi, **FN** karıştırıcısız + oyuk, **SN** şerit + oyuk. *Oyuk:* şerit Doppler hücresi ±2 hücre (5 hücre), tüm menzillerde, şeritten uzak sütunların gürültü düzeyinde (ortanca güç / ln 2) rastgele karmaşık gürültüyle değiştirilir. (Önce sıfırla doldurmayı denedim; karıştırıcısız kontrolde ağ 77 yanlış alarm/harita verdi, yani sıfır oyuk geçersiz bir karşı-olgu çıktı. Bu yüzden gürültü dolgusu seçildi. Bu değişiklik hata arama aşamasındadır, karar sayıları görülmeden yapıldı.)
**Eşik:** deney 24 `kal` sahnelerinden her ağ tohumu için 0,01/harita; tüm biçimlerde aynı.
**Ölçüler:** her biçimde (8 tohum ortalaması): yanlış alarm/harita; yanlış alarmların yüzde kaçı şerit hücresinin ±2 ve ±6 hücresinde; hedef yakalama (şerit ±2 içinde ve dışında ayrı).
**Kod:** `serit26.py`.

**Karar kuralları (ön kayıtlı):**
- **"Şeride yerel"** ⇔ S biçiminde yanlış alarmların ≥ %60'ı şeridin ±2 hücresinde **ve** SN'de yanlış alarm ≤ 0,5/harita **ve** SN − FN ≤ 0,2/harita (oyuğun kendi etkisi ayrı tutulur).
- **"Yaygın"** ⇔ şeride yerel değil ve S'de ≥ 1/harita yanlış alarm varsa: çöküşün nedeni şeridin komşuluğundan daha geniştir (ör. genel beyazlatma kovaryansı ya da ağın ölçek duyarlılığı); bu deneyde ayrıştırılamaz.
- **"Şerit kaybı hedefe de vuruyor"** (ayrı soru): şerit ±2 içindeki hedeflerin yakalaması (S) şerit dışındakinden ≥ 10 puan düşükse evet. (Oyukta şerit içindeki hedefler tasarım gereği kaybolur; bu bir tanı sonucu değil, bir bedeldir ve raporlanır.)

**Beklentiler (Parça S; hata arama izleniminden sonra yazıldı, kör değil):** şeride yerel %80; yaygın %10; oyuğun kontrolde artefakt yaratması (FN ≥ 0,1/harita) %60.

## 5. Yasaklar ve sapma kuralı

- Bu dosya push edildikten sonra ölçütler, kurallar, koşul kümesi, sahne sayısı ve tohumlar değiştirilmez. Kod hatası çıkarsa yalnız koda dokunulur ve "SONRADAN" başlığında not edilir.
- Sonuç ne olursa olsun tam tablo raporlanır.
- Bu deney ağı iyileştirmez; yalnız çöküşün mekanizmasını tanılar. İyileştirme (ör. Doppler şeridine karşı ağ tasarımı) ayrı, yeni bir ön kayıtlı deney olur.

## 6. Sınırlılıklar (önceden)

- Tek sahne (cadde), tek bant, 16 anten; karıştırıcı modelleri basit (gürültü benzeri maske × kanal; şerit = tek Doppler hücresi).
- P'de h10 referansı nokta tahminine göre seçilir; aralıklar referans seçimini içermez. 300 sahne/koşulla aralıklar deney 24'ten (1000 sahne) geniştir (yaklaşık ±6–8 puan); eşik 15 puanlık farklar bu genişliğe göre seçildi.
- Oyuk, oracle bir karşı-olgudur (şerit hücresini bilir); dağıtılabilir bir çözüm değildir. Yalnız "yanlış alarmların kaynağı şerit mi" sorusunu yanıtlar.
- Yapı (blok/kapı) dışında görev oranı ve güç dağılımı da değişebilir (blokta güç 1/görev katı; kapıda kapı açıkken 1/görev katı): ızgara ortalama gücü iki modelde de aynıdır, ama anlık güç ve süre farklıdır; bu açıklamaya dahildir ("yapı" = blok/kapı çifti).

## 7. Kod özetleri (yayım anındaki sürüm; SHA-256 ilk 16 hane)

| Dosya | SHA-256 |
|---|---|
| `deney26.py` | 60d5b586f536d47d |
| `serit26.py` | a3286ffe428646c0 |
| `karar26.py` | fafa88e86ecbc840 |

Hata arama: `DUMAN=1 deney26.py` (eski veri3, 1 parça, 2 koşul, 3 ağ) hatasız bitti (255 sn); `karar26.py d26_duman` çökmeden çalıştı (sayılara bakılmadı); `DUMAN=1 serit26.py` hatasız bitti (sıfır oyuk → gürültü dolgulu oyuk değişikliği sonrası). Yeni sahneler (veri24 test, ilk 6 parça) üzerinde parça P/S için henüz hiçbir şey çalıştırılmadı.
Tahmini süre: parça P ≈ 50–60 dk (9 koşul × 300 sahne, 3 işçi), parça S ≈ 10 dk.
