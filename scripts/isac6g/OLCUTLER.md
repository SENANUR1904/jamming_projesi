# ISAC pilotu: elenme ölçütleri

Benzetim çalıştırılmadan önce yazıldı (29 Kasım 2026). Sonradan değiştirilmez; sapma olursa ayrıca belirtilir.

**Soru.** 6G ISAC baz istasyonu, yalnız normal veriden öğrenerek, daha önce görmediği jamming saldırısını yakalayabilir mi?
Haberleşme tarafı ve algılama tarafı neyi görüyor?

**Hedef yanlış alarm:** %5 (eşikler yalnız normal kalibrasyon verisinden). **Yakalama:** saldırı ailesi başına,
jammer gücü / gürültü gücü 0-15 dB arasında düzgün dağılmışken.

| No | Kontrol | Karar |
|---|---|---|
| E1 | Basit klasik dedektörlerin en iyisi (tek tek ya da klasik banka) HER jammer ailesini >= %90 yakalıyor mu? | Evet ise **sorun yok, bırak** |
| E2 | Klasik bankanın %70'in altında kaldığı en az bir ailede, öğrenen ya da birleştiren bir yöntem >= 10 puan daha iyi mi? | Hayır ise **yöntem katkısı yok**; en fazla ölçüm bildirisi |
| E3 | E2 sağlanırsa: fark 3 farklı rastgele tohumda korunuyor mu? | Hayır ise sayılmaz |

**Baştan bilinen:** sahte hedef (ghost) işaret düzeyinde gerçek hedeften farksız üretiliyor; yalnız-normal dedektörün onu
yanlış alarm düzeyinde yakalaması beklenir. Bu bir "açık fırsat" sayılmaz ve E1/E2 dışında tutulur.

**Bu pilot ne değildir:** 3GPP kanal modeli (TR 38.901) değildir, donanım bozulmaları yoktur. Sonuç olumlu çıkarsa
Sionna ile tekrarlanmadan hiçbir iddia kurulmaz.
