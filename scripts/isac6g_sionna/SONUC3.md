# Doğrulama deneyi sonucu (3 Aralık 2026)

Ölçütler: [OLCUTLER3.md](OLCUTLER3.md) (yeni veri üretilmeden önce yazıldı). 16 anten, kayıtlı ağlar (yeniden eğitim yok),
bant başına 1000 yeni eşik + 1000 yeni test sahnesi. Aynı sokak sahnesi. Çalıştırma: `zincir4.sh`; ham sonuç `cikti/d3/`.

## Karar

| Ölçüt | 28 GHz | 7,8 GHz |
|---|---|---|
| D1: eşit yanlış tespit 0,01 | 4/4 geçer | 4/4 geçer |
| D2: eşit yanlış tespit 0,03 | 4/4 geçer | 4/4 geçer |
| D3: eşik saldırısız sahnelerden, 0,01 | 4/4 geçer | 4/4 geçer |

**Doğrulandı.** Ağ eksi klasik (puan), seçilmiş sürümler; köşeli parantez %95 yeniden örnekleme aralığı:

| Koşul | 28 GHz: 0,01 | 28 GHz: sabit eşik | 7,8 GHz: 0,01 | 7,8 GHz: sabit eşik |
|---|---|---|---|---|
| Saldırısız | +12,4 [5,4; 18,9] | +11,6 | +11,6 [5,1; 17,4] | +14,3 |
| Geniş bant | +18,6 [14,2; 27,3] | +18,7 | +17,2 [9,3; 25,1] | +18,5 |
| Kısmi bant | +16,2 [10,7; 24,0] | +19,3 | +14,4 [10,0; 23,2] | +19,7 |
| Ton | +15,9 [12,3; 19,3] | +22,9 | +15,3 [9,7; 25,1] | +18,5 |

Sabit eşikte ağın ölçülen yanlış tespiti bu dört koşulda 0,005-0,013/harita (hedef 0,01).
Yeni veride en iyi klasik sürüme karşı sabit eşik farkı yine en az 11,6 puandır (betimleyici).

## Üstünlüğün olmadığı yerler (betimleyici)

- **Darbeli ve Doppler şeridi, eşit yanlış tespit 0,01:** ağ 20-43 puan geride.
- **Menzil şeridi, 0,01:** fark +4,6 ve +1,8; güven aralığı sıfırı içeriyor.
- **0,1 noktası:** en iyi sürümler arası fark dört koşulda yalnız 0,2-2,2 puan (eski bulgu yineleniyor).
- **Sabit eşik, darbeli ve Doppler:** ağ (satır-sütun) 0,06-0,07 ve 0,67-0,83 yanlış tespit/harita üretiyor (hedef 0,01).
  Bu satırlardaki "sabit eşik farkı" bu yüzden karşılaştırma değildir.
- **Dört koşulda kazanan ağ (`ag_genel`)** darbeli, menzil ve Doppler şeridinde sabit eşikle 0,36-12,8 yanlış
  tespit/harita üretiyor. Yani tek bir dedektör olarak, bu girişimler varken kullanılamaz.

## Beklentiyle karşılaştırma

D1, D2 beklendiği gibi geçti. D3 "belirsiz" denmişti; geçti. Darbeli ve Doppler'de gerilik beklendiği gibi.

## Sınırlar

Aynı sahne, aynı benzetim aracı, aynı ağlar: başka ortama genelleme kanıtı değildir. 0,01 noktası 1000 haritada yaklaşık
10 yanlış tespite dayanır. Güven aralığı yalnız test sahnesi örneklemesini kapsar (eşik sahneleri ve ağ tohumları değil).
Üstünlüğün nedeni incelenmedi.
