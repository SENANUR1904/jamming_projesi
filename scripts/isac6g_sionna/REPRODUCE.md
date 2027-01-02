# Yeniden üretim rehberi (H4: kod ve veri paketi)

Bu dosya `scripts/isac6g_sionna/` içindeki deneylerin (1-28) nasıl yeniden çalıştırılacağını, repoda **ne olduğunu ve ne olmadığını** söyler. Bir şey denenmediyse "denenmedi" diye yazılmıştır.

## 1. Repoda ne var, ne yok

| Var | Yok (yalnız yazarın diskinde, `cikti/`, toplam ~46 GB, git dışı) |
|---|---|
| Tüm betikler (`uret*.py`, `deney*.py`, `karar*.py`, `skor22.py`, `ozellik28.py`, ...) | Üretilmiş sahneler: `cikti/veri3` 8,2 GB, `cikti/veri24` 4,1 GB |
| Her deneyin ön kayıtlı ölçütü (`OLCUTLERn.md`) ve sonucu (`SONUCn.md`), `DENEY_OZET_TABLOSU.md`, `ON_KAYIT_KANITI.md` | Sahne başına dedektör skorları: `cikti/d22` 1,1 GB, `cikti/d24` 859 MB, `cikti/d28` 310 MB |
| **Donmuş ağ ağırlıkları ve ayar dosyaları: `donmus/` (1,3 MB, `SHA256SUMS` ile)** | Ham çıktı günlükleri, ara önbellekler |

Sahne başına skor dosyalarının (ve isterseniz sahnelerin) bir veri deposuna (ör. Zenodo) yüklenmesi kararı henüz verilmedi. Yüklenene kadar hakem tablolara sahneleri yeniden üreterek ulaşabilir (bölüm 4).

## 2. Ortamlar (üç ayrı ortam kullanıldı)

| Ortam | Ne için | Sürümler |
|---|---|---|
| Sistem Python 3.12.1 (`OMP_NUM_THREADS=1`) | dedektörler, `deney*.py`, `karar*.py`, `skor22.py` | numpy 1.26.4, scipy 1.13.1, pandas 2.2.2, torch 2.5.1+cpu |
| Torch CUDA ortamı | GPU gecikme ölçümü (deney 23), isteğe bağlı hız | torch 2.5.1+cu124, numpy 1.26.4 |
| Sionna RT ortamı | yalnız sahne üretimi (`uret*.py`) | sionna-rt 2.2.0, mitsuba 3.9.1, drjit 1.5.0, numpy 2.5.4, scipy 1.18.1 |

Tüm dedektör/karar betikleri en fazla 3 işçi kullanır. `DUMAN=1` ortam değişkeni, 1 parçalık hata arama çalıştırmasıdır (sayıları kullanılmaz).

## 3. Donmuş ağları ve ayarları yerine koyma

Ağlar (8 tohum, `ag_genel`, 37.857 parametre) ve uyarlanabilir/klasik dedektör ayarları **bir kez** belirlenmiş ve sonraki deneylerde değiştirilmemiştir. Betikler bunları `cikti/` altında arar. Repodaki kopyaları yerine koymak için (`scripts/isac6g_sionna/` içinden):

```
mkdir -p cikti && cp -r donmus/* cikti/
cd donmus && sha256sum -c SHA256SUMS      # 12 dosya, hepsi OK olmalı
```

| Dosya | İçerik | Nerede kullanılır |
|---|---|---|
| `d2/f28_16_{1..8}_ag_genel.pt` | sokak sahnesi, 16 anten, 28 GHz, 8 tohum | deney 16, 22, 24-28 |
| `d22/ayar_son.json` | 4 uyarlanabilir dedektörün 0,01 noktasındaki son ayarı | deney 22, 24-28 |
| `d22/ayar_secilen.json`, `d11/ayar_secilen.json`, `d14/ayar_secilen.json` | önceki ayar turları (0,03 noktası) | deney 11, 14, 16, 22 |

Ağları **yeniden eğitmek** isterseniz: tohum 1-3 `python -X utf8 deney2.py f28 16 <tohum>`, tohum 4-8 `python -X utf8 egit8.py`. Yeniden eğitimin aynı ağırlıkları vereceği **denenmedi**; yayımlanan tablolar `donmus/` içindeki ağırlıklarla üretilmiştir.

