#!/usr/bin/env bash
# OLCUTLER13.md: mimari duyarlılığı. Eğitim (3 tohum x 2 mimari), sonra değerlendirme. En fazla 3 iş parçacığı/işçi.
# İlerleme: cikti/d13/durum.log
cd "$(dirname "$0")" || exit 1
mkdir -p cikti/d13
yaz() { echo "$1 $(date +%d.%m_%H:%M)" >> cikti/d13/durum.log; }
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
yaz "basladi"
for t in 1 2 3; do
  if python -X utf8 egit13.py "$t" >> cikti/d13/egit.log 2>&1; then yaz "egitim tohum $t bitti"; else yaz "HATA egitim $t"; exit 1; fi
done
yaz "egitim hepsi bitti"
