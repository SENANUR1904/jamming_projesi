#!/usr/bin/env bash
# Doğrulama deneyi zinciri (OLCUTLER3.md): yeni sahne (ekran kartı) -> değerlendirme (işlemci).
# Çalıştırma: SIONNA_PY=<sionna-ortami>/Scripts/python.exe bash zincir4.sh      İlerleme: cikti/d3/durum.log
cd "$(dirname "$0")" || exit 1
mkdir -p cikti/d3
yaz() { echo "$1 $(date +%d.%m_%H:%M)" >> cikti/d3/durum.log; }
uret() {
  if "${SIONNA_PY:?}" -X utf8 uret3.py "$1" > "cikti/uret3_$1.log" 2>&1; then yaz "uret $1 bitti"; else yaz "HATA uret $1"; return 1; fi
}
sina() {
  if OMP_NUM_THREADS=1 python -X utf8 deney3.py "$1" > "cikti/d3/$1.log" 2>&1; then yaz "deney $1 bitti"; else yaz "HATA deney $1"; fi
}
yaz "basladi"
uret f28 || exit 1
uret f7 &
F7=$!
sina f28
if wait "$F7"; then sina f7; fi
yaz "hepsi bitti"
