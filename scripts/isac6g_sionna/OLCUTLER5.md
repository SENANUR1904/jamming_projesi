# Yerinde eğitim sınaması: kampüste eğitilen ağ (yeni veri üretilmeden önce yazıldı, 4 Aralık 2026)

**Amaç.** SONUC4: cadde sahnesinde eğitilen ağ kampüste üstünlüğünü yitirdi. Baz istasyonu sabit olduğundan kendi
çevresinde eğitilebilir. Soru: ağ kampüste eğitilirse üstünlük geri geliyor mu?

**Bu yazılırken görülenler.** SONUC4'ün tamamı (cadde ağlarının ve klasik dedektörlerin eski kampüs test verisindeki
sonuçları). Kampüste eğitilmiş hiçbir ağ yok.

**Sabit.** SONUC4 ile aynı sahne, bant (28 GHz), 16 anten, gürültü gücü, karıştırma biçimleri; cadde eğitimiyle aynı
ağ yapısı, eğitim miktarı (3000 sahne, her biri 2 gürültü çekimi, yalnız karıştırmasız), tur sayısı ve tohumlar (1, 2, 3).
Eğitim, eşik ve test sahneleri birbirinden ayrı ve **yeni** çekimlerdir (test: 1000 sahne). Ağ sürümü koşula göre:
saldırısız, geniş, kısmi, ton -> `ag_genel`; darbeli, menzil, Doppler şeridi -> `ag_satir_sutun`. Hiçbir ayar değiştirilmez.

**Büyüklük.** D = kampüs ağının yakalaması (3 tohum ortalaması) - yeni test verisinde en iyi klasik dedektörün
yakalaması, puan; %95 yeniden örnekleme aralığı.

| No | Ölçüt | Geçme koşulu (dört koşul: saldırısız, geniş, kısmi, ton) |
|---|---|---|
| Y1 (ana) | Eşit yanlış tespit 0,01/harita | En az 3 koşulda D >= 5 ve alt sınır > 0 |
| Y2 | Eşit yanlış tespit 0,03/harita | Aynı |
| Y3 | Eşik yalnız yeni saldırısız eşik sahnelerinden (0,01) | En az 3 koşulda D >= 5, alt sınır > 0, ağın yanlış tespiti <= 0,02 |
| Y4 (yerinde eğitimin etkisi) | Kampüs ağı - cadde ağı, aynı test verisi, eşit yanlış tespit 0,01 | En az 3 koşulda fark > 0 ve alt sınır > 0 |

**Karar** (sırayla ilk tutan):
1. Y1 geçerse: "yerinde eğitimle üstünlük geri geliyor".
2. En az 3 koşulda D > 0 ve alt sınır > 0 ise: "yerinde eğitimle küçük bir üstünlük (5 puandan az) var".
3. Y4 geçerse: "yerinde eğitim ağı iyileştiriyor ama klasiği geçirmiyor".
4. Aksi hâlde: "yerinde eğitim sorunu çözmüyor".

**Yalnız betimleyici.** Darbeli, menzil ve Doppler şeridi; 0,1 noktası; mutlak yakalama oranları.

**Önceden beklentim.** Y4'ün geçmesini beklerim. Y1'in geçme olasılığını yarıdan düşük görüyorum: kampüste klasik
dedektör (iki kat örneklemeli) caddedekinden güçlü çıktı.

**Sınır.** Geçse bile söylenebilecek olan "bu kampüs sahnesinde, yerinde eğitimle" ile sınırlıdır.
