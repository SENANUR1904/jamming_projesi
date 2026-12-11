#!/bin/bash
# Deney 20 zinciri (OLCUTLER20.md). CPU akışı: D20 verisi, sonra yeni ortam koşulları. GPU akışı: eğitimler. Sonda: kalibrasyon + değerlendirme.
cd "$(dirname "$0")"
PY=/c/Users/Nurhat/torch-gpu-venv/Scripts/python.exe
L=cikti/d20
mkdir -p $L
( $PY -X utf8 karisik20.py veri_d > $L/veri_d.log 2>&1 ; $PY -X utf8 karisik20.py yeni > $L/yeni.log 2>&1 ) &
CPU=$!
(
  for a in T20 c1 c2 c3 c4 c5 c6 c7 TRa TRb; do $PY -X utf8 karisik20.py egit $a 1 >> $L/egit.log 2>&1; done
  for t in 2 3; do $PY -X utf8 karisik20.py egit T20 $t >> $L/egit.log 2>&1; done
  for t in 1 2 3; do $PY -X utf8 karisik20.py egit D20 $t >> $L/egit.log 2>&1; done
  $PY -X utf8 karisik20.py secim > $L/secim.log 2>&1
  if $PY -c "import json,sys; s=json.load(open('$L/secilen.json')); sys.exit(0 if s['H20'] else 1)"; then
    for t in 1 2 3; do $PY -X utf8 karisik20.py egit H20 $t >> $L/egit.log 2>&1; done
  fi
  for t in 1 2 3; do $PY -X utf8 karisik20.py egit TR20 $t >> $L/egit.log 2>&1; done
) &
GPU=$!
wait $GPU; wait $CPU
$PY -X utf8 karisik20.py kalibrasyon > $L/kalibrasyon.log 2>&1
$PY -X utf8 karisik20.py degerlendir > $L/degerlendir.log 2>&1
echo BITTI > $L/zincir.done
