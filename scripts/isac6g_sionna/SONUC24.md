# Deney 24 sonucu: yeni sahnelerde doğrulayıcı deney (ağ ve ayarlı dedektörler donmuş)

Tarih: 1 Ocak 2027. Ölçütler: `OLCUTLER24.md` (veri üretilmeden önce yazıldı ve GitHub'a gönderildi: commit ef32543, 12:47; üretim 12:47:13'te başladı, değerlendirme 13:24'te).
Kod: `uret24.py`, `deney24.py`, `karar24.py`. Ham çıktı: `cikti/d24/` (karar.md, karar.json, temel.json, skor_*.pkl). Hakem maddeleri: H2-2, H3-3, H1-6 (ayarlı karşılaştırmanın yeni sahnelerde doğrulanması).

**Protokol:** 1000 kal + 1000 test sahnesi (yeni tohumlar), 7 koşul, 8 ağ tohumu (donmuş), 6 klasik + 4 ayarlı uyarlanabilir dedektör (donmuş), B = 1000 bootstrap, alt sınır = yüzdelik 1,25.
Hiçbir şey yeniden eğitilmedi, ayarlanmadı, seçilmedi. Koşu hatasız bitti (13 273 sn, yaklaşık 3,7 sa); üretim 37 dk.

## Karar (ön kayıtlı ölçüte göre)

| Uç nokta | Ölçüt | Sonuç (h10 havuzu) | Karar |
|---|---|---|---|
| **E1** eşit yanlış tespit, 0,01/harita | ana 4 koşulun >= 3'ünde D >= 5 ve alt sınır > 0 | **S4 = 1/4** (yalnız karıştırıcısız koşul) | **başarısız** |
| **E2** sabit eşik, tam hat bootstrap'ı | ana 4 koşulun >= 3'ünde D >= 5, alt sınır > 0, ağın yanlış tespiti <= 0,02/harita | **S4 = 0/4** (D = +4,4/+4,4/+4,4/+4,9; hepsi D >= 5 eşiğinin altında) | **başarısız** |
| İkincil: h6 (yalnız klasik havuz) | betimleyici | E1 ve E2'de **S4 = 4/4**, D = +13,8 … +19,2 | klasik dedektörlere üstünlük yeni sahnelerde de doğrulandı |

## E1 — eşit yanlış tespit, h10 (ref = ayarlı AMF ana dört koşulun dördünde)

| Koşul | AMF % | Ağ % | D | %95 aralık | Alt sınır (1,25) | Sınıf |
|---|---|---|---|---|---|---|
| test (karıştırıcısız) | 61,4 | 67,8 | +6,4 | [+1,8, +9,6] | +0,8 | destekleniyor |
| genis_bant | 57,2 | 61,4 | +4,2 | [−1,0, +7,5] | −2,2 | belirsiz |
| kismi_bant | 54,8 | 61,3 | +6,5 | [−1,4, +11,8] | −2,3 | belirsiz |
| ton | 57,7 | 63,4 | +5,7 | [+0,2, +8,2] | −0,5 | belirsiz |
| darbeli | 46,9 | 1,6 | −45,4 | [−48,9, −41,4] | −49,3 | ≥5 puan üstünlük reddedildi |
| menzil_seridi | 55,1 | 29,1 | −26,1 | [−32,9, −20,6] | −33,6 | ≥5 puan üstünlük reddedildi |
| doppler_seridi | 47,9 | 1,5 | −46,5 | [−49,2, −42,8] | −49,5 | ≥5 puan üstünlük reddedildi |

(menzil ve Doppler şeridinde referans: komşu_satır_sütun; darbelide ay_amf.)

## E2 — sabit eşik, h10

| Koşul | Referans | Ref % | Ağ % | D | %95 aralık | Alt sınır (1,25) | Ağın yanlış tespiti/harita |
|---|---|---|---|---|---|---|---|
| test | ay_kelly | 65,1 | 69,5 | +4,4 | [+1,1, +12,9] | +0,4 | 0,02 |
| genis_bant | ay_amf | 59,0 | 63,4 | +4,4 | [−0,6, +8,9] | −1,5 | 0,01 |
| kismi_bant | ay_amf | 59,8 | 64,2 | +4,4 | [−0,8, +9,2] | −1,8 | 0,02 |
| ton | ay_amf | 59,7 | 64,6 | +4,9 | [−0,8, +9,3] | −1,8 | 0,01 |
| darbeli | komsu_satir_sutun | 45,1 | 63,9 | +18,8 | [+14,7, +21,5] | +14,1 | **1,00** |
| menzil_seridi | ikikat_satir_sutun | 52,7 | 62,7 | +10,0 | [+5,5, +16,0] | +3,4 | **0,97** |
| doppler_seridi | ikikat_satir_sutun | 48,6 | 59,6 | +10,9 | [+6,2, +17,1] | +5,2 | **14,35** |

Son üç satırdaki pozitif D **geçersiz bir karşılaştırmadır**: ağın sabit eşikte yanlış tespiti 0,97–14,35/harita, yani ağ kendi çalışma noktasında değil. Bu satırlar ölçütte "sağlandı" sayılmaz ve öyle yazılmalıdır.

## h6 (yalnız 6 klasik dedektör), ana 4 koşul

| | E1 D | E1 alt sınır | E2 D | E2 alt sınır |
|---|---|---|---|---|
| test | +13,8 | +6,0 | +15,1 | +6,5 |
| genis_bant | +14,0 | +7,5 | +15,0 | +8,4 |
| kismi_bant | +16,2 | +6,5 | +15,8 | +7,5 |
| ton | +19,2 | +11,3 | +15,4 | +7,8 |

Darbeli, menzil ve Doppler şeridi h6'da da kötü (E1 D = −41,7 / −26,1 / −46,5).

## Ön kayıtlı beklentilere göre

| Beklenti | Olasılık | Gerçekleşen |
|---|---|---|
| E1 başarısız (S4 ≤ 1) | %80 | başarısız (S4 = 1) — tuttu |
| E1 başarılı (S4 ≥ 3) | %7 | olmadı |
| E2 başarılı | %25 | olmadı |
| h6'da E1 başarılı (S4 ≥ 3) | %90 | S4 = 4/4 — tuttu |
| Darbeli ve Doppler şeridinde D₁ < −20 | %95 | −45,4 / −46,5 — tuttu |
| Ağ yakalaması deney 22'ye göre ±5 puandan fazla oynamaz (ana 4) | %70 | tuttu: −1,7 / −3,3 / −2,4 / −2,4 puan (AMF ise −6,2 / −4,5 / −7,2 / −5,7 düştü) |

## Deney 22 ile yan yana (betimleyici; birleştirilmiş bir analiz önceden yazılmadığı için karar vermez)

| Koşul | D (deney 22, veri3) | D (deney 24, veri24) | Ağ % (22 → 24) | AMF % (22 → 24) |
|---|---|---|---|---|
| test | +2,0 | +6,4 | 69,5 → 67,8 | 67,6 → 61,4 |
| genis_bant | +3,0 | +4,2 | 64,7 → 61,4 | 61,7 → 57,2 |
| kismi_bant | +1,7 | +6,5 | 63,7 → 61,3 | 62,0 → 54,8 |
| ton | +2,4 | +5,7 | 65,8 → 63,4 | 63,4 → 57,7 |

Gözlem: yön iki deneyde de ağ lehine (8 karşılaştırmanın 8'i pozitif), ama boyut +1,7 … +6,5 arasında oynuyor ve aralıkların çoğu 0'ı içeriyor. Yeni sahnelerde ağın yakalaması deney 22'ye göre 1,7–3,3 puan düşerken ayarlı AMF'ninki 4,5–7,2 puan düşüyor; bu, farkın büyümesinin ana nedeni. Nedenini bilmiyoruz (sahne örneklemesi mi, ayarın eğitim sahnelerine uyumu mu); bu bir hipotezdir, bu deneyle sınanmadı.

## Ne söylenebilir, ne söylenemez

- **Söylenebilir:** Ağ, klasik CFAR/komşu dedektörlerden iki bağımsız sahne kümesinde, dört ana koşulda belirgin biçimde üstündür. Ayarlı uyarlanabilir dedektörlere karşı ağ sekiz karşılaştırmanın sekizinde öndedir (+1,7 … +6,5 puan) ama ön kayıtlı çubuk (≥ 3/4 koşulda D ≥ 5 ve alt sınır > 0) iki deneyde de karşılanmadı.
- **Söylenemez:** "Ağ ayarlı uyarlanabilir dedektörlerden üstündür" ya da "eşdeğerdir". İlki ölçütü karşılamadı; ikincisi için ≥ 5 puan üstünlüğün reddedildiği koşul bu deneyde yok (ana 4 koşulda alt sınır 0'ı içeriyor, üst sınır 5'in üstünde).
- **Güç sınırı (ölçütte önceden yazıldı):** 1000 harita ile aralıklar ±3–5 puan; ≥ 5 puanlık gerçek bir fark bile kolay kanıtlanmaz.
- **Darbeli/menzil/Doppler şeridi:** ağ çok kötü (−26 … −46 puan). Bu deneyin ana sonucu değil ama makalede açıkça yazılması gereken bir sınırlılıktır (H3-4, H4-2).

## Sınırlılıklar

- Yeni sahneler aynı simüle edilmiş caddeden yeni rastgele çekimlerdir; bağımsız bir ortam ya da gerçek ölçüm değildir.
- Referans dedektör nokta tahminine göre seçildi, bootstrap içinde yeniden seçilmedi; aralıklar bu seçim belirsizliğini içermez (ağ lehine hafif yanlılık).
- İki uç nokta için alt sınır %97,5'lik aralıktan (yüzdelik 1,25) alındı; %95 alt sınırı (yüzdelik 2,5) de tabloda verilmiştir ("%95 aralık" sütunu). E1'de ton koşulunun %95 alt sınırı +0,2'dir (D ≥ 5 şartı da sağlanır): %95 ile bakılsaydı E1 S4 = 2/4 olurdu, yine de 3 eşiğinin altında.
- E2'de referans seçimi nokta tahminiyle yapıldı ve karıştırıcılı koşullarda ağın yanlış tespiti çubuğu aşıyor (yukarıda).
