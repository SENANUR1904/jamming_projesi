#!/bin/bash
# 3 tohum + özet (veri zaten üretildi)
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for t in 1 2 3; do
  python -X utf8 deney.py $t > cikti/deney_$t.log 2>&1 || { echo "deney $t HATA $(date +%H:%M)" >> cikti/zincir.log; exit 1; }
  echo "tohum $t bitti $(date +%H:%M)" >> cikti/zincir.log
done
python -X utf8 deney.py ozet > cikti/deney_ozet.log 2>&1
echo "hepsi bitti $(date +%H:%M)" >> cikti/zincir.log
