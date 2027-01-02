# Deney 28 sonucu: hayalet / yan kulak / karıştırıcı ayrımı (H1-5, H2-10, H3-6, H4-2)

Tarih: 2 Ocak 2027. Ölçütler: `OLCUTLER28.md` (commit dd87c46, 23:48'de GitHub'a gönderildi; koşu 23:48'de başladı). Kod: `ozellik28.py`, `deney28.py`, `karar28.py` (hash'ler OLCUTLER28 §8 ile aynı). Ham çıktı: `cikti/d28/` (karar28.md/json, skor28_*.pkl, ozellik_*.npz).
Protokol: parça G = veri24 ve veri3 test sahneleri (1000'er), mevcut skorlar + gürültüsüz kanaldan hayalet ölçüsü; parça F = veri24 (`test`, `genis_bant`, 1000 sahne) deney 24 ile aynı tohumlarla yeniden skorlandı (3294 sn), yanlış tepelere sınıf eklendi. Hiçbir şey yeniden eğitilmedi/ayarlanmadı. Koşu hatasız bitti.
**Yeniden üretim denetimi: geçti.** Deney 24'ün skorlarıyla ilk 200 yanlış tepe skoru, tüm yöntemlerde ve iki koşulda, sahnelerin %100'ünde birebir aynı (beklentim %85: tuttu).

## Karar (ön kayıtlı kurallara göre)

| Parça | Birincil sonuç | Karar |
|---|---|---|
| **G** (sahne düzeyinde hayalet varlığı ağın D'sini büyütüyor mu), `test`, h10 | veri24: D(var) − D(yok) = **−3,0** [−7,3, +1,8]; veri3: **−0,9** [−3,6, +2,0] | **reddedildi** (iki veri kümesinde de %95 üst sınır < 5) |
| **F** (hayalet yanlış tepeler sayılmayınca D düşüyor mu), `test`, h10 | D(tüm) = +6,4 → D(hayalet_yok) = **−1,1**; Δ = **+7,5** [+1,2, +11,3] | **açıklıyor** (Δ ≥ 4 ve alt sınır > 0) |

Birleşik kural (OLCUTLER28 §4): G "reddedildi" + F "açıklıyor" = "diğer bileşimler": **sonuç karışık; iki parçanın sonuçları ayrı yazılır, birleşik iddia kurulmaz.** Aşağıdaki yorum bölümü ön kayıtlı değildir, benim okumamdır.

## Parça F — yanlış tepelerin bileşimi (test, veri24, her yöntemin kendi oracle eşiği 0,01/harita = 10 olay)

| yöntem | diğer % | hedef yakını % | hayalet % |
|---|---|---|---|
| klasik 6 dedektör | 0 | 10–60 | 40–90 |
| ayarlı (AMF, Kelly, ACE, mah) | 0 | 50–60 | 40–50 |
| **ağ (8 tohum toplamı, 80 olay)** | **21** | 59 | **20** |

(Klasik dedektörlerde 10 olay olduğu için paylar 10'un katı; ağda 80 olay. `genis_bant`: klasik 6: hayalet %60–80; ayarlı %10–50; ağ: diğer 38, yakın 39, hayalet 24.)
- Klasik ve ayarlı dedektörlerin 0,01/harita noktasındaki yanlış tepeleri **tamamen** hayalet ya da hedef yakını sınıfında; "diğer" (gürültü, girişim, karıştırıcı kalıntısı) sınıfında hiç yok. Ağın yanlış tepelerinin ise %21'i "diğer".
- Beklentilerim: AMF hayalet payı ≥ %30 (%50; tuttu: %50), ağ payı AMF'den düşük (%60; tuttu: %20'ye karşı %50).

## Parça F — üç etiketlemeyle D (test, oracle 0,01/harita, referans her çekimde yeniden seçilir)

| havuz | etiketleme | ref % | ağ % | D | %95 aralık | Δ = D(tüm) − D | Δ aralığı |
|---|---|---|---|---|---|---|---|
| h10 | tüm (deney 24'teki) | 61,4 | 67,8 | +6,4 | [+1,5, +9,3] | — | — |
| h10 | hayalet yok | 69,8 | 68,7 | **−1,1** | [−4,3, +4,3] | **+7,5** | [+1,2, +11,3] |
| h10 | hayalet ve yakın yok | 74,4 | 71,4 | **−3,0** | [−4,4, −1,5] | +9,4 | [+4,2, +12,5] |
| h6 | tüm | 54,0 | 67,8 | +13,8 | [+6,7, +16,1] | — | — |
| h6 | hayalet yok | 64,4 | 68,7 | +4,3 | [+1,2, +6,8] | +9,5 | [+2,9, +12,0] |
| h6 | hayalet ve yakın yok | 74,4 | 71,4 | −3,0 | [−4,4, −1,5] | +16,8 | [+9,5, +19,1] |

Hayalet yanlış tepeler sayılmadığında referansın yakalaması 61,4 → 69,8 (+8,4) yükselirken ağınki 67,8 → 68,7 (+0,9) neredeyse değişmiyor: ağın 0,01 noktasındaki yanlış tepe tabanı hayaletle belirlenmiyordu, klasik dedektörlerinki belirleniyordu. Hayalet + hedef yakını yanlış tepeler sayılmazsa ağ, en iyi klasik dedektörün 3 puan gerisine düşüyor (aralık 0'ı içermiyor).
Secondary `genis_bant` (h10): Δ(hayalet_yok) = +2,3 [−2,3, +7,3] (belirsiz); h6: +5,1 [−0,2, +10,7]; `hayalet_ve_yakin_yok` h10: D −3,3 [−4,8, −2,0] (Δ +7,6 [+2,4, +10,3]).

## Parça G — hayalet katmanlaması

- Hayaletli sahne oranı: veri24 %32, veri3 %33 (≥ 6 dB: %16–17). **Hayaletli sahnelerde hedefler çok daha güçlü**: hedef tepe SNR ortancası 16,6 dB, hayaletsizde 7,6 / 7,2 dB (beklentim ≥ 3 dB fark %40: tuttu). Yani hayalet varlığı hedef gücüyle karışık.
- Oracle eşik (tüm sahnelerde) altında ağ ve AMF yanlış tespitlerinin neredeyse hepsi hayaletli sahnelerde: ağ 0,003 (yok) / 0,026–0,023 (var), AMF 0,000 / 0,031 yanlış tespit/harita.
- D katman içinde: `test` h10: veri24 +7,8 (yok) / +4,8 (var); veri3 +2,4 / +1,5. Hayaletli sahnelerde ağın üstünlüğü büyümüyor, küçülüyor ya da aynı kalıyor (h6'da belirgin küçülüyor: −3,4…−11,9).
- Birincil kural "reddedildi".

## Yorum (ön kayıtlı değil; benim okumam)

1. G ve F çelişmiyor: yanlış tespitlerin hemen hepsi hayaletli sahnelerden geldiği için 0,01/harita eşiği **hayaletli sahnelerdeki yanlış tepeler** tarafından belirleniyor ve bu eşik tüm sahnelere uygulanıyor. Ağ bu yanlış tepeleri daha iyi bastırdığında eşik aşağı iniyor ve kazanç **hayaletsiz sahnelerdeki hedeflerde de** görünüyor (D(yok) ≥ D(var)). Bu yüzden katman içi D hayaleti göstermiyor ama yanlış tepe etiketleme değişince üstünlük kayboluyor.
2. Sonuç: karıştırıcısız (ve geniş bant karıştırıcılı) koşuldaki ayarlı dedektöre üstünlüğün, en azından ayarlı AMF için, büyük kısmı hayalet/hedef yakını yanlış tepelerinin bastırılmasıyla açıklanabiliyor. Bu, hakemin "yarar karıştırıcıyla ilgili olmayabilir" çekincesini **destekleyen** bir bulgu; makale iddiası "karıştırıcıya dayanıklılık" yerine "çok yollu ortamda hayalet kaynaklı yanlış tepelerin bastırılması" biçiminde çerçevelenmeli (karar hocanın).
3. "Hayalet" burada "hedef dışı ≥ 0 dB deterministik yankı" demektir (çok yollu hayaletler ve diğer hedef dışı yansımalar ayrıştırılamadı). Sınıf sınırları (3–6 hücre, 0 dB, ±1) ön kayıtlıdır ama keyfîdir; kenar duyarlılığı sınanmadı. Klasik dedektörlerde sınıf payları 10 olayın üstüne kurulu (yüzde ±30 düzeyinde gürültülü).
4. Ağ "diğer" (gürültü tipi) yanlış tepelerde klasiklerden **kötü** (hayalet ve yakın yok etiketlemesinde D −3,0, aralık 0'ın altında). Ağın avantajı hayalet/yan kulak bölgesi bastırmadan gelir; gürültü tabanında değil.
5. Sınırlar: tek sahne tipi (cadde), veri24; ağ eğitim etiketleri (hayaletler "yanlış") değiştirilmedi, yani ağın sahneye özgü hayalet bastırmayı öğrenmiş olması olasılığı bu deneyle ayrıştırılmadı (yalnız "bastırmanın etkisi" ölçüldü); hayalet-dışı etiketleme karşı-olgusaldır.

## Beklenti–sonuç

| Beklenti | Olasılık | Sonuç |
|---|---|---|
| Yeniden üretim ≥ %99 birebir | %85 | tuttu (%100) |
| AMF yanlış tepelerinin ≥ %30'u hayalet | %50 | tuttu (%50) |
| Ağın hayalet payı AMF'ninkinden düşük | %60 | tuttu (%20 / %50) |
| F birincil açıklıyor | %40 | **tuttu** (Δ +7,5) |
| G birincil reddedildi | %30 | **gerçekleşti** (açıklıyor %25, belirsiz %45 idi) |
| Hayaletli katmanda hedef SNR ≥ 3 dB farklı | %40 | tuttu (+9 dB) |

## Makaleye etkisi (hoca için)

1. Hakemin hayalet-etiket çekincesi **haklı çıkıyor** ayarlı AMF karşısındaki karıştırıcısız üstünlük için: hayalet yanlış tepeler sayılmayınca üstünlük −1,1'e iniyor (aralık 0'ı içeriyor). Bu ifade makalede açıkça yer almalı; "CNN karıştırıcıya dayanıklı" iddiası bu sonuçla desteklenmiyor.
2. Klasik CFAR/komşu dedektörlere (h6) karşı üstünlük hayalet-dışı etiketlemede de sürüyor (+4,3 [+1,2, +6,8]) ama küçülüyor; hayalet ve yakın yanlış tepeler birlikte dışarıda bırakılınca ağ gerideki (−3,0).
3. Yayılım derinliği 1'de üstünlüğün kaybolması (deney 8/10) bu sonuçla tutarlı: hayalet olmayan sahnede bastırılacak hayalet yok.
4. Hakemin "hayalet, yan kulak ve karıştırıcı" ayrımı: karıştırıcı koşulunda (`genis_bant`) ağın D'si zaten küçük (+4,2) ve hayalet etiketlemesi ona Δ +2,3 ekliyor (belirsiz); karıştırıcıya özgü bir katkı ölçülmedi.
