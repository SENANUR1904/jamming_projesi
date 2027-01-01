"""Ölçüt duyarlılığı (OLCUTLER24.md notu): deney 22 (ve deney 11) sonuçlarına farklı karar ölçütleri uygulanır. Yeni deney yok; yalnız cikti/d22/temel.json, cikti/d11/temel.json."""
import json, pathlib
K = pathlib.Path(__file__).resolve().parent / "cikti"
ANA = ["test", "genis_bant", "kismi_bant", "ton"]
JAM3 = ["genis_bant", "kismi_bant", "ton"]
TUM = ANA + ["darbeli", "menzil_seridi", "doppler_seridi"]
ALTI = JAM3 + ["darbeli", "menzil_seridi", "doppler_seridi"]      # orijinal K1: altı jamming türü


def yukle(d):
    return json.load(open(K / d / "temel.json", encoding="utf8"))


def f(v, k, hv, olcu):
    return next((r for r in v if r["det"] == "FARK" and r["kosul"] == k and r.get("havuz") == hv and r["tohumlar"] == "s8" and r["olcu"] == olcu), None)


def say(v, kosullar, hv, olcu, esik=5, aralik=True):
    n = 0
    for k in kosullar:
        r = f(v, k, hv, olcu)
        if r is None:
            return None
        ok = r["fark"] >= esik and (not aralik or r.get("alt", 1) > 0)
        n += ok
    return n


def main():
    satir = []
    for ad, d, kos in (("deney 22 (yeniden ayarlı)", "d22", TUM), ("deney 11 (0,03'te ayarlı)", "d11", ANA)):
        v = yukle(d)
        for hv in ("h6", "h10"):
            for olcu, nok in (("fa0.01", "0,01"), ("fa0.03", "0,03"), ("fa0.1", "0,1"), ("kal", "sabit eşik")):
                ar = olcu == "fa0.01"
                c0 = say(v, ANA, hv, olcu, aralik=ar)
                c1 = say(v, [k for k in ALTI if k in kos], hv, olcu, aralik=False)
                c2 = say(v, JAM3, hv, olcu, aralik=ar)
                c3 = say(v, [k for k in TUM if k in kos], hv, olcu, aralik=ar)
                c4 = say(v, ANA, hv, olcu, esik=0.0001, aralik=ar)
                satir.append((ad, hv, nok, c0, c1, c2, c3, c4))
    print("| Deney | Havuz | Nokta | C0: S = ana 4'te D>=5 (0,01'de alt sınır>0) | C1: orijinal K1 (altı jamming türünden D>=5; sayı, >=2 gerekir) | C2: yalnız 3 jammed ana koşul (3/3 gerekir) | C3: tüm koşullar (D>=5) | C4: ana 4'te D>0 (alt sınır>0) |")
    print("|---|---|---|---|---|---|---|---|")
    for s in satir:
        print("| " + " | ".join("-" if x is None else str(x) for x in s) + " |")


if __name__ == "__main__":
    main()
