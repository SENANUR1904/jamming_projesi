"""OLCUTLER16 işlerini en fazla 4 'işçi birimi' ile sırayla başlatır (gen = 1 birim, değerlendirme = 2 işçi = 2 birim). Yalnız standart kütüphane.
Normal Python:  python -X utf8 sched16.py [NPARCA]     Kesilirse yeniden çalıştırılabilir (biten işler atlanır, parça önbelleği sürer).
"""
import os
import pathlib
import subprocess
import sys
import time

KOK = pathlib.Path(__file__).resolve().parent
SIONNA = r"C:\Users\Nurhat\sionna-rt-venv\Scripts\python.exe"
NPARCA = sys.argv[1] if len(sys.argv) > 1 else "6"
V16 = KOK / "cikti" / "veri16"
D16 = KOK / "cikti" / "d16"
env_ = dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")

# (ad, birim, bagimlilik dosyasi, bitti dosyasi, komut, ek ortam)
IS = []
for e, mod in (("E1", "sokak"), ("F1", "sokak"), ("A1", "kendi"), ("K1", "sokak"), ("A1", "sokak")):         # 2. sürüm: A1'de sokak gürültüsüyle tepe SNR -1,3 dB, bu yüzden önce SNR eşlemeli
    IS.append((f"deney_{e}_{mod}", 2, V16 / f"{e}.bitti", D16 / f"{e}_{mod}.json", [sys.executable, "-X", "utf8", "deney16.py", e, mod],
               {"ISCI": "2", "NPARCA": NPARCA}, D16 / f"{e}_{mod}.log"))

calisan = {}
dis = []     # dışarıdan başlatılmış
while True:
    for ad in list(calisan):
        if calisan[ad][0].poll() is not None:
            print(time.strftime("%H:%M:%S"), ad, "bitti, çıkış", calisan[ad][0].returncode, flush=True)
            del calisan[ad]
    kullanilan = sum(b for _, b, f in dis if not f.exists()) + sum(v[1] for v in calisan.values())
    kalan = [i for i in IS if not i[3].exists() and i[0] not in calisan]
    if not kalan and not calisan:
        break
    for ad, birim, dep, bitti, komut, ek, log in kalan:
        if dep is not None and not dep.exists():
            continue
        if kullanilan + birim > 4:
            continue
        pr = subprocess.Popen(komut, cwd=KOK, env=dict(env_, **ek), stdout=open(log, "a"), stderr=subprocess.STDOUT)
        calisan[ad] = (pr, birim)
        kullanilan += birim
        print(time.strftime("%H:%M:%S"), "başladı", ad, flush=True)
    time.sleep(20)
print("hepsi bitti", flush=True)
