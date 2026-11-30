# ISAC pilotu: sonuç (29 Kasım 2026)

Ölçütler: [OLCUTLER.md](OLCUTLER.md) (deneyden önce yazıldı). Kod: `sim.py`, `deney.py`. 3 tohum; hedef yanlış alarm %5,
gerçekleşen %4,8-5,8. Basit NumPy benzetimi: 3GPP TR 38.901 değil, donanım bozulması yok, Sionna kullanılmadı.

## Yakalama (üç görünümün en iyisi)

| Saldırı | Klasik banka | En iyi öğrenen |
|---|---:|---:|
| Geniş bant | %82 | %93 |
| Kısmi bant | %85 | %98 |
| Darbeli | %100 | %100 |
| Ton | %100 | %100 |
| Pilot hedefli | %100 | %100 |
| Sahte hedef | %5 | %6 |

En iyi **tek** klasik istatistik geniş/kısmi bantta %87 (hangi istatistiğin en iyi olduğu sonuca bakılarak seçildi).

## Ölçütlere göre karar

| Ölçüt | Sonuç |
|---|---|
| E1: klasik yöntem her aileyi >= %90 yakalıyor mu? | Hayır (geniş/kısmi bant %87) |
| E2: klasik bankanın < %70 kaldığı ailede >= 10 puanlık kazanç var mı? | **Yok**: banka hiçbir ailede %82'nin altında değil |
| E3 | Uygulanmadı (E2 sağlanmadı) |

**Karar:** yöntem katkısı yok. Önceden yazılan kurala göre en fazla bir ölçüm bildirisi.

## Sonradan görülenler (ölçüte dahil değil, doğrulanmadı)

- Geniş bant jammer'ı algılama tarafı haberleşme tarafından daha iyi görüyor; pilot hedefli saldırıyı yalnız haberleşme
  tarafı görüyor; sahte hedefi kimse görmüyor (kurgu gereği beklenen).
- Pilot hedefli saldırı eğitimde yokken, iki tarafı birlikte kullanan denetimli model (Random Forest) yalnız %6-9
  yakalıyor (3 tohum). Aynı model yalnız haberleşme tarafıyla %93-95, yalnız-normal Mahalanobis iki tarafla %100.
  Olası neden: eğitimdeki jammer'ların hepsi algılama tarafını da vurduğu için model oraya bakmayı öğrendi. Bu,
  saldırı kümesinin kurgusuna bağlı; başka kurgularla sınanmadı.
- Yalnız haberleşme tarafı kullanılabiliyorsa, geniş/kısmi bantta klasik banka %46-49, denetimli model %83-87.

## İkinci sınama: bulguyu çürütme denemesi

Ölçütler: [OLCUTLER_2.md](OLCUTLER_2.md) (deneyden önce yazıldı). Kod: `deney2.py`. 3 tohum; ortalama yanlış alarm %5,1.

| Ölçüt | Sonuç |
|---|---|
| S1: etki iki yönde de var mı? | **Hayır.** Yalnız haberleşmeyi vuran saldırılar gizleniyor, yalnız algılamayı vuranlar T1'de hiç gizlenmiyor |
| S2: en az iki model türünde iki yönde de var mı? | **Hayır** (0/3) |
| S3: basit çare kaybı kapatıyor mu? | **Evet:** etkili 8 durumun 8'inde hem VEYA hem yalnız-normal Mahalanobis |
| S4: eğitime tek taraflı örnek eklenince etki bitiyor mu? | Çoğunlukla hayır (8 durumun 2'sinde fark < 10 puan) |

**Karar:** önceden yazılan S1 kuralına göre bulgu bırakıldı; S3'e göre de yöntem katkısı yok.

Gözlem olarak kalan: iki tarafı birlikte kullanan denetimli model, yalnız haberleşmeyi vuran görülmemiş saldırıları
kaçırabiliyor (T1: Random Forest %8, lojistik %2-33, sinir ağı %5-62; pilot hedeflide sinir ağı istisna, %98). Olası
neden: eğitimdeki iki taraflı jammer'lar algılama tarafında daha belirgin, model oraya yaslanıyor. Taraf başına ayrı
model kurmak bunu gideriyor.
