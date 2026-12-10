# Dört ek deney: sonuç (8 Aralık 2026)

Ölçütler: [OLCUTLER8.md](OLCUTLER8.md) (hiçbiri çalıştırılmadan önce yazıldı). 28 GHz, 16 anten, cadde gürültüsü, cadde ağları `ag_genel`
(yeniden eğitim yok), 1000 eşik + 1000 test sahnesi, eşit yanlış tespit 0,01/harita. Çalıştırma: `deney8.py` (temel, d1, s01, s06);
ham sonuç `cikti/d8/*.json`, özet `karar8.py`.

## Ek-A. Neden (ışın derinliği 1)

- **Tahmin H-A (G < 5) tuttu:** derinlik 3'te G = 14,8, derinlik 1'de G = **0,3**. Klasik dedektörün eşik sıkılaştırınca kaybı tamamen kayboluyor.
- Ama iki şey birlikte değişti, ayrıştırılamadı: hayalet yankılar kalktı **ve** hedef yankısı zayıfladı (tepe SNR ortancası 11,3 -> 0,4 dB).
  Derinlik 1'de en iyi klasik 0,01'de %53,1, 0,1'de %53,4 yakalıyor (derinlik 3: %57,4 ve %72,2): yani hedeflerin yaklaşık yarısı hiçbir
  eşikte görünmüyor; eşiğin etkisi kalmıyor çünkü yakalanabilen hedefler zaten güçlü, geri kalanlar yok.
- **Ağın önceki üstünlüğü de kayboluyor:** D(0,01) dört koşulda -0,7 ile -1,2 (aralıklar sıfırın altında, S 0/4). Ağ da %52,5 ile aynı tavana
  çarpıyor.
- Yorum (temkinli): sokaktaki G ve D, çok yollu yapıya bağlı (yapı kalkınca ikisi de sıfırlanıyor); ama "hayalet yankı hedefi gömüyor" mekanizması
  bu müdahaleyle yalnız tutarlı, kanıtlanmış değil (hedef gücü karıştırıcı).

## Ek-B. Uyarlanabilir dizi dedektörleri (Kelly, AMF, ACE)

- Seçilen pencere/koruma: 9/5 (veri2 eğitim sahnelerinden). Havuz 6 klasik + 3 uyarlanabilir.
- **Karar B: "üstünlük korunuyor"** (S 4/4, 6'lı ve 9'lu havuzda **aynı** sayılar). Sebep: üç uyarlanabilir dedektör de en iyi eski klasiğin
  hep gerisinde kaldı (eşik sahnelerinde 0,01: AMF %28,6, Kelly %9,7, ACE %5,2; en iyi klasik %57,4; test koşullarında AMF %29,5-37,0 ve
  eski klasik %45-58), bu yüzden en iyi klasik hiç değişmedi.
- **Beklentim ("kısmen") tutmadı.** Yanlış nedenle çürümedi: uyarlanabilir dedektörler hiç rekabetçi çıkmadı, ağın farkı küçülmedi.
- **Ciddi sınır:** yalnız pencere boyutu ayarlandı (OLCUTLER8'deki karar); yükleme, açı ızgarası, çok-darbeli yapı ayarlanmadı. 16 antenle ve
  küçük pencerelerde örnek kovaryansı zayıf kestirilir; bu yüzden "uyarlanabilir klasik karşısında da üstün" demek yerine "bu ayarla kurulan
  uyarlanabilir dedektörlere karşı da üstün; daha iyi kurulmuş sürümler denenmedi" denir.

## Ek-C. Tohum sayısı

- 8 tohumla D(0,01): saldırısız +11,7 [+5,0; +18,4], geniş bant +18,3, kısmi bant +16,2, ton +16,2; 3 tohumla +12,4 / +18,6 / +16,2 / +15,9.
  Karar aynı, sayılar 1 puan içinde.
- Tohumlar arası standart sapma (ağın yakalaması): saldırısız 1,2, geniş bant 0,7, kısmi bant 1,9, ton 0,6 puan; en küçük-en büyük farkı
  en çok kısmi bantta (59,7-65,8). Tohum belirsizliği, test sahnesi örnekleme belirsiziğinden (aralık genişliği ~13-25 puan) çok küçük.
- Menzil şeridi: 3 tohumla -12,6, 8 tohumla -22,9 (tohum başına dağılım geniş; betimleyici koşul).

## Ek-D. Saçılma katsayısı (0,1 ve 0,6; esas 0,3)

| Saçılma | G | En iyi klasik 0,01 -> 0,1 yakalama | Ağ ort. 0,01 | S | D(0,01): saldırısız / geniş / kısmi / ton |
|---|---|---|---|---|---|
| 0,1 | 7,5 | %26,6 -> %34,1 | %31,1 | 3/4 | +5,4 / +5,2 / +6,5 / +3,4 |
| 0,3 (esas) | 14,8 | %57,4 -> %72,2 | %70,0 | 4/4 | +11,7 / +18,3 / +16,2 / +16,2 |
| 0,6 | 20,2 | %65,1 -> %85,3 | %76,9 | 4/4 | +15,7 / +23,7 / +24,5 / +21,5 |

- **Karar D: iki değerde de S sağlandı -> "cadde üstünlüğü saçılmaya karşı sağlam".** (0,1'de üç koşulda D >= 5 ve alt sınır > 0; tonda +3,4 [0,0; +7,0]
  sayılmadı.)
- **Beklentim ("S'yi ikisinde de geçmez") tutmadı;** yön korundu, büyüklük beklediğimden de düzenli arttı: saçılma arttıkça hem G hem D büyüyor.
- Düzenli artış, Ek-A ile birlikte okununca "ışın derinliği 1 (G 0,3) < saçılma 0,1 (7,5) < 0,3 (14,8) < 0,6 (20,2)" sıralaması verir: G, çok yollu/saçılmış
  enerjiyle birlikte artıyor. Mekanizma kanıtı değil, doz-yanıt benzeri bir tutarlılık.
- **Sınır:** 0,1'de hedeflerin yalnız yaklaşık %30'u hiçbir dedektörce görülebiliyor (tepe SNR ortancası -107 dB: yarıdan fazla hedefin hareketli
  yol gücü pratikte sıfır); bu yüzden o satırdaki D'ler düşük tavanlı bir sahnede ölçüldü. Ağlar yeniden eğitilmedi (esas sahnede eğitilmiş).
  0,6 sahnesinde gürültü sabit, yankı daha güçlü (tepe SNR 17,1 dB).

## Beklentilerle özet

| Ek | Beklenti | Sonuç |
|---|---|---|
| A | G(d1) < 5 | tuttu (0,3), ama hedef gücü karıştırıcı |
| B | "kısmen" (düşük güven) | tutmadı: "korunuyor"; uyarlanabilir dedektörler zayıf çıktı |
| C | karar aynı | tuttu |
| D | S ikisinde de sağlanmaz | tutmadı: ikisinde de sağlandı |

Dört beklentiden ikisi (B, D) tutmadı; A'nın tutması da karıştırıcı yüzünden zayıf. Bunlar makalede olduğu gibi yazılır.
