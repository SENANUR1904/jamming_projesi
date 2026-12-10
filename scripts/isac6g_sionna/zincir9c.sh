#!/usr/bin/env bash
# Munich (OLCUTLER9.md): veri (uret9.py) bitince değerlendirme. İlerleme: cikti/d8/durum.log
cd "$(dirname "$0")" || exit 1
yaz() { echo "$1 $(date +%d.%m_%H:%M)" >> cikti/d8/durum.log; }
until [ -f cikti/veri9/M1.bitti ]; do sleep 30; done
yaz "munich verisi hazir"
mkdir -p cikti/d9
if OMP_NUM_THREADS=1 python -X utf8 deney9.py M1 > cikti/d9/M1.log 2>&1; then yaz "munich deney bitti"; else yaz "HATA munich deney"; exit 1; fi
