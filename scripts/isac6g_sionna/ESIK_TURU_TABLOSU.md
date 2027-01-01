# Manşet sayıların eşik türü: oracle (eşit yanlış tespit) mi, sabit eşik mi? (H2-2)

Tarih: 1 Ocak 2027. Bu tablo `DENEY_OZET_TABLOSU.md` ve ilgili OLCUTLER/SONUC dosyalarından okunarak hazırlandı (yeni deney değil). **Yalnız ölçüt metninde açıkça yazılanlar işaretlendi**; açık olmayanlar "elle doğrulanmalı". Dosya içi kelime taraması (`sabit eşik`, `kal eşiği`) tek başına kanıt sayılmadı.

**Tanımlar.** *Oracle (eşit yanlış tespit):* eşik, değerlendirilen koşulun kendi test sahnelerinde, etiketlerle, 0,01 (ya da 0,03/0,1) yanlış tespit/harita verecek biçimde seçilir; dağıtılabilir bir çalışma noktası değildir. *Sabit eşik:* eşik yalnız karıştırıcısız kal sahnelerinden (0,01) alınır ve tüm koşullarda aynen uygulanır.

| Deney | Karar ölçütünün eşiği | Sabit eşik ayrıca raporlandı mı | Not |
|---|---|---|---|
| 1 | oracle (K1: eşit yanlış tespit) + normal eşikte yanlış tespit ≤ 2× klasik | kısmen (yanlış tespit koşulu) | ölçüt metninde |
| 2 | oracle (K1) | — | elle doğrulanmalı |
| 3 | D1 (0,01) ve D2 (0,03) oracle; **D3 sabit eşik** | **evet (D3)** | ölçüt metninde |
| 4 | K1 (0,01), K2 (0,03) oracle; **K3 sabit eşik** (ve ağın yanlış tespiti ≤ 0,02) | **evet (K3)** | ölçüt metninde |
| 5 | Y1 (0,01), Y2 (0,03) oracle; **Y3 sabit eşik** | **evet (Y3)** | ölçüt metninde |
| 6, 7, 9 | S kuralı (oracle, 0,01) | dosyada anılıyor (elle doğrulanmalı) | S tanımı: özet tablo başlığı |
| 8 | A–D: S/G (oracle) | — | elle doğrulanmalı |
| 10 | G (eşit tepe SNR, oracle) | — | elle doğrulanmalı |
| 11, 13, 15 | S (oracle, 0,01) | 15'in sonucunda anılıyor (elle doğrulanmalı) | |
| 12 | "zarar yok"/"giderildi" kuralı: D ve yanlış tespit ≤ 0,05 | yanlış tespit koşulu ölçütte | elle doğrulanmalı |
| 14 | S (oracle, 0,03) | — | ölçüt metninde |
| 16 | D > 0 ve alt sınır > 0 (oracle) + **kalibrasyon kayması yok** | kısmen (kalibrasyon kayması) | elle doğrulanmalı |
| 17 | S (oracle); **kalibrasyon kayması** (sabit eşikte yanlış tespit 0,005–0,02 sağlıklı) karar kuralına girmez, ek ölçü | **evet (ek)** | ölçüt metninde |
| 18 | karar verilemez; kalibrasyon ölçüldü | kısmen | elle doğrulanmalı |
| 19, 20 | S / K kuralları | 19'un ve 20'nin ölçütünde anılıyor (elle doğrulanmalı) | |
| 22 | S4/S7 sayı olarak, oracle 0,01 | **evet** (sabit eşik tablosu: SONUC22) | aralıksız |
| 24 | **E1 oracle, E2 sabit eşik (tam hat bootstrap'ı)** | **evet (E2)** | ölçüt metninde |
| 25 | yeniden çözümleme; sabit eşik, tek referans | **evet** | keşifsel |
| 23 | ölçüm (eşik yok) | — | |

**Makale için sonuç:** "Ağ klasik dedektörlere üstün" iddiası hem oracle (E1, D = +13,8 … +19,2) hem sabit eşikte (E2, +15,0 … +15,8; tek referans: +20,8 … +22,8) aynı yönde ve anlamlıdır; "ayarlı uyarlanabilirlere karşı" iddiası da (oracle +4,2 … +6,5; sabit +4,4 … +4,9) iki kurulumda aynı büyüklüktedir (anlamlı değil). Yani manşet sonuç oracle eşikten doğmuyor; ama üç zayıf koşulda oracle ve sabit eşik tamamen farklı (ve ikisi de yanıltıcı) hikâye anlatıyor (SONUC25.md, bölüm 4).
