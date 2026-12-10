# Tarama: işbirlikli ISAC'ta ele geçirilmiş baz istasyonu (1 Aralık 2026)

**Soru.** Birden çok baz istasyonu birlikte hedef algılarken, biri saldırganın elinde ve merkeze inandırıcı sahte rapor
gönderiyor (sahte hedef, gizlenen hedef, kaydırılmış konum). Bunu yakalayan ve birleştirmeyi dayanıklı yapan çalışma var mı?

**Kapsam.** Web araması, arXiv sorguları ve birkaç sayfanın okunması. Sistematik derleme **değildir**. IEEE Xplore, Scopus ve
Google Scholar taranmadı; çoğu kaynağın yalnız özeti ya da arama özeti görüldü.

## Sonuç

Bu tam birleşimi yapan bir çalışma **bulunamadı**. Yakın alanlar ise dolu.

| Yakın çalışma | Ne yapıyor | Eksik kalan |
|---|---|---|
| Ren vd. 2026, [arXiv:2610.14639](https://arxiv.org/abs/2610.14639), [2608.28017](https://arxiv.org/abs/2608.28017) | ISAC'lı İHA sürüsünde yalan söyleyen düğümler; merkezde dayanıklı birleştirme | Baz istasyonu yok; ikinci makale yalnız özetten |
| Zhang vd., USENIX Security 2024, [arXiv:2309.12955](https://arxiv.org/abs/2309.12955) | İşbirlikli araç algılamasında içeriden uydurma veri ve çapraz doğrulama | ISAC ve baz istasyonu yok |
| Shui vd. 2021, [Applied Sciences 11(10):4564](https://www.mdpi.com/2076-3417/11/10/4564) | Radar ağında sahte veri enjeksiyonu; tespit ve birleştirme (izleme) | ISAC değil |
| Yu ve Liang 2025, [Sensors 25(11):3526](https://pmc.ncbi.nlm.nih.gov/articles/PMC12158377/) | Çok sensörlü hedef izlemede sahte veri; güvenilir referans düğüm | Hat üzerinde enjeksiyon; ISAC değil |
| Yang vd. 2018, IEEE TSIPN, doi:10.1109/TSIPN.2018.2790361 | Ağ radarında sahte veriye karşı birleştirme | **Okunamadı**; yalnız arama özeti |
| Bizans dağıtık tespit kuramı ([ör. arXiv:1503.05829](https://arxiv.org/abs/1503.05829)) | Yalan rapor veren sensörlerle en iyi birleştirme | Olgun alan; yalnız arama özeti |
| Kötü niyetli referans noktalı konumlama ([ör. arXiv:2009.02259](https://arxiv.org/abs/2009.02259)) | Yalancı ölçümü ayıklama ya da dayanıklı kestirim | Olgun alan; yalnız arama özeti |

## Problemin önemli sayıldığına dair izler

- Noh vd. 2026 derlemesi ([arXiv:2610.22995](https://arxiv.org/abs/2610.22995), Bölüm VII-E): rapor düzeyinde açık tehdit modelleri
  ve ele geçirilmiş algılama birimleriyle sınama yapılması gerektiğini söylüyor.
- ETSI GR ISC 004 (2026): kötü niyetli düğümlerin sahte sensör verisi sokabileceğini belirtiyor (yalnız arama özeti).
- 3GPP SA3, TR 33.777 (ISAC güvenlik çalışması): kapsam gNB tabanlı algılama ve **5G-Advanced** ile hizalı (yalnız arama özeti).

## Yargı

- Yenilik: **orta**. Doğrudan çalışma görülmedi; İHA sürüsü sürümü 2026'da yayımlandığı için yakında dolabilir.
- Asıl risk: "bilinen aykırı değer ayıklama ISAC'a uygulanmış" itirazı. Dört ya da daha çok istasyon ve kaba yalanlarda basit
  tutarlılık testi büyük olasılıkla yeter.
- Katkı olabilecek yer: gerçek bir hedefin istasyonlar arasında **meşru olarak tutarsız** görülebildiği durum (engellenme,
  yansıtma farkı, geometri), az istasyon ve kurallara uyan sinsi saldırgan. Soru: "saldırgan yakalanmadan en fazla ne kadar
  zarar verebilir?" Katkı büyük olasılıkla yapay zekâdan değil bu analizden gelir.
