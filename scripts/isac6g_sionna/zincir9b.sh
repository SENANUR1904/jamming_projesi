#!/usr/bin/env bash
# Dört ek deney, aşama 2 (OLCUTLER8.md): değerlendirmeler. Veri (zincir9.sh) ve tohum 4-8 eğitimi (egit8.py) bitince çalışır.
# Çalıştırma: bash zincir9b.sh      İlerleme: cikti/d8/durum.log
cd "$(dirname "$0")" || exit 1
mkdir -p cikti/d8
yaz() { echo "$1 $(date +%d.%m_%H:%M)" >> cikti/d8/durum.log; }
yaz "deger basladi"
for t in 4 5 6 7 8; do
  until [ -f "cikti/d2/f28_16_${t}_ag_genel.pt" ]; do sleep 30; done
done
yaz "ağlar hazir"
for v in temel d1 s01 s06; do
  [ -f "cikti/d8/$v.json" ] && continue
  if [ "$v" != "temel" ]; then
    until [ -f "cikti/veri8/$v/bitti" ]; do sleep 30; done
  fi
  if OMP_NUM_THREADS=1 python -X utf8 deney8.py "$v" > "cikti/d8/$v.log" 2>&1; then yaz "$v deney bitti"; else yaz "HATA deney $v"; exit 1; fi
done
yaz "deger hepsi bitti"
