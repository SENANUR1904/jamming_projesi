# Ortam genellemesi (zero-shot): sonuç (9 Aralık 2026)

Ölçütler: [OLCUTLER16.md](OLCUTLER16.md) (ön kayıt, yeni ortamlarda hiçbir dedektör çalıştırılmadan önce yazıldı; sonradan yapılan sapmalar o dosyanın sonundaki
"Sapmalar ve ek kayıtlar" bölümünde ve burada). Kod: `yer16.py` (koridor taraması, yalnız geometri), `sahne16.py` (kendi sahne XML'leri), `uret16.py` (veri; `uret9.py`'nin aynısı, yalnız sahne/koridor değişir),
`deney16.py` (değerlendirme), `karar16.py`, `ozet16.py`, `ince16.py`, `sched16.py` (iş sıralayıcı). Ham sonuç ve günlükler `cikti/d16/` (`ENV_MOD.json`, `karar_sokak.log`, `karar_kendi.log`, `ozet16.log`, `ince_F1.json`).

**Ne yapıldı.** Cadde sahnesinde eğitilmiş 8 ağ (`ag_genel`) **hiç yeniden eğitilmeden / değiştirilmeden**, ve cadde eğitim sahnelerinde ayarlanmış tüm dedektörler (6 eski klasik + SONUC11 ayarlı AMF/Kelly/ACE/mah + SONUC14 ayarlı CA/GO/SO/OS = havuz h14)
**hedef ortamda hiç ayar yapılmadan**, beş ortamda sınandı. Eşikler cadde `kal` sahnelerinden alındı (`sokak_esik.json`) ve hedef ortama aynen taşındı (kalibrasyon ölçüsü).
**Önemli sınır: her ortamda yalnız 300 eşik + 300 test sahnesi** (6 x 50; cadde deneylerinde 1000+1000'di). Zaman nedeniyle (bir sahne ~10 sn CPU, 14 dedektör; makine başka deneylerle paylaşıldı).
Sonuç: aralıklar geniş ve eğik, karar kuralı (S: D >= 5 ve alt sınır > 0) aşırı katı. Sayılar "puan tahmini + aralık" olarak okunmalı. 1000+1000'e tamamlama yapılmadı.

## Ortamlar nasıl üretildi (aynı üretici; ne sabit, ne değişti)

| Ortam | Sahne | Üretim | Koridor | Hedef tepe SNR (cadde gürültüsüyle) | Hareketli yol/sahne |
|---|---|---|---|---|---|
| M1 | Munich (Sionna hazır sahnesi) | eski veri (`uret9.py`, SONUC9) | en kapalı koridor, bina oranı 0,738 | 14,4 dB | 15 |
| E1 | Etoile/Paris (hazır) | `uret16.py E1` | aynı kural: en kapalı koridor, 0,630 (orijin 195,9; 185,7; 171 derece) | 11,9 dB | ~22 |
| F1 | Floransa (hazır) | `uret16.py F1` | aynı kural: 0,401 (orijin 99,2; -75; 0 derece) | 8,9 dB | ~13 |
| A1 | **Açık alan (kendi XML)**: yalnız 800 x 800 m ITU beton zemin | `sahne16.py` + `uret16.py A1` | düz zemin, bina yok | **-1,3 dB** | ~7 |
| K1 | **Dar sürekli kanyon (kendi XML)**: zemin + iki 40 m beton duvar, iç yüzler y = +-9 m, x in [-300, 300] | `sahne16.py` + `uret16.py K1` | iki duvar arası | 10,2 dB | ~25 |

Cadde (eğitim ortamı) aynı ölçümle 11,3 dB. (Tepe SNR, ilk 50 'kal' sahnesinin hedef tepe ortancasıdır; gürültü gücü aynı: 2,05e-11.)
**Sabit tutulanlar:** 28 GHz, 16 anten, 256 x 120 kHz, 64 sembol, yankı fiziği (derinlik 3, 200 000 ışın, yansıma + dağınık yansıma, saçılma 0,3 her yüzeyde), aynı 8 araba mesh'i (metal), şeritler y = +5,6 / -4,9, x in [-40, 95], 0-3 hareketli araç
(5-18 m/s), baz istasyonu yerel (-60, 0, 10), karıştırıcı konum kuralı (x in [-95, 100], |y| <= 6, z in [1,5; 8]) ve karıştırıcı kanalı/dalga biçimleri (`deney2.sahne_rd`), dört koşul, gürültü gücü (cadde), ağ ağırlıkları, dedektör ayarları ve eşikler.
**Değişen:** yalnız sahne geometrisi/malzemeleri ve koridorun yeri. (E1/F1: Sionna hazır sahneleri; en kapalı koridor kuralı Munich'le aynıdır, ama bu iki sahnede en kapalı koridor Munich'ten açıktır: 0,63 ve 0,40; medyan koridorlar neredeyse açık.)
Koşul tohumu (gürültü/dalga biçimi çekimi) 16, cadde 9 ve Munich'in eski deneyi 17'ydi.

## Ana sonuç: D(0,01), h14 (6 klasik + 4 ayarlı uyarlanabilir + 4 ayarlı klasik CFAR), 8 tohum, 300+300 sahne

D = ağ (8 tohum ort.) - havuzdaki en iyi dedektör (koşul başına en iyi, testte eşit yanlış tespit 0,01/harita), puan; köşeli parantez %95 yeniden örnekleme aralığı; parantezde en iyi dedektör ve yakalamalar (referans / ağ).

| Ortam | Saldırısız | Geniş bant | Kısmi bant | Ton | S | G (h14) |
|---|---|---|---|---|---|---|
| Cadde (referans, 1000+1000; SONUC14 h14) | +4,9 [+0,6; +9,7] (AMF) | +8,8 [+3,2; +12,8] (AMF) | +5,5 [-0,2; +10,0] (AMF) | +5,3 [+0,8; +10,1] (AMF) | 2/4 | 8,8 |
| M1 Munich | +2,3 [-5,2; +21,4] (komsu_genel 77,3 / 79,6) | +3,9 [-2,4; +23,5] (komsu_genel 69,4 / 73,3) | +0,5 [-2,0; +21,6] (Kelly 73,4 / 74,0) | +1,1 [-4,1; +23,8] (komsu_genel 73,4 / 74,5) | 0/4 | 10,1 |
| E1 Etoile | **+13,6** [+4,6; +24,3] (AMF 57,3 / 70,9) | **+14,1** [+0,2; +23,7] (Kelly 50,9 / 64,9) | +8,6 [-0,4; +21,6] (AMF 56,7 / 65,2) | **+11,5** [+1,4; +16,8] (AMF 54,7 / 66,2) | **3/4** | 20,4 |
| F1 Floransa | +2,6 [-20,8; +14,5] (komsu_genel 54,1 / 56,7) | +4,2 [-6,4; +19,3] (mah 48,7 / 53,0) | +12,5 [-13,1; +22,7] (komsu_genel 40,8 / 53,3) | +1,4 [-9,8; +8,5] (komsu_genel 50,4 / 51,8) | 0/4 | 8,4 |
| A1 Açık alan, SNR eşlemeli (`kendi`) | +0,7 [-0,6; +9,0] (CA 59,2 / 59,9) | -0,3 [-1,8; +4,1] (CA 55,8 / 55,5) | +0,2 [-25,5; +4,0] (komsu_genel 54,7 / 54,9) | -1,5 [-6,6; +0,1] (tek_genel 55,4 / 53,9) | 0/4 | 2,9 |
| A1 Açık alan, cadde gürültüsü (`sokak`) | -0,3 [-1,3; +0,9] | -1,6 [-2,7; +1,0] | -1,1 [-2,5; +6,1] | -1,7 [-6,7; +0,2] | 0/4 | 0,4 |
| K1 Dar kanyon | **+19,8** [+7,2; +24,6] (AMF 54,7 / 74,5) | **+18,2** [+5,0; +25,0] (AMF 53,0 / 71,2) | **+16,7** [+5,5; +31,3] (AMF 49,6 / 66,3) | **+16,6** [+6,0; +22,3] (AMF 51,9 / 68,5) | **4/4** | 16,4 |

- **Ağ hiçbir ortamda klasik havuzun anlamlı biçimde gerisine düşmedi.** Nokta tahmini M1, E1, F1, K1'de 16 ortam-koşul biriminin 16'sında ağın lehine; A1 `kendi`de 4'te 2 (+0,7 ve +0,2 lehine, -0,3 ve -1,5 aleyhine, hepsi sıfıra yakın), A1 `sokak`ta 4'ünde aleyhine (-0,3...-1,7). Alt sınırı sıfırın altına geçen aralıklar çoğunlukla sıfırı içeriyor (M1, F1, A1).
- **E1 ve K1'de üstünlük caddeden büyük** (D_ortam - D_cadde: E1 +3,0...+8,7, K1 +9,3...+14,9; h14'te en iyi dedektör çoğunlukla ayarlı AMF). Bu iki ortamda G de yüksek (20,4 ve 16,4; caddede 8,8): klasik dedektörler 0,01 noktasında çok kaybediyor, ağın eğrisi daha yassı kalıyor (E1: en iyi dedektör 54,9, ağ 72,5; K1: 60,8 ve 70,0).
- **M1 ve F1'de küçük/belirsiz** (M1: +0,5...+3,9, F1: +1,4...+12,5; aralıklar çok geniş). M1'de en iyi dedektör ayarlı değil, eski `komsu_genel`: cadde ayarlı uyarlanabilirler Munich'te işe yaramadı (ayar ortama bağlı çıktı, h10/h14, M1'in 4 koşulunun 3'ünde h6'yla aynı).
  SONUC9 (1000+1000, h6, ortamın kendi gürültüsüyle) D = +4,7/+2,7/+6,6/+5,2 vermişti; burada h6 (cadde gürültüsü, 300 sahne) +2,3/+3,9/+2,0/+1,1: aynı yönde, küçük farklar aralıklar içinde.
