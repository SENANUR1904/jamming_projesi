"""OLCUTLER6.md'deki kararları cikti/d6/*.json dosyalarından üretir -> cikti/d6/karar.txt

Normal Python:  python -X utf8 karar6.py
"""
import json
import pathlib

KOK = pathlib.Path(__file__).resolve().parent / "cikti" / "d6"
DORT = ["test", "genis_bant", "kismi_bant", "ton"]

metin, gecen, tahmin = [], [], []
for nokta in ["y1", "y2", "y3", "y4"]:
    veri = json.load(open(KOK / f"{nokta}.json", encoding="utf8"))
    G = next(r for r in veri if r["det"] == "DUSUS")["G"]
    f = {r["kosul"]: r for r in veri if r["det"] == "FARK" and r["olcu"] == "fa0.01"}
    tutan = [a for a in DORT if f[a]["fark"] >= 5 and f[a]["alt"] > 0]
    S = len(tutan) >= 3
    gecen.append(S)
    ust_sinif = G >= 5
    var = f["test"]["fark"] >= 5 and f["test"]["alt"] > 0
    tutar = var if ust_sinif else f["test"]["fark"] < 5
    tahmin.append((ust_sinif, tutar))
    metin.append(f"{nokta}: S {'GEÇTİ' if S else 'KALDI'} ({len(tutan)}/4) | G {G:.1f} | D saldırısız {f['test']['fark']:+.1f} "
                 f"[{f['test']['alt']:+.1f}, {f['test']['ust']:+.1f}] | H {'tutuyor' if tutar else 'TUTMUYOR'}")
n = sum(gecen)
metin.append(f"Karar ({n}/4 nokta): " + ("üstünlük kampüsün sınanan öbür yollarında da yok" if n == 0 else
             "ilk kampüs yolu ayrıksı" if n == 4 else "üstünlük bazı yollarda var; yola bağlı"))
if not all(t for _, t in tahmin):
    h = "H desteklenmedi"
elif len({u for u, _ in tahmin}) == 2:
    h = "H destekleniyor"
else:
    h = "H ayırt edici biçimde sınanamadı"
metin.append(f"{h} ({sum(t for _, t in tahmin)}/4 nokta tutuyor; G >= 5 olan {sum(u for u, _ in tahmin)} nokta)")
(KOK / "karar.txt").write_text("\n".join(metin) + "\n", encoding="utf8")
print("\n".join(metin))
