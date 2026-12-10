# Tek baz istasyonu (35 m direk): sonuç (6 Aralık 2026)

Ölçütler: [OLCUTLER7.md](OLCUTLER7.md) (veri üretilmeden önce yazıldı). 28 GHz, 16 anten, cadde ağları `ag_genel`
(yeniden eğitim yok), yol başına 1000 eşik + 1000 test sahnesi. Çalıştırma: `zincir8.sh` (6 Aralık 14:14-16:58); ham
sonuç `cikti/d7/` (`karar.txt`, `R*.json`). Önceki, yarıda kesilen çalıştırmadan hiçbir sayı kullanılmadı.

## Karar

- **Hiçbir yol ölçütü (S) geçmedi** (S: 0/4 koşul, beş yolda da; beşi de "ölçülebilir") -> **"üstünlük tek istasyon
  senaryosunda yok"**. Beklentim ("hiçbir yol S'yi geçmez") tuttu.

## Sayılar (eşit yanlış tespit 0,01/harita; D = ağ - o yolda en iyi klasik, puan; köşeli parantez %95 aralık)

| Yol | Görünen kısım | G | Saldırısız | Geniş bant | Kısmi bant | Ton |
|---|---|---|---|---|---|---|
| R1 | %100 | 0,7 | -2,9 [-6,5; -1,0] | -5,6 | -6,0 | -3,7 |
| R2 | %60 | 16,7 | +5,3 [-0,9; +15,6] | -0,2 | -1,1 | +2,1 |
| R3 | %70 | 3,7 | -2,3 [-10,7; +0,3] | +0,4 | +0,4 | -0,5 |
| R4 | %73 | 23,1 | -18,8 [-29,4; -9,4] | -7,9 | -4,3 | -10,6 |
| R5 | %100 | 2,0 | -12,4 [-23,2; -4,3] | -9,0 | -11,4 | -5,1 |

20 yol-koşul biriminin 16'sında D eksi. R2 saldırısızda +5,3 verir ama alt sınır sıfırın altında (S'yi geçmez); öteki
üç koşulda -1,1 ile +2,1.

## Betimleyici (karara girmez)

- **Gürültü farkı:** bu senaryonun gürültüsü cadde sahnesininkinden **28,0 dB düşük** (aynı kural, tek değer). Yani
  bu, caddedekinden çok daha güçlü bir istasyon (bağlantı bütçesi) varsaymaktır. Cadde gürültüsüyle klasik yakalama
  0,1 noktasında R1 %0,3, R2 %0,1, R3 %4,2, R4 %0,2, R5 %29,4: tek direk, cadde gürültüsüyle yolların çoğunda hiçbir
  şey görmez.
- **Klasiğin saldırısız yakalaması (0,01/0,1):** R1 93,1/93,8; R2 60,1/76,9; R3 59,2/63,0; R4 57,6/80,7; R5 96,7/98,7.
- **0,1 noktası:** R4'te ağ klasiğin **önünde** (saldırısız +7,9 [5,7; 10,1], ton +7,2, kısmi +6,9, geniş +5,4; üstü
  0,01'de -4 ile -19). Ağın eğrisi çok dik: R4'te 0,01'de %35,7, 0,1'de %89,5; klasik %57,6 -> %80,7. Bu bir
  0,1 noktası bulgusudur; önceden belirlenmiş karar noktası (0,01) değildir ve S'ye girmez. Cadde sahnesinde 0,1
  noktasında kazanç yoktu; burada R4'te var.
- **Sabit eşik (eşik sahnelerinden):** R2'de ağ klasiğin önünde (+3,8 ile +8,6; hepsinde alt sınır > 0); R4 ve R5'te
  gerisinde (-13 ile -24).
- **G >= 5 olan yollar:** R2 (16,7) ve R4 (23,1). Önceki "G büyükse ağ öne geçer" tahmini bu iki yolda tutarsız: R2'de
  0,01'de yönü doğru ama aralık sıfırı içeriyor, R4'te 0,01'de en kötü fark, 0,1'de en iyi fark.

## Dürüst özet

Tek istasyon, 28 dB daha güçlü bir bağlantı varsayımıyla bile, ağın klasik dedektörün önüne geçtiğini göstermedi.
Sonuç yola ve çalışma noktasına bağlı: R2'de 0,01'de belirsiz bir avantaj, R4'te 0,1'de açık avantaj ama 0,01'de açık
dezavantaj, R1/R5'te açık dezavantaj. Bu karışık tablo önceden yazılmış ölçütle "yok" olarak kararlaştırıldı.

## Sınırlar

Görünen kısım %60-100 (R2'de yolun %40'ı doğrudan görülmüyor); yola dönük çok sektörlü panel ve panellerin birbirine
karışmadığı varsayımı; çevrimsel önek süresini aşan gecikmelerin yol açacağı semboller arası girişim modellenmedi
(uzaklıklar 571 m'ye kadar); tek kampüs modeli, tek bant, tüm yüzeyler beton, ağaç yok. Beş yol bağımsız ortam
sayılmamalıdır. Gürültü ayarı bu senaryonun kendi sahnelerinden yapıldığı için 28 dB'lik fark doğrudan bir varsayımdır.
