# Mimari duyarlılığı: sonuç (8 Aralık 2026)

Ölçütler: [OLCUTLER13.md](OLCUTLER13.md) (eğitimden ve değerlendirmeden önce yazıldı). Kod: `mimari13.py`, `egit13.py`, `deney13.py`, `karar13.py`;
ham sonuç `cikti/d13/sokak.json`, özet `cikti/d13/karar.log`, kayıp eğrileri `cikti/d13/*_kayip.json`. Sokak sahnesi (veri3/f28, 16 anten),
aynı eşik sahneleri/test sahneleri/gürültü, 6'lı klasik havuz, her mimari için 3 tohum. Hızlı hata arama (DUMAN) koşusu sonuç olarak kullanılmadı.

## Ağlar ve eğitim

| Ağ | Parametre | Alıcı alan | Eğitim süresi/tohum (3 iş parçacığı) | Son tur ort. kayıp (3 tohum) |
|---|---|---|---|---|
| Temel (kayıtlı `ag_genel`) | 37 857 | 35 | (önceki) | ~0,02-0,03 (SONUC8 günlüğü) |
| Artık (ResNet tarzı, 9 evrişim) | 42 313 (1,12x) | 37 | 41-45 dk | 0,0272 / 0,0280 / 0,0277 |
| U-Net (3 düzey) | 66 457 (1,76x) | 44 | 17-18 dk | 0,0269 / 0,0279 / 0,0268 |

- **Çökme yok:** altı eğitimin hepsinde çıktı sd 1,9-3,7 ve hedef-ortanca logit farkı +9,6...+11,1 (eşik 2,0; temel ağda 8,8). Yeniden eğitim gerekmedi (hepsi deneme 0).
- Kayıp eğrileri üç tohumda da aynı biçimde düşüyor (tur 1: 0,06-0,12; tur 12: ~0,027); eğri son turlarda düzleşmiş. U-Net'in ilk tur kaybı daha yüksek (0,09-0,12), sonra yetişiyor.
- **Tutarlılık denetimi:** temel ağın bu betikte yeniden hesaplanan D(0,01) değerleri SONUC8'in 3 tohumlu h6 satırlarıyla yedi koşulun hepsinde bire bir aynı (aynı sahneler, aynı klasik referanslar). G = 14,8 de aynı.

## Ana sonuç: D(0,01) = ağ (3 tohum ort.) - en iyi klasik, [%95 yeniden örnekleme aralığı]

| Koşul | En iyi klasik (yakalama %) | Temel | Artık | U-Net |
|---|---|---|---|---|
| Saldırısız | komsu_satir_sutun (57,8) | +12,4 [+5,4; +18,9] | +13,8 [+7,6; +20,7] | +12,0 [+2,8; +19,0] |
| Geniş bant | komsu_genel (46,4) | +18,6 [+14,2; +27,3] | +20,3 [+15,6; +28,8] | +19,9 [+15,2; +28,3] |
| Kısmi bant | komsu_genel (47,5) | +16,2 [+10,7; +24,0] | +19,6 [+14,5; +27,7] | +18,0 [+12,9; +26,0] |
| Ton | komsu_satir_sutun (49,7) | +15,9 [+12,3; +19,3] | +18,7 [+15,7; +22,3] | +18,6 [+14,8; +21,8] |
| **S (>=3/4 koşulda D>=5 ve alt sınır>0)** | | **4/4** | **4/4** | **4/4** |

Ağın mutlak yakalaması (0,01, %): saldırısız 70,2 / 71,6 / 69,8; geniş bant 65,0 / 66,7 / 66,3; kısmi bant 63,7 / 67,1 / 65,5; ton 65,6 / 68,3 / 68,3 (temel / artık / U-Net).
Yeni mimarilerin temel ağdan farkı (D yeni - D temel): artık +1,4 / +1,7 / +3,5 / +2,8; U-Net -0,4 / +1,3 / +1,8 / +2,7; hiçbiri 10 puana yaklaşmıyor ve hepsi aralık genişliğinin (13-25 puan) çok altında; yani üç mimari istatistiksel olarak ayırt edilemez.

## Karar (OLCUTLER13 kuralı)

- Artık: S sağlandı (4/4), temel ağla aynı yön (dört koşulda D > 0 ikisinde de).
- U-Net: S sağlandı (4/4), temel ağla aynı yön. (En zayıf nokta: saldırısızda alt sınır +2,8; yine > 0.)
- **Genel: "bulgu bu üç mimaride korunuyor (mimariden bağımsız görünüyor)".**

