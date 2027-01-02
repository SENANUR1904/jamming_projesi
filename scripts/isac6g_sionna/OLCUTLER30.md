# Deney 30 — Hakem maddeleri için küçük analizler: JSR tablosu, yanlış alarm eğrisi, katman içi eşit yanlış tespit

**Durum: ÖLÇÜTLER YAZILDI, ANALİZLER HENÜZ ÇALIŞTIRILMADI.** Bu dosya sonuçlar görülmeden yazıldı ve GitHub'a gönderilecek (sunucu zamanı üçüncü taraf damgasıdır). Sonradan yapılan her değişiklik "SONRADAN" başlığı altında, tarihiyle eklenir.
**Tür:** betimleyici / keşifsel yeniden çözümleme. Yeni dedektör, ağ ya da yeniden eğitim yok; hiçbir şey ayarlanmaz. Parça A (JSR) mevcut sahne ve kanal dosyalarından ölçer; B ve C mevcut skorları kullanır (veri3 ve veri24 daha önce görüldü). **Yeni bir üstünlük iddiası sınanmaz.**

## 1. Hakem cümleleri

- **Hakem 2:** *"…jammer power relative to target echoes (JSR) is not given for structured jamming; please define all symbols and power ratios."*
- **Hakem 1 ve 3:** *"Adaptive detectors were tuned at 0.03 false detections per map but compared at 0.01."* (ayarlı dedektörlerin 0,03'te ayarlanıp 0,01'de karşılaştırılması; adalet itirazı). Deney 22'de 0,01'de yeniden ayarlandı (SONUC22); bu deney, farkın **yanlış alarm noktasına göre** nasıl değiştiğini bir eğri olarak sunar.
- **Mekanizma / hayalet:** deney 28'deki hakem cümleleri (OLCUTLER28 §1); parça G 0,01'de ve tüm sahnelerde eşikle yapılmıştı, burada eşik katman içinde.

## 2. Açık beyanlar (sonuç görülmeden önce)

1. **Parça B yeni iddia üretmez:** deney 22/24'te 0,01 noktasında raporlanan D'nin başka yanlış alarm noktalarındaki değerlerini verir. 0,003 noktası 1000 sahnede yaklaşık 3 olaya dayanır (çok gürültülü; ayrıca işaretlenir).
2. **Parça C, deney 28 parça G'nin bir varyantıdır** (G: eşikler tüm sahnelerde 0,01'de, sonuç "reddedildi"). G′'de eşikler katman içinde ve 0,03 / 0,1'de alınır. Varyant, G'nin sonucu görüldükten sonra seçildi; bu yüzden **ikincil ve keşifsel**, G'nin birincil kararını **değiştirmez**. Katman içi 0,03'te olay sayısı düşüktür (katman başına yaklaşık 10–20); sonucun "belirsiz" çıkması beklenir.
3. **Parça A'da "JSR" ölçüsü tanımı bu dosyada yapılır** (aşağıda); hakemin "JSR" ile kastettiği başka olabilir (ör. anten girişinde, darbe sıkıştırma öncesi). Bu ölçü, menzil-Doppler haritasında, 16 antenin toplam gücü üzerindedir.
4. Yazım işleri (sembol tanımları, terim sözlüğü, Kelly/ACE açıklaması, yapay zekâ destekli kod doğrulama) bu dosyanın dışındadır; ölçüt gerektirmeyen belgelerdir.
5. **Denetim çalıştırması:** ölçüt yazılmadan önce yalnız "deney 24 E1 ile 0,01 noktasının birebir aynı çıkması" denetimi B=2 ile gerçek veride bir kez çalıştırıldı (tablo okunmadı; yalnız 8 hücrede fark = 0,0 görüldü). JSR betiği yalnız eski veride (1 parça) hata arama amaçlı çalıştırıldı, sayı kullanılmadı.

## 3. Parçalar

