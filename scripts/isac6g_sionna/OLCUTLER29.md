# Deney 29 — Yanlış tespit izleyen güvenlik kapısı ve geçerlilik tablosu (Hakem 3: darbeli ve Doppler şeridi açıkları)

**Durum: ÖLÇÜTLER YAZILDI, ANALİZ HENÜZ ÇALIŞTIRILMADI.** Bu dosya sonuçlar görülmeden yazıldı ve GitHub'a gönderilecek (sunucu zamanı üçüncü taraf damgasıdır). Sonradan yapılan her değişiklik "SONRADAN" başlığı altında, tarihiyle eklenir.
**Tür:** mekanik geçerlilik sınaması (mevcut skorların yeniden çözümlemesi). Yeni sahne, ağ ya da dedektör çalıştırılmaz; hiçbir şey yeniden eğitilmez/ayarlanmaz. **Yeni bir üstünlük iddiası sınanmaz.**

## 1. Neden

Hakem 3: *"Pulsed, range-band and Doppler-band jamming are excluded, yet Fig. 4(a) shows deficits of about 20–43 points for pulsed and Doppler-band jamming."* Deney 24/25/26'da ağın sabit eşikteki yanlış tespiti darbeli (bitişik blok), menzil şeridi ve Doppler şeridinde 1,00 / 0,97 / 14,35 harita başına çıktı (hedef 0,01); yani ağ o koşullarda çalışma noktasında değil. Ayarlı AMF de bu üç koşulda geçersiz (0,24 / 2,60 / 4,21). Yanlış tespiti ≤ 0,02 kalan dedektörler yalnız klasik satır-sütun CFAR'lardır (SONUC25 §2). Soru: **haritada ağın kendi çıktısına bakarak "kalibrasyon bozuldu" diyen basit bir kapı, bozulan haritaları klasik CFAR'a devredip yanlış tespiti çalışma noktasına geri getirir mi, ve karıştırıcısız/ana koşullarda ağdan çok şey götürmeden mi?**

## 2. Açık beyanlar (sonuç görülmeden önce)

1. **Kapı, gördüğümüz başarısızlığa bakılarak tasarlandı.** Aynı veri kümeleri (veri3 = deney 22, veri24 = deney 24) bu başarısızlığı göstermişti. Bu deney kapının **mekanik olarak çalışıp çalışmadığını** sınar; yeni koşullara/sahnelere genelleme kanıtı **değildir**. Genelleme sınaması ancak taze sahnelerde (ileride planlanan veri29) yapılabilir.
2. **Yedek kol seçimi bilgiden etkilenmiştir.** SONUC25'ten biliniyor: yedek olarak `komsu_satir_sutun`'un Doppler şeridinde yanlış tespiti 0,17 (> 0,02); `tek_satir_sutun` ve `ikikat_satir_sutun` üç yapısal koşulda ≤ 0,02 (veri24). Bu yüzden üç kol (tek, komşu, ikikat satır-sütun CFAR) **ayrı ayrı ve eşit statüyle** ön kaydedilir; "en az bir kol geçerli" kuralı çoklu deneme içerir ve bu sonuçta açıkça belirtilir. Hangi kolun geçerli olduğu raporlanır.
3. **Parametreler tek atışta sabitlendi, taranmaz:** `t_düşük` = kal'da 0,1 yanlış tepe/harita; kapı tetik oranı %1; ağ ve yedek eşikleri kal'da 0,01/harita. Duyarlılık tablosu (0,03 / 0,3 ve %0,5 / %2) betimleyicidir, karar vermez.
4. **Sınırlar:** hızlı chirp (deney 17) ve gerçek FMCW (deney 18) bu deneyde yoktur (sahne başına skor dosyaları bu formatta yok). Kapı, karıştırıcısız kal haritalarına göre kalibre edilir (kal'da sahne başına hedef sayısı ortalama ~1,5; ağın kal'da harita başına toplam tepe sayısı en çok 4); hedef sayısı çok fazla sahnelerde yanlış tetiklenebilir. Uyarlamalı bir karıştırıcının kapıyı aşmak üzere tasarlanması sınanmadı.

## 3. Tanım

Her ağ tohumu için ayrı kapı (kal = karıştırıcısız kalibrasyon sahneleri, 1000 harita):
- Tepe sayısı `S(harita)`: o haritada ağın `t_düşük` eşiğinin üstündeki tüm tepeler (yanlış tepe + hedefe eşleşen tepe; etiket gerektirmez, dağıtımda gözlenebilir).
- `t_düşük`: kal'da harita başına 0,1 yanlış tepe veren eşik (toplu, 1000 haritadan 100. en büyük yanlış tepe).
- `K`: kal haritalarının en çok %1'inde `S > K` olan en küçük tamsayı.
- Karar (harita başına): `S > K` ise o harita için **yedek** dedektör (kal'da 0,01/harita eşikli), değilse **ağ** (kal'da 0,01/harita eşikli). Yakalama = hedef eşleşmeleri toplamı / hedef sayısı (seçilen dedektörün çıktısı); yanlış tespit = seçilen dedektörün harita başına yanlış tepe sayısı.
- Yedek kollar: `tek_satir_sutun`, `komsu_satir_sutun`, `ikikat_satir_sutun` (deney 22/24'teki donmuş klasik CFAR'lar).
- Koşullar: veri24 ve veri3'te ana 4 (test, genis_bant, kismi_bant, ton) ve yapısal 3 (darbeli, menzil_seridi, doppler_seridi). Kapı ve eşikler **her veri kümesinin kendi kal sahnelerinden** kalibre edilir.
- Belirsizlik: tam hat bootstrap'ı (B = 1000, tohum 29029): kal sahneleri (tüm eşikler + kapı + yedek eşiği), test sahneleri ve ağ tohumları yeniden örneklenir; %95 aralıklar.

