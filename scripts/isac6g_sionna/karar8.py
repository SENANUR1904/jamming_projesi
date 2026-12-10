"""OLCUTLER8/9 kararlarını ham sonuçlardan çıkarır: cikti/d8/temel.json (+ d1, s01, s06 varsa), cikti/d9/M1.json."""
import json
import pathlib

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent / "cikti"
ANA = ["test", "genis_bant", "kismi_bant", "ton"]
DIGER = ["darbeli", "menzil_seridi", "doppler_seridi"]


def yukle(yol):
    return json.load(open(yol, encoding="utf8"))


def fark(v, kosul, havuz, tohum, olcu="fa0.01"):
    return next((r for r in v if r["det"] == "FARK" and r["kosul"] == kosul and r.get("havuz") == havuz
                 and r.get("tohumlar") == tohum and r["olcu"] == olcu), None)


def S(v, havuz, tohum, kosullar=ANA):
    f = [fark(v, k, havuz, tohum) for k in kosullar]
    return sum(x["fark"] >= 5 and x["alt"] > 0 for x in f), f


def rapor(ad, v, havuzlar, tohumlar):
    o = next(r for r in v if r["det"] == "OZET")
    print(f"== {ad} | tepe SNR {o['tepe_snr_db']:.1f} dB | " + " ".join(f"G_{h} {o['G_' + h]:.1f}" for h in havuzlar))
    for h in havuzlar:
        for t in tohumlar:
            n, f = S(v, h, t)
            print(f"  {h}/{t}: S {n}/4 | " + " | ".join(f"{k} {x['fark']:+.1f} [{x['alt']:+.1f},{x['ust']:+.1f}] ref {x['ref']}" for k, x in zip(ANA, f)))
            print("      diğer: " + " | ".join(f"{k} {fark(v, k, h, t)['fark']:+.1f} [{fark(v, k, h, t)['alt']:+.1f},{fark(v, k, h, t)['ust']:+.1f}]" for k in DIGER))
            for olcu in ("fa0.03", "fa0.1", "kal"):
                print(f"      {olcu}: " + " ".join(f"{fark(v, k, h, t, olcu)['fark']:+.1f}" for k in ANA))


def main():
    if (KOK / "d8" / "temel.json").exists():
        v = yukle(KOK / "d8" / "temel.json")
        rapor("TEMEL (veri3, 8 tohum, 9'lu havuz)", v, ["h6", "h9"], ["s3", "s8"])
        # tohumlar arası dağılım: saldırısız ve dört koşul, 0,01'de ağın yakalaması
        for k in ANA:
            pd = [r["pd_fa0.01"] * 100 for r in v if r["det"] == "ag_genel" and r["kosul"] == k]
            print(f"  ağ tohum dağılımı {k}: ort {np.mean(pd):.1f} sd {np.std(pd, ddof=1):.1f} min {min(pd):.1f} max {max(pd):.1f}")
        o = next(r for r in v if r["det"] == "OZET")
        print("  adaptif tek başına (0,01, kal sahneleri):", {a: round(x["0.01"], 1) for a, x in o["adaptif_tek"].items()})
        for k in ANA + DIGER:
            ad = {r["det"]: r["pd_fa0.01"] * 100 for r in v if r["kosul"] == k and r["det"].startswith("adaptif")}
            kl = {r["det"]: r["pd_fa0.01"] * 100 for r in v if r["kosul"] == k and r.get("tohum") == 0 and not r["det"].startswith("adaptif") and r["det"] not in ("FARK", "OZET")}
            print(f"  {k}: en iyi adaptif {max(ad.values()):.1f} ({max(ad, key=ad.get)}) | en iyi eski klasik {max(kl.values()):.1f} ({max(kl, key=kl.get)})")
    for ad in ("d1", "s01", "s06"):
        y = KOK / "d8" / f"{ad}.json"
        if y.exists():
            rapor(ad, yukle(y), ["h6"], ["s3"])
    m = KOK / "d9" / "M1.json"
    if m.exists():
        v = yukle(m)
        o = next(r for r in v if r["det"] == "OZET")
        print("== MUNICH", {k: (round(x, 1) if isinstance(x, float) else x) for k, x in o.items() if k in ("G", "fark_db", "yol_ortanca", "hedef")},
              "klasik", {k: round(x, 1) for k, x in o["klasik"].items()}, "cadde gürültüsünde klasik", {k: round(x, 1) for k, x in o["cadde_gurultusunde_klasik"].items()})
        f = {k: [r for r in v if r["det"] == "FARK" and r["kosul"] == k] for k in ANA}
        for k in ANA:
            print("  " + k + ": " + " | ".join(f"{r['olcu']} {r['fark']:+.1f}" + (f" [{r['alt']:+.1f},{r['ust']:+.1f}] ref {r['ref']}" if "alt" in r else "") for r in f[k]))
        n = sum(next(r for r in f[k] if r["olcu"] == "fa0.01")["fark"] >= 5 and next(r for r in f[k] if r["olcu"] == "fa0.01")["alt"] > 0 for k in ANA)
        print(f"  S: {n}/4")


if __name__ == "__main__":
    main()
