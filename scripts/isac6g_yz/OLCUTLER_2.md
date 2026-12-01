# İkinci deney: aynı ön işlemle klasik dedektör ve daha güçlü ağ

Çalıştırılmadan önce yazıldı (30 Kasım 2026). İlk pilotun iki kusurunu giderir: klasik tarafta uzamsal süzme yoktu,
ağ da küçüktü ve süzülmemiş girdi görüyordu.

**Tasarım (2 x 2).** İki ön işlem, her biri için hem CA-CFAR hem ağ:

- **Genel beyazlatma:** harita başına tek anten kovaryansı.
- **Satır-sütun beyazlatma:** her menzil satırı, ardından her Doppler sütunu için ayrı kovaryans (güçlü hücreler
  kestirimden çıkarılır). Şeritli jammer için; öğrenme içermez.

Ağ: 5 evrişim katmanı, 32 kanal, genişletilmiş çekirdek; 12 tur.
Ana ağlar yalnız NORMAL sahnelerle eğitilir. Ayrıca bir **üst sınır** ağı jamming'li sahneler de görerek eğitilir
(satır-sütun girdisiyle); "jamming önceden bilinse bile öğrenme geçiyor mu" sorusu için.

Jamming aileleri, sahne üretimi ve yakalama tanımı ilk pilotla aynı. 3 tohum. Eşik: harita başına 0,1 yanlış tespit.
Her aile için "klasik" = iki ön işlemin iyisi, "ağ" = iki ön işlemin iyisi (iki tarafa aynı seçme hakkı).

| No | Kontrol | Karar |
|---|---|---|
| S0 | Saldırısız yakalama: ağ >= aynı ön işlemli CA-CFAR - 5 puan | Hayır ise o ağın sonucu **geçersiz** |
| Q1 | Yalnız normalle eğitilen ağ, en az 2 jamming ailesinde, eşit yanlış tespitte klasikten >= 5 puan fazla hedef buluyor VE o ailelerde normal eşikle yanlış tespiti klasiğin 2 katını (en az 0,2) aşmıyor | Evet ise **öğrenme katkı veriyor** |
| Q2 | Üst sınır ağı aynı koşulu sağlıyor | Q1 hayır, Q2 evet: **fark var ama jamming'i bilmek gerekiyor**. İkisi de hayır: **bu benzetimde öğrenmeye yer yok** |
| Q3 | Satır-sütun beyazlatma, şerit ailelerinde klasiğin yanlış tespitini normal eşikle <= 0,2'ye indiriyor mu? | Bilgi amaçlı |

**Önceden beklentim:** Q1 "hayır"; Q2 belirsiz; Q3 "evet".

## Koşu sırasında olanlar ve sapmalar (sonradan yazıldı, 1 Aralık 2026)

- 3 tohumu aynı anda başlatma işlemciyi tıkadı; tohumlar sırayla koşuldu (tasarım değişmedi).
- 3. tohumun "genel beyazlatma" ağı eğitimde çöktü (her hücrede aynı çıktı). Yalnız o ağ, başlangıç tohumu
  değiştirilerek (3 -> 33) yeniden eğitildi (`ikinci_onar.py`).
- Sonuç görüldükten sonra klasik tarafa komşu hücre toplayan ve sık örnekleyen dedektörler eklendi
  (`guclu_klasik.py`). Önceden yazılmış ölçütlere dahil değildir.
