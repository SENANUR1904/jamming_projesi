"""OLCUTLER10.md kararını cikti/d10/A.json ve B.json'dan çıkarır (başvuru: cikti/d8/d1.json, cikti/d8/temel.json). Kayıtlı sonuçları değiştirmez."""
import json
import pathlib
import sys

KOK = pathlib.Path(__file__).resolve().parent / "cikti"
ANA = ["test", "genis_bant", "kismi_bant", "ton"]


def yukle(y):
    return json.load(open(y, encoding="utf8"))


def fark(v, kosul):
    return next(r for r in v if r["det"] == "FARK" and r["kosul"] == kosul and r["olcu"] == "fa0.01" and r.get("havuz") == "h6"
                and r.get("tohumlar") == "s3")


def satirlar(ad, v):
    o = next(r for r in v if r["det"] == "OZET")
    print(f"== {ad} | tepe SNR (kal_000) {o['tepe_snr_db']:.1f} dB | G {o['G_h6']:.1f}" + (f" [{o['G_alt']:.1f}, {o['G_ust']:.1f}]" if "G_alt" in o else "")
          + f" | en iyi klasik 0,01 {o['klasik_h6']['0.01']:.1f} 0,1 {o['klasik_h6']['0.1']:.1f}")
    if "dagilim" in o:
        for ad2, dd in o["dagilim"].items():
            print(f"   tepe SNR yüzdelikleri {ad2} (hedef {dd['hedef']}): " + " ".join(f"{q}:{x:+.1f}" for q, x in dd["yuzdelik"].items()))
    if "klasik_tek" in o:
        print("   klasik tek 0,1->0,01: " + " | ".join(f"{a} {x['0.1']:.1f}->{x['0.01']:.1f}" for a, x in o["klasik_tek"].items()))
    n = 0
    for k in ANA:
        f = fark(v, k)
        s = f["fark"] >= 5 and f["alt"] > 0
        n += s
        print(f"   D(0,01) {k:11s} {f['fark']:+6.1f} [{f['alt']:+.1f}, {f['ust']:+.1f}] ref {f['ref']:22s} klasik {f['pd_ref']:.1f} ag {f['pd_ag']:.1f}")
    print(f"   S {n}/4")
    return o, n


def main():
    # başvurular (deney8'den, değiştirilmeden)
    print("--- başvuru (deney8) ---")
    for ad, y in (("veri3 orijinal gürültü", "d8/temel.json"), ("d1 orijinal gürültü", "d8/d1.json")):
        v = yukle(KOK / y)
        o = next(r for r in v if r["det"] == "OZET")
        f = [next(r for r in v if r["det"] == "FARK" and r["kosul"] == k and r["olcu"] == "fa0.01" and r.get("havuz") == "h6"
                  and r.get("tohumlar") == "s3") for k in ANA]
        print(f"{ad}: tepe SNR {o['tepe_snr_db']:.1f} dB | G {o['G_h6']:.1f} | klasik 0,01 {o['klasik_h6']['0.01']:.1f} 0,1 {o['klasik_h6']['0.1']:.1f} | D "
              + " ".join(f"{x['fark']:+.1f}" for x in f))
    ok = {}
    for ad, etiket in (("A", "A: d1, gürültü -10,87 dB (kal_000 ortancasına göre)"), ("B", "B: veri3, gürültü +10,87 dB"),
                       ("A2", "A2: d1, gürültü -4,86 dB (20 parça ortancasına göre)"), ("B2", "B2: veri3, gürültü +4,86 dB")):
        y = KOK / "d10" / f"{ad}.json"
        if not y.exists():
            print(f"{ad}: yok")
            continue
        print(f"--- {etiket} ---")
        ok[ad] = satirlar(ad, yukle(y))
    SIRA = ["DESTEKLENİYOR", "KOŞULLU DESTEK (gerekli ama yeterli değil)", "KARIŞIK", "ÇÜRÜYOR"]
    sinif = {}
    for a, b in (("A", "B"), ("A2", "B2")):
        if a in ok and b in ok:
            ga, gb = ok[a][0]["G_h6"], ok[b][0]["G_h6"]
            if ga >= 10:
                h = "ÇÜRÜYOR"
            elif ga >= 5:
                h = "KARIŞIK"
            elif gb >= 5:
                h = "DESTEKLENİYOR"
            else:
                h = "KOŞULLU DESTEK (gerekli ama yeterli değil)"
            sinif[(a, b)] = h
            yakin = [x for x in (5, 10) if abs(ga - x) < 1.5]
            print(f"\nKARAR ({a},{b}): G_{a} {ga:.1f}, G_{b} {gb:.1f} -> {h}" + (f" (G_{a} {yakin} sınırına yakın: sınırda)" if yakin else ""))
    if len(sinif) == 2:
        s1, s2 = sinif.values()
        print("\nNİHAİ HÜKÜM: " + (s1 if s1 == s2 else f"KARIŞIK (kalibrasyona duyarlı: {s1} / {s2})"))


if __name__ == "__main__":
    main()