### Parça A — JSR tablosu (betimleyici; karar vermez) — `jsr30.py` (özet `af77e53f2efe25ed`)
- Veri: veri24 test sahneleri, her karıştırıcı ailesi için ilk 6 parça (300 sahne); deney 24 ile **aynı** sahne ve gürültü çekimi. Aileler: genis_bant, kismi_bant, ton, darbeli, menzil_seridi, doppler_seridi. Hedefsiz sahneler atlanır.
- `sahne_rd` (deney2.py) karıştırıcı bileşeni ayrı izlenecek biçimde aynen yeniden yazılır; toplam harita `deney2.sahne_rd` ile her parçanın ilk sahnesinde karşılaştırılır (fark > 1e-9 ise durur).
- Ölçüler (menzil-Doppler hücresi başına, 16 antenin toplam gücü): `JSR_ort` = karıştırıcının harita ortalama gücü / hedef tepe gücü; `JSR_tepe` = haritadaki en büyük karıştırıcı hücre gücü / hedef tepe gücü; `JNR_ort` ve `SNR_hedef` nominal gürültü gücü σ² ve anten sayısına (A σ²) göre. Hedef tepe gücü: hedef çevresinde 3×3 hücrenin en büyüğü (gürültüsüz yankı), sahnedeki hedeflerin ortancası. Ortanca ve %10–%90, ve "JSR ≥ 0 dB" oranı.
- Kod sabitleri (tabloya not): genis/kısmi/ton/darbeli karıştırıcı gücü gürültüye göre U(0, 15) dB; menzil ve Doppler şeridi U(−15, 0) dB; sahne başına gürültü σ² × 10^(U(−3, 3) dB / 10).
- Beklentiler: (i) menzil ve Doppler şeridi için JSR_tepe ortancası genis_bant'tan ≥ 10 dB yüksek (enerji birkaç hücrede/çizgide yoğun): %75; (ii) genis_bant için JSR_tepe ortancası < 0 dB: %60; (iii) kısmi bant için JSR_ort ortancası genis_bant'tan yüksek değil: %70.

