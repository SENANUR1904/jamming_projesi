# Ön kayıt zaman damgası kanıtı (H3-2) ve ölçüt geçmişi

Tarih: 1 Ocak 2027. Hakem maddesi: H3-2 ("Please provide time-stamped evidence that the criteria were set in advance."), H2-3. Üretim: `kanit24.py` (ham tablo: `cikti/d24/on_kayit_kanit.csv/.md`). Bu dosya yalnız **ölçülen zamanları** ve **kanıtın sınırlarını** yazar; makale metni hocaya aittir.

## 1. Kanıt kaynakları ve ne kadar ikna edici oldukları (dürüst değerlendirme)

| Kaynak | Ne gösteriyor | Sınırı |
|---|---|---|
| **Git geçmişi** | Her ölçüt dosyasının (OLCUTLERn.md) hangi commit'te ilk göründüğü | **Tek başına sıra kanıtlamıyor.** Deney 4-18'in ölçüt, kod, sonuç ve veri özeti **tek commit'te** (`6885736`, 10 Aralık 2026 11:52). Commit tarihleri istemcinin beyanıdır. |
| **Dosya sistemi zamanı (mtime)** | Ölçüt dosyasının son değişiklik zamanı ve her deney klasöründeki ilk çıktı dosyasının zamanı | Değiştirilebilir; yalnız tutarlılık kanıtıdır. Proje temizliğinde (11 Aralık) bazı eski çıktı dosyaları silindi (deney 12, 18, 19 önbellekleri gibi); silinen dosyaların zamanları bu tabloda yok, yani "ilk çıktı" gerçek ilk çıktıdan **geç** görünebilir (kanıtı zayıflatır). |
| **Yapay zekâ asistanı oturum kayıtları (.jsonl)** | Ölçüt dosyasını yazan araç çağrısının (Write/Edit/Bash) saniyeli zaman damgası; deneyi başlatan komutun zamanı | Yerel dosyalardır; bağımsız üçüncü taraf tarafından doğrulanmış değildir; içinde kişisel bilgi vardır (ham kayıt paylaşılmaz, yalnız çıkarılan zamanlar). Deney 10-13 ve 15-17 alt ajanlarla yürütüldü; bu ajanların kayıtları da taranmıştır. |

**Sonuç:** Elimizde "ölçütler önceden yazıldı"yı üçüncü taraf kanıtıyla **kanıtlayan bir şey yok**. Var olan, **birbirini destekleyen üç yerel kayıt** (mtime + oturum kaydı + dosya içi etiketler), ve bunlar **dakika düzeyinde tutarlı**. Makalede "zaman damgalı kanıt" yerine şu cümleyi kurmak dürüst olur: "Ölçütler, ilgili veri üretilmeden/dedektörler çalıştırılmadan önce depoya ait ölçüt dosyalarına yazılmıştır; dosya değişiklik zamanları ve geliştirme oturumu kayıtları sırayı desteklemektedir; ancak deneylerin çoğunda commit geçmişi toplu olduğundan sıra bağımsız olarak doğrulanamaz." Bu tablo ve `kanit24.py` ek dosya olarak hakeme verilebilir.

**Bundan sonrası için:** ölçüt dosyası yazıldıktan hemen sonra, **deney çalıştırılmadan önce ayrı bir commit ve push** yapılırsa GitHub'ın sunucu zamanı üçüncü taraf kanıtı olur (deney 22 ve 23 için bu şimdi yapılabilir: ölçüt dosyaları `OLCUTLER22.md`, `OLCUTLER23.md` commit edilmedi; **commit/push yalnız sen istersen yapılır**).

## 2. Her deney için sıra (yerel saat, UTC+3, Aralık 2026 / Ocak 2027)

Sütunlar: ölçüt dosyasının **ilk yazımı** (oturum kaydı), **son düzenleme**, ilk **dedektör/ağ çıktısı** (veri üretimi ayrı), git'te ilk commit. "Sıra" = ölçütün son düzenlemesi ilk dedektör/ağ sonucundan önce mi.

