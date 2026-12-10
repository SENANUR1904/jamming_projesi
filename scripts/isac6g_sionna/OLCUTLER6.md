# Kampüsün öbür yolları (yeni veri üretilmeden önce yazıldı, 4 Aralık 2026)

**Amaç.** (1) Cadde sahnesinde eğitilmiş ağın üstünlüğü kampüsün başka yollarında görülüyor mu? (2) SONUC5'teki
sonradan yapılan gözlemin ("üstünlük, klasik dedektör sıkı noktada hedef yitiriyorsa var") önceden yazılmış bir tahmin
olarak sınanması.

**Bu yazılırken görülenler.** SONUC1-5'in tümü. Cadde: klasik düşüş 14,5 puan, D = +12,4. Kampüs kuzey yolu: düşüş 1,7,
D = -2,9. Dört yeni noktanın yalnız haritadaki yeri; hiçbirinde yankı üretilmedi, dedektör çalıştırılmadı.

**Nokta seçimi** (yalnız geometri, `docs/taslak/dergi/kampus_yollar.py`): ana yol (trunk) dışındaki yolların 200 m'lik
kesitleri; kirişten sapma <= 8 m; arazi sınırından >= 40 m içeride; yol ekseni binalara >= 8 m. Yakınında (50 m) en çok
bina olan kesit önce; orta noktalar birbirine ve ilk yola >= 150 m uzak. 67 uygun kesitten dört nokta: y1-y4. Seçim
sonuçlara bakılarak değiştirilmez; bir noktada hedef yankısı zayıf çıksa da nokta atılmaz.

**Sabit.** 28 GHz, 16 anten, kayıtlı cadde ağları `ag_genel` (tohum 1-3; yeniden eğitim yok, çünkü SONUC5'te yerinde eğitim
fark yaratmadı; bu varsayım yeni noktalarda sınanmaz), cadde deneyiyle aynı gürültü gücü, aynı 8 araç / 0-3 hedef / şerit
aralığı (yol genişliği ne olursa olsun) / karıştırma biçimleri. Nokta başına 1000 yeni eşik + 1000 yeni test sahnesi.
Dört koşul: saldırısız, geniş bant, kısmi bant, ton.

**Büyüklükler.**
- D = ağın yakalaması (3 tohum ortalaması) - o noktanın test verisinde en iyi klasik dedektör (altı sürüm), eşit yanlış
  tespit 0,01/harita, puan; %95 yeniden örnekleme aralığı.
- Klasik düşüş G = o noktanın **saldırısız eşik sahnelerinde** (testten ayrı çekim) en iyi klasik yakalamanın 0,1'deki
  değeri - 0,01'deki değeri.

**Ölçüt S (nokta başına).** Dört koşulun en az 3'ünde D >= 5 ve alt sınır > 0.
**Karar (dört yeni nokta).** Hiçbiri geçmezse: "üstünlük kampüsün sınanan öbür yollarında da yok". Bir-üç nokta geçerse:
"üstünlük bazı yollarda var; yola bağlı". Dördü de geçerse: "ilk kampüs yolu ayrıksı".

**Tahmin H.** Her yeni noktada saldırısız koşulda: G >= 5 ise D >= 5 (alt sınır > 0); G < 5 ise D < 5.
Karar: dört noktanın dördü tutar ve iki sınıfın (G >= 5, G < 5) ikisinde de en az bir nokta varsa "H destekleniyor";
dördü tutar ama tek sınıf varsa "H ayırt edici biçimde sınanamadı"; tutmayan varsa "H desteklenmedi".
Not: D ile G yapıca bağlıdır (ağ da aynı düşüşü yaşamazsa kazanır); sınanan, ağın bu düşüşü paylaşmadığının başka
yollarda da geçerli olup olmadığıdır.

**Yalnız betimleyici.** 0,03 ve 0,1 noktaları; eşik sahnelerinden seçilen sabit eşik; mutlak yakalama; altı noktanın
(cadde, kuzey yolu, y1-y4) G-D dağılımı. Darbeli, menzil ve Doppler şeridi bu deneyde çalıştırılmaz.

**Önceden beklentim.** Çoğu yeni noktanın S'yi geçmesini beklemiyorum (kampüs açık bir ortam, binalar yoldan uzak).
H için belirsizim.

**Sınır.** Aynı kampüs modeli, aynı benzetim aracı, tek bant; bütün yüzeyler beton, ağaç yok.
