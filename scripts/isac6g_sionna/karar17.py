"""Özet tablolar (OLCUTLER17.md): cikti/d17/temel.json ve karisik.json -> cikti/d17/karar.md (sonuç raporuna girdi)."""
import json
import pathlib

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent
C = KOK / "cikti" / "d17"
YENI = ["chirp_yavas", "chirp_hizli", "darbe_50", "darbe_25", "tepkili"]
ESKI = ["test", "genis_bant", "kismi_bant", "ton"]
AD = {"test": "saldırısız", "genis_bant": "geniş bant", "kismi_bant": "kısmi bant", "ton": "ton"}
cikti = []


def yaz(s=""):
    print(s)
    cikti.append(s)


def fark(satir, kosul, hv, tk, olcu, ag_ad=None):
    r = [x for x in satir if x["det"] == "FARK" and x["kosul"] == kosul and x["havuz"] == hv and x["tohumlar"] == tk and x["olcu"] == olcu
         and (ag_ad is None or x.get("ag_ad") == ag_ad)]
    return r[0] if r else None


def ana():
    s = json.load(open(C / "temel.json", encoding="utf8"))
    yaz("## Ana sonuç (zero-shot; ağ 8 tohum, havuz h14)\n")
    yaz("| Koşul | en iyi dedektör (0,01) | dedektör | ağ | D [%95 aralık] | etiket | ağ yt/harita (kal-eşik; min-maks) | dedektör yt/harita | ağ yakalama kal-eşik | ded. yakalama kal-eşik | G havuz | G ağ |")
    yaz("|---|---|---|---|---|---|---|---|---|---|---|---|")
    S = 0
    for kosul in YENI:
        f = fark(s, kosul, "h14", "s8", "fa0.01")
        if f is None:
            continue
        S += f["etiket"] == "ag_onde"
        yaz(f"| {kosul} | {f['ref']} | {f['pd_ref']:.1f} | {f['pd_ag']:.1f} | {f['fark']:+.1f} [{f['alt']:+.1f}; {f['ust']:+.1f}] | {f['etiket']} | "
            f"{f['yt_kal_ag']:.3f} ({f['yt_kal_ag_min']:.3f}-{f['yt_kal_ag_max']:.3f}) | {f['yt_kal_ref']:.3f} | {f['pd_kal_ag']:.1f} | {f['pd_kal_ref']:.1f} | "
            f"{f['G_havuz']:.1f} | {f['G_ag']:.1f} |")
    yaz(f"\nS (h14, s8, 'ag_onde' sayısı) = {S}/{len(YENI)}\n")
    yaz("### D, diğer havuzlar ve eşit yanlış tespit noktaları (s8)\n")
    yaz("| Koşul | h6 D(0,01) | h10 D(0,01) | h14 D(0,01) | h14 D(0,03) | h14 D(0,1) | h14 D(kal-eşik) |")
    yaz("|---|---|---|---|---|---|---|")
    for kosul in YENI:
        a = [fark(s, kosul, hv, "s8", "fa0.01") for hv in ("h6", "h10", "h14")]
        if a[0] is None:
            continue
        b = [fark(s, kosul, "h14", "s8", o) for o in ("fa0.03", "fa0.1", "kal")]
        yaz(f"| {kosul} | " + " | ".join(f"{x['fark']:+.1f} [{x['alt']:+.1f}; {x['ust']:+.1f}]" for x in a) + " | " +
            " | ".join(f"{x['fark']:+.1f} ({x['ref']})" for x in b) + " |")
    yaz("\n### Dedektör ve ağ tek başına: yakalama %, eşit yt 0,01 / kal-eşikle yt/harita\n")
    dets = [x for x in s if x["det"] != "FARK"]
    adlar = sorted({x["det"] for x in dets} - {"ag_genel"}, key=lambda a: [x["det"] for x in dets].index(a))
    yaz("| Dedektör | " + " | ".join(YENI) + " |")
    yaz("|---|" + "---|" * len(YENI))
    for a in adlar:
        yaz(f"| {a} | " + " | ".join(
            (lambda r: f"{100 * r[0]['pd_fa0.01']:.1f} / {r[0]['yt_kal']:.3f}")([x for x in dets if x["kosul"] == k and x["det"] == a])
            for k in YENI) + " |")
    yaz("| ağ (8 tohum ort.; min-maks) | " + " | ".join(
        (lambda r: f"{100 * np.mean([x['pd_fa0.01'] for x in r]):.1f} ({100 * min(x['pd_fa0.01'] for x in r):.0f}-{100 * max(x['pd_fa0.01'] for x in r):.0f}) / "
                   f"{np.mean([x['yt_kal'] for x in r]):.3f} ({min(x['yt_kal'] for x in r):.3f}-{max(x['yt_kal'] for x in r):.3f})")
        ([x for x in dets if x["kosul"] == k and x["det"] == "ag_genel"]) for k in YENI) + " |")
    # eski dört koşul (karşılaştırma)
    try:
        e = json.load(open(KOK / "cikti" / "d14" / "temel.json", encoding="utf8"))
        yaz("\n### Karşılaştırma: eski dört koşul (d14, h14, s8)\n")
        yaz("| Koşul | en iyi dedektör | dedektör | ağ | D [%95 aralık] |")
        yaz("|---|---|---|---|---|")
        for kosul in ESKI:
            f = [x for x in e if x.get("det") == "FARK" and x["kosul"] == kosul and x["havuz"] == "h14" and x["tohumlar"] == "s8" and x["olcu"] == "fa0.01"][0]
            yaz(f"| {AD[kosul]} | {f['ref']} | {f['pd_ref']:.1f} | {f['pd_ag']:.1f} | {f['fark']:+.1f} [{f['alt']:+.1f}; {f['ust']:+.1f}] |")
    except FileNotFoundError:
        pass


def ikincil():
    if not (C / "karisik.json").exists():
        return
    s = json.load(open(C / "karisik.json", encoding="utf8"))
    yaz("\n## İkincil: karışık eğitim (3 tohum, havuz h14)\n")
    yaz("| Koşul | dedektör (0,01) | temel ağ (tohum 1-3) D [aralık] | karışık ağ D [aralık] | karışık etiket | temel yt/harita | karışık yt/harita | karışık - temel (yakalama) |")
    yaz("|---|---|---|---|---|---|---|---|")
    for kosul in YENI + ESKI:
        a = fark(s, kosul, "h14", "s3", "fa0.01", "ag_genel")
        b = fark(s, kosul, "h14", "s3", "fa0.01", "ag_karisik")
        if a is None or b is None:
            continue
        yaz(f"| {AD.get(kosul, kosul)} | {b['ref']} ({b['pd_ref']:.1f}) | {a['fark']:+.1f} [{a['alt']:+.1f}; {a['ust']:+.1f}] ({a['pd_ag']:.1f}) | "
            f"{b['fark']:+.1f} [{b['alt']:+.1f}; {b['ust']:+.1f}] ({b['pd_ag']:.1f}) | {b['etiket']} | {a['yt_kal_ag']:.3f} | {b['yt_kal_ag']:.3f} | {b['pd_ag'] - a['pd_ag']:+.1f} |")


if __name__ == "__main__":
    ana()
    ikincil()
    (C / "karar.md").write_text("\n".join(cikti), encoding="utf8")
