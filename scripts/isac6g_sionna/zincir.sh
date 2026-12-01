#!/bin/bash
# Sionna deneyinin tamamı: üretim bitsin -> jammer kanallarını 7000'e tamamla -> 3 tohum -> özet
cd "$(dirname "$0")"
while powershell -NoProfile -Command "if (Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { \$_.CommandLine -match 'uret.py' }) { exit 0 } else { exit 1 }"; do sleep 60; done
echo "üretim 1. tur bitti $(date +%H:%M)" > cikti/zincir.log
"${SIONNA_PY:?SIONNA_PY: Sionna RT kurulu ortamın python yolunu verin}" -X utf8 uret.py >> cikti/uret.log 2>&1 || { echo "uret HATA" >> cikti/zincir.log; exit 1; }
echo "üretim tamam $(date +%H:%M)" >> cikti/zincir.log
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for t in 1 2 3; do
  python -X utf8 deney.py $t > cikti/deney_$t.log 2>&1 || { echo "deney $t HATA" >> cikti/zincir.log; exit 1; }
  echo "tohum $t bitti $(date +%H:%M)" >> cikti/zincir.log
done
python -X utf8 deney.py ozet > cikti/deney_ozet.log 2>&1
echo "hepsi bitti $(date +%H:%M)" >> cikti/zincir.log