| Deney | Konu | Ölçüt ilk yazım | Ölçüt son düzenleme | Veri üretimi başlangıcı | İlk dedektör/ağ çıktısı | Git ilk commit | Sıra |
|---|---|---|---|---|---|---|---|
| 1 | Sionna ilk sınama | 1 Ara 22:15 (tam yeniden yazım)* | 1 Ara 22:25 | 1 Ara ~23:00 (uret) | 2 Ara 00:30 | a4b7e4e (2 Ara 02:10) | doğrulandı* |
| 2 | Anten sayısı, bant | 2 Ara 22:08 | 22:08 | 2 Ara 23:52 | 3 Ara 00:23 | 73de68b (3 Ara 23:36) | doğrulandı |
| 3 | Doğrulama (0,01) | 3 Ara 20:18 | 20:18 | 3 Ara 20:27 | 3 Ara 21:48 | 73de68b | doğrulandı |
| 4 | Kampüs sahnesi | 4 Ara 00:41 | 00:41 | 4 Ara 00:42 | 4 Ara 01:52 (duman 01:05) | 6885736 (10 Ara 11:52) | doğrulandı |
| 5 | Kampüste eğitim | 4 Ara 11:53 | 11:53 | - | 4 Ara 13:07 | 6885736 | doğrulandı |
| 6 | Kampüs öbür yolları | 4 Ara 23:35 | 23:35 | - | 5 Ara 00:51 | 6885736 | doğrulandı |
| 7 | Tek baz istasyonu | 6 Ara 00:47 | 00:57 ("sonradan" notu: deney durdu, sonuç yok) | - | 6 Ara 15:02 | 6885736 | doğrulandı |
| 8 | Ek A-D | 6 Ara 22:40 | 22:40 | - | 6 Ara 23:29 | 6885736 | doğrulandı |
| 9 | Munich | 7 Ara 00:09 | 00:09 | 7 Ara 00:14 | 7 Ara 02:05 (koridor seçim dosyası 00:08) | 6885736 | doğrulandı; koridor seçimi (geometrik kural) 1 dk önce** |
| 10 | Hayalet yankı / hedef gücü | 8 Ara 14:20 | 14:26 | - | 8 Ara 15:36 | 6885736 | doğrulandı |
| 11 | Uyarlanabilir ayar (0,03) | 8 Ara 14:24 | 14:24 | - | 8 Ara 14:35 (eğitim sahnelerinde ayar) | 6885736 | doğrulandı |
| 12 | Karıştırmalı eğitim, satır-sütun girdi | 8 Ara 14:21 | 14:21 | - | 8 Ara 15:12 | 6885736 | doğrulandı |
| 13 | Mimari duyarlılığı | 8 Ara 14:26 | 14:26 | - | 8 Ara 15:19 | 6885736 | doğrulandı |
| 14 | Klasik CFAR ayarı | 8 Ara 21:47 | 21:47 | - | 8 Ara 21:48 | 6885736 | **dakika düzeyi** (0-1 dk)*** |
| 15 | CFAR 0,01 ayarı, maliyet | 9 Ara 00:12 | 00:12 | - | 9 Ara 00:15 | 6885736 | doğrulandı (3 dk) |
| 16 | Ortam genellemesi | 9 Ara 00:21 | **15:01** (sonradan bölüm, etiketli)**** | **9 Ara 00:19** | 9 Ara 00:37 (dedektör) | 6885736 | veri üretimi ölçütten ~2 dk önce başladı; dedektör sonuçları 16 dk sonra**** |
| 17 | Yeni bozucu türleri | 9 Ara 00:13 | 00:15 | - | 9 Ara 00:34 | 6885736 | doğrulandı |
| 18 | FMCW 77 GHz | 9 Ara 18:33 | 18:36 (etiket kuralı eki) | 18:34 (hazırlık) | 9 Ara 18:36 | 6885736 | **aynı dakika**; ek, ham sinyale bakılarak yazıldı (dosyada etiketli)***** |
| 19 | Karışık eğitim | 9 Ara 21:14 | 10 Ara 11:27 (yeniden yazım) | - | 10 Ara 12:15 | 6885736 | doğrulandı (48 dk) |
| 20 | Kalibrasyon, hiperparametre | 10 Ara 19:00 | 19:00 | - | 10 Ara 19:13 | f6d7b5a (11 Ara 13:10) | doğrulandı |
| 21 | Tampere taslağı | 11 Ara 13:50 | - | yok | çalıştırılmadı | (commit yok) | - |
| 22 | 0,01'de yeniden ayar | 1 Oca 01:33 | 01:33 (+ 04:51 etiketli yürütme notları) | 1 Oca 01:44 | 1 Oca 02:03 | (commit yok) | doğrulandı |
| 23 | GPU maliyeti | 1 Oca 10:39 | 10:39 (+ 10:43 etiketli not) | - | 1 Oca 10:42 | (commit yok) | doğrulandı (3 dk; ölçüm, karar ölçütü yok) |

