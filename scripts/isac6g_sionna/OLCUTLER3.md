# Doğrulama deneyi: sıkı yanlış alarm noktasında ağ üstünlüğü (yeni veri üretilmeden önce yazıldı, 3 Aralık 2026)

**Amaç.** İkinci Sionna deneyinde, önceden belirlenen noktada (0,1 yanlış tespit/harita) ağ üstün değildi; ama 16 antende
0,01'de bazı koşullarda 15-21 puan öndeydi. Bu, sonuçlar görüldükten sonra fark edildi. Burada yeni sahnelerde sınanır.

**Ne yeni.** Araba yerleşimleri, hedefler, karıştırıcı konumları, gürültü ve karıştırma dalga biçimleri yeniden çekilir
(bant başına 1000 eşik sahnesi + 1000 test sahnesi). Sokak sahnesi aynıdır: bu, başka ortama genelleme sınaması değildir.

**Ne sabit.** Kayıtlı ağlar (yeniden eğitim yok; tohum 1, 2, 3), 16 anten, 28 ve 7,8 GHz, aynı gürültü gücü. Her koşul için
dedektör sürümü eski veriden seçilmiştir ve değiştirilmez:

| Koşul | 28 GHz klasik / ağ | 7,8 GHz klasik / ağ |
|---|---|---|
| Saldırısız | komsu_satir_sutun / ag_genel | komsu_satir_sutun / ag_genel |
| Geniş bant | komsu_genel / ag_genel | komsu_genel / ag_genel |
| Kısmi bant | komsu_genel / ag_genel | komsu_genel / ag_genel |
| Ton | komsu_satir_sutun / ag_genel | komsu_genel / ag_genel |
| Darbeli, menzil ve Doppler şeridi | komsu_satir_sutun / ag_satir_sutun | komsu_satir_sutun / ag_satir_sutun |

**Büyüklük.** D = ağın yakalaması (3 ağ tohumunun ortalaması) - klasiğin yakalaması, puan. Güven aralığı: test sahneleri
üzerinden yeniden örnekleme (bootstrap, %95).

| No | Ölçüt | Karar |
|---|---|---|
| D1 (ana) | Eşit yanlış tespit 0,01/harita (eski ölçü). Dört koşuldan (saldırısız, geniş, kısmi, ton) en az 3'ünde D >= 5 ve güven aralığının alt sınırı > 0 | Bant başına geçer/kalır. İki bant geçerse "doğrulandı", biri geçerse "kısmen", hiçbiri geçmezse "doğrulanmadı" |
| D2 | Aynısı 0,03/harita'da | Aynı kural |
| D3 (uygulanabilirlik) | Eşik yalnız yeni saldırısız eşik sahnelerinden 0,01'e göre seçilir; test koşulunda etiket kullanılmaz. Dört koşulun en az 3'ünde D >= 5, alt sınır > 0 ve ağın ölçülen yanlış tespiti <= 0,02 | Bant başına geçer/kalır |

**Yalnız betimleyici:** darbeli, menzil şeridi, Doppler şeridi; 0,1 noktası; eski veriden seçilmeyen sürümler (yeni veride en
iyi klasik).

**Karar sonrası.** D1 tutmazsa makaledeki sıkı nokta iddiası geri çekilir ya da "yinelenmedi" diye yazılır. D3 tutmazsa üstünlük
yalnız tanılama ölçüsünde var diye yazılır.

**Önceden beklentim.** D1 ve D2 iki bantta da geçer. D3 belirsizdir: karıştırma altında saldırısız veriden seçilen eşik yanlış
tespiti 0,01'de tutmayabilir. Darbeli ve Doppler şeridinde ağ yine geride kalır.
