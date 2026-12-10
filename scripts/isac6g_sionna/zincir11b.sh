#!/bin/bash
# OLCUTLER11: donmuş ayarlarla değerlendirme (3 işçi + ana süreçte 3 torch iş parçacığı, sırayla çalışır)
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p cikti/d11
python -X utf8 deney11.py > cikti/d11/temel.log 2>&1
echo bitti > cikti/d11/temel_bitti.txt
