#!/usr/bin/env bash
# Kampüs sınaması zinciri (OLCUTLER4.md): kampüs verisi (ekran kartı) -> değerlendirme (işlemci).
# Çalıştırma: SIONNA_PY=<sionna-ortami>/Scripts/python.exe bash zincir5.sh      İlerleme: cikti/d4/durum.log
cd "$(dirname "$0")" || exit 1
mkdir -p cikti/d4
yaz() { echo "$1 $(date +%d.%m_%H:%M)" >> cikti/d4/durum.log; }
yaz "basladi"
if "${SIONNA_PY:?}" -X utf8 uret4.py > cikti/uret4_f28.log 2>&1; then yaz "uret bitti"; else yaz "HATA uret"; exit 1; fi
if OMP_NUM_THREADS=1 python -X utf8 deney4.py > cikti/d4/f28.log 2>&1; then yaz "deney bitti"; else yaz "HATA deney"; exit 1; fi
yaz "hepsi bitti"
