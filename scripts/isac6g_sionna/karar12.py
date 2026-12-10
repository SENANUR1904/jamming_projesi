"""OLCUTLER12.md kararları: cikti/d12/sonuc.json'dan tablolar ve kural uygulaması."""
import json
import pathlib

KOK = pathlib.Path(__file__).resolve().parent / "cikti" / "d12"
ANA = ["test", "genis_bant", "kismi_bant", "ton"]
ZAYIF = ["darbeli", "menzil_seridi", "doppler_seridi"]
SINIR_AYRIK = -5.0        # "giderildi": D >= -5
YT_SINIR = 0.05           # normal eşikte harita başına yanlış tespit


def main():
    v = json.load(open(KOK / "sonuc.json", encoding="utf8"))

    def f(kosul, grup, olcu="fa0.01"):
        return next(r for r in v if r["det"] == "FARK" and r["kosul"] == kosul and r.get("grup") == grup and r["olcu"] == olcu)

    gruplar = sorted({r["grup"] for r in v if r["det"] == "FARK"}, key=["temel", "B", "A", "A2"].index)
    ref = {r["kosul"]: r for r in v if r["det"] == "REF"}
    for kosul in ANA + ZAYIF:
        print(f"{kosul:15s} ref(0,01) {ref[kosul]['refs']['fa0.01']:20s} hedef {ref[kosul]['hedef']}  tüm klasik normal eşik: "
              + " ".join(f"{x[:6]}:{y['pd_kal'] * 100:.0f}%/{y['yt_kal']:.2f}" for x, y in ref[kosul]["tum_klasik_kal"].items()))
    print()
    for g in gruplar:
        print(f"=== {g} ===")
        for kosul in ANA + ZAYIF:
            r = f(kosul, g)
            s = (f"{kosul:15s} ag {r['pd_ag']:5.1f} ref {r['pd_ref']:5.1f} D {r['fark']:+6.1f} [{r['alt']:+.1f},{r['ust']:+.1f}]"
                 + (f" | K {r['K']:+6.1f} [{r['K_alt']:+.1f},{r['K_ust']:+.1f}]" if "K" in r else "")
                 + f" | normal eşik: ag yakalama {r['pd_kal_ag']:5.1f} yt {r['yt_kal_ag']:.3f} | ref {r['pd_kal_ref']:5.1f} yt {r['yt_kal_ref']:.3f}"
                 + f" | 0,03 {f(kosul, g, 'fa0.03')['fark']:+.1f} 0,1 {f(kosul, g, 'fa0.1')['fark']:+.1f}"
                 + f" | tohumlar {[round(x, 1) for x in r['tohum_pd'].values()]}")
            print(s)
        print()
    temel = {k: f(k, "temel") for k in ANA + ZAYIF}
    print("=== KARAR (OLCUTLER12.md kuralı) ===")
    for g in gruplar:
        if g == "temel":
            continue
        ana = {k: f(k, g) for k in ANA}
        zayif = {k: f(k, g) for k in ZAYIF}
        S = sum(ana[k]["fark"] >= 5 and ana[k]["alt"] > 0 for k in ANA)
        S_t = sum(temel[k]["fark"] >= 5 and temel[k]["alt"] > 0 for k in ANA)
        zarar_yok = ana["test"]["fark"] >= temel["test"]["fark"] - 5 and S >= 3
        giderildi = [k for k in ZAYIF if zayif[k]["fark"] >= SINIR_AYRIK and zayif[k]["yt_kal_ag"] <= YT_SINIR]
        k10 = [k for k in ZAYIF if zayif[k]["K"] >= 10 and zayif[k]["K_alt"] > 0]
        if not zarar_yok:
            karar = "Zararlı"
        elif len(giderildi) >= 2:
            karar = "Zayıflık giderildi"
        elif len(k10) >= 2 or len(giderildi) >= 1:
            karar = "Kısmen azaldı"
        else:
            karar = "Etkisiz"
        print(f"{g}: S {S}/4 (temel {S_t}/4) | zarar yok {zarar_yok} | giderildi (D>=-5 ve yt<=0,05): {giderildi} | K>=10 ve alt>0: {k10} -> {karar}")


if __name__ == "__main__":
    main()