\* Deney 1: aynı dosya adları (`OLCUTLER.md`, `SONUC.md`) 29-30 Kasım'da önceki küçük deneyler için de kullanıldı ve **üzerine yazıldı**; yalnız 1 Aralık 22:15 sürümü Sionna deneyinin ölçütüdür. Dosyanın kendisi, ölçütlerden önce bir **yapılabilirlik denemesi** yapıldığını ve bu denemede şerit jammer güçlerinin değiştirildiğini yazar ("ölçütler değişmedi"). Ölçütlerin yazımı ile veri üretimi arasında ~40 dk, ilk sonuca kadar ~2 saat var.

\*\* Koridor seçimi geometrik bir kuraldır (en yüksek bina oranlı koridor) ve ölçüt dosyasında "önceden yazılmış kural" olarak geçer; dedektör sonucu değildir.

\*\*\* Deney 14'te ölçüt yazımı ile ilk çıktı aynı dakikaya düşüyor. Bu çıktı eğitim sahnelerinde ayar aşamasıdır (değerlendirme çıktısı çok sonra); dakika çözünürlüğüyle sıra ayrılamıyor, yani bu deney için "önceden" iddiası **yalnız oturum kaydıyla ve dosya içi etikete dayanır.**

\*\*\*\* Deney 16: ilk sahne dosyaları (9 Ara 00:19) ölçüt dosyasının ilk yazımından (00:21) ~2 dk önce üretilmiş; dedektörler 00:37'de çalıştı. Ayrıca ölçüt dosyasına 15:01'de, **M1 (Munich) ve E1 (Etoile) sonuçları görüldükten sonra**, "Sapmalar ve ek kayıtlar" bölümü eklendi (dosyada "ön kayıt değil, açıkça sonradan alınmış kararlardır" diye işaretli): sahne sayısı 300+300'e düşürüldü (plan 1000+1000), A1'de gürültü modu, tek kelimelik yön düzeltmesi. Bu bölüm **ön kayıt sayılmamalı.**

\*\*\*\*\* Deney 18: etiket kuralı ve yaya ölçümü kararları dosyaya 18:36'da eklendi ("dedektörler çalıştırılmadan önce yazıldı; yalnız ham sinyale bakılarak"); bu karar ham veriye bakılarak verildi.

