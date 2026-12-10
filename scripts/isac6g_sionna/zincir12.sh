#!/usr/bin/env bash
# OLCUTLER12.md zinciri: A eğitimi bitince (cikti/d12/f28_16_3_A.pt) duman denemesi, sonra önbellek, değerlendirme, karar.
# Çalıştırma: bash zincir12.sh      (en çok 3 iş parçacığı: her adım sırayla)      İlerleme: cikti/d12/durum.log
cd "$(dirname "$0")" || exit 1
mkdir -p cikti/d12
export OMP_NUM_THREADS=3
yaz() { echo "$1 $(date +%d.%m_%H:%M)" >> cikti/d12/durum.log; }
yaz "zincir basladi (A bekleniyor)"
until [ -f cikti/d12/f28_16_3_A.pt ]; do sleep 60; done
sleep 20
yaz "A egitimi bitti"
if DUMAN=1 python -X utf8 deney12.py onbellek > cikti/d12/duman_onbellek.log 2>&1 \
   && DUMAN=1 python -X utf8 deney12.py degerlendir > cikti/d12/duman_degerlendir.log 2>&1; then yaz "duman tamam"; else yaz "HATA duman"; exit 1; fi
rm -rf cikti/d12_duman
if python -X utf8 deney12.py onbellek > cikti/d12/onbellek.log 2>&1; then yaz "onbellek tamam"; else yaz "HATA onbellek"; exit 1; fi
if python -X utf8 deney12.py degerlendir > cikti/d12/degerlendir.log 2>&1; then yaz "degerlendirme tamam"; else yaz "HATA degerlendirme"; exit 1; fi
if python -X utf8 karar12.py > cikti/d12/karar.log 2>&1; then yaz "karar tamam"; else yaz "HATA karar"; exit 1; fi
