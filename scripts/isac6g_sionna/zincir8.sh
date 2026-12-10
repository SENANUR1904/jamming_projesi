#!/usr/bin/env bash
# Tek baz istasyonlu kampüs (OLCUTLER7.md): veri (ekran kartı) sürerken biten yollar sırayla değerlendirilir.
# Çalıştırma: SIONNA_PY=<sionna-ortami>/Scripts/python.exe bash zincir8.sh      İlerleme: cikti/d7/durum.log
cd "$(dirname "$0")" || exit 1
mkdir -p cikti/d7
yaz() { echo "$1 $(date +%d.%m_%H:%M)" >> cikti/d7/durum.log; }
yaz "basladi"
"${SIONNA_PY:?}" -X utf8 uret7.py > cikti/uret7_f28.log 2>&1 &
URET=$!
for n in R1 R2 R3 R4 R5; do
  [ -f "cikti/d7/$n.json" ] && continue          # yeniden başlatmada bitmiş yol atlanır (json yalnız sonda yazılır)
  until [ -f "cikti/veri7/$n.bitti" ]; do
    kill -0 "$URET" 2>/dev/null || { [ -f "cikti/veri7/$n.bitti" ] || { yaz "HATA uret $n"; exit 1; }; }
    sleep 20
  done
  yaz "$n verisi hazir"
  if OMP_NUM_THREADS=1 python -X utf8 deney7.py "$n" > "cikti/d7/$n.log" 2>&1; then yaz "$n deney bitti"; else yaz "HATA deney $n"; exit 1; fi
done
if python -X utf8 karar7.py > cikti/d7/karar.log 2>&1; then yaz "hepsi bitti"; else yaz "HATA karar"; exit 1; fi
