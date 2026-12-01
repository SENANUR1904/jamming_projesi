# Yön A taraması: jamming altında yapay zekâlı hedef tespiti (30 Kasım 2026)

## Soru

6G ISAC'ta algılama haritasında hedef bulan bir sinir ağı jamming altında ne yapar; hem hedefi bulup hem saldırıyı
bildirebilir mi?

## Hüküm

| Biçim | Durum |
|---|---|
| Geniş: "menzil-Doppler haritasında derin öğrenmeyle hedef bulma + jamming tanıma" | **Radarda yapılmış** |
| ISAC'ta jamming tespiti (yalnız tespit) | Yapılmış |
| Dar: OFDM-ISAC'ta, eğitimde olmayan jamming altında öğrenen hedef dedektörünün yanlış alarmı ve yakalaması + saldırı uyarısı | Bu aramalarda bulunamadı |

Yenilik düzeyi (yargımız): **düşük-orta**. Hakem "radarda yapılanı OFDM'e taşımışsınız" diyebilir.
"Bulunamadı", "yok" demek değildir.

## En yakın çalışmalar

Okuma düzeyi: **[T]** sayfa kısmen okundu (yardımcı ajan), **[A]** yalnız özet sayfası, **[Ö]** yalnız arama özeti.

| Çalışma | Ne yapıyor | Bizden farkı |
|---|---|---|
| Chen, Liu, *TSMF-Det*, [Sensors 26(20):6419](https://www.mdpi.com/1424-8220/26/20/6419), Ekim 2026 **[T]** | Menzil-Doppler dizisinden gerçek hedefi bulur, altı aldatıcı jamming türünü etiketler; çok aşamalı | Yalnız darbeli radar; eğitimde olmayan tür sınanmıyor; benzetim; veri kapalı. Yanlış alarm ve veri ayrıntıları sayfanın okunamayan kısmından model özetiyle geldi: doğrulanmalı |
| Zhao vd., *JointHRRP-Net*, [arXiv:2605.22857](https://arxiv.org/abs/2605.22857) **[A]** | Tek ağda hedef tanıma + bileşik jamming sınıflandırma | Menzil profili, radar; bilinmeyen jamming türü yok |
| Xu, Petrunin, Tsourdos, [Radar 2024](https://ieeexplore.ieee.org/document/10994104/) **[Ö]** | Ortak radar-haberleşmede LSTM ile jamming tespiti | Hedef tespiti yok |
| Arcangeloni vd., [arXiv:2410.01632](https://arxiv.org/abs/2410.01632) | MIMO-OFDM ISAC'ta VAE ile jamming tespiti | Hedef tespiti yok |
| Göreli entropi ile açık-küme radar jamming tanıma, [IEEE 10563059](https://ieeexplore.ieee.org/document/10563059/) **[Ö]** (sayfa okunamadı) | Zaman-frekans + menzil-Doppler; bilinmeyen jamming reddi | Radar; hedef tespiti birleşik değil |
| Obando vd., [arXiv:2603.11516](https://arxiv.org/abs/2603.11516) **[A]** | MIMO ISAC'ta gürültü belirsizliği altında öz değer oranı dedektörü | Öğrenme yok |
| Zang vd., [arXiv:2611.01407](https://arxiv.org/abs/2611.01407) **[A]** | Etiketsiz veriyle derin radar dedektörünün başarımını izleme | Jamming yok (clutter kayması) |
| CFARnet, [arXiv:2208.02474](https://arxiv.org/abs/2208.02474) **[Ö]** | Sabit yanlış alarmlı öğrenen dedektör | Jamming/ISAC bağlantısı görülmedi |

## Denenen aramalar

Ortak hedef tespiti + jamming tanıma (menzil-Doppler); OFDM-ISAC'ta derin öğrenme ve jamming; araç radarında girişim +
nesne tespiti; baskılayıcı jamming altında ISAC hedef kestirimi; ISAC'ta dağılım dışı girişim uyarısı; YOLO ile radar
jamming ve hedef; tek ağda hedef ve jamming tespiti; jamming'e dayanıklı öğrenen ISAC dedektörü; Xu vd. başlığı; jamming
altında öğrenen dedektörün sabit yanlış alarm özelliği.

## Sınırlar

Web araması ve sayfa okuması; sistematik derleme değil. IEEE tam metinleri okunmadı. PMC sayfası bot kontrolü gösterdi,
aşılmadı; yayıncı sayfası kullanıldı. Çince radar literatürü taranmadı; bu alanda jamming + derin öğrenme çalışmaları yoğundur.