## 4. Karar ölçütü (nokta tahminleri üzerinden; aralıklar raporlanır ama karar vermez)

Bir **kol**, bir veri kümesinde **geçerli**dir ⇔ şunların üçü de sağlanırsa:
- **V1:** üç yapısal koşulun her birinde kapılı melezin yanlış tespiti ≤ 0,02/harita.
- **V2:** dört ana koşulun her birinde kapılı melezin yanlış tespiti ≤ max(0,02; kapısız ağın yanlış tespiti) (kapı ana koşullarda yanlış tespiti artırmadı).
- **V3:** dört ana koşulun her birinde kapılı melezin yakalaması kapısız ağınkinden **en çok 1,0 puan** düşük.

**Birleşik karar:**
| Sonuç | Koşul |
|---|---|
| **Geçerlilik doğrulandı** | En az bir kol **iki veri kümesinde de** geçerli |
| **Kısmen** | Bir kol yalnız tek veri kümesinde geçerli (ya da iki veri kümesinde farklı kollar) |
| **Reddedildi** | Hiçbir kol hiçbir veri kümesinde geçerli değil |

**Yorum kuralı (ön kayıtlı):**
- *Doğrulandı:* "Kapılı melez, bu üç yapısal karıştırıcıda ağın kalibrasyon çöküşünü yedek CFAR'a devrederek önler. Bu bir geçerlilik önlemidir, üstünlük iddiası değildir: kapılı haritalarda yakalama yedek dedektör düzeyine iner." Makalede yalnız "mekanik doğrulama, aynı veri kümelerinde, yeni sahnelerde sınanmadı" kaydıyla yazılır.
- *Kısmen:* hangi koşulun hangi veri kümesinde kurtarıldığı koşul koşul yazılır; genel "kapı çözüyor" cümlesi kurulmaz.
- *Reddedildi:* "Ağın kendi tepe sayısı kalibrasyon bozulmasını güvenilir biçimde haber vermiyor"; yapısal karıştırıcılar sınır olarak yazılır.
- Hiçbir durumda melezin yapısal koşullardaki yakalaması "ağın başarısı" olarak raporlanmaz; yedek dedektörle yan yana verilir.

**Betimleyici (karar vermez):** kapı tetik oranı (her koşulda), yedek tek başına sayıları, kapılı melez − ağ yakalama farkı, bootstrap üst sınırı ≤ 0,03 işareti, duyarlılık tablosu.

## 5. Kod ve denetimler

`karar29.py` (özet `c0c90de93c3180b1`). Yazılırken yalnız kal sahnelerinin dağılımına ve biçimine bakıldı (ağın kal'da toplam tepe sayısı en çok 4, klasik satır-sütun CFAR'ların kal yakalaması 53–62 %); koşul (karıştırıcılı) sonuçlarına bakılmadı. Hata arama (`DUMAN=1`, eski veri, B = 20) çalıştırıldı, sayılar kullanılmadı; kapının mantığı sınandı (hiç tetiklenmezse melez = ağ, hep tetiklenirse melez = yedek; her ikisi de doğru).
**Çalıştırma sonrası denetim:** kapısız ağın ana ve yapısal koşullardaki sayıları SONUC25 Tablo A ile (veri24) ve deney 22 kararıyla (veri3) aynı çıkmalı; farklıysa hata sayılır ve raporlanır.

## 6. Beklentiler (sonuçtan önce)

| Beklenti | Olasılık |
|---|---|
| Kapı ana dört koşulda ortalama ≤ %3 tetiklenir | %80 |
| Doppler şeridinde en az bir kol iki veri kümesinde V1'i sağlar | %80 |
| Menzil şeridinde en az bir kol iki veri kümesinde V1'i sağlar | %60 |
| Darbeli (bitişik blok) koşulda en az bir kol iki veri kümesinde V1'i sağlar | %45 |
| `komsu_satir_sutun` kolu Doppler şeridinde V1'i sağlamaz | %90 |
| Ana koşullarda V3 (kayıp ≤ 1 puan) en az bir kol için iki veri kümesinde sağlanır | %60 |
| **Birleşik karar:** doğrulandı / kısmen / reddedildi | %25 / %50 / %25 |

## 7. Çıktılar

`cikti/d29/karar29.md`, `karar29.json`, `karar29_d24.md/json`, `karar29_d22.md/json`. Sonuç: `SONUC29.md`; satır `DENEY_OZET_TABLOSU.md`'ye (doğrulayıcı değil, **mekanik/keşifsel yeniden çözümleme** olarak).

## SONRADAN (2 Ocak 2027)
Koşu 12:52'deki push'tan (a1818bb) sonra başlatıldı; `karar29.py` özeti koşu sonrasında da `c0c90de93c3180b1` (kod değişmedi). Birleşik karar: **reddedildi** (V1 yalnız Doppler şeridinde sağlandı; V2 ve V3 tüm kollarda sağlandı). Ayrıntı ve beklenti çizelgesi: SONUC29.md. Kapı ana koşullarda %0,1–0,3 tetiklendi ve yakalamayı ≤ 0,2 puan düşürdü; darbeli ve menzil şeridinde yanlış tespit 0,035–0,072'de kaldı (sınır 0,02). Duyarlılık tablosunun sonuçları sonradan okundu ve karar vermez.
