# SONUC14 — Klasik CFAR'ın eğitim sahnelerinde ayarlanması (deney 14)

Ön kayıt: OLCUTLER14.md. Kodlar: cfar14.py, ayar14.py, deney14.py, zincir14.sh. Çıktı: cikti/d14/ (temel.json, ayar_secilen.json).
Süre: ~30 dk (21:49–22:19). Bu raporu ana oturum cikti/d14 kayıtlarından yazdı.

## Ne yapıldı
- Klasik CFAR için 120 ayarlık uzay (ön işlem, pencere/koruma, komşu birleştirme, tip CA/GO/SO/OS50/OS75) yalnız eğitim sahnelerinde tarandı
  (aşama 1: egitim_000-001, aşama 2: taze egitim_004-007); aile başına en iyi ayar donduruldu.
- Seçim ölçütü: dört ana koşulda ortalama yakalama, **0,03 yanlış alarm/harita** düzeyinde.
- Değerlendirme: ağ (8 tohum) ile havuz h6 (6 eski) / h10 (+4 ayarlı uyarlanabilir) / h14 (+4 ayarlı klasik); ölçüt 0,01 yanlış alarm/harita.

## Seçilen ayarlar (ön işlem | pencere | koruma | tip | komşu)
CA: genel|21|9|CA|evet; GO: satır_sütun|15|7|GO|evet; SO: satır_sütun|11|5|SO|evet; OS: satır_sütun|11|5|OS75|evet.

## Sonuç (0,01 yanlış alarm, koşul "kal")
| dedektör | yakalama % |
|---|---|
| eski en iyi klasik (komşu satır-sütun) | 57,4 |
| ayarlı CA / GO / OS / SO | 40,2 / 42,6 / 37,1 / 32,2 |
| ayarlı AMF (deney 11) | 64,0 |

h14 sonuçları h10 ile **birebir aynı**: ayarlı klasikler hiçbir koşulda havuzun en iyisi olmadı.

Ağ farkı D (8 tohum, h14 = h10): test +4,9 [+0,6; +9,7]; geniş bant +8,8 [+3,2; +12,8]; kısmi bant +5,5 [−0,2; +10,0]; ton +5,3 [+0,8; +10,1].
G (klasik 0,1→0,01 düşüşü): h6 14,8; h10 = h14 = 8,8.
S kuralı: 2/4 (geniş bant ve ton) → "kısmen korunuyor" (deney 11 ile aynı).

## Beklenti
Ön kayıtta ayarlı klasiklerin 0,01'de %58–64 vermesini bekledim (tuttu: P(kısmen)≈%50 bölgesine düştü). **Tutmadı:** ayarlı klasikler %32–43 çıktı, eski en iyinin altında.

## Sınırlar (dürüst)
- Ayar 0,03'te seçildi, değerlendirme 0,01'de: ayarın 0,01'e taşınmaması olası bir neden (doğrulanmadı) → deney 15 bu tutarsızlığı kapatmak için yeniden seçimi 0,01'de yapar.
- Ayar kümesi küçük (aşama 2: koşul başına 200 sahne); 0,01'de tek bir sahnenin ağırlığı büyük, seçim gürültülü olabilir.
- Yalnız tek-hedef-yakalama ölçütü ve tek bozucu ailesi; simülasyon.
