#!/usr/bin/env bash
# Dört ek deney (OLCUTLER8.md). Aşama 1: cadde sahnesi değişkenlerinin verisi (ekran kartı). Aşama 2 ayrı çalıştırılır.
# Çalıştırma: SIONNA_PY=<sionna-ortami>/Scripts/python.exe bash zincir9.sh     İlerleme: cikti/d8/durum.log
cd "$(dirname "$0")" || exit 1
mkdir -p cikti/d8
yaz() { echo "$1 $(date +%d.%m_%H:%M)" >> cikti/d8/durum.log; }
yaz "veri basladi"
for v in d1 s01 s06; do
  [ -f "cikti/veri8/$v/bitti" ] && continue
  if "${SIONNA_PY:?}" -X utf8 uret8.py "$v" > "cikti/uret8_$v.log" 2>&1; then yaz "veri $v bitti"; else yaz "HATA veri $v"; exit 1; fi
done
yaz "veri hepsi bitti"
