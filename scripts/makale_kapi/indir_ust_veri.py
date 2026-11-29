"""Iridium veri setinin .txt dosyalarından KÜÇÜK BİR ÖRNEKLEM indirir (toplam <= ~40 MB) ve mesaj başına
üst veriyi çıkarır: zaman, frekans, SNR, gürültü tabanı, güven, düzey, sembol sayısı. I/Q metni diske yazılmaz.

Saldırısız dosyalar: dosyaya yayılmış 4 parça x 256 KB. Saldırılı dosyalar: baştan 80 KB.
Kısmi indirme olduğu için Git LFS özet doğrulaması YAPILAMAZ.
Her dosya bitince kaydedilir; yeniden çalıştırılırsa kaldığı yerden devam eder.

Kaynak: github.com/GiuliaFliescher/LEOSatelliteWeakJammingDetectionDataset (MIT lisansı)
Çıktı: data/harici/iridium_ust_veri.csv   (data/ git dışıdır). Çalıştırma: python -X utf8 indir_ust_veri.py
"""
import concurrent.futures as cf
import csv
import hashlib
import json
import pathlib
import re
import urllib.parse
import urllib.request

KOK = pathlib.Path(__file__).resolve().parents[2]
ARA = KOK / "data" / "harici" / "iridium_ust_veri_parca"
CIKTI = KOK / "data" / "harici" / "iridium_ust_veri.csv"
DEPO = "GiuliaFliescher/LEOSatelliteWeakJammingDetectionDataset"
TEMIZ_PARCA, TEMIZ_ADET, SALDIRI_BAS = 256 * 1024, 4, 80 * 1024
BASLIK = "dosya,sira,oturum,ms,hz,snr,gurultu,guven,duzey,uzunluk".split(",")
SATIR = re.compile(
    rb"^RAW(?:\+IQ)?: (\S+) (\d+\.\d+) (\d+) N:(-?\d+\.\d+)([+-]\d+\.\d+) I:(\S+)\s+(\d+)% (\d+\.\d+)\s+(\d+) ")


def ac(url, aralik=None):
    istek = urllib.request.Request(url, headers={"Range": f"bytes={aralik[0]}-{aralik[1]}"} if aralik else {})
    return urllib.request.urlopen(istek, timeout=180)


def isle(yol):
    ara = ARA / (hashlib.md5(yol.encode()).hexdigest() + ".json")
    if ara.exists():
        v = json.loads(ara.read_text(encoding="utf8"))
        return v["satirlar"], 0
    q = urllib.parse.quote(yol)
    ptr = ac(f"https://raw.githubusercontent.com/{DEPO}/main/{q}").read(400).decode()
    boy = int(re.search(r"size (\d+)", ptr).group(1))
    if yol.startswith("Benign"):
        if boy <= TEMIZ_PARCA * TEMIZ_ADET:
            araliklar = [(0, boy - 1)]
        else:
            adim = (boy - TEMIZ_PARCA) // (TEMIZ_ADET - 1)
            araliklar = [(i * adim, i * adim + TEMIZ_PARCA - 1) for i in range(TEMIZ_ADET)]
    else:
        araliklar = [(0, min(boy, SALDIRI_BAS) - 1)]
    satirlar, indirilen = [], 0
    for bas, son in araliklar:
        with ac(f"https://media.githubusercontent.com/media/{DEPO}/main/{q}", (bas, son)) as r:
            if r.status != 206 and not (bas == 0 and son == boy - 1):
                raise ValueError(f"sunucu parça isteğini yok saydı (durum {r.status})")
            blok = r.read(son - bas + 1)
        indirilen += len(blok)
        parcalar = blok.split(b"\n")
        if son < boy - 1:
            parcalar = parcalar[:-1]  # yarım kalan son satır
        for s in parcalar:  # parça ortasından başlayan yarım satır kalıba uymaz, atlanır
            m = SATIR.match(s)
            if m:
                ad, ms, hz, snr, gur, _, guven, duzey, uz = (g.decode() for g in m.groups())
                satirlar.append([yol, len(satirlar), ad, ms, hz, snr, gur, guven, duzey, uz])
    ara.write_text(json.dumps(dict(satirlar=satirlar, bayt=indirilen)), encoding="utf8")
    return satirlar, indirilen


def main():
    ARA.mkdir(parents=True, exist_ok=True)
    agac = json.load(ac(f"https://api.github.com/repos/{DEPO}/git/trees/main?recursive=1"))
    yollar = sorted(x["path"] for x in agac["tree"] if x["type"] == "blob" and x["path"].endswith(".txt"))
    tum, bayt, sorun = [], 0, []
    with cf.ThreadPoolExecutor(4) as ex:
        isler = {ex.submit(isle, p): p for p in yollar}
        for i, f in enumerate(cf.as_completed(isler), 1):
            try:
                s, b = f.result()
                tum += s
                bayt += b
            except Exception as e:  # tek dosya hatası tümünü durdurmasın
                sorun.append(f"{isler[f]}: {e}")
            if i % 10 == 0 or i == len(yollar):
                print(f"{i}/{len(yollar)} dosya | {bayt / 1e6:.1f} MB | {len(tum)} mesaj | sorun {len(sorun)}", flush=True)
    tum.sort(key=lambda r: (r[0], r[1]))
    with open(CIKTI, "w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(BASLIK)
        w.writerows(tum)
    print("bitti. mesaj", len(tum), "indirilen MB", round(bayt / 1e6, 1))
    print("\n".join(sorun[:10]))


if __name__ == "__main__":
    main()
