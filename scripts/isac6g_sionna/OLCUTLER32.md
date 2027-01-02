# Deney 32 — Taze sahnelerde (veri32) donmuş sistemin ayarlı dedektörlere karşı üstünlüğü: daha yüksek güçle yineleme (iş 13; H2-2, H3-3, H1-6)

**Durum: ÖLÇÜTLER YAZILDI, YENİ SAHNELER HENÜZ ÜRETİLMEDİ, HİÇBİR DEDEKTÖR/AĞ YENİ SAHNELERDE ÇALIŞTIRILMADI.** Bu dosya yeni veri üretilmeden önce yazıldı ve GitHub'a gönderilecek (sunucu zamanı üçüncü taraf damgasıdır). Sonradan yapılan her değişiklik "SONRADAN" başlığı altında, tarihiyle eklenir.
**Tür:** doğrulayıcı. Hiçbir şey yeniden eğitilmez, ayarlanmaz, seçilmez: 8 ağ tohumu, ayarlı dedektörlerin (AMF/Kelly/ACE/Mahalanobis) ayarları ve 6 klasik dedektör **donmuş** (`donmus/`, SHA256SUMS ile doğrulanır).

## 1. Neden bu deney

Deney 22 (veri3) ve deney 24 (veri24), ağın ayarlı dedektörlere üstünlüğünü ölçemedi (E1 ana koşullarda 0/4 ve 1/4; D ≈ +2…+6,5 puan, aralıklar 0'ı çoğunlukla içeriyor). Üstelik sonraki çözümlemeler (deney 28, 30, 31: hayalet etiketi, yanlış alarm noktası, tanım eşiği) **bu iki veri kümesinin üstünde** seçildi ve görüldü; bu çözümlemelerin bulguları ("üstünlük yalnız FA ≤ 0,01'de var", "hayalet yanlış tepeleri sayılmayınca kayboluyor") ikisi de veri3/veri24 üzerinde keşfedildi. Bu deney şunu sorar:
*"Bu bulgular hiç görülmemiş sahnelerde, daha büyük örneklemle (3 kat) yinelenir mi?"*
Deney 24'ün sınırlılığı (aralık genişliği ±5–8 puan) bu deneyde örneklemi 1000 → **3000** test ve 3000 kal sahnesine çıkararak azaltılır (beklenen aralık ±2,5–4 puan).
Sonuç ne olursa olsun makalede aynen bildirilir.

## 2. Donmuş olanlar ve veri

| Ne | Nerede |
|---|---|
| Ağ, 8 tohum (`ag_genel`, 37 857 parametre; eğitim: veri2) | `donmus/d2/f28_16_{1..8}_ag_genel.pt` (= `cikti/d2/`); özetler `donmus/SHA256SUMS` |
| 4 ayarlı dedektör ayarı (deney 22, yalnız eğitim sahnelerinde seçildi) | `donmus/d22/ayar_son.json` |
| 6 klasik dedektör, ağ girdi/çıktı hattı, gürültü gücü σ² | `deney3.py`, `adaptif2.py`, `d.gurultu_gucu("f28")` |

**Yeni veri (veri32):** `uret32.py` = `uret24.py` ile aynı fizik, sahne ve protokol (28 GHz, 16 anten, N = 256, M = 64, aynı cadde); **yeni tohum kökü 20270103**, Sionna yol çözücü tohumları 150 000 000 kaydırılmış (veri3/veri24/veri2 ile çakışmaz). **3000 kal + 3000 test** sahnesi; karıştırıcı kanalları her ana aile (genis_bant, kismi_bant, ton) için 3000 ayrı kanal. Gürültü/dalga biçimi çekimi `TOHUM_RT = 32`. Koşullar: **test (karıştırıcısız), genis_bant, kismi_bant, ton** (4 ana koşul; yapısal koşullar bu deneyde yok: çöküşleri deney 22, 24, 26, 29'da belirlendi, yeni veri gerektirmez).
"Taze" sınırı: aynı simüle edilmiş caddeden yeni rastgele çekimler; bağımsız bir ortam ya da gerçek ölçüm değildir (makalede böyle yazılmalı).

## 3. Ön kayıtlı kararlar (h10 = 6 klasik + 4 ayarlı; referans nokta tahminiyle seçilir, deney 24 ile aynı)

- **K1 — E1 (oracle eşit yanlış tespit, 0,01/harita; B = 1000, tohum 32032):** "sağlandı" ⇔ D ≥ 5 puan **ve** yüzdelik-1,25 alt sınırı > 0; dört ana koşuldan ≥ 3'ünde sağlanırsa **YİNELENDİ**, aksi halde **YİNELENMEDİ**. (Deney 24 ile aynı kural.)
- **K2 — E2 (sabit eşik, eşik `kal`'dan 0,01/harita; tam hat bootstrap'ı kal + test + ağ tohumu):** "sağlandı" ⇔ D ≥ 5 **ve** alt sınır (1,25) > 0 **ve** ağın ortalama yanlış tespiti ≤ 0,02/harita; ≥ 3/4 ⇒ YİNELENDİ.
- **K3 — E1 üç yollu sınıf ve hüküm:** her koşul için *destekleniyor* (D ≥ 5 ve alt sınır > 0) · *≥ 5 puan üstünlük reddedildi* (%95 üst sınır < 5) · *belirsiz*. Hüküm: K1 YİNELENDİ ⇒ "üstünlük yeni sahnelerde de ≥ 5 puan"; K1 YİNELENMEDİ ve ≥ 3 koşulda "reddedildi" ⇒ "üstünlük < 5 puan"; aksi halde "belirsiz". Betimleyici: D > 0 ve %95 alt sınır > 0 olan koşul sayısı (küçük ama gerçek bir üstünlüğü gösterir).
- **K4 — yanlış alarm noktası (deney 30 B1'in yinelemesi):** h10, oracle eşit yanlış tespit, **FA = 0,03**, dört ana koşulun **hepsinde D < 5** ⇔ "0,03'te üstünlük yok (deney 30 B1 yinelendi)"; en az bir koşulda D ≥ 5 ise "yinelenmedi". (FA ∈ {0,003; 0,01; 0,03; 0,1} tam tablo betimleyici; aynı kod, deney 30'daki hücre içi denetimle.)
- **K5 — hayalet (deney 31 birincil hücre, `test`, h10):** hayalet yanlış tepeleri (0 dB, R = 6) sayılmadığında Δ = D(tüm) − D(hayalet_yok) ≥ 4 **ve** %95 alt sınır > 0 ⇔ **YİNELENDİ**; Δ > 0 ve alt sınır > 0 ama Δ < 4 ⇔ YÖNÜ DOĞRULUYOR; aksi halde YİNELENMEDİ. Betimleyici: 15 hücre ızgarasında Δ ≥ 4 ve alt sınır > 0 olan hücre sayısı; mesafeden bağımsız etiketleme; h6.
- **Betimleyici (karar vermez):** h6 havuzu; veri3 / veri24 / veri32 D değerleri yan yana; %95 (yüzdelik 2,5) alt sınırlar.

## 4. Koşu öncesi kapı ve denetimler

1. **Yeniden üretim kapısı (yeni veriye dokunmadan, koşudan önce):** `KAPI=1 deney32.py` bu deneyin skorlama hattını **veri24'ün ilk parçasında (kal ve test, 50'şer sahne, TOHUM_RT = 24)** çalıştırır; `karar32.py kapi` sonucu `cikti/d24/skor_{kal,test}.pkl` ile karşılaştırır: 18 yöntemin hepsinde ilk 50 sahnenin yanlış tepe ve hedef skorları **birebir aynı** olmalı. Sağlanmazsa veri üretilmez. **Kapı, bu dosya yazılırken çalıştırıldı ve geçti:** kal ve test, 18 yöntem, ilk 50 sahne, birebir aynı oran 1,000000 (`cikti/d32_kapi`).
2. **Hata arama (sayılar kullanılmaz):** `DUMAN=1` ile üretim (50 + 50 sahne, Sionna; 103 sn), skorlama (kal + test + ton, 3 ağ; 384 sn) ve `karar32.py duman` (B = 20) hatasız çalıştı. Bu koşularda hiçbir sayıya bakılmadı.
3. **Çapraz denetim:** `karar32.py` içinde FA = 0,01 noktası (yanlış alarm eğrisi) `karar.json` E1 ile birebir karşılaştırılır (fark > 1e-8 ise durur).
4. Üretim sonrası yalnız dosya sayısı ve şekil kontrolü yapılır (kal_000-059, test_000-059, jammer_000-179; her `yanki` dizisi (50, 16, 256, 64)); hiçbir dedektör/ağ üretim aşamasında çalıştırılmaz.

## 5. Önceden yazılmış beklentiler (veriyi görmeden, 2 Ocak 2027; kör değil: deney 22, 24, 28, 30, 31'i biliyorum)

| Beklenti | Olasılık |
|---|---|
| Kapı geçer (%100 birebir) | %90 |
| K1 YİNELENDİ (E1 ≥ 3/4) | %20 |
| K2 YİNELENDİ (E2 ≥ 3/4) | %10 |
| K3: "üstünlük < 5 puan" %30 · "belirsiz" %50 · "≥ 5 puan" %20 | |
| Betimleyici: E1 h10'da D > 0 ve alt sınır > 0 olan koşul ≥ 3/4 | %50 |
| K4 (0,03'te hiçbir koşulda D ≥ 5) | %85 |
| K5 YİNELENDİ %50 · yönü doğruluyor (Δ < 4) %25 · yinelenmedi %25 | |
| h6'da E1 ≥ 3/4 (klasiklere üstünlük) | %90 |

Güç sınırı (önceden bilinen): 3000 sahnede D'nin %95 aralığının yarı genişliği yaklaşık ±2,5–4 puan beklenir. Gerçek üstünlük ≈ +4,5 ise K1 ("D ≥ 5") çoğunlukla sağlanmaz, ama alt sınır 0'ın üstünde çıkabilir; bu yüzden betimleyici sayı ve K3 ayrı raporlanır ve **"YİNELENMEDİ" "üstünlük yok" diye yazılmaz**; sınıf çıktısı esas alınır.

## 6. Sonuca göre makalede nasıl konumlanılacağı (önceden)

| Sonuç | Makale iddiası |
|---|---|
| K1 ve K2 YİNELENDİ | "Ağın ayarlı dedektörlere üstünlüğü taze sahnelerde de doğrulandı." |
| K1 YİNELENMEDİ, betimleyici D > 0 anlamlı | "Ağ, sıkı yanlış alarm noktasında ayarlı dedektörlerden küçük (≈ 3–5 puan) ama tutarlı biçimde üstün; ≥ 5 puan iddiası desteklenmedi." |
| K1 YİNELENMEDİ ve "reddedildi" çoğunlukta | "Ağ, ayarlı dedektörlerle eşdeğer; ≥ 5 puan üstünlük reddedildi." |
| K4 ve K5 YİNELENDİ | "Üstünlük yalnız sıkı yanlış alarm noktasında ve hayalet yanlış tepelerinin bastırılmasından geliyor (üç veri kümesinde)." |

## 7. Yasaklar ve sapma kuralı

- Bu dosya push edildikten sonra ağ/ayar/eşik seçimi, ölçütler, referans kuralı, B, tohumlar, koşul kümesi, sahne sayısı (3000 + 3000) değiştirilmez. Üretim ya da skorlama kodunda hata çıkarsa (bellek, çökme) yalnız koda dokunulur ve "SONRADAN"da neden/ne zaman yazılır; sayıları etkileyen bir düzeltme, yeni sahnelerin sayılarına bakılmadan yapılır.
- Koşu kesilirse kaldığı yerden sürer (parça önbelleği). Sonuç ne olursa olsun tam tablo rapor edilir.

## 8. Sınırlılıklar (önceden)

- Aynı simüle edilmiş cadde: "taze" = yeni rastgele çekim, yeni ortam değil; sistematik simülasyon-gerçek farkı (sim2real) bu deneyle ölçülmez.
- Eşikler E1'de oracle (test etiketli); E2 dağıtılabilir nokta.
- Referans seçimi, bootstrap içinde yeniden yapılmaz (E1'de deney 24 ile aynı; SONUC24'te belirtildi): ağ lehine hafif yanlılık.
- Hayalet = "hedef dışı ≥ 0 dB deterministik yankı" (ayrıştırılamaz); karşı-olgusal etiketleme; ağın eğitim etiketleri değişmedi.
- Yalnız 4 ana koşul; karıştırıcı aileleri üçü; yapısal koşullar dışarıda.

## 9. Kod özetleri (yayım anındaki sürüm; SHA-256 ilk 16 hane)

| Dosya | SHA-256 |
|---|---|
| `uret32.py` | 2c8c3bf37baa9ff7 |
| `deney32.py` | 42253ce7f6b0ca92 |
| `karar32.py` | 082323475b995da3 |
| (yeniden kullanılan, değişmeyen) `karar30.py` | 6f6a164fe90c8dd6 |
| (yeniden kullanılan, değişmeyen) `karar31.py` | 7aa96bb3c7ad4515 |

## 10. Çıktılar ve süre

`cikti/veri32/f28/` (üretim; yaklaşık 1,8 sa), `cikti/d32/` (skor_*.pkl, ozellik32_*.pkl, karar.md/json, karar32.md/json; skorlama yaklaşık 7 sa, 3 işçi). Sonuç: `SONUC32.md`; satır `DENEY_OZET_TABLOSU.md`'ye.