## 4. Yeniden üretim sırası (kanıt zinciri)

Sahne üretimi Sionna ortamında, gerisi sistem Python'unda çalışır.

| Adım | Komut (`scripts/isac6g_sionna/` içinden) | Üretir |
|---|---|---|
| Sahneler, deney 3/22 (veri3) | `python -X utf8 uret3.py f28` | `cikti/veri3/f28` |
| Sahneler, doğrulayıcı deney 24 (veri24, **yeni tohum**) | `python -X utf8 uret24.py f28` | `cikti/veri24/f28` |
| Deney 22 (ayarlı dedektörler, 7 koşul) | `python -X utf8 deney22.py`, sonra `karar22.py` | `cikti/d22/temel.json` |
| Deney 24 (doğrulayıcı) | `python -X utf8 deney24.py`, sonra `karar24.py` | `cikti/d24/skor_*.pkl`, karar |
| Deney 25 (tek sabit yapılandırma) | `python -X utf8 karar25.py` (deney 24 skorlarını okur) | `cikti/d25` |
| Deney 26 (darbeli yapı, Doppler şeridi; veri24'ün ilk 6 test parçası, `cikti/d24/skor_kal.pkl` gerekir) | `python -X utf8 deney26.py`, sonra `karar26.py` | `cikti/d26` |
| Deney 27 (tam hat bootstrap) | `python -X utf8 skor22.py`, sonra `karar27.py` | `cikti/d22/skor_*.pkl`, `cikti/d27` |
| Deney 28 (hayalet ayrımı; deney 24'ün veri24'ünü ve deney 22/24 skorlarını kullanır) | `python -X utf8 ozellik28.py`, `deney28.py`, `karar28.py` | `cikti/d28` |

Notlar:
- Deney 22'nin önbelleği (`cikti/d22/deney_tmp`) deney 27'nin `skor22.py` adımı için gereklidir; `skor22.py` eksikse yeniden hesaplamaya girmez, hata verir.
- Her deneyin ayrıntıları, hangi veriyi okuduğu ve beklenen çıktılar ilgili betiğin ilk satırlarındaki açıklamadadır ve `OLCUTLERn.md` dosyasındadır.
- Deney 28 (55 dakika, 3 işçi) dışındaki koşu sürelerini bu dosyaya yazmadım, çünkü hepsi kayıtlı değil.
- Deney 18 (ölçülmüş 77 GHz FMCW verisi): veri Zenodo 21933926'dadır (CC BY 4.0), repoda yoktur. `gercek18.py` içindeki `VERI` yolu kendi indirdiğiniz klasöre çevrilmelidir. Bu, OFDM-ISAC'ın doğrulaması değil, hat kontrolüdür (`SONUC18.md`).

## 5. Ön kayıt kanıtı

Her `OLCUTLERn.md` dosyası, ilgili dedektörler çalıştırılmadan önce yazılmıştır. **Deney 24, 26, 27 ve 28'de** ölçüt ve kod, sonuç görülmeden önce **ayrı bir commit ve push** ile gönderilmiştir (GitHub sunucu zamanı; sonuç commit'i sonradandır: `git log -- OLCUTLERn.md SONUCn.md`). Deney 22 ve 23'te ölçüt ve sonuç **aynı commit'tedir** (2cde3b3), yani ayrı sunucu zamanı yoktur. Deney 25 zaten keşifsel yeniden çözümlemedir. Deney 1-21 için kanıt yalnız yerel kayıtlardır; sınırları `ON_KAYIT_KANITI.md` içinde dürüstçe yazılıdır.

## 6. Denenmeyenler ve bilinen sınırlar

- Boş bir bilgisayarda, bu rehberi baştan sona izleyerek **uçtan uca** yeniden üretim denenmedi.
- Sionna ışın izleme çıktısının farklı makine/sürümde bit düzeyinde aynı çıkacağı doğrulanmadı. Aynı makinede deney 28, deney 24'ün ilk 200 yanlış tepe skorunu sahnelerin %100'ünde birebir yeniden üretti (`SONUC28.md`).
- Deney 25 ve 27 yeni veri üretmez; deney 24 ve 22 verisinin keşifsel yeniden çözümlemesidir (`DENEY_OZET_TABLOSU.md`).
