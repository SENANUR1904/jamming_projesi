# SONUC29 — Yanlış tespit izleyen güvenlik kapısı (ağ → klasik satır-sütun CFAR)

Ön kayıt: OLCUTLER29.md (ölçüt ve kod, sonuçtan önce GitHub'a gönderildi: a1818bb, 2 Ocak 2027 12:52; `karar29.py` özeti `c0c90de93c3180b1`, koşuda değişmedi). Çıktılar: `cikti/d29/` (`karar29.md/json`, `karar29_d24.*`, `karar29_d22.*`). Koşu B = 1000, tek işlem, birkaç dakika. Mevcut skorların yeniden çözümlemesi: yeni sahne/ağ/dedektör yok.

## Karar (ön kayıtlı kurala göre)

**REDDEDİLDİ:** hiçbir yedek kol, hiçbir veri kümesinde V1 + V2 + V3'ü birlikte sağlamadı. **Ölçüt karşılanmadı.**

**Denetim geçti:** kapısız ağın sayıları SONUC25 Tablo A ile veri24'te birebir aynı (ana koşullar 69,5 / 63,4 / 64,2 / 64,6; yanlış tespit darbeli 1,00, menzil 0,97, Doppler 14,35) ve veri3'te deney 22 ile tutarlı.

## Ne oldu (kapısız ağ → kapılı melez, harita başına yanlış tespit; hedef 0,01, geçerlilik sınırı 0,02)

| Koşul | Kapı tetik oranı | veri24: ağ → melez (tek / komşu / ikikat) | veri3: ağ → melez (tek / komşu / ikikat) |
|---|---|---|---|
| darbeli (bitişik blok) | %11–12 | 1,003 → 0,064 / 0,072 / 0,063 | 1,097 → 0,051 / 0,052 / 0,051 |
| menzil şeridi | %77 | 0,968 → 0,055 / 0,067 / 0,060 | 0,902 → 0,035 / 0,036 / 0,036 |
| Doppler şeridi | %99,8 | 14,351 → **0,013** / 0,170 / **0,014** | 13,711 → **0,010** / 0,054 / **0,010** |

- **V1 (yapısal koşullarda ≤ 0,02):** yalnız **Doppler şeridi** iki veri kümesinde de sağlandı (`tek` ve `ikikat` kolları; `komşu` kolu sağlamadı, beklenen). **Darbeli ve menzil şeridinde hiçbir kol sağlamadı** (0,035–0,072): kapı yanlış tespiti 15–25 kat azalttı ama sınırın 2–3,5 katında kaldı.
- **V2 (ana koşullarda yanlış tespit artmadı): tüm kollar, iki veri kümesinde sağlandı.**
- **V3 (ana koşullarda yakalama kaybı ≤ 1 puan): tüm kollar sağlandı.** Kapı ana koşullarda yalnız %0,1–0,3 tetiklendi; kayıp 0,0–0,2 puan. Yani kapının maliyeti pratikte sıfır.

## Neden başarısız (tanı; ön kayıtlı değil, benim okumam)

- **Darbeli:** yanlış alarmlar sahneler arasında çok dengesiz dağılıyor. Haritaların %11–12'sinde ağın tepe sayısı kapıyı aşıyor (bunlar yedeğe devrediliyor ve yanlış tespitin çoğunu taşıyor), kalan ~%88'lik haritada ise ağ hâlâ hedefin birkaç katı yanlış tespit veriyor (melez toplamından çıkarsama: kapıya takılmayan haritada yaklaşık 0,06–0,08/harita) ama tepe sayısı kapıyı aşmıyor. Tepe sayısı bu koşulda çöküşü yalnız kısmen haber veriyor.
- **Menzil şeridi:** kapı %77 tetikleniyor; kaçan %23'ün yanlış tespiti sınırın üstünde kalıyor.
- **Doppler şeridi:** çöküş o kadar şiddetli (14/harita) ki hemen her harita kapıya takılıyor; burada kapı tam çalışıyor.

## Duyarlılık tablosu (betimleyici; karar vermez, sonradan bakıldı)

- `t_düşük` = 0,3 yanlış tepe/harita alındığında menzil şeridi 0,011–0,018'e iniyor (tek/ikikat, iki veri kümesinde de sınırın altı); darbeli ise 0,036–0,057'de kalıyor. Hiçbir duyarlılık ayarında darbeli ≤ 0,02 olmuyor (en iyisi 0,033).
- Bu sayılar **birincil ölçüt değildir ve sonuç görüldükten sonra okundu**; parametreyi bu sonuca göre seçmek p-hacking olur. Yalnız taze sahnelerde (ileride planlanan veri29) ön kayıtlı olarak sınanabilir.

## Beklentilerim (OLCUTLER29 §6)

| Beklenti | Sonuç |
|---|---|
| Kapı ana koşullarda ≤ %3 tetiklenir (%80) | **Tuttu:** %0,1–0,3 |
| Doppler'de ≥ 1 kol iki veri kümesinde V1 (%80) | **Tuttu:** `tek` ve `ikikat` |
| Menzil şeridinde ≥ 1 kol iki veri kümesinde V1 (%60) | **Tutmadı:** 0,035–0,067 |
| Darbelide ≥ 1 kol iki veri kümesinde V1 (%45) | **Tutmadı:** 0,051–0,072 |
| `komşu` kolu Doppler'de V1'i sağlamaz (%90) | **Tuttu:** 0,170 / 0,054 |
| V3 ≥ 1 kol, iki veri kümesinde (%60) | **Tuttu** (hepsi; beklediğimden iyi) |
| Karar: doğrulandı / kısmen / reddedildi = %25 / %50 / %25 | **Reddedildi** (%25). "Kısmen" bu tanımda tek bir kolun tek veri kümesinde üç koşulun üçünü de sağlamasını gerektiriyordu; o da olmadı. Üç koşulun birlikte sağlanması gerektiğini (AND) yeterince hesaba katmamışım. |

## Makale için dürüst okuma

1. **Ön kayıtlı geçerlilik ölçütü karşılanmadı.** "Kapı çözüyor" denemez.
2. **Doğru ve ölçülmüş olan:** basit bir tepe-sayısı kapısı, ana koşullarda neredeyse hiçbir şey götürmeden (kayıp ≤ 0,2 puan, tetik %0,1–0,3), yapısal karıştırıcılarda yanlış tespiti 15–1100 kat azaltıyor ve Doppler şeridinde çalışma noktasına geri getiriyor (`tek`/`ikikat` kolları). Darbeli bloğu ve menzil şeridini tam kurtarmıyor.
3. **Yedek dedektör ağ değil:** kapılı haritalarda yakalama klasik CFAR düzeyine iniyor (ör. Doppler: 41–49 %); bu bir üstünlük değil geçerlilik tedbiri.
4. **Sınırlar:** iki veri kümesi de başarısızlığı gösterdiği için kapı o başarısızlığa bakılarak tasarlandı; sonuç genelleme kanıtı değil; yedek kol seçimi SONUC25'ten etkilendi; parametreler tek atışta sabitti; hızlı chirp ve FMCW kapsam dışı.
5. **Olası devam (karar sende/hocada):** kapıyı geliştirmek (ör. tepe sayısı yerine kalibrasyon bozulmasını daha iyi haber veren bir istatistik) ancak **taze sahnelerde ön kayıtlı** sınanabilir; mevcut iki veri kümesinde daha fazla ayar yapmak sonuçları kirletir.