- **A1 (açık alan) ağ-dedektör ayrımı için anlamsız bir ortam çıktı:** her iki modda tüm dedektörler ve ağ %47-59 yakalamada tavan yapıyor (yakalama SNR'a bağlı değil: `sokak`ta -1,3 dB, `kendi`de ~6 dB, ikisinde de ~%50-55). Hipotezim (doğrulanmadı): açık alanda araçların önemli bir kısmı baz istasyonuna geri dönen yol vermiyor (yalnız düz yüzey yansıması, çok yol yok).
  Bu bir "ağ başarısız" değil, "ayırt edilemez" sonucudur.
- **S (kural, h14): M1 0/4, E1 3/4, F1 0/4, A1 0/4, K1 4/4.** Ön kayıtlı genel ölçüt ("en az 4/5 ortamda D > 0 ve alt sınır > 0 ve kalibrasyon kayması yok") **karşılanmadı** (2/5 ortamda S >= 3; M1, F1, A1'de 300 sahnenin aralığı sıfırı içeriyor), yani kurala göre "genelleme sınırlı". Cadde sahnesinin kendisi bile aynı kuralda "kısmen" (S 2/4) idi, bu yüzden bu sonuç "ağ bozuldu" demek değil.
  Daha doğru okuma: "ağ üstünlüğünü iki yeni ortamda artırdı (E1, K1), iki ortamda kesin söylenemeyecek kadar belirsiz (M1, F1), birinde (A1) ölçülemez; hiçbirinde klasikten kötü değil."
- Diğer eşit yanlış tespit noktaları (h14, D): 0,03'te M1 +0,1...+0,6, F1 +0,9...+5,9, E1 +6,5...+12,2, K1 +5,4...+12,9; 0,1'de M1 -1,0...0, F1 -2,6...+1,0, E1 +2,1...+2,9, K1 +0,8...+2,4; A1'de ~0 (`karar_sokak.log`). Yani üstünlük yine esas olarak 0,01'de (SONUC3'teki örüntü).

## Kalibrasyon: cadde eşiği hedef ortamda (ön kayıtlı yeni ölçü)

Cadde `kal` sahnelerinden her dedektör ve her ağ tohumu için 0,01 yanlış tespit/harita eşiği alındı ve hedef ortamın **test** sahnelerine aynen uygulandı. Aşağıda dört koşulun ortalaması (yanlış tespit/harita; hedef 0,01) ve yakalama.
Referans: cadde (aynı eşik, cadde testi) ağ 0,0105, ayarlı AMF 0,0113, `komsu_genel` 0,0087, 14 dedektörün ortalaması 0,0066 (cadde SONUC13'te ağ 0,005-0,018).

| Ortam | Ağ yt (8 tohum ort.) | Ağ yt en kötü koşul (tohum ort.) | Ayarlı AMF yt | komsu_genel yt | Ağ yakalama % (cadde eşiğiyle) | En iyi dedektör (hep ayarlı AMF) yakalama % |
|---|---|---|---|---|---|---|
| M1 | 0,0095 (0,95 x) | 0,0146 (ton) | 0,0067 | 0,0067 | 75,1 | 68,8 |
| E1 | 0,0161 (1,6 x) | 0,0179 (kısmi bant) | **0,0358 (3,6 x)** | 0,0208 | 68,9 | 62,9 |
| F1 | 0,0200 (2,0 x) | 0,0263 (saldırısız) | 0,0175 | 0,0042 | 58,5 | 52,3 |
| K1 | 0,0106 (1,06 x) | 0,0142 (ton) | **0,0342 (3,4 x)** | 0,0258 | 70,8 | 65,5 |
| A1 `kendi` | 0,0066 (0,66 x) | 0,0096 | 0,0133 | 0,0008 | 55,4 | 52,1 |
| A1 `sokak` | 0,0022 (0,22 x) | - | 0,0033 | 0 | 47,3 | 43,5 |

- **Kayma kuralı (dört koşul ortancası oran > 2 ya da < 0,5): M1 0,81, E1 1,71, F1 1,85, K1 1,12, A1 `kendi` 0,60: kayma yok.** Yalnız A1 `sokak` (0,15 x) kayma sayıldı (yanlış alarm azaldı: zaten tavanda ve çok yolsuz bir ortam).
  Ama sınırdayız: F1'de saldırısız koşulda 2,6 x (tohum başına 2,0-3,7 x), E1'de dört koşulda 1,3-1,8 x; yani cadde eşiğiyle ağın yanlış alarmı bazı ortamlarda ~2 katına çıkıyor, hiçbir yerde 3-4 katına çıkmıyor (tohum başına tek tek en kötü 3,7 x).
  Bu ölçü 300 haritada ~3 yanlış tepeye dayanıyor (0,01 için bağıl belirsizlik ~%30-60): tek tek koşul değerleri gürültülü.
- **Beklentimin tersi:** dedektörlerin cadde eşiği daha dengeli kalacak diye bekliyordum. Tersine, **en iyi dedektör (ayarlı AMF) yeni ortamlarda ağdan daha çok kaydı: E1'de 3,6 x, K1'de 3,4 x** (ağ 1,6 x ve 1,06 x), yani ayarlı AMF'nin cadde sahnesinde "eşit" görünen kalibrasyonu çok-yol yapısı değişince bozuluyor.
  CFAR-tabanlı dedektörlerin çoğu tersine (ayarlı CA M1'de 0,08 x, F1'de 0, A1'de ~0) muhafazakâr kalıyor (yanlış alarm hedefin altında, ama yakalama da düşük). 14 dedektörün ortalaması 0,2-1,7 x aralığında.
- Aynı cadde eşiğiyle (yanlış alarm oranları ağda biraz yüksek ya da benzer olduğu halde) ağ yakalaması en iyi dedektörden 5-7 puan yüksek (M1 +6,3, E1 +6,0, F1 +6,2, K1 +5,3, A1 `kendi` +3,3). Bu karşılaştırma eşit yanlış alarm ölçüsü değildir; E1'de ağ yanlış alarm 1,6 x, AMF 3,6 x iken ağ hem daha az yanlış alarm hem daha çok yakalama veriyor.
- Hedef ortamın **kendi** `kal` eşiğiyle (yani ortamda eşik kurulabilseydi) ağın yanlış alarm oranı 0,0004-0,018 aralığında (A1'de 0,0004-0,004: çok-yolsuz ortamda `kal` sahnelerindeki birkaç aykırı sahne eşiği şişirir). Kendi eşikle yakalama ayrıntıları `karar_*.log`'da.

## İkincil: hedef ortamda küçük ince ayar (F1, 500 sahne, 3 tohum, 4 tur, Adam 3e-4)

F1 (en düşük SNR, ağın cadde eşiğiyle yanlış alarmı en yüksek) seçildi (ön kayıttaki sapma notu). Ağırlıklar yeni dosyalara (`ince_F1_t.pt`) yazıldı. Test: aynı F1 test sahneleri, h14'ün en iyisi. İnce ayarlı ağ (tohum 1-3 ortalaması) / sıfır atış (aynı 3 tohum):

| Koşul | D sıfır atış | D ince ayar | Yakalama sıfır atış / ince ayar | Yanlış tespit (kendi `kal` eşiği) sıfır atış / ince ayar |
|---|---|---|---|---|
| Saldırısız | +7,4 | +5,2 | 61,4 / 59,3 | 0,0133 / 0,0144 |
| Geniş bant | +6,4 | +6,2 | 55,2 / 54,9 | 0,0067 / 0,0067 |
| Kısmi bant | +13,2 | +13,0 | 53,9 / 53,8 | 0,0078 / 0,0100 |
| Ton | +4,4 | +3,5 | 54,9 / 53,9 | 0,0078 / 0,0078 |

**İnce ayar hiçbir şeyi iyileştirmedi** (D birkaç puan düştü ya da aynı kaldı, yakalama aynı; kayıp eğrisi neredeyse düz, 0,032-0,033). Yani F1'deki zayıflık eğitim ortamıyla uyumsuzluktan değil, ortamın kendisinden (düşük SNR, ~%50 tavan) geliyor görünüyor; bu küçük bütçeli (500 sahne, 4 tur) denemeyle ince ayar gerekmiyor (ya da yetmiyor).
Dedektörler hedef ortamda ayarlanmadığından (adaletsiz karşılaştırma) bu sonuç karara girmez. Yalnız F1 denendi; diğer ortamlar ve daha uzun ince ayar denenmedi.

## Beklentilerle özet (OLCUTLER16)

| Beklenti | Sonuç |
|---|---|
| M1: D küçük (-1...+4), S 0/4 (~%65) | **Tuttu:** D +0,5...+3,9, S 0/4. |
| E1/F1: D caddenin ve Munich'in altında; F1'de S 0-1/4 (~%60); ağın D<0 olması ~%25 | **Kısmen tutmadı:** F1'de S 0/4 (tuttu), ama E1'de S 3/4 ve D cadde D'sinden büyük (+8,6...+14,1). D<0 olan ortam çıkmadı. |
| A1: D <= 0, "ayırt edilemez ya da ağ geride" | **Tuttu** (D -1,7...+0,7; ayırt edilemez). Tavan etkisi beklediğimden güçlü, SNR eşleşmeden de aynı. |
| K1: D > 0 ~%60, S >= 3 ~%35 | **Tuttu, beklenenden güçlü:** S 4/4, D +16,6...+19,8. |
| Kalibrasyon: cadde eşiğiyle ağ yanlış alarmı >2x kayar (en az iki ortamda ~%55) | **Tutmadı:** ortanca oran 0,81-1,85 (kural bakımından kayma yok); ağ en kötü koşulda 2,6 x (F1). |
| Dedektörlerde oran ağdan daha az kayar (~%55) | **Tutmadı:** ayarlı AMF E1'de 3,6 x, K1'de 3,4 x; ağ 1,6 x ve 1,06 x. |
| Genel: "genelleniyor" ~%15, "sınırlı" ~%60, "başarısız" ~%25 | **"Sınırlı" (ön kayıtlı ölçüt karşılanmadı: 2/5 ortamda S >= 3), ama "başarısız" değil:** ağ hiçbir ortamda klasikten kötü değil; yeni ortamların ikisinde üstünlük arttı. |

## Sınırlar (dürüst liste)

- **Örnek küçük:** 300+300 sahne (~467 hedef/koşul); 0,01 hedefi 300 haritada ~3 yanlış tepe. Aralıklar geniş (M1/F1'de 20-30 puan) ve eğik; S kuralı bu yüzden M1/F1/A1'de karar vermiyor. Kalibrasyon oranları da gürültülü.
- **Gürültü modları:** asıl ölçü cadde gürültüsüdür (SNR ortamla değişir: F1 8,9 dB, A1 -1,3 dB). SNR eşlemeli `kendi` modu yalnız A1'de çalıştırıldı; M1/E1/F1/K1'de çalıştırılmadı, dolayısıyla "SNR farkı mı çok-yol yapısı mı" ayrımı yalnız A1 için var. (M1'de eski SONUC9 kendi gürültüyle h6'yı vermişti.)
- **Ortamlar:** her biri tek koridor; E1/F1'de en kapalı koridor kuralı geniş avenü/meydan seçti; K1 ve A1 yapay (uç noktaları sınar, gerçek kentin temsili değil); tüm yüzeylerde ortak saçılma 0,3; gerçek ölçüm yok; A1'deki tavan etkisinin nedeni doğrulanmadı.
- **Tek mimari/ağ ailesi** (cadde `ag_genel`, saldırısız eğitim), tek bant, 16 anten; dedektör ayarları cadde sahnelerinden, hedefte ayar yok (adil ama ayar yeniden yapılsa klasik taraf iyileşebilir; M1'de ayarlı AMF bile en iyi değildi, bu ayarın ortama bağlı olduğunu gösteriyor).
- **Eşik sahnesi kalibrasyonu:** cadde eşiği 1000 haritadan (~10 yanlış tepe) geliyor; bu, "cadde eşiği" ölçüsünün kendi belirsizliğini artırıyor.
- İnce ayar yalnız F1, 3 tohum, kısa; negatif sonuç küçük bütçeli bir denemenin sonucudur.
- Yarım kalan ilk çalıştırma kullanıcı tarafından durduruldu (E1/F1 değerlendirmeleri) ve önbellekten sürdürüldü; aynı tohumlarla aynı sahneler yeniden hesaplandı, sonuçları etkilemez. M1'in ilk 8 dakikalık çalışması iptal edildi (NPARCA 10 -> 6).
- Ön kayıttaki bir ifade (Munich yankısının caddeden zayıf olduğu) işaret olarak yanlış yazılmıştı; Munich yankısı caddeden ~4,6 dB **güçlü** (14,4 dB, cadde 11,3 dB). Düzeltme sonuç görülmeden yapıldı (OLCUTLER16'da not).
