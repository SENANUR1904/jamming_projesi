#!/usr/bin/env bash
# OLCUTLER10: koşul A (d1, gürültü düşük) ve B (veri3, gürültü yüksek) sırayla; en çok 3 işçi. İlerleme: cikti/d10/durum.log
cd "$(dirname "$0")" || exit 1
mkdir -p cikti/d10
yaz() { echo "$1 $(date +%d.%m_%H:%M)" >> cikti/d10/durum.log; }
export OMP_NUM_THREADS=1
yaz "basladi"
for n in A B A2 B2; do
  [ -f "cikti/d10/$n.json" ] && continue
  if python -X utf8 deney10.py "$n" > "cikti/d10/$n.log" 2>&1; then yaz "$n bitti"; else yaz "HATA $n"; exit 1; fi
done
if python -X utf8 karar10.py > cikti/d10/karar.log 2>&1; then yaz "hepsi bitti"; else yaz "HATA karar"; exit 1; fi
