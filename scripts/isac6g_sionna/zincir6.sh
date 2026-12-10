#!/usr/bin/env bash
# Yerinde eğitim zinciri (OLCUTLER5.md): veri (ekran kartı) + 3 tohum eğitim (işlemci, eşzamanlı) -> değerlendirme.
# Çalıştırma: SIONNA_PY=<sionna-ortami>/Scripts/python.exe bash zincir6.sh      İlerleme: cikti/d5/durum.log
cd "$(dirname "$0")" || exit 1
mkdir -p cikti/d5
yaz() { echo "$1 $(date +%d.%m_%H:%M)" >> cikti/d5/durum.log; }
yaz "basladi"
"${SIONNA_PY:?}" -X utf8 uret5.py > cikti/uret5_f28.log 2>&1 &
URET=$!
until [ -f cikti/veri5/f28/egitim_059.npz ]; do
  kill -0 "$URET" 2>/dev/null || { yaz "HATA uret"; exit 1; }
  sleep 20
done
yaz "egitim verisi uretildi"
IS=()
for t in 1 2 3; do
  OMP_NUM_THREADS=1 python -X utf8 egit5.py "$t" > "cikti/d5/egit_$t.log" 2>&1 &
  IS+=($!)
done
HATA=0
for i in "${IS[@]}"; do wait "$i" || HATA=1; done
[ "$HATA" = 0 ] || { yaz "HATA egitim"; exit 1; }
yaz "egitim bitti"
wait "$URET" || { yaz "HATA uret"; exit 1; }
yaz "uret bitti"
if OMP_NUM_THREADS=1 python -X utf8 deney5.py > cikti/d5/f28.log 2>&1; then yaz "deney bitti"; else yaz "HATA deney"; exit 1; fi
yaz "hepsi bitti"
