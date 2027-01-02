# SONUC31 — Hayalet açıklamasının dayanıklılığı: tanım eşiği taraması ve veri3 yinelemesi

Ön kayıt: OLCUTLER31.md (ölçüt ve kod, sonuçtan önce GitHub'a gönderildi: 8ccf38a, 2 Ocak 2027; `deney31.py` özeti `2d3172efd56fb874`, `karar31.py` özeti `7aa96bb3c7ad4515`, koşuda değişmedi). Çıktılar: `cikti/d31/karar31.md/json`, `cikti/d31_veri24/`, `cikti/d31_veri3/`. Koşu: iki veri kümesi yeniden skorlandı (yalnız `test`, karıştırıcısız, 1000 sahne, 8 donmuş ağ), B = 1000; hatasız bitti.

**Denetimler geçti:** ilk 200 yanlış tepe skoru, deney 24 (veri24) ve deney 22 (veri3) skorlarıyla tüm yöntemlerde sahnelerin %100'ünde birebir aynı. Veri24'te (0 dB, R = 6) sınıfları deney 28'inkilerle %100 aynı; D(tüm), D(hayalet_yok) ve Δ noktaları `karar28.json` ile fark 0.

## Karar (ön kayıtlı kurallara göre)

| Karar | Ölçüt | Sonuç | Hüküm |
|---|---|---|---|
| R1 (veri24, h10, hayalet_yok, 15 hücre) | Δ ≥ 4 ve alt sınır > 0 olan hücre ≥ 10 | **10/15** | **DAYANIKLI** (tam eşikte) |
| R2 (veri24, h10, mesafeden bağımsız, 5 hücre) | ≥ 4/5 | **5/5** | **DAYANIKLI** |
| R3 (veri3, h10, birincil hücre 0 dB / R = 6) | Δ > 0 ve alt sınır > 0; büyüklük için Δ ≥ 4 | Δ = **+4,4 [+1,3, +9,4]** | **YÖNÜ VE BÜYÜKLÜĞÜ DOĞRULUYOR** |
| R4 (betimleyici, veri3, 15 hücre) | Δ > 0 ve alt sınır > 0 | 13/15 | — |

Birleşik kural: **hayalet bastırma açıklaması tanım eşiklerine ve ikinci veri kümesine karşı dayanıklı** (yön ve büyüklük ayrı yazılır).

**Dürüstlük notu:** R1 kapıyı tam eşikte geçti (10/15, gerekli ≥ 10). Geçemeyen 5 hücre hep aynı yerde: R = 8 (beş G0'ın beşi; alt sınırlar −0,1…−0,3, Δ +4,2…+5,5). Yani Δ'nın nokta tahmini bu hücrelerde de ≥ 4, ama aralık 0'ı hafifçe içeriyor. Eşik 11/15 olsaydı karar "eşik duyarlı" olurdu; bu yüzden R1 için "kesin dayanıklı" değil, "ön kayıtlı sınırı ancak geçti" denmeli. R2 (5/5) ve R3 daha rahat geçti.

## Ne görüldü

**Veri24, h10, D(etiketleme) (ağ − en iyi havuz dedektörü; D(tüm) = +6,4 [+1,6, +9,5]):**
- `hayalet_yok` 15 hücrede D −2,4…+2,2, Δ +4,2…+8,8. Deney 28'in noktası (0 dB, R = 6): D = −1,1, Δ = +7,5 (birebir yeniden üretildi).
- Mesafeden bağımsız etiketleme (`deterministik_yok`): D = −3,0…−0,5, Δ = +6,9…+9,4, 5/5 hücrede alt sınır > 0. G0 ≤ 0 dB'de D = −3,0 [−4,4, −1,7]: **aralık 0'ın altında**, yani bu etiketlemede ağ en iyi havuz dedektörünün anlamlı biçimde gerisinde.
- Etki yönü tutarlı: tanım sıkılaştıkça (G0 = +6 dB) etiketlenen tepe azalıyor ve Δ küçülüyor (7,0 / 4,8 / 4,2; 0 dB'de 7,8 / 7,5 / 5,5).
- G0 = −6, −3, 0 dB hücreleri neredeyse aynı: hedef dışı yankıların büyük kısmı ya ≥ 6 dB ya da çok düşük; tanım eşiği bu aralıkta az etkili, asıl duyarlılık **R'de** (4 → 8 hücre: Δ +7,9 → +5,5).

**Veri3, h10 (D(tüm) = +2,0 [−2,3, +7,1]):**
- Hayalet yanlış tepeleri sayılmayınca D = −2,5 [−4,7, −0,8] (birincil hücre): **aralık 0'ın altında**; Δ = +4,4 [+1,3, +9,4]. 15 hücrede D −2,8…−0,8, Δ +2,7…+4,7; 13'ünde alt sınır > 0.
- Mesafeden bağımsız etiketlemede D = −3,2 [−5,0, −2,1] (G0 ≤ 0), Δ = +5,2 [+1,2, +10,3].
- Önemli: veri3'te başlangıçtaki üstünlük (D(tüm) = +2,0) zaten aralığı 0'ı içeren küçük bir değerdi; bu yüzden "Δ büyüklüğünün doğrulanması" aslında şu demek: üstünlük yok sayıldığında yerini anlamlı bir **eksi** alıyor.

**h6 (klasik havuz):** iki veri kümesinde de hayalet etiketleri kaldırılınca üstünlük küçülüyor ama çoğu hücrede pozitif kalıyor (veri24: D +1,4…+6,0; veri3: −2,8…+4,8). Mesafeden bağımsız etiketlemede h6 D'si −3,2…+2,7.

## Okuma (ön kayıtlı değil; benim yorumum)

1. Deney 28 bulgusu, aynı iki noktada da (ikinci veri kümesi, tanım eşiği taraması) ayakta: ağın ayarlı dedektörlere (AMF) üstünlüğü, hedef dışı deterministik yankıların yanlış tepe sayılmasına bağlı. Bu üstünlük hayalet yanlış tepeleri (ve hedef dışı yankıları) sayılmadığında kayboluyor, veri24'te −2,4…+2,2 aralığına (aralıkların çoğu 0'ı içeriyor), veri3'te −2,5'e (aralık 0'ın altında) dönüşüyor.
2. Eşik duyarlılığı G0'da değil, **hedef yakını dış sınırı R'de**: R = 8'de Δ'nın alt sınırı 0'ın hafif altına iniyor (veri24). Ön kayıtlı kapının tam eşikte geçilmesinin sebebi bu.
3. Hakem 1, 3, 2 ve 4'ün çekincesi ("yarar hayalet bastırmadan gelebilir") bu deneyle **güçleniyor**, zayıflamıyor. Makalede "CNN karıştırıcıya dayanıklı/ayarlı dedektörden üstün" ifadesi yerine "çok yollu ortamda hayalet kaynaklı yanlış tepeleri daha iyi bastırıyor; bu yanlış tepeler sayılmazsa üstünlük yoktur, hatta hafif ters yöndedir" yazılmalı (karar hocanın).
4. Ağ "hayalet olmayan" yanlış tepelerde ayarlı dedektörlerden **daha kötü** (D −0,5…−3,2, G0 ≤ 0 dB'de anlamlı biçimde negatif). Bu, deney 30 parça C'deki "hayalet olmayan sahnede D negatif" bulgusuyla aynı yönde.
5. **Sınırlar:** yalnız karıştırıcısız `test` koşulu; "hayalet" = hedef dışı ≥ G0 dB deterministik yankı (çok yollu ve diğer yansımalar ayrıştırılamadı); karşı-olgusal etiketleme, yol düzeyi etiket değil; ağın eğitim etiketleri değişmedi (sahneye özgü bastırmayı öğrenmiş olma ihtimali ayrıştırılmadı; iş 16); ±1 komşuluk değişikliği taranmadı; 15 hücre bağımlı; veri3'te birincil R3 hücresi tek sınama (çoklu karşılaştırma düzeltilmedi).

## Beklenti–sonuç

| Beklenti | Olasılık | Sonuç |
|---|---|---|
| Denetimler geçer | %90 | tuttu (%100, fark 0) |
| R1 DAYANIKLI | %55 | tuttu (10/15, tam eşikte) |
| R2 DAYANIKLI | %65 | tuttu (5/5) |
| R3 yönü doğruluyor | %55 | tuttu |
| R3 yönü ve büyüklüğü doğruluyor | %20 | **gerçekleşti** (Δ +4,4; alt sınır +1,3) |
| G0 = +6 dB hücrelerinde Δ, 0 dB hücrelerinden küçük | %80 | tuttu (üç R'de de; deterministikte de) |
