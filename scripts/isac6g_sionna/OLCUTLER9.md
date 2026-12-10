# Yoğun kentsel sahne (Munich): ölçütler (veri üretilmeden önce yazıldı, 7 Aralık 2026)

**Neden.** Önceki sonuçlar: ağ yalnız basit cadde sahnesinde önde (D +11,6...+19,7), kampüsün hiçbir yerinde ve tek direkte
değil. Soru: **yoğun, iki yanı bina dolu gerçek bir kent kanyonunda** ne oluyor? Bu, "G büyükse ağ öne geçer" ilişkisini
(şimdilik tek uç noktaya, cadde sahnesine dayanıyor) ikinci bir yüksek-G benzeri ortamda sınar.

**Bu yazılırken görülenler.** SONUC1-7, OLCUTLER8 (Ek-A..D henüz sonuçlanmadı); yer taraması yalnız geometriyle
(`munich_yer.py`), hiçbir dedektör çalıştırılmadı.

**Sahne.** Sionna RT 2.2.0'ın pakete dahil Munich sahnesi (indirme yok). Koridor seçim kuralı (geometri; `munich_yer.py`
çalıştırılmadan önce yazıldı): cadde sahnesiyle aynı göreli yerleşim için x in [-98, 102] m, |y| <= 7 m zemin açık olacak; iki
yanda 8-30 m yanal uzaklıkta bina örnek oranı en büyük (en kapalı kanyon) olan koridor. Seçilen: orijin (355,0; 110,3) m,
yönelim 165 derece, bina oranı 0,738 (110 793 aday içinden en büyük; ilk 5 aday aynı caddedir). Cadde sahnesindeki
yerleşim aynen taşınır: baz istasyonu yerel (-60, 0, 10), 8 araba (aynı mesh), şeritler y = +5,6 ve -4,9 (+-0,5), x in [-40, 95],
0-3 hareketli 5-18 m/s, karıştırıcı x in [-95, 100], |y| <= 6, z in [1,5; 8]. Fizik: derinlik 3, 200 000 ışın, saçılma 0,3
(bütün yüzeyler), 28 GHz, 16 anten, aynı tohum yapısı. 1000 eşik + 1000 test sahnesi; ayar için 50 sahne.

**Dedektörler.** Altı klasik + cadde sahnesinin `ag_genel` ağları (8 tohum, yeniden eğitim yok). Uyarlanabilir dedektör
bu deneye konmaz (Ek-B sonucuna göre gerekirse sonradan, yazılmış olarak eklenir).

**Gürültü.** (a) Esas: cadde kuralı (4 antende ortanca hedef tepe SNR'ı 14 dB), bu sahnenin 50 ayar sahnesinden; cadde
sahnesinden dB farkı raporlanır. (b) Betimleyici: cadde gürültüsüyle aynı koşullar.

**Ölçüt.** Koşullar: saldırısız, geniş bant, kısmi bant, ton. D = ağın (8 tohum ortalaması) yakalaması - en iyi klasik (testte
seçilir), eşit yanlış tespit 0,01/harita, puan; %95 aralık (1000 yeniden örnek). Ölçülebilir: en iyi klasik 0,1 noktasında
eşik sahnelerinde en az %20. S: dört koşulun en az 3'ünde D >= 5 ve alt sınır > 0.
- **Karar:** S sağlanırsa "üstünlük yoğun kent kanyonunda var"; sağlanmazsa "yok"; ölçülebilir değilse "ölçülemedi".
- Betimleyici: G (0,1 -> 0,01 düşüşü); 0,03 ve 0,1; sabit eşik; ağın yanlış tespiti.
- **G ilişkisi (betimleyici):** G >= 5 ise ağın önde olması, G < 5 ise olmaması önceki tahminle uyumlu sayılır; yalnız
  uyum/uyumsuzluk bildirilir, doğrulama denmez.

**Beklentim (düşük güvenle):** G >= 5 çıkar; ağ en az bir koşulda önde olur ama dört koşulun hepsinde ölçüt sağlanmaz. Yön konusunda
güvenim yaklaşık yarı yarıya.

**Sınırlar.** Tek kent kesiti (Munich'in bir caddesi), tek bant, tüm yüzeyler Sionna'nın sahnedeki malzemeleri ile (saçılma
0,3 ortak), araba yok / sabit araba dışı trafik yok, çevrimsel önek aşımı modellenmez. Bu sahnenin zemini düzdür (z = 0).
