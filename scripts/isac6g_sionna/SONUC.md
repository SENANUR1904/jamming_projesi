# Sionna RT ile sınama: sonuç (2 Aralık 2026)

Ölçütler: [OLCUTLER.md](OLCUTLER.md). Kod: `uret.py` (sahne), `deney.py` (dedektörler). 3 tohum. Benzetimdir, ölçüm değil.
Tohumlar gürültü, jammer çekimi ve ağ başlangıcını değiştirir; yankı geometrileri tüm tohumlarda aynıdır.

## Ölçütlere göre

| Ölçüt | Sonuç |
|---|---|
| G0 | Geçti: karıştırmasız en iyi klasik yakalama %73,9 (aralık %20-%90) |
| S0 | Geçti: ağ >= CA-CFAR - 5 puan, iki ön işlemde de |
| K1 | **Sağlanmadı: katkı yok.** Altı jamming türünün altısında da ağ en iyi klasikten geride (-0,6 ile -2,4 puan) |
| K2 | **Uygulanmadı** (ağ eğitim sahnesinde bile önde değil; ikinci sahne sonucu değiştirmez) |

## Eşit yanlış tespitte hedef yakalama (3 tohum ortalaması)

| Koşul | En iyi klasik | En iyi ağ | Fark (puan) |
|---|---:|---:|---:|
| Saldırısız | %73,9 | %73,9 | -0,1 |
| Geniş bant | %56,6 | %55,5 | -1,2 |
| Kısmi bant | %59,4 | %57,0 | -2,4 |
| Darbeli | %56,9 | %55,1 | -1,8 |
| Ton | %61,1 | %59,3 | -1,8 |
| Menzil şeridi | %71,5 | %70,9 | -0,6 |
| Doppler şeridi | %68,7 | %67,7 | -1,0 |

Tohum bazında 21 çiftin 19'unda ağ geride. Tek sabit yapılandırmada (satır-sütun ön işlemi) ağ, komşu toplamalı CFAR'ın 1,2-2,6 puan
önündedir; ama sık örneklemeli klasik dedektör bu farkı kapatır.

## Notlar

- Önceki basit benzetimde ağ güçlendirilmiş klasiğin 1,2-5,0 puan önündeydi; bu sahnede fark yok. Nedeni sınanmadı. Olası
  açıklamalar (kanıtsız): hedeflerin çoğu yakın ve güçlü; sahne fazladan öğrenilebilir yapı sunmuyor.
- Önceki deneydeki gibi genel beyazlatma, darbeli ve şeritli jammer'da yanlış alarm denetimini yitiriyor; satır-sütun beyazlatma düzeltiyor.
- Sınırlar: tek sahne, sabit saçılma katsayısı, durağan çevre mükemmel bastırılır, donanım bozulması yok, hayalet yankılar yanlış tespit sayılır.
