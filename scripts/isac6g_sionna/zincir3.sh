#!/bin/bash
# Anten/bant deneyi: veri hazır oldukça başlar; önce tüm yapılandırmaların 1. tohumu.
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p cikti/d2
for t in 1 2 3; do
  for y in "f28 4" "f28 16" "f7 4" "f7 16" "f28 8"; do
    set -- $y
    until grep -q "$1 bitti" cikti/uret2.durum 2>/dev/null; do sleep 60; done
    if [ ! -s cikti/d2/${1}_${2}_${t}.json ]; then
      if python -X utf8 deney2.py $1 $2 $t > cikti/d2/${1}_${2}_${t}.log 2>&1; then
        echo "$1 $2 $t bitti $(date +%d.%m_%H:%M)" >> cikti/d2/durum.log
      else
        echo "HATA $1 $2 $t $(date +%H:%M)" >> cikti/d2/durum.log
      fi
    fi
  done
done
echo "hepsi bitti $(date +%d.%m_%H:%M)" >> cikti/d2/durum.log