### Parça B — yanlış alarm eğrisi — `karar30.py` (özet `6f6a164fe90c8dd6`)
- Veri: veri24 (deney 24) ve veri3 (deney 22) test sahneleri; dört ana koşul (test, genis_bant, kismi_bant, ton); havuzlar h10 ve h6.
- Yöntem: **deney 24 E1 ile aynı** (eşik test etiketli "oracle", referans her noktada nokta tahminiyle seçilir, test sahneleri yeniden örneklenir, B = 1000, %95 aralık), D = ağ (8 tohum ortalaması) − en iyi havuz dedektörü; FA ∈ {0,003; 0,01; 0,03; 0,1} harita başına. FA = 0,01'de D, deney 24 E1 ile **birebir** aynı olmalı (kodda denetlenir, fark > 1e-8 ise durur).
- **B1 ("ayarlı dedektörlerin ayarlandığı noktada üstünlük yok"):** h10, FA = 0,03, iki veri kümesinde, dört ana koşulun **sekiz hücresinin hepsinde** D (nokta tahmini) < 5 puan ⇔ **"0,03'te üstünlük (D ≥ 5) yok"**; aksi halde "en az bir hücrede D ≥ 5".
- **B2 ("üstünlük eşik gevşedikçe azalıyor"):** h10, ana 4 koşul ortalaması D(0,01) − D(0,1) ≥ 3 puan, **iki veri kümesinde de** ⇔ EVET; aksi halde HAYIR.
- Betimleyici: tüm hücreler (h6 dahil), 0,003 noktası (≈ 3 olay, gürültülü), referans dedektör adları.
- Beklentiler: B1 sağlanır (yani 0,03'te üstünlük yok): %85; B2 EVET: %75; D(0,003) ≥ D(0,01) ana 4 koşul ortalamasında iki veri kümesinde: %55.

### Parça C — katman içi eşit yanlış tespit (G′; ikincil, keşifsel) — `karar30.py`
- Veri: deney 28'in sahne özellikleri (`cikti/d28/ozellik_d24.npz`, `ozellik_d22.npz`): "hayalet var" ⇔ hedef dışı ≥ 0 dB gürültüsüz yankı olan en az bir hücre. Katmanlar: var / yok; dört ana koşul; h10 ve h6; FA ∈ {0,03; 0,1} **katman içi** (eşik her katmanın kendi sahnelerinde).
- D_var ve D_yok: her katmanda ağ − o katmanın en iyi havuz dedektörü (referans nokta tahminiyle katman içinde seçilir, bootstrap'ta sabit). Fark = D_var − D_yok; tüm sahneler yeniden örneklenir (B = 1000).
- **Birincil G′ kararı (test, h10, FA = 0,03, iki veri kümesi):** **"açıklıyor"** ⇔ iki veri kümesinde de fark ≥ 5 **ve** %95 alt sınırı > 0; **"reddedildi"** ⇔ iki veri kümesinde de %95 üst sınırı < 5; aksi halde **"belirsiz"**. FA = 0,1, h6 ve diğer koşullar betimleyicidir.
- **Birleşik yorum kuralı:** G′ "belirsiz" ise deney 28'in birleşik kararı ("karışık") değişmez; G′ "açıklıyor" ise makalede G′ yalnız ikincil bir bulgu olarak, G ile yan yana ve katman içi olay sayılarıyla yazılır.
- Beklentiler: belirsiz %55, reddedildi %30, açıklıyor %15.

## 4. Denetimler ve yorum sınırları

- B ve C, deney 24 ile aynı skor dosyalarını okur (`cikti/d24/skor_*.pkl`, `cikti/d22/skor_*.pkl`); eşiklerde her sahneden en çok 32 yanlış tepe kullanılır (deney 24'te 400; fark FA = 0,01'de denetimle ölçüldü: 0,0).
- Eşikler oracle'dır (test etiketli); sabit eşik tablosu (deney 25/27) bu deneyde yoktur.
- Hiçbir sonuç "üstünlük doğrulandı" diye okunmaz; bu deney yalnız D'nin yanlış alarm noktasına ve hayalet katmanına nasıl bağlı olduğunu betimler.

## 5. Çıktılar

`cikti/d30/jsr30.md/json`, `cikti/d30/karar30.md/json`. Sonuç: `SONUC30.md`; satır `DENEY_OZET_TABLOSU.md`'ye (betimleyici/keşifsel olarak).

## SONRADAN (2 Ocak 2027, 13:5x): JSR betiğinde tanım düzeltmesi (koşu başladıktan sonra, sonuç okunmadan)
- **Ne oldu:** `jsr30.py` push edildikten (fdf01bc, özet `af77e53f2efe25ed`) hemen sonra çalıştırılınca log10'da sıfıra bölme uyarısı verdi; ilk aile (genis_bant) yarım iken süreç **durduruldu**, hiçbir çıktı dosyası yazılmadı, hiçbir JSR değeri okunmadı.
- **Neden:** ölçütte öngörülmeyen uç durum: bazı sahnelerde (genis_bant için 300 sahnede 6, yaklaşık %2) sahnedeki **tüm hedeflerin gürültüsüz yankı gücü sıfır** (görünmez hedef; tepe gücü 0). Karıştırıcı gücü hiçbir kontrol edilen sahnede 0 çıkmadı.
- **Düzeltme (tanım):** hedef tepe gücü = sahnedeki **gücü > 0** hedeflerin ortancası; hiç güçlü hedefi olmayan (ya da karıştırıcı gücü 0 olan) sahne atlanır ve tabloda "n (atlanan)" olarak sayılır. Başka hiçbir şey değişmedi. Yeni özet: `ddd2f073c83b75e6`.
- **Parça B ve C** bu düzeltmeden etkilenmez (ayrı betik `karar30.py`, özet `6f6a164fe90c8dd6`, değişmedi). Bu betik, düzeltme yapılırken paralel olarak bitti; düzeltmenin push'undan ÖNCE sonuçları okundu (B ve C ön kayıtlı kurallarına göre; JSR ile ilgisiz).
