#!/bin/bash
# Karışık eğitim (ikincil, OLCUTLER17.md): ana koşu (deney17.py) bitince başlar. Kesilirse yeniden çalıştırılabilir.
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1
durum() { echo "$1 $(date +%d.%m_%H:%M)" >> cikti/d17/durum.log; }
until grep -q "^bitti" cikti/d17/temel.log; do sleep 60; done
durum "ana koşu bitti"
[ -f cikti/d17/karisik_egitim.npz ] || { python -X utf8 karisik17.py veri > cikti/d17/karisik_veri.log 2>&1 && durum "veri tamam" || { durum "veri HATA"; exit 1; }; }
for t in 1 2 3; do python -X utf8 karisik17.py egit $t > cikti/d17/karisik_egit_$t.log 2>&1 & done
wait
durum "egitim tamam"
[ -f cikti/d17/karisik.json ] || { python -X utf8 karisik17.py degerlendir > cikti/d17/karisik.log 2>&1 && durum "degerlendirme tamam" || { durum "degerlendirme HATA"; exit 1; }; }
durum "bitti"
