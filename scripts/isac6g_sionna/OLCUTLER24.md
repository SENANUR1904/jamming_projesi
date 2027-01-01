# Deney 24 — Doğrulayıcı (onaylayıcı) deney: yeni sahnelerde, donmuş ağlar ve donmuş dedektörlerle

**Durum: ÖLÇÜTLER YAZILDI, DENEY HENÜZ ÇALIŞTIRILMADI.** Bu dosya, yeni sahneler üretilmeden ve hiçbir yeni sahnede hiçbir dedektör/ağ çalıştırılmadan önce
yazıldı ve GitHub'a gönderildi (GitHub'ın sunucu zamanı üçüncü taraf zaman damgasıdır). Dosyadan sonra yapılan her değişiklik, değişiklik tarihi ve nedeniyle
"SONRADAN" başlığı altında eklenir; yukarıdaki metin değiştirilmez.

## 1. Neden bu deney (ve ne olmadığı)

Deney 22'de (0,01 yanlış tespit/harita noktasında yeniden ayarlanmış AMF/Kelly/ACE/Mahalanobis dedektörleriyle) ağın ayarlı dedektörlere üstünlüğü ölçülemedi:
S4 = 0/4, S7 = 0/7 (ağ − en iyi havuz farkı +1,7 … +3,0 puan, hiçbirinde %95 alt sınır ≥ 0'ın belirgin üstünde değil; SONUC22.md).
Hakemler bu noktayı "ayarsız karşılaştırma" diye eleştirmişti; deney 22 eleştirinin haklı olduğunu gösterdi.

Bu deney o sonucu **kurtarmak için değil**, şu soruya yeni veriyle, önceden yazılmış ölçütle cevap vermek için yapılır:
*"Deney 22'de gördüğümüz durum, eski değerlendirme sahnelerinin (veri3) ya da seçilen ölçütün bir yan etkisi miydi, yoksa yeni sahnelerde de aynı mı çıkıyor?"*
Sonuç ne olursa olsun, makalede aynen bildirilir (bkz. bölüm 8).

Deney 22 verisi (veri3) karar için yeniden kullanılmaz: o veride 3–22. deneylerin tümü değerlendirildi ve sonuçlar görüldü. Yeni sahneler (veri24) hiç görülmedi.

## 2. Donmuş olanlar (bu deneyde HİÇBİR şey yeniden eğitilmez, ayarlanmaz, seçilmez)

| Ne | Nerede | SHA-256 (ilk 16 hane) |
|---|---|---|
| Ağ, 8 tohum (`ag_genel`, 37 857 parametre, eğitim: veri2 `egitim`) | `cikti/d2/f28_16_{1..8}_ag_genel.pt` | 1: ee8ba21318b23ac5 · 2: 68d13b3a22b4080f · 3: f4f2b5e2c3933223 · 4: c72e28a4de4fd79b · 5: eb1038cc34b23061 · 6: 5b5816cc71f65a87 · 7: d6a5bf0656097e65 · 8: 9283bc9079120e82 |
| 4 ayarlı uyarlanabilir dedektör ayarı (deney 22, yalnız eğitim sahnelerinde seçildi) | `cikti/d22/ayar_son.json` | b6003129458db94f (tam: b6003129458db94f2b7e419914470dd9c6ee661d203630d2103f1b20dfbf47c1) |
| 6 klasik dedektör (CA/GO/SO/OS-CFAR, komşu genel, komşu satır-sütun) | `deney3.py`, `adaptif2.py` | bkz. bölüm 9 (kod özetleri) |
| Gürültü gücü σ² = 2,049e-11 (yeniden üretilmiş veri2 eğitim 0–2'den; deney 22 ile aynı) | `d.gurultu_gucu("f28")` | — |

Seçilmiş ayarlar (deney 22): AMF = genel ön-işlem, pencere 25/9, yükleme 1,0, açı 32, max, k3c; Kelly = ham, 25/9, 0,1, 32, max, k3c;
ACE = satır_sütun, 33/13, 1e-4, 32, max, k3c; mah = ham, 33/13, 1e-4, k3c.

## 3. Veri (yeni)

- Aynı simülatör, aynı sahne, aynı 16 antenli düzen, aynı protokol (N = 256, M = 64, 28 GHz): `uret24.py` = `uret3.py` + yeni tohumlar
  (kök 20270102; Sionna yol çözücü tohumları 50 000 000 kaydırılmış; eski veri2 ve veri3 ile çakışmaz).
- `kal` 1000 sahne (eşik sahneleri, karıştırıcısız) + `test` 1000 sahne + karıştırıcı kanalları 20–139. parça.
- Koşullar (7): test (karıştırıcısız), genis_bant, kismi_bant, ton (ana 4) + darbeli, menzil_seridi, doppler_seridi.
- Değerlendirme: `deney24.py` = `deney22.py` ile aynı akış; tek farklar: veri yolu (veri24), gürültü/dalga biçimi tohumu `TOHUM_RT = 24`, ham sahne başı skorların kaydı.
- "Yeni veri" sınırı: yeni sahneler aynı simüle edilmiş caddeden, yeni rastgele çekimlerle üretilir. Bu bağımsız bir ortam ya da gerçek ölçüm değildir; yalnızca
  veri3'e özgü şans/seçim etkisini ayırır. (Makalede bu şekilde yazılmalıdır.)

## 4. Birincil uç noktalar (2 tane; aile = 2, bu yüzden alt sınır için yüzdelik 1,25 kullanılır = iki yanlı %97,5 aralığı)

Referans dedektör, her koşulda ve her uç noktada, **nokta tahminine göre** en iyi olan h10 dedektörüdür (h10 = 6 klasik + 4 ayarlı). Referans seçimi bootstrap içinde
yeniden yapılmaz (sınırlılık: aralıklar referansın seçimindeki belirsizliği içermez; bu ağ lehine hafif bir yanlılıktır ve raporlanır).

**E1 — Eşit yanlış tespit (0,01/harita), test sahneleri yeniden örneklenir (B = 1000, tohum 24024).**
D₁ = (8 ağ tohumunun ortalama yakalama %'si) − (referansın yakalama %'si); her ikisinde de eşik aynı test sahnelerinden, kendi etiketleriyle 0,01 yanlış tespit/harita verecek biçimde seçilir (deney 3–22'deki "eşit yanlış tespit" tanımı; bu yüzden "oracle" eşiktir ve dağıtılabilir bir çalışma noktası değildir).
Koşul "sağlandı" ⇔ D₁ ≥ 5 puan **ve** D₁'in yüzdelik-1,25 alt sınırı > 0.
**E1 kararı: dört ana koşuldan en az 3'ünde sağlandıysa (S4 ≥ 3) E1 başarılı.** (Deney 3–22 ile aynı çubuk.)

**E2 — Sabit eşik (dağıtılabilir nokta): eşik `kal` sahnelerinden 0,01/harita ile bir kez belirlenir, test sahnelerinde uygulanır.**
Referans: yanlış tespiti ≤ 0,02/harita olan h10 dedektörleri arasında en yüksek yakalamalı olan (yoksa tüm h10).
Tam hat bootstrap'ı (B = 1000, aynı tohum akışı): her çekimde **kal sahneleri**, **test sahneleri** ve **ağ tohumları** birbirinden bağımsız yeniden örneklenir; eşikler yeniden hesaplanır.
Koşul "sağlandı" ⇔ D₂ ≥ 5 puan **ve** yüzdelik-1,25 alt sınırı > 0 **ve** ağın ortalama yanlış tespiti ≤ 0,02/harita (test sahnelerinde, sabit eşikle).
**E2 kararı: dört ana koşuldan en az 3'ünde sağlandıysa başarılı.** Karıştırıcılı koşullarda kal eşiği (karıştırıcısız) ağ için çok fazla yanlış tespit üretirse (deney 22'de 0,9–13,7/harita), E2 o koşulda sağlanmaz; bu bir "başarısızlık" olarak sayılır ve öyle raporlanır.

Üç yollu sınıflama (her koşul, her uç nokta): **destekleniyor** (yukarıdaki "sağlandı") · **≥5 puan üstünlük reddedildi** (%95 üst sınır < 5) · **belirsiz** (ikisi de değil).
Bu sınıflama, "sağlanmadı" ile "üstünlük yok" ifadelerinin karıştırılmasını önler.

## 5. İkincil / betimleyici çıktılar (karar vermez)

- Her iki uç nokta için h6 havuzu (yalnız 6 klasik) — ağın klasik dedektörlere üstünlüğü.
- Yedi koşulun tamamı (S7), üç zayıf koşul (darbeli, menzil şeridi, Doppler şeridi) ayrı raporlanır; bunlar ana karardan ve E1/E2 sayımından hariçtir (S4 zaten dört ana koşuldur).
- Deney 22 (veri3) ve deney 24 (veri24) D değerleri yan yana; fark büyükse gösterilir.
- %95 alt sınır (yüzdelik 2,5) da tabloda raporlanır.

## 6. Önceden yazılmış beklentiler (veriyi görmeden, 1 Ocak 2027)

| Beklenti | Olasılık (öznel) |
|---|---|
| E1 başarısız (S4 ≤ 1) | %80 |
| E1 başarılı (S4 ≥ 3) | %7 |
| E2 başarılı (S4 ≥ 3) | %25 |
| h6 havuzunda E1 başarılı (S4 ≥ 3) | %90 |
| Darbeli ve Doppler şeridinde D₁ < −20 puan (ağ çok kötü) | %95 |
| Ağın yakalaması deney 22'ye göre ±5 puandan fazla oynamaz (ana 4 koşulda) | %70 |

Güç sınırı (önceden bilinen): 1000 test haritasında D'nin %95 aralık genişliği deney 22'de yaklaşık ±5–8 puan çıktı. Bu yüzden gerçek üstünlük +5 puan ise bile
alt sınırın 0'ın üzerinde çıkması pek olası değildir; E1 yalnızca gerçek üstünlük yaklaşık ≥ 8 puan olursa sağlanır. **Bu nedenle "başarısız" sonucu "üstünlük yoktur"
diye yazılamaz; sınıf çıktısı (belirsiz / reddedildi) esas alınır.** Gücü artırmak için sahne sayısını artırmıyoruz: aynı 1000+1000 protokolü, karşılaştırılabilirlik için.

## 7. Yasaklar ve sapma kuralı

- Bu dosya yayımlandıktan (push) sonra: ağ/ayar/eşik seçimi, ölçüt, referans kuralı, B, tohum, koşul kümesi değiştirilmez.
- Kodda hata çıkarsa (ör. bellek, çökme) yalnız koda dokunulur; düzeltme "SONRADAN" başlığında neden/ne zaman yazılır ve sayılar etkilenmiyorsa koşu sürer; etkileniyorsa
  düzeltme, yeni sahnelere bakmadan ve hata mesajı dışında sayılara bakılmadan yapılır.
- Hata arama: yalnız eski veri3 üzerinde, `DUMAN=1` ile 1 parça (sayılar kullanılmaz). Yeni veriye hiçbir dedektör/ağ, üretim betiğinin kendi doğrulaması (dosya sayısı, şekil) dışında dokunmaz.
- Sonuç ne olursa olsun tam tablo (h10/h6 × E1/E2 × 7 koşul) rapor edilir; seçici alt küme raporlanmaz.

## 8. Sonuca göre makalede nasıl konumlanılacağı (önceden)

| Sonuç | Makale iddiası |
|---|---|
| E1 ve E2 başarılı | "Ağ, ayarlı uyarlanabilir dedektörlere karşı da dört ana koşulda üstün; yeni sahnelerde doğrulandı." (deney 22 sonucu veri3'e özgü bir sapma olarak yazılır) |
| E1 başarısız, E2 başarılı | "Dağıtılabilir eşikte üstünlük; oracle eşikte ölçülemedi." (E2'nin referans/eşik sınırlılıklarıyla) |
| İkisi de başarısız (beklenen) | "Ağ klasik CFAR/komşu dedektörlerden üstün (h6); 0,01'de ayarlı uyarlanabilir dedektörlere üstünlüğü ölçülemiyor. Ağın katkısı: çok daha düşük hesap/bellek maliyeti (deney 23) ve ayarsız çalışma." |
| Sınıf "reddedildi" çoğunlukta | "Ağ, ayarlı uyarlanabilir dedektörlerle eşdeğer bulunur; ≥5 puan üstünlük reddedildi." |

## 9. Kod özetleri (yayım anındaki sürüm; SHA-256 ilk 16 hane)

| Dosya | SHA-256 (ilk 16 hane) |
|---|---|
| `uret24.py` | c97eaec0543f4c6b |
| `deney24.py` | 0a3eccf2bfe7fdbc |
| `karar24.py` | 5f896005a285eafc |
| `deney3.py` (klasik dedektörler, ölçüm yardımcıları) | 2004153a7193292c |
| `adaptif2.py` (ayarlı dedektörlerin kodu) | bca5c7cf245ee4e3 |

Hata arama: `DUMAN=1 deney24.py` eski veri3'ün 1 parçasında (2 koşul, 3 ağ) hatasız bitti (416 sn); `karar24.py d24_duman` hatasız çalıştı (tek bir JSON yazdırma hatası, sayılara
dokunmadan düzeltildi). Bu koşulun sayıları (yalnız 50 sahne) kullanılmaz. Yeni veriye (veri24) henüz hiçbir şey çalıştırılmadı.

## 10. Zaman çizelgesi (tahmini ve gerçekleşen)

Tahmini: veri üretimi ≈ 1 sa, değerlendirme ≈ 4 sa, karar ≈ 10 dk. Gerçekleşen zamanlar bu bölümün altına eklenir.

**Gerçekleşen (1 Ocak 2027):** ölçütler + kod commit ef32543, push 12:47:07 · üretim 12:47:13 – 13:24 (2201 sn, 160 dosya) · değerlendirme 13:24 – 17:05 (13 273 sn) · karar 17:17.

## SONRADAN (veri görüldükten sonra eklendi; yukarıdaki ölçütler değiştirilmedi)

- Ölçütlerde değişiklik yapılmadı; kodda değişiklik yapılmadı (hata arama dışında, push'tan önce). Sonuç: `SONUC24.md`.
- E1 S4 = 1/4, E2 S4 = 0/4 (h10) → her iki uç nokta da başarısız. Bölüm 6'daki bir beklenti ("ağın yakalaması deney 22'ye göre ±5 puandan fazla oynamaz") sonuç yazılırken kontrol edildi ve tuttu.
- SONUC24.md'deki "deney 22 ile yan yana" tablosu ve "%95 alt sınırla S4 = 2/4" notu veri görüldükten sonra eklenmiş betimleyici içeriktir; karar vermez.

