"""OLCUTLER7.md'deki kararları ham sonuçlardan çıkarır: cikti/d7/R*.json -> cikti/d7/karar.txt"""
import json
import pathlib

KOK = pathlib.Path(__file__).resolve().parent / "cikti" / "d7"
YOLLAR = ["R1", "R2", "R3", "R4", "R5"]
DORT = ["test", "genis_bant", "kismi_bant", "ton"]


def main():
    satirlar, olculebilir, gecen = [], [], []
    for yol in YOLLAR:
        v = json.load(open(KOK / f"{yol}.json", encoding="utf8"))
        ozet = next(r for r in v if r["det"] == "OZET")
        f = {(r["kosul"], r["olcu"]): r for r in v if r["det"] == "FARK"}
        olc = ozet["klasik"]["0.1"] >= 20
        kosul = sum(f[(s, "fa0.01")]["fark"] >= 5 and f[(s, "fa0.01")]["alt"] > 0 for s in DORT)
        if olc:
            olculebilir.append(yol)
            if kosul >= 3:
                gecen.append(yol)
        satirlar.append(
            f"{yol}: klasik 0,01/0,1 {ozet['klasik']['0.01']:.1f}/{ozet['klasik']['0.1']:.1f} | G {ozet['G']:.1f} | "
            f"cadde gürültüsünde klasik 0,1 {ozet['cadde_gurultusunde_klasik']['0.1']:.1f} | ölçülebilir {'evet' if olc else 'HAYIR'} | "
            f"S koşul {kosul}/4 | D(0,01) " + " ".join(f"{f[(s, 'fa0.01')]['fark']:+.1f}" for s in DORT))
    if not olculebilir:
        karar = "hiçbir yol ölçülebilir değil"
    elif not gecen:
        karar = "üstünlük tek istasyon senaryosunda yok"
    elif len(gecen) == len(olculebilir):
        karar = "üstünlük tek istasyon senaryosunda var"
    else:
        karar = "üstünlük yola bağlı"
    satirlar.append(f"ölçülebilir: {olculebilir} | geçen: {gecen} | karar: {karar}")
    metin = "\n".join(satirlar) + "\n"
    (KOK / "karar.txt").write_text(metin, encoding="utf8")
    print(metin)


if __name__ == "__main__":
    main()
