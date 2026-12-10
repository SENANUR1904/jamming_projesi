#!/bin/bash
# OLCUTLER19: veri (CPU, 4 işçi) ve eğitim (GPU) iki akışta; sonra koşul önbelleği ve değerlendirme.
cd "$(dirname "$0")"
PY=/c/Users/Nurhat/torch-gpu-venv/Scripts/python.exe
export OMP_NUM_THREADS=1 PYTHONUNBUFFERED=1
ARMLAR="B T L_darbeli L_doppler L_chirp"
mkdir -p cikti/d19
( for a in $ARMLAR; do $PY -X utf8 karisik19.py veri $a; done ) > cikti/d19/veri.log 2>&1 &
V=$!
( for a in $ARMLAR; do for t in 1 2 3; do $PY -X utf8 karisik19.py egit $a $t; done; done ) > cikti/d19/egit.log 2>&1 &
E=$!
wait $V
$PY -X utf8 karisik19.py kosul > cikti/d19/kosul.log 2>&1
wait $E
$PY -X utf8 karisik19.py degerlendir > cikti/d19/degerlendir.log 2>&1
echo bitti > cikti/d19/bitti.txt
