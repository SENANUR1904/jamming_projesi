# İkinci sınama: "ikinci bilgi kaynağı görülmemiş saldırıyı gizliyor" bulgusunu çürütme denemesi

Çalıştırılmadan önce yazıldı (29 Kasım 2026).

**Saldırılar.** İki tarafı da vuran: geniş bant, kısmi bant, darbeli, ton. Yalnız haberleşmeyi vuran: pilot hedefli,
UL geniş bant, UL darbeli. Yalnız algılamayı vuran: algı geniş bant, algı darbeli.

**Eğitim karışımları.** T1: yalnız iki tarafı vuranlar. T2: T1 + sınanan dışındaki tek taraflı saldırılar.
Sınanan saldırı (tek taraflı) eğitimde hiçbir zaman yok.

**Fark** = (yalnız ilgili tarafı kullanan model) - (iki tarafı birlikte kullanan model), yakalama puanı.
Hedef yanlış alarm %5. 3 tohum ortalaması.

| No | Kontrol | Karar |
|---|---|---|
| S1 | T1'de fark >= 20 puan, HER İKİ yönde de (en az bir haberleşme ve bir algılama saldırısında) görülüyor mu? | Hayır ise bulgu kurguya özgü: **bırak** |
| S2 | Fark üç model türünün (Random Forest, lojistik regresyon, küçük sinir ağı) en az ikisinde var mı? | Hayır ise modele özgü: **bırak** |
| S3 | Basit bir çare (taraf başına ayrı model + VEYA; ya da yalnız-normal Mahalanobis) kaybı 10 puan içine kapatıyor mu? | Evet ise yöntem katkısı yok; en fazla **uyarı niteliğinde gözlem** |
| S4 | T2'de fark 10 puanın altına iniyor mu? | Evet ise etki eğitim karışımına bağlı |

**Önceden beklentim:** S3 büyük olasılıkla "evet" çıkar (VEYA kuralı kurgu gereği ayrı tarafları korur). Ayrıca çok
kipli öğrenmede bir kipin baskın gelmesi genel olarak bilinen bir olgudur; bu bulgu tek başına yeni sayılmamalı.
