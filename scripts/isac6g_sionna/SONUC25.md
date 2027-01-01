# Deney 25 sonucu: yöntem başına tek, dağıtılabilir yapılandırma ve oracle / sabit eşik ayrımı (H2-2, H3-3)

Tarih: 1 Ocak 2027. Kurallar: `OLCUTLER25.md` (çözümleme çalıştırılmadan önce yazıldı). Kod: `karar25.py`. Ham çıktı: `cikti/d25/karar25.md`, `karar25.json`.
**Tür: keşifsel yeniden çözümleme.** Veri: deney 24'ün ham skorları (veri24; daha önce görüldü, SONUC24.md). Yeni sahne, ağ ya da dedektör çalıştırılmadı. Tam hat bootstrap'ı: kal sahneleri + test sahneleri + ağ tohumları, B = 1000.
Betikte bir hata bulundu ve düzeltildi (kaçırılan hedeflerin −∞ skoru dolgu sanılıp paydadan atılmıştı); düzeltilmiş sürümün ağ yakalamaları deney 24 E2 ile birebir aynıdır (69,5 / 63,4 / 64,2 / 64,6 …).

## 1. Seçimler (yalnız kal sahnelerinde, karıştırıcısız, 0,01 noktası)

| Yöntem | kal yakalaması % |
|---|---|
| tek_genel / tek_satir_sutun | 46,0 / 54,0 |
| komsu_genel / komsu_satir_sutun | 58,8 / **66,5** |
| ikikat_genel / ikikat_satir_sutun | 46,9 / 55,5 |
| ay_amf / ay_kelly / ay_ace / ay_mah | **71,2** / 70,2 / 49,5 / 70,5 |
| ağ (ag_genel, 8 tohum ortalaması) | 77,1 |

- **Her CFAR ailesi için tek yapılandırma = satır-sütun beyazlatma** (tek, komşu, ikikat hepsinde kal yakalaması daha yüksek).
- **Tek referans:** h6 → `komsu_satir_sutun`; h10 → `ay_amf`. Bütün koşullarda aynı referans.
- Ayarlı uyarlanabilirler ve ağ zaten tek yapılandırmadır.

## 2. H3-3'ün asıl bulgusu: hiçbir tek yapılandırma iki şeyi birden yapmıyor (Tablo A, sabit eşik)

