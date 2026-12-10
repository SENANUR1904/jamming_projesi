# SONUC12: zayıf noktayı azaltma denemesi (karıştırmalı eğitim A, satır-sütun beyazlatılmış girdi B)

Not: Koşular `zincir12.sh` ile bitti (A eğitimi 16:56, önbellek 18:51, değerlendirme 19:26, 8 Aralık 2026); bu özet, ajan rapor
vermeden kapandığı için `cikti/d12/karar.log` ve `degerlendir.log`'dan ana oturumda yazıldı. Sayılar o günlüklerle birebir aynıdır.
Ölçütler `OLCUTLER12.md`'de çalıştırmadan önce yazılmıştı. Duman koşusu sayı olarak bildirilmedi. A2 (bir-aile-dışarıda) kolu
**çalıştırılmadı**.

## Karar (OLCUTLER12 kuralı)

- **B (satır-sütun beyazlatılmış girdi): Zararlı.** Ana dört koşulda S 0/4 (temel 4/4); saldırısızda D +2,0 (temel +12,4).
  Üç zayıf koşulda K ≥ 10 ve alt sınır > 0 (darbeli +21,9, menzil şeridi +17,1, Doppler şeridi +14,9) ama bu ana koşullardaki kayıpla birlikte
  gelir. Yalnız menzil şeridi "giderildi" (D +4,6, yt 0,015).
- **A (karıştırmalı eğitim; geniş bant ve ton görülmüş aileler): Etkisiz.** Zarar yok (ana dört koşulda S 4/4), ama zayıf üç koşuldan hiçbirinde
  giderilme yok ve K ≥ 10 sağlanmıyor.

## Sayılar: D(0,01), puan (3 tohum ort.; [%95]); K = müdahale − temel

| Koşul | Temel D | B D (K) | A D (K) |
|---|---|---|---|
| Saldırısız | +12,4 | +2,0 (−10,4) | +13,0 (+0,5) |
| Geniş bant* | +18,6 | +2,7 (−15,9) | +19,1 (+0,5) |
| Kısmi bant | +16,2 | −1,2 (−17,3) | +17,7 (+1,6) |
| Ton* | +15,9 | +1,4 (−14,5) | +17,7 (+1,8) |
| Darbeli | −42,1 | −20,1 (+21,9) | −36,6 (+5,5) |
| Menzil şeridi | −12,6 | +4,6 (+17,1) | −21,5 (−8,9) |
| Doppler şeridi | −47,3 | −32,4 (+14,9) | −40,6 (+6,7) |

(*) A'nın eğitimde gördüğü aileler.

Normal eşikte (karıştırmasız eşik sahnelerinden) harita başına yanlış tespit, zayıf üç koşulda (hedef ≤ 0,05):

| Koşul | Temel | B | A | en iyi klasik |
|---|---|---|---|---|
| Darbeli | 1,005 | 0,069 | 0,841 | 0,004 |
| Menzil şeridi | 0,364 | 0,015 | 0,496 | 0,011 |
| Doppler şeridi | 12,805 | 0,832 | 8,271 | 0,052 |

## Yorum

- Karıştırmalı eğitim (A) görülmemiş ailelerde yanlış alarmı bastırmadı; yt hâlâ 0,5–8 yanlış tespit/harita. Menzil şeridi, tona yapısal yakınlığa
  rağmen, geriledi (K −8,9; aralık sıfırın altında). Darbeli ve Doppler şeridinde küçük iyileşme (K +5,5 ve +6,7), D hâlâ −37 ve −41.
- Satır-sütun girdi (B) zayıf koşullarda yanlış alarmı belirgin düşürdü (darbeli 1,0→0,07; Doppler 12,8→0,83) ve D'yi 15–22 puan artırdı,
  ancak bunu ana koşullardaki üstünlüğü yok ederek yaptı (saldırısız D +12,4 → +2,0). Yani zayıf noktaya karşı bir kazanç değil, bir takas.
- A'nın eğitimde gördüğü iki ailede (geniş bant, ton) kazanç neredeyse yok (K +0,5 ve +1,8): karıştırmayı eğitimde görmek, temelin
  zaten sahip olduğu üstünlüğe bir şey eklemedi.

## Beklentilerim nasıl tuttu

- **A "kısmen azaldı" ve menzil şeridinde K ≥ 10: tutmadı.** Sonuç "etkisiz"; menzil şeridi kötüleşti. Darbeli/Doppler "küçük veya yok" ve D < −20 beklentisi tuttu.
  Saldırısızda küçük kayıp beklentisi tutmadı (+0,5).
- **B "etkisiz": kısmen tutmadı.** Karar "zararlı" çıktı (beklediğimden daha fazla kayıp, saldırısızda −10,4); zayıf koşullarda ise beklemediğim bir iyileşme var.
  yt_kal beklentisi (> 0,05 kalır) darbeli ve menzil şeridinde tutmadı, Doppler şeridinde tuttu (0,83).

## Sınırlar

Üç tohum, tek sahne (cadde); A'da karıştırmasız eğitim sahnesi yarıya indi (etki bununla karışır); karıştırıcı dalga biçimi üretimi eğitim ve değerlendirmede aynı kodu paylaşır
(iyimser); yalnız tek karışım oranı ve aile kümesi denendi; menzil şeridi ve kısmi bant, eğitilmiş ailelere yapısal olarak yakın olduğundan bağımsız genelleme sayılmaz;
A2 çalıştırılmadı; uyarlanabilir dedektörler havuzda yoktur.
