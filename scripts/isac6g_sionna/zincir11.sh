#!/bin/bash
# OLCUTLER11: ayar aşama 1 -> aşama 2 (en fazla 3 işçi, her biri tek iş parçacığı)
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p cikti/d11
python -X utf8 ayar11.py a1 > cikti/d11/ayar_a1.log 2>&1 && python -X utf8 ayar11.py a2 > cikti/d11/ayar_a2.log 2>&1
echo bitti > cikti/d11/ayar_bitti.txt