| Yapılandırma | Karıştırıcısız yakalama | Geniş bant / kısmi / ton altında yakalama | Menzil ve Doppler şeridinde yanlış tespit/harita |
|---|---|---|---|
| komşu, **genel** beyazlatma | 54,4 | 48,3 / 48,4 / 49,2 (yanlış tespit 0,01 — kontrol altında) | **5,39 / 2,14** (kontrol kaybı) |
| komşu, **satır-sütun** beyazlatma | 61,0 | **42,5 / 41,4 / 43,8** (5–7 puan düşer) | 0,03 / 0,17 (büyük ölçüde kontrol altında; Doppler'de 0,02 sınırının üstünde) |
| ayarlı AMF | 64,9 | 59,0 / 59,8 / 59,7 (yanlış tespit 0,01–0,02) | **2,60 / 4,21** (kontrol kaybı) |
| ağ (ag_genel) | 69,5 | 63,4 / 64,2 / 64,6 (yanlış tespit 0,01–0,02) | **0,97 / 14,35** (kontrol kaybı) |

Satır-sütun beyazlatma yanlış tespiti tutar ama geniş bant karıştırıcı altında yakalamayı düşürür; genel beyazlatma tersini yapar. Bu, hakemin tarif ettiği ödünleşimin (H3-3) ölçümle doğrulanmasıdır.
**Ağın (tek yapılandırma, ag_genel) darbeli, menzil şeridi ve Doppler şeridinde yanlış tespiti 1,00 / 0,97 / 14,35 per harita**; yani sabit eşikte o üç koşulda ağ çalışma noktasında değildir.
Bu üç koşulda yanlış tespiti ≤ 0,02 kalan dedektörler yalnız klasik CFAR'lardır: menzil ve Doppler şeridinde tek_satir_sutun ve ikikat_satir_sutun (yanlış tespit 0,01–0,02; yakalama %47–53; menzilde ayrıca ay_ace %46,5), darbelide tek/ikikat CFAR'ları ve komsu_satir_sutun (%38–45). Ağın o koşullardaki %60–64'lük yakalaması geçerli sayılamaz.

## 3. Tablo B — ağ − tek referans, sabit eşik (h10: referans ayarlı AMF)

| Koşul | AMF % | Ağ % | D | %95 aralık | Alt sınır (1,25) | Durum |
|---|---|---|---|---|---|---|
| test | 64,9 | 69,5 | +4,5 | [+0,0, +9,5] | −1,2 | sağlanmadı |
| genis_bant | 59,0 | 63,4 | +4,4 | [−0,7, +9,3] | −1,4 | sağlanmadı |
| kismi_bant | 59,8 | 64,2 | +4,4 | [−0,4, +9,5] | −1,5 | sağlanmadı |
| ton | 59,7 | 64,6 | +4,9 | [−0,8, +9,5] | −2,1 | sağlanmadı |
| darbeli | 58,9 | 63,9 | +5,0 | [−0,9, +9,5] | −2,0 | geçersiz (ağ 1,00/harita, AMF 0,24) |
| menzil_seridi | 61,9 | 62,7 | +0,8 | [−4,5, +5,4] | −5,7 | geçersiz (ağ 0,97, AMF 2,60) |
| doppler_seridi | 61,4 | 59,6 | −1,8 | [−7,7, +3,7] | −9,4 | geçersiz (ağ 14,35, AMF 4,21) |

Ana 4 koşulda sağlanan: **0/4**. Tek referansla D, deney 24'ün E2'sindeki (her koşul için en iyi referans) D ile ana 4 koşulda aynı çıktı (+4,4 … +4,9): AMF zaten dört koşulun dördünde en iyi referanstı, yani H3-3'ün "koşul başına seçim" kaygısı h10 karşılaştırmasında sonucu değiştirmiyor.

**h6 (yalnız klasik), referans `komsu_satir_sutun`:** genis_bant +20,9 [+16,7, +23,4], kismi_bant +22,8 [+18,4, +25,4], ton +20,8 [+16,2, +23,7] sağlandı; test +8,4 [+4,2, +10,6] alt sınırı +3,3 > 0, ama referansın yanlış tespiti 0,022/harita olduğu için (ön kayıtlı kural: > 0,02 geçersiz) "geçersiz" işaretlendi. Ana 4'te sağlanan: 3/4, test hücresi sınırda geçersiz.
Darbeli, menzil ve Doppler şeridinde ağ geçersiz olduğu için D yorumlanamaz.

## 4. Tablo C — aynı veri, üç kurulum (D, puan)

| Koşul | h10 oracle (E1) | h10 sabit, koşul başına en iyi ref (E2) | h10 sabit, tek ref (B) | h6 oracle | h6 sabit, koşul başına en iyi | h6 sabit, tek ref |
|---|---|---|---|---|---|---|
| test | +6,4 | +4,4 | +4,5 | +13,8 | +15,1 | +8,4 |
| genis_bant | +4,2 | +4,4 | +4,4 | +14,0 | +15,0 | +20,9 |
| kismi_bant | +6,5 | +4,4 | +4,4 | +16,2 | +15,8 | +22,8 |
| ton | +5,7 | +4,9 | +4,9 | +19,2 | +15,4 | +20,8 |
| darbeli | −45,4 | +18,8* | +5,0* | −41,7 | +18,8* | +18,8* |
| menzil_seridi | −26,1 | +10,0* | +0,8* | −26,1 | +10,0* | +2,4* |
| doppler_seridi | −46,5 | +10,9* | −1,8* | −46,5 | +10,9* | +3,1* |

\* Ağın yanlış tespiti > 0,02/harita: geçersiz karşılaştırma. **Aynı üç koşulda oracle eşik ağı −26 … −46 puan geride gösterirken sabit eşik pozitif D veriyor; ikisi de yanıltıcıdır** (oracle, ağın eşiğini o koşulda çok yükseltip yakalamayı düşürür; sabit eşik ağın yanlış tespitini kontrolsüz bırakır). Makalede bu üç koşul için hiçbir tek D sayısı raporlanmamalı; "ağ bu koşullarda çalışma noktasını koruyamıyor" yazılmalı.

## 5. Manşet sayıların eşik türü (H2-2)

Ayrıntı: `ESIK_TURU_TABLOSU.md`. Özet:
- Özet tablodaki tanıma göre deney 3–22'deki "S", "D" ve "G" sayıları **oracle eşit-yanlış-tespit** (0,01/harita; koşulun kendi etiketleriyle eşik) üzerine kuruludur. Sabit eşik sonuçlarının ayrıca raporlandığı deneyler, dosyalardan doğrulanabildiği kadarıyla: 3 (D3), 4 (K3), 5 (Y3), 17 (kalibrasyon kayması), 22 ve 24 (E2); diğerleri için `ESIK_TURU_TABLOSU.md`'de "elle doğrulanmalı" notu var.
- Yeni sahnelerde, ayarlı referanslarla, ana 4 koşulda **oracle (E1) D = +4,2 … +6,5; sabit eşik (E2/B) D = +4,4 … +4,9**. İki kurulum benzer sonuç veriyor: manşet üstünlüğün (ya da üstünlük eksikliğinin) oracle eşikten kaynaklanmadığı anlaşılıyor (h10'da).
- Yalnız karıştırıcısız-kalibre sabit eşik (dağıtılabilir) hâlinde ağ, dört ana koşulda yanlış tespiti 0,01–0,02/harita tutuyor; darbeli, menzil ve Doppler şeridinde tutamıyor.

## 6. Sınırlılıklar

- Veri24 üzerinde yeniden çözümleme; deney 22'nin ham skorları kaydedilmediği için orada tekrarlanmadı.
- Seçimler (aile içi, tek referans) kal'daki örnek-içi yakalamaya göre yapıldı; aralıklar seçim belirsizliğini içermez.
- `ag_satir_sutun` ağı bu deneyde değerlendirilmedi; "satır-sütun beyazlatma ağın üstünlüğünü kaldırıyor" gözlemi yalnız eski deneylerdedir (SECIM / deney 3–12) ve burada yeniden ölçülmedi.
- Ön kayıtlı "geçerlilik" kuralı (yanlış tespit ≤ 0,02) sert bir sınırdır: h6 test hücresi (referans 0,022) buna takıldı.
