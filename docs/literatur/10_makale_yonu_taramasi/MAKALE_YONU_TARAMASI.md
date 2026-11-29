# Makale yönü taraması (27 Kasım 2026)

Amaç: projeden yayımlanabilir, savunulabilir bir makale çıkaracak yönü seçmek.

## Hüküm

| Aday | Yenilik | Gerçek veri | 6G bağı | Karar |
|---|---|---|---|---|
| **A. Yeni sahada kalibre alarm eşiği** | Orta (yöntem bilinen; jamming için ölçüm ve çözüm bu aramalarda bulunamadı) | Evet, açık | Zayıf–orta | **Önerilen: 1. makale** |
| B. 6G ISAC'ta iki gözün kalibre birleştirilmesi | Orta | Hayır (benzetim) | Güçlü | 2. makale / dergi uzantısı |
| C. Sahte hedef savunmalarının kıyası | Orta (kıyas bulunamadı) | Hayır | Güçlü | Önerilmedi: üç yöntem + uyarlanan saldırgan, ağır iş; en yakın iki çalışma okunamadı |
| D. Yeni sahte hedef savunması | Düşük | – | Güçlü | Bırakıldı (`09_sahte_hedef_taramasi/`) |

"Bulunamadı", "yok" demek değildir. "İlk" ifadesi kullanılmamalı.

Okuma düzeyi: **[T]** metin okundu (ilgili bölümler; çoğu yardımcı ajan aracılığıyla), **[Ö]** yalnız arama özeti.

## A'nın dayandığı açık nokta

- **Huso vd.**, *Cloudy Skies*, [arXiv:2611.08118](https://arxiv.org/abs/2611.08118) **[T]** (aşağıdaki rakamlar metinden ayrıca doğrulandı)
  - Gerçek Iridium ölçümü. Hedef yanlış alarm 0,05.
  - Ham I/Q otoenkoderi, "yüksek çok yol"da eğitilip "düşük çok yol"da denenince yanlış alarm 0,04 → **0,38** (mesaj başına), 0,04 → **0,61** (birleştirilmiş karar).
  - Ters yönde yanlış alarm 0,00'a düşüyor (eşik fazla gevşek kalıyor).
  - Yazarlar "eşik sahada temiz trafikle yeniden kalibre edilmeli" diyor; **kaç örnek gerektiği ölçülmemiş**, güvence yok, kirli kalibrasyon ve zaman bağımlılığı incelenmemiş.
- **Gopal vd.**, [arXiv:2611.04369](https://arxiv.org/abs/2611.04369) ve [arXiv:2610.20816](https://arxiv.org/abs/2610.20816) **[T]**: 5G Open RAN, ortamlar arası eşik bozuluyor; temiz örnekle yeniden kalibrasyon ve güvence yok. Veri herkese açık görünmüyor.
- **WiFiSpectralJam**, [arXiv:2608.15728](https://arxiv.org/abs/2608.15728) **[T]**: eşik aktarım sorununu anıyor; kalibrasyon ve yeni ortam yanlış alarmı deneyi yok.
- **CITADEL**, [arXiv:2606.22939](https://arxiv.org/abs/2606.22939): eşik aynı ortamın verisinden; sahada uyum gelecek iş **[Ö]**.

## Yöntem komşuları (atıf verilmeli)

- Su, Zhu, Simeone vd., [arXiv:2605.02486](https://arxiv.org/abs/2605.02486), [arXiv:2609.26625](https://arxiv.org/abs/2609.26625) **[T]**: conformal ile dar bant girişim konumlama; jamming değil, ortam değişimi ele alınmıyor.
- Farzaneh, Simeone, [arXiv:2505.01783](https://arxiv.org/abs/2505.01783) **[T]**: conformal anomali tespiti, ağ saldırı verisi; radyo jamming yok.
- Zaman bağımlı veride conformal: bilinen bir sorun ve genel çözümler var **[Ö]** (ör. [arXiv:2511.13608](https://arxiv.org/abs/2511.13608)). Bu yöntemler incelenmeden "yeni yöntem" denmemeli.

## Açık veri

| Veri | İçerik | Durum |
|---|---|---|
| [Iridium (Huso)](https://github.com/GiuliaFliescher/LEOSatelliteWeakJammingDetectionDataset) | Ham I/Q; yüksek/düşük çok yol × sabit/hareketli; AWGN ve aldatıcı jamming | MIT lisansı. Saldırısız kısım **0,88 GB** (işaretçi dosyalarından toplandı). Git LFS: indirme henüz denenmedi |
| [WiFiSpectralJam](https://arxiv.org/abs/2608.15728) | Spektral tarama özetleri (I/Q değil); 3 konum + ekranlı oda; 14,5 GB | Kaggle; veri lisansı doğrulanamadı; jamming yalnız ekranlı odada |
| [Alhazbi](https://zenodo.org/records/7119040) | Ham I/Q; sessiz, ton, Gauss; mesafe ve güç değişiyor; tek ofis; 118,5 GB (dosya başı ~3,5 GB) | CC BY 4.0 |

## Riskler

- Hakem: "Sahada yeniden kalibre etmek bariz." → Katkı, **kaç bağımsız örnek / kaç saniye** gerektiği, bağımlılık ve kirlenme altında ne olduğu olmalı.
- Huso ekibi aynı deneyi kendisi yapabilir.
- Ortam sayısı az (veri başına 3–5); istatistiksel genelleme sınırlı.
- Veriler 6G değil (Iridium, Wi-Fi). 6G yalnız motivasyon olarak yazılabilir.

## Taramanın sınırları

Web araması ve sayfa okumasıyla yapıldı; sistematik derleme değildir. IEEE Xplore/Scopus taranmadı. Gönderimden önce yinelenmeli.