## Betimleyici koşullar ve diğer ölçütler

- Darbeli / menzil şeridi / Doppler şeridi koşullarında (ağlar yalnız saldırısız veriyle eğitilmişti) D(0,01): temel -42,1 / -12,6 / -47,3; artık -27,9 / +3,8 [-2,7; +6,9] / -40,8; U-Net -25,6 / -4,4 / -45,4. **Üç mimari de darbeli ve Doppler şeridinde klasiğin çok gerisinde;** bu zayıflık da mimariden bağımsız. Artık ve U-Net bu üç koşulda temel ağdan daha az kötü, ama tohumlar arası dağılım çok geniş (örn. darbeli yakalaması temel 0,1-6,6 %, artık 16-18 %, U-Net 16-26 %; tohum başına tablolar `karar.log`'da), bu yüzden bu fark güvenilir sayılmaz.
- Eşit yanlış tespit 0,03 ve 0,1 noktalarında D ana dört koşulda yine pozitif ve üç mimaride aynı yönde, ama küçülüyor: 0,03'te +6,3...+12,3; 0,1'de +0,2...+4,0 (temel ağ 0,1'de +0,2 ile +2,2). Yani üstünlük kesin eşik sıkılığına bağlı (SONUC3'teki gibi), mimariye değil.
- Kayıtlı ("kal") eşikle üç mimari de ana dört koşulda klasikten önde (D +11,6...+22,2) ve yanlış tespit/harita 0,005-0,018 aralığında (hedef 0,01). Artık ağ saldırısız koşulda eşiği biraz aşıyor (0,018), U-Net 0,016, temel 0,010. Darbeli ve Doppler şeridinde yanlış tespit/harita yüksek (1,0-1,7 ve 10-20) üç mimaride de; bunlar ağların eğitimde görmediği karıştırmalar.
- Tohum başına yakalama (ana dört, 0,01): artık 66,1-72,3 %, U-Net 62,0-71,9 % (U-Net tohum 3 saldırısız ve kısmi bantta ~65,6 ve 62,0 ile diğer iki tohumdan 5-6 puan düşük), temel 62,5-71,4 %. U-Net'te tohum değişkenliği temel ve artıktan biraz fazla.

## Beklentilerle özet

| Beklenti (OLCUTLER13) | Sonuç |
|---|---|
| Artık: S sağlanır, D'ler temelin 6 puan içinde | **Tuttu** (fark +1,4...+3,5, S 4/4) |
| U-Net: S sağlanır (~%60 güven) | **Tuttu** (S 4/4) |
| U-Net: D ortalaması temelden birkaç puan düşük | **Tutmadı:** D temelle aynı düzeyde ya da biraz üstte (-0,4...+2,7). Ton ya da saldırısızda alt sınırın sıfırı geçmesi beklentim de gerçekleşmedi (en düşük alt sınır +2,8). |
| Genel: "mimariden bağımsız" ~%50, "kısmen" ~%35 | **"Mimariden bağımsız" çıktı** (olasılığı en yüksek gördüğüm sonuç) |
| Yeni ağlar için tarifin temel ağa ayarlı olması aleyhe taraflılık yaratabilir | Gerçekleşmedi: yeni ağlar temelden kötü değil, biraz iyi. |

## Sınırlar

- Yalnız evrişimli üç ağ; Transformer/dikkat tabanlı mimari yok. Parametre sayıları 1,12x ve 1,76x: U-Net daha büyük, ama temelle farkı yoktur, bu yüzden "büyüklük" açıklamasına da ihtiyaç kalmıyor, fakat kapasite/mimari etkisi tam ayrıştırılmadı.
- Mimari başına hiperparametre taraması yok (temelin tarifi aktarıldı); yeni mimariler için ayarlı tarif daha da iyi olabilir, bu üstünlüğü büyütür, küçültmez.
- Üç tohum; aralıklar yalnız test sahnesi örneklemesini kapsar, tohum belirsizliğini kapsamaz. Mimariler arası farklar (<= 3,5 puan) bu belirsizlik içinde.
- Tek sahne (sokak, 8 araba), tek bant (28 GHz), 16 anten; ağlar yalnız saldırısız veriyle eğitildi (darbeli/şerit koşullarındaki başarısızlık bu yüzden beklenir ve üç mimaride de var).
- Makine ortak olduğundan 3 iş parçacığı kullanıldı (yalnız süreyi etkiler).
