#!/usr/bin/env bash
# Kampüsün öbür yolları (OLCUTLER6.md): veri (ekran kartı) sürerken biten noktalar sırayla değerlendirilir.
# Çalıştırma: SIONNA_PY=<sionna-ortami>/Scripts/python.exe bash zincir7.sh      İlerleme: cikti/d6/durum.log
cd "$(dirname "$0")" || exit 1
mkdir -p cikti/d6
yaz() { echo "$1 $(date +%d.%m_%H:%M)" >> cikti/d6/durum.log; }
yaz "basladi"
"${SIONNA_PY:?}" -X utf8 uret6.py > cikti/uret6_f28.log 2>&1 &
URET=$!
for n in y1 y2 y3 y4; do
  [ -f "cikti/d6/$n.json" ] && continue          # yeniden başlatmada bitmiş nokta atlanır (json yalnız sonda yazılır)
  until [ -f "cikti/veri6/$n.bitti" ]; do
    kill -0 "$URET" 2>/dev/null || { [ -f "cikti/veri6/$n.bitti" ] || { yaz "HATA uret $n"; exit 1; }; }
    sleep 20
  done
  yaz "$n verisi hazir"
  if OMP_NUM_THREADS=1 python -X utf8 deney6.py "$n" > "cikti/d6/$n.log" 2>&1; then yaz "$n deney bitti"; else yaz "HATA deney $n"; exit 1; fi
done
if python -X utf8 karar6.py > cikti/d6/karar.log 2>&1; then yaz "hepsi bitti"; else yaz "HATA karar"; exit 1; fi