**Özet (çalıştırılan 22 deney: 1-20, 22, 23; deney 21 çalıştırılmadı):**
- **17 deneyde** (1-13, 17, 19, 20, 22) ölçüt dosyasının son düzenlemesi ilk dedektör/ağ çıktısından **en az 10 dakika**, çoğunda saatler önce.
- **4 deneyde** (14, 15, 18, 23) fark **dakika düzeyinde** (0-3 dk); sıra yalnız oturum kaydına ve dosya içi etikete dayanıyor, mtime ile ayrılamıyor (deney 23'te karar ölçütü yok, yalnız ölçüm).
- **1 deneyde** (16) veri üretimi ölçütten ~2 dk önce başlamış, dedektörler 16 dk sonra çalışmış; ayrıca sonuçlar görüldükten sonra etiketli bir bölüm eklenmiş.
- Deney 1'de ölçütlerden önce bir yapılabilirlik denemesi yapılmış (dosyada yazılı).
- **Hiçbir deneyde ölçüt dosyasının karar kuralı bölümünün sonuçlar görüldükten sonra değiştirildiğine dair kayıt bulamadım.** Sonradan yapılan değişiklikler "ek/sapma/yürütme notu" bölümleridir ve dosyalarda **sonradan yazıldığı açıkça etiketlidir** (deney 7, 16, 18, 22, 23; deney 10 ve 15'te ilk yazımdan dakikalar içinde yapılan tamamlama, içerik sonuç görülmeden).

## 3. Ölçütlerin kendisi zaman içinde değişti (H3-2'nin ikinci yarısı)

Hakem haklı: **karar ölçütü deney 1-2 ile deney 3 arasında değişti.**

| Aşama | Ölçüt | Nokta |
|---|---|---|
| Deney 1-2 (K1) | Ağ, **en az 2 jamming türünde**, eşit yanlış tespitte güçlendirilmiş klasikten >= 5 puan iyi ve normal eşikte yanlış tespit <= 2x klasik (en az 0,2) | eşit yanlış tespit **0,1/harita** |
| Deney 3 ve sonrası (D1, S) | Dört koşuldan (**saldırısız** dahil) **en az 3'ünde** D >= 5 ve %95 aralığın alt sınırı > 0 | eşit yanlış tespit **0,01/harita** (yanında 0,03 ve sabit eşik) |

**Neden değişti:** `OLCUTLER3.md`'nin ilk paragrafı: ikinci deneyde önceden belirlenen noktada (0,1) ağ üstün değildi; "ama 16 antende 0,01'de bazı koşullarda 15-21 puan öndeydi. **Bu, sonuçlar görüldükten sonra fark edildi.** Burada yeni sahnelerde sınanır." Yani 0,01 noktası **keşifsel bir gözlemdi**; deney 3 bunu **yeni veride, ölçüt önceden yazılarak** doğrulayıcı olarak sınadı. Ölçütün (3/4 koşul, saldırısız dahil) neden öncekinden farklı seçildiğine dair dosyada gerekçe yoktur; bu bir eksikliktir. **Dürüst okuma:** 0,01 noktası ve "3/4" kuralı, önceki sonuçlar görüldükten sonra seçilmiştir. Bunun ağ lehine seçim olduğu hakem tarafından belirtilmiştir (doğru olabilir: ilk ölçüt 0,1'de ağ için sağlanmamıştı).
Ölçüt "saldırısız dahil 3/4" kuralı deney 3'ten itibaren **değişmedi** (deney 3, 4, 5, 6, 7, 8, 9, 11, 13, 14, 15, 22); deney 12, 16, 17, 19, 20 kendi soruları için ayrı kurallar kullandı (tabloda).

**"Kısmen" etiketi:** deney 8, 11, 14, 15'in önceden yazılmış karar kuralı S >= 3 → "korunuyor", 1-2 → "kısmen", 0 → "ortadan kalkıyor" biçimindeydi. Yani "kısmen" kuralın içinde önceden tanımlı bir **kategori**; ama **ölçüt (S >= 3) sağlanmadı**. Hakemin okuması doğru: makalede "ölçüt sağlanmadı (S = 2/4)" yazılmalı, "kısmen korunuyor" başlık cümlesi olmamalı. Deney 22 bu yüzden "S4 = x/4, S7 = y/7" sayılarıyla raporlandı.

**Zayıf üç koşulun dışlanması:** ölçüt S, dört ana koşul (saldırısız, geniş, kısmi, ton) üzerinde tanımlıydı; darbeli, menzil şeridi, Doppler şeridi sonradan betimleyici koşul olarak raporlandı. Bu dışlama ilk tasarımdan beri var (OLCUTLER3'te "darbeli, menzil ve Doppler şeridi" ayrı satır, karar dışı), ama ağ aleyhine olan koşulların karar dışında kalması yine de ağ lehine bir tasarım tercihi. Deney 22'de 7 koşullu S7 sayısı verildi.

## 4. Ölçüt duyarlılığı: ölçüt değişmeseydi sonuç değişir miydi? (`duyarlilik24.py`, yeni deney yok)

Mevcut sonuçlara (deney 22 ve deney 11; 8 tohum, %95 yeniden örnekleme aralığı) farklı karar ölçütleri uygulandı. Hücre = ölçütü sağlayan koşul sayısı.
C0 = makaledeki S (ana 4 koşulda D >= 5, 0,01'de alt sınır > 0; >= 3 gerekir). C1 = **orijinal K1** (altı jamming türünden kaçında D >= 5, aralık koşulu yok; >= 2 gerekir). C2 = yalnız 3 jammed ana koşul (3/3 gerekir). C3 = 7 koşulun hepsi (D >= 5). C4 = ana 4'te D > 0 ve alt sınır > 0 (5 puan payı yok).

| Deney | Havuz | Nokta | C0 | C1 | C2 | C3 | C4 |
|---|---|---|---|---|---|---|---|
| 22 (0,01'de ayarlı) | h6 (yalnız klasik) | 0,01 | 4 | 3 | 3 | 4 | 4 |
| 22 | h6 | 0,03 | 4 | 3 | 3 | 4 | 4 |
| 22 | h6 | 0,1 | 0 | 0 | 0 | 0 | 4 |
| 22 | **h10 (ayarlı uyarlanabilir dahil)** | 0,01 | **0** | **0** | **0** | **0** | 1 |
| 22 | h10 | 0,03 | 0 | 0 | 0 | 0 | 2 |
| 22 | h10 | 0,1 | 0 | 0 | 0 | 0 | 1 |
| 11 (0,03'te ayarlı) | h10 | 0,01 | 2 | **3** | 2 | 2 | 3 |
| 11 | h10 | 0,03 / 0,1 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 4 / 4 |

(Sabit eşik satırları tabloya alınmadı: darbeli/menzil/Doppler koşullarında ağın yanlış tespiti hedefin 90-1400 katı olduğundan o satırdaki D sayıları yorumlanamaz; bkz. SONUC22.)

**Ne diyor (yalnız bu tablo):**
1. **Ölçüt seçimi sonucu çevirmiyor.** Yeniden ayarlı uyarlanabilir dedektörlere karşı (deney 22, h10) orijinal K1, 3/3 kuralı, 7 koşulun hepsi ve S'nin hepsi aynı cevabı veriyor: **sağlanmadı**. Tek gevşek ölçüt C4 (yalnız D > 0 ve alt sınır > 0) ve o da yalnızca 1 koşulu geçiriyor.
2. **S, orijinal K1'den daha katı** (aralık koşulu var). Deney 11'de (0,03'te ayarlı, h10) K1 sağlanır (3 tür) ama S sağlanmaz (2/4); yani ölçütün K1'den S'ye değişmesi bu havuzda ağ **aleyhine** çalışmıştır. Hakemin "ölçüt ağ lehine değişti" eleştirisi bu açıdan tam doğru değil; ancak 0,1'den 0,01'e geçiş (nokta değişikliği) ağ lehine seçilmiştir ve bunun (C1 ile h6'da) 0,1'de sağlanmadığı, 0,01 ve 0,03'te sağlandığı tablodan görülüyor.
3. **Yalnız klasik havuzda (h6)** 0,01 ve 0,03'te ağ her ölçütte önde (4/4), 0,1'de hiçbir ölçütte (D >= 5) önde değil; yani üstünlük **işlem noktasına bağımlı**, ölçüte değil.
4. **Zayıf üç koşulun karar dışı bırakılması ağ lehine bir tercihti:** yalnız klasik havuzda (h6, 0,01) ağ, ana 3 jammed koşulun 3'ünde önde (C2 = 3/3) ama 7 koşulun yalnızca 4'ünde (C3 = 4/7); darbeli, menzil şeridi ve Doppler şeridinde D negatif. Ayarlı uyarlanabilir havuzda (h10) hem C2 hem C3 = 0.

Makale için: ölçüt değişikliğinin sonucu etkilemediğini bu tabloyla göstermek (ek tablo) mümkündür; ama "ölçütler hiç değişmedi" denemez.
