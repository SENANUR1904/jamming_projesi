# Pilot sonucu: jamming altında yapay zekâlı hedef tespiti (30 Kasım 2026)

Ölçütler: [OLCUTLER.md](OLCUTLER.md). Kod: `pilot.py`; sonradan eklenen kontrol: `beyazlatma.py`. 3 tohum.
Basit NumPy benzetimi (3GPP kanal modeli değil), küçük ağ (4 evrişim katmanı, 16 kanal, işlemcide 10 tur).

## Ölçütlere göre

| Ölçüt | Sonuç |
|---|---|
| S0: saldırısız yakalama ağ >= CA-CFAR - 5 puan | Geçti: ağ %35,5, CA-CFAR %28,9 |
| P1: ağın yanlış tespiti hedefin 2 katını aşıyor | Evet, altı ailenin altısında. **Ama ölçüt hatalı kuruldu:** klasik CFAR da aşıyor |
| P2: eşit yanlış tespitte ağ >= 5 puan iyi | Yalnız menzil şeridinde (+7,4 puan; mutlak yakalama %7) |
| P3: ağın saldırı uyarısı >= 10 puan iyi | **Hayır**; klasik testler %85-100, ağ daha düşük |

## Sonradan yapılan kontrol: klasik tarafa uzamsal beyazlatma

Tek noktadan gelen jammer 4 antende bağlıdır; antenler toplanıp geçilince gürültü dağılımı değişir. Pilot, klasik
tarafa bunun en temel çaresini koymamıştı.

| Koşul | Yanlış tespit / harita: ağ | beyazlatma + CFAR | Yakalama: ağ | beyazlatma + CFAR |
|---|---:|---:|---:|---:|
| Saldırısız | 0,09 | 0,11 | %36 | %32 |
| Geniş bant | 1,91 | 0,07 | %5 | %23 |
| Kısmi bant | 3,07 | 0,07 | %7 | %23 |
| Darbeli | 4,38 | 0,47 | %14 | %25 |
| Ton | 0,73 | 0,08 | %11 | %24 |
| Menzil şeridi | 7,28 | 6,99 | %36 | %30 |
| Doppler şeridi | 22,57 | 9,68 | %38 | %31 |

(Hedef yanlış tespit 0,1. Ağ ve beyazlatma ayrı sahne örneklerinde, aynı üretim kurallarıyla ölçüldü.)

## Karar

**Yön bırakıldı.** Öğrenme içermeyen bir ders kitabı ön işlemi, düz jammer'larda ağdan hem daha az yanlış alarm veriyor
hem daha çok hedef buluyor. Ağın tek üstünlüğü saldırısız durumda yaklaşık 4-5 puan.

Denenmeyenler: beyazlatılmış girdiyle eğitilen ağ (bilinen ön işlem + ağ olurdu); şeritli jammer için satır/sütun boyunca
CFAR ya da yerel kovaryans.

---

# İkinci deney: aynı ön işlemle klasik dedektör ve daha güçlü ağ (1 Aralık 2026)

Ölçütler ve sapmalar: [OLCUTLER_2.md](OLCUTLER_2.md). Kod: `ikinci.py`, `ikinci_onar.py`, `guclu_klasik.py`.
3 tohum. Sayılar **eşit yanlış tespitte** (harita başına 0,1) hedef yakalama; her sütunda ilgili seçeneklerin iyisi.

| Koşul | İlk klasik | Güçlendirilmiş klasik | Ağ (yalnız normalle) | Ağ - güçlendirilmiş klasik | Üst sınır ağı* |
|---|---:|---:|---:|---:|---:|
| Saldırısız | %31,6 | %41,0 | %45,7 | +4,7 | %39,9 |
| Geniş bant | %27,0 | %33,3 | %36,8 | +3,5 | %26,2 |
| Kısmi bant | %26,4 | %32,8 | %37,2 | +4,4 | %26,4 |
| Darbeli | %23,3 | %28,2 | %29,3 | +1,2 | %29,1 |
| Ton | %26,6 | %34,8 | %38,3 | +3,5 | %32,2 |
| Menzil şeridi | %27,9 | %35,8 | %40,8 | +5,0 | %39,9 |
| Doppler şeridi | %25,9 | %32,6 | %36,9 | +4,2 | %35,4 |

\* Jamming'i eğitimde görür ama yalnız satır-sütun girdisi kullanır; bu yüzden düz jammer'larda geride.

**Ölçütler.** S0 geçti. Q1, ilk klasik yönteme karşı biçimsel olarak **geçti** (altı ailede +6 ile +13 puan).
Güçlendirilmiş klasik yönteme karşı aynı ölçüt **sağlanmaz** (en çok bir aile 5 puana ulaşıyor). Q3: satır-sütun
beyazlatma, şeritli jammer'da klasik yöntemin yanlış tespitini 7-9'dan harita başına 0,1'e indiriyor.

**Yorum.** İlk klasik yönteme karşı görülen farkın büyük kısmı o yöntemin eksikliğinden geliyordu. Ağın geriye kalan
üstünlüğü küçük (1-5 puan), tohumlar arasında çoğunlukla aynı yönde. Klasik taraf ayarlanmadı; daha iyi bir klasik
dedektör farkı daha da azaltabilir (denenmedi). Basit benzetim; 3GPP kanal modeli ve donanım bozulması yok.
