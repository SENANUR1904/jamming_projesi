# Yeni ortam sınaması: kampüs sahnesi (kampüs verisi üretilmeden ve dedektör çalıştırılmadan önce yazıldı, 4 Aralık 2026)

**Amaç.** Cadde sahnesinde doğrulanan sonuç (SONUC3.md: 16 antende 0,01 yanlış tespit/harita noktasında ağ dört koşulda
öndeydi) hiç görülmemiş bir ortamda korunuyor mu? Ağlar **yeniden eğitilmez**.

**Bu yazılırken görülenler.** Kampüs sahnesinde 100 sahnelik fizik denemesi: sahne başına yaklaşık 10.000 yol (cadde
20.800); hedef yankı gücünün ortancası caddeyle benzer, çok zayıf hedef oranı daha yüksek. Hiçbir dedektör çalıştırılmadı.

**Ortam.** Kullanıcının kampüs modeli; iki bina arasındaki hafif eğri ve eğimli yol; bütün durağan yüzeyler beton; 8 araç
(cadde sahnesindeki ağlar), 0-3 hedef, aynı hız aralığı ve antenler. Kurulum: docs/taslak/dergi/kampus_sahne.py.

**Sabit.** 28 GHz (tek bant), 16 anten, kayıtlı ağlar (tohum 1, 2, 3), cadde deneyiyle aynı gürültü gücü, aynı karıştırma
biçimleri ve güçleri. Ağ sürümü koşula göre SONUC3'teki gibidir: saldırısız, geniş, kısmi, ton -> `ag_genel`; darbeli,
menzil ve Doppler şeridi -> `ag_satir_sutun`. 1000 yeni eşik + 1000 yeni test sahnesi.

**Büyüklük.** D = ağın yakalaması (3 tohum ortalaması) - **kampüs test verisinde en iyi çıkan klasik dedektörün**
yakalaması, puan (klasik taraf yeni veride seçilir; bu klasiğin lehinedir). %95 yeniden örnekleme aralığı.

| No | Ölçüt | Geçme koşulu |
|---|---|---|
| K1 (ana) | Eşit yanlış tespit 0,01/harita | Dört koşuldan (saldırısız, geniş, kısmi, ton) en az 3'ünde D >= 5 ve alt sınır > 0 |
| K2 | Eşit yanlış tespit 0,03/harita | Aynı |
| K3 (uygulanabilirlik) | Eşik yalnız kampüsün saldırısız eşik sahnelerinden (0,01) | En az 3 koşulda D >= 5, alt sınır > 0, ağın ölçülen yanlış tespiti <= 0,02. Klasik: yanlış tespiti <= 0,02 olanların en iyisi (hiçbiri yoksa caddede seçilmiş sürüm) |

**Karar.** K1 geçerse "üstünlük yeni ortamda korundu". K1 kalır ama en az 3 koşulda D > 0 ve alt sınır > 0 ise
"zayıfladı". Aksi hâlde "korunmadı". Sonuç hangisiyse makaleye o yazılır.

**Yalnız betimleyici.** Darbeli, menzil ve Doppler şeridi; 0,1 noktası; **cadde eşiklerinin kampüste hiç ayarlanmadan**
kullanılması (ölçülen yanlış tespit ve yakalama); mutlak yakalama oranlarının caddeyle karşılaştırılması.

**Önceden beklentim.** Belirsiz. Üstünlüğün caddedekinden küçük çıkmasını beklerim (ağ yalnız cadde yankılarıyla
eğitildi). K1'in geçme olasılığını yarıdan biraz yüksek, K3'ünkini yarıdan düşük görüyorum. Cadde eşiklerinin kampüste
yanlış tespiti tutmayabileceğini beklerim.

**Sınır.** Tek yeni ortam, tek bant, aynı benzetim aracı. Geçse bile "her ortama genellenir" denemez.
