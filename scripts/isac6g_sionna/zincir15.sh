#!/bin/bash
# Klasik CFAR ayarı (0,01 ölçütü) ve değerlendirmesi (OLCUTLER15.md). Kesilirse yeniden çalıştırılabilir (parça sonuçları saklanır).
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1
mkdir -p cikti/d15
durum() { echo "$1 $(date +%d.%m_%H:%M)" >> cikti/d15/durum.log; }
[ -f cikti/d15/ayar_a1.json ] || { python -X utf8 ayar15.py a1 > cikti/d15/ayar_a1.log 2>&1 && durum "ayar a1 tamam" || { durum "ayar a1 HATA"; exit 1; }; }
[ -f cikti/d15/ayar_secilen.json ] || { python -X utf8 ayar15.py a2 > cikti/d15/ayar_a2.log 2>&1 && durum "ayar a2 tamam" || { durum "ayar a2 HATA"; exit 1; }; }
[ -f cikti/d15/temel.json ] || { python -X utf8 deney15.py > cikti/d15/temel.log 2>&1 && durum "degerlendirme tamam" || { durum "degerlendirme HATA"; exit 1; }; }
durum "bitti"
