# Kapı testi: bu projeden güçlü bir 6G makalesi çıkar mı? (28 Kasım 2026)

## Hüküm

| Soru | Yanıt |
|---|---|
| Elde hazır, güçlü bir 6G makalesi var mı? | **Hayır** |
| Gerçek veride yayımlanabilir bir bulgu var mı? | **Evet**, konferans düzeyinde; 6G bağı yalnız karasal olmayan ağlar (LEO uydu) üzerinden |
| Güçlüye dönüşebilir mi? | Yalnız aşağıdaki ikileme bir çözüm bulunursa; bulunacağı **belli değil** |

## Test 1: 6G ISAC, iki gözün birleştirilmesi (benzetim)

Küçültülmüş öğretici model; normal gürültü seviyesi sahneden sahneye ±3 dB. Skor: Mahalanobis; hedef yanlış alarm %5; görünür saldırılarda (sahte hedef ve hız aldatma hariç) ortalama yakalama.

| Yöntem | Yakalama |
|---|---:|
| Yalnız haberleşme | %93 |
| VEYA kuralı | %91 |
| Fisher skor birleştirme | %88 |
| Ortak model | %85 |
| Yalnız algılama | %22 |

- Birleştirme, tek başına haberleşme gözünü geçemedi. Sahte hedef ve hız aldatma yaklaşık %10 (yanlış alarm düzeyine yakın).
- Sınır: oyuncak model, jammer iki alıcıya da ulaşıyor, algılama öznitelikleri basit. Daha iyi bir algılama dedektörü sonucu değiştirebilir; değiştireceğine dair bir işaret görülmedi.
- Betikler: `scripts/makale_kapi/isac_ozellik_uret.js`, `isac_fuzyon_deney.py`.

## Test 2: gerçek veri (Iridium I/Q, Huso vd., MIT)

4 ortam; parça = 200 örnek; dedektörler: enerji, Isolation Forest, küçük otoenkoder; hedef yanlış alarm %5. |I| veya |Q| ≥ 0,5 olan bozuk örnekler atıldı (%2,2).

| Bulgu | Sayı |
|---|---|
| Eşik başka ortama taşınınca yanlış alarm | 12 çiftin 7'sinde hedefin 2 katından fazla; en kötü %62 (Isolation Forest), %80 (enerji) |
| Aynı ortamda, zaman olarak sonraki kayıtta | ortalama %14–16; en kötü %49 |
| Yeni ortamda bir kez yeniden kalibre (200 parça) | ortalama %15–21; en kötü çift %59–68 |
| Aynı işlem, kalibrasyon ve test karışık bölünürse | %5,0 (sorun görünmez oluyor) |
| Uyarlanır conformal / kayan pencere | %5,0–5,9 (yanlış alarm düzeliyor) |

**İkilem.** Temiz akışa 1000 parçalık, gücü bilinen yapay Gauss jammer eklendi (+20 dB, enerji skoru):

| Eşik | Yakalama | Temiz yanlış alarm |
|---|---:|---:|
| İdeal (uygulanamaz üst sınır) | %55 | %5 |
| Bir kez kalibre | %86 | %20 |
| Kayan pencere | %8 | %6 |
| Uyarlanır conformal | %5 | %5 |
| Hız sınırlı (basit deneme) | %63 | %11 |

Yanlış alarmı düzelten uyarlanır eşik, uzun süren jammer'ı "normal" sayıyor. Alarm veren parçaları pencereden dışlamak ise yanlış alarmı %71–79'a çıkarıyor.

### Sınırlar

- Huso vd.'nin işlem hattı birebir kurulmadı (SNR dengeleme ve geçerlilik süzgeci yok). Gerçek jamming'de parça başına AUC 0,58–0,71; onların bildirdiğinden zayıf.
- Otoenkoder pratikte enerji dedektörü gibi davrandı (sonuçları neredeyse aynı).
- Güçlü jammer deneyi yapay gürültü eklemesidir.
- 4 ortam, tek veri seti. Yapay jammer deneyinde ortamlar arası fark büyük (+10 dB'de ideal eşik %4 ile %100 arası).
- İkilemin kendisi yeni değil ("boiling frog" zehirlemesi: Rubinstein vd.; kayma ile saldırının karışması). Jamming/LEO için gerçek veride ölçümü bu aramalarda bulunamadı.

Betikler: `scripts/makale_kapi/iridium_deney.py`, `iridium_uyarlanir.py`, `iridium_kontrollu.py`. Veri `data/harici/iridium/` altında, depoya girmez.

## Test 3: yalnız gürültü tabanını izlemek yetiyor mu? (ön kontrol)

Veri: `.txt` dosyalarının yaklaşık 40 MB'lık örneklemi (16.477 mesaj; saldırısız dosyalardan 4'er parça, saldırılılardan yalnız baş kısım; özet doğrulaması yok). Gösterge: alıcının her mesaj için raporladığı gürültü tabanı (dBFS/Hz).

| Bulgu | Sayı |
|---|---|
| Saldırısız oturumlar arasında ortanca taban farkı | HM-sabit 20 dB, LM-sabit 15 dB |
| Taban eşiği başka ortama taşınırsa yanlış alarm (hedef %5) | ortalama %18, en kötü %77–81 (k=1, 10) |
| Aynı ortamda zaman sırasıyla (k=1) | %14–57 |
| Aynı veri karışık bölünürse (k=1) | %2–6 |
| Tabanı 3 dB'den fazla yükselen saldırılı kayıt oranı | %55 |
| Mesaj başına yakalama (AWGN) / yanlış alarm | %50 / %30 (AUC 0,60) |
| Uzun süren jamming: sabit / kayan / uyarlanır eşik yakalaması | %100 / %8 / %4 (yalnız HM-sabit; jammer örnekleri %95 üstünden seçildi) |

**Sonuç:** basit çözüm sorunu ortadan kaldırmıyor; kayma ve yutulma bu göstergede de görülüyor.

**Açık risk:** oturumlar arası taban farkı alıcı kazanç ayarından kaynaklanıyor olabilir. Makalede kazancın sabit tutulduğu yazmıyor; yazarlara sorulmalı. Öyleyse "ortam kayması" bulgusunun bir kısmı düzenek yapaylığıdır.

Betikler: `scripts/makale_kapi/indir_ust_veri.py`, `ust_veri_analiz.py`.

## Sıradaki adım için süre kutusu (öneri)

2 hafta. Başarı ölçütü: gerçek veride temiz yanlış alarm ≤ %7 iken, uzun süren güçlü jammer'ı ideal eşiğin en az dörtte üçü kadar yakalayan bir yöntem. Denenebilecek fikirler (hiçbiri sınanmadı): jammer'ın etkileyemediği bir referanstan kayma tahmini (uydu geçiş geometrisi), yavaş kayma için model + ani değişim için sıralı test, güç ölçeğinden bağımsız skor.

Tutmazsa: bulguları bildiri olarak yaz ya da konuyu bırak.
