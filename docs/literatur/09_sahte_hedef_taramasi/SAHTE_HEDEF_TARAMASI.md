# Sahte hedef savunması: yenilik taraması (27 Kasım 2026)

## Soru

6G ISAC'ta tek bakışta ayırt edilemeyen sahte hedef (kopyalayıp geri gönderme) saldırısına karşı iki aday fikir yeni mi?

1. **Zaman tutarlılığı:** hedefin iz geçmişi fiziksel olarak mantıklı mı?
2. **İkinci baz istasyonu:** başka açıdan bakınca sahte hedefin konumu tutuyor mu?

## Hüküm

| Fikir | Durum | Kısa gerekçe |
|---|---|---|
| 1. Zaman / iz tutarlılığı | **Çakışıyor** | ISAC'ta iz tutarlılığıyla sahtecilik tespiti yapılmış (Shui vd.); radarda mesafe değişimi–Doppler tutarlılığı eski bir yöntem |
| 2. İkinci baz istasyonu (ilke) | **Çakışıyor** | Radarda çok istasyonlu sahte hedef ayrımı yerleşik bir alan; ISAC için de önerilmiş |
| 2'nin dar hali: OFDM-ISAC'ta P_d / P_fa ölçülen, senkron ve konum hatalı çok-gNB testi | **Belirsiz** | Bu aramalarda bulunamadı, ama en yakın iki çalışma okunamadı |

"Bulunamadı", "yok" demek değildir.

## En yakın çalışmalar

Okuma düzeyi: **[T]** metin okundu (ilgili bölümler), **[Ö]** yalnız arama özeti veya künye, **[X]** erişilemedi.

### Zaman / iz tutarlılığı

- **Shui, Chou, Saad, Chen**, *Analysis and Detection of RIS-based Spoofing in ISAC*, [arXiv:2508.18100](https://arxiv.org/abs/2508.18100) **[T]**
  - Araç ISAC'ı; saldırgan kötü niyetli bir RIS.
  - Saldırgan, pekiştirmeli öğrenmeyle uzay-zaman tutarlı sahte yörünge üretiyor (yani "akıllı taklitçi" de ele alınmış).
  - Savunma, yalnız normal yörüngelerle (kendi ürettiği sözde etiketlerle) öğrenilen mantık kuralları.
  - Bildirilen doğruluk %74,17; karşılaştırma yöntemi %20,83. Test: 120 normal, 120 sahte yörünge.
- **Yıldırım, Keskin, Wymeersch, Horlin**, [arXiv:2501.06798](https://arxiv.org/abs/2501.06798) **[T]**
  - Saldırı çalışması: saldırganın takip filtrelerini ve mikro-Doppler'i taklit edebileceğini anlatıyor.
  - arXiv v1'de sahtecilik dedektörü **yok**. Bir arama özeti bu makaleye "birleşik dedektör" atfetti; metinde doğrulanamadı. Dergi sürümü (DOI 10.1109/JIOT.2025.3527062) kontrol edilmedi.
- Radar: mesafe değişimi ile Doppler hızını karşılaştırma, eski patentlerde var **[Ö]** (örn. [EP2374024](https://data.epo.org/publication-server/rest/v1.2/patents/EP2374024NWB1/document.xml)).

### İkinci baz istasyonu / çok istasyon

- **Ali, Blefari Melazzi, Bartoletti**, *Cooperative ISAC Under Spoofing Attacks*, IEEE Wireless Communications Letters, 2025 ([künye](https://www.semanticscholar.org/paper/Cooperative-ISAC-Under-Spoofing-Attacks-Ali-Melazzi/0d4cace0836cf63d65c7dd059043291136c483db)) **[X]** (üniversite arşivi 403 verdi)
  - Özete göre: işbirlikli gNB'lerde sahteciliğin konumlamaya etkisini kuramsal sınırla ölçüyor. Tespit testi içerip içermediği **bilinmiyor**.
- **Bartoletti vd.**, tam çerçeve kopyalama saldırısı, IEEE JSAC 2026 (doi:10.1109/jsac.2026.3671241) **[X]**
  - Natanzi'ye göre çok istasyonlu işbirliğini bu saldırıya karşı ilk önlem olarak öneriyor.
- **Natanzi, Tang**, [arXiv:2611.08658](https://arxiv.org/abs/2611.08658) **[T]** (giriş ve kaynakça)
  - Çevredeki duvarları "sanal alıcı" gibi kullanarak tek baz istasyonunda konumsal kontrol. Işın izleme benzetiminde AUC 1,000; güvence yalnız 24 sokağın 3'ü için verilebiliyor.
- **Al Khansa, Mekki**, [arXiv:2611.06236](https://arxiv.org/abs/2611.06236) **[T]** (ajan)
  - Çok alıcılı geometrik tutarlılıkla hayalet eleme, ama hayaletler saldırı değil, referans sinyali belirsizliği. Saldırgan modeli yok.
- Radar **[Ö]**: [Calatrava vd. derlemesi](https://arxiv.org/abs/2503.00285); [Zhao vd., IET RSN](https://ietresearch.onlinelibrary.wiley.com/doi/10.1049/iet-rsn.2016.0540); [kayıt hatası altında, Sensors 2022](https://pmc.ncbi.nlm.nih.gov/articles/PMC9571016/); [hız tabanlı, Remote Sensing 2024](https://mdpi.com/2072-4292/16/2/382).

### Diğer savunma yolları (bunlar da çalışılmış)

- Kopyalayıcı donanımının bıraktığı frekans kayması testi: Argyriou, [arXiv:2303.14782](https://arxiv.org/abs/2303.14782) **[Ö]**
- Sinyale gizli etiket ekleyerek doğrulama (WLAN): [arXiv:2609.33539](https://arxiv.org/abs/2609.33539) **[Ö]**
- Saldırı tarafı: Chrysanidis vd., [IEEE Access 2024](https://ieeexplore.ieee.org/document/10416823) **[Ö]**

## Ne yapılabilir?

| Seçenek | İçerik | Değerlendirme |
|---|---|---|
| A. Ölçüm makalesi (mevcut plan) | İki gözün tamamlayıcılığı; sahte hedef açık sınır olarak raporlanır | Yapılabilir, katkı mütevazı |
| **B. Savunmaların kıyası (önerilen)** | Frekans kayması testi, iz tutarlılığı ve çok-gNB tutarlılığı aynı saldırı, aynı yanlış alarm, uyarlanan saldırgan ve gerçekçi hatalar altında: **hangisi ne zaman çöker?** | Yöntemler bilinen; katkı adil kıyas. Böyle bir kıyas bu aramalarda görülmedi, ama özel olarak aranmadı |
| C. Çok-gNB testi | Senkron ve konum hatası altında dedektör tasarımı | Daha yüksek yenilik olasılığı, daha yüksek risk: okunamayan iki çalışma bunu kapsıyor olabilir |

## Yazmadan önce okunmalı

1. Ali vd., IEEE WCL 2025
2. Bartoletti vd., IEEE JSAC 2026
3. Yıldırım vd. dergi sürümü, IEEE IoT Journal

## Taramanın sınırları

- Yaklaşık 13 web araması, 3 sayfa okuma, 3 yerel PDF. Sistematik derleme değildir.
- IEEE/ACM tam metinleri ve Çince radar literatürü taranmadı.
- Seçenek B için ayrı bir yenilik taraması yapılmadı.
