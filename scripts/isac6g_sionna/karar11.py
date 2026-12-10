"""OLCUTLER11 kararı: cikti/d11/temel.json (+ ayar_a1/a2/secilen.json) -> özet."""
import json
import pathlib

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent / "cikti" / "d11"
ANA = ["test", "genis_bant", "kismi_bant", "ton"]
AYLAR = ["ay_amf", "ay_kelly", "ay_ace", "ay_mah"]


def yukle(y):
    return json.load(open(KOK / y, encoding="utf8"))


def fark(v, kosul, havuz, tohum, olcu="fa0.01"):
    return next(r for r in v if r["det"] == "FARK" and r["kosul"] == kosul and r.get("havuz") == havuz
                and r.get("tohumlar") == tohum and r["olcu"] == olcu)


def main():
    sec = yukle("ayar_secilen.json")
    print("SEÇİLEN AYARLAR (aşama 2 puanı = 4 koşul ortalaması, 0,03):")
    for a, s in sec.items():
        print(f"  {a}: on={s['on']} pencere/koruma={s['pencere']}/{s['koruma']} yükleme={s['yukleme']} aci={s['aci']} topla={s['topla']} son={s['son']}"
              f" | puan(0,03) {s['puan_a2']:.1f}, (0,01) {s['puan_a2_fa001']:.1f}")
    a2 = yukle("ayar_a2.json")["puan"]
    print("  bağlam (aşama 2 sahneleri, 0,03):",
          {k.split('|')[1] if k.startswith('klasik') else k: round(v[0], 1) for k, v in a2.items() if k.startswith("klasik") or k.endswith("ham|9|5|0.01|32|max|yok")})
    v = yukle("temel.json")
    o = next(r for r in v if r["det"] == "OZET")
    print(f"\nDEĞERLENDİRME (veri3, 8 tohum) | tepe SNR {o['tepe_snr_db']:.1f} dB | hedef {o['hedef']} | G_h6 {o['G_h6']:.1f} G_h10 {o['G_h10']:.1f}")
    print("  eşik sahneleri, en iyi dedektör (0,1 / 0,03 / 0,01) h6:", {k: round(x, 1) for k, x in o["klasik_h6"].items()},
          "h10:", {k: round(x, 1) for k, x in o["klasik_h10"].items()})
    print("  tek başına yakalama (eşik sahneleri; 0,01 / 0,1):")
    for det, x in o["tek"].items():
        print(f"    {det:22s} {x['0.01']:5.1f} / {x['0.1']:5.1f}")
    print("  ağ (8 tohum ortalama) 0,01 / 0,1:", f"{np.mean([x['0.01'] for x in o['ag'].values()]):.1f} / {np.mean([x['0.1'] for x in o['ag'].values()]):.1f}")
    for hv in ("h6", "h10"):
        for t in ("s8", "s3"):
            f = [fark(v, k, hv, t) for k in ANA]
            n = sum(x["fark"] >= 5 and x["alt"] > 0 for x in f)
            print(f"  {hv}/{t}: S {n}/4 | " + " | ".join(f"{k} {x['fark']:+.1f} [{x['alt']:+.1f},{x['ust']:+.1f}] ref {x['ref']}" for k, x in zip(ANA, f)))
            if t == "s8":
                for olcu in ("fa0.03", "fa0.1", "kal"):
                    print(f"      {olcu}: " + " ".join(f"{fark(v, k, hv, t, olcu)['fark']:+.1f}" for k in ANA))
    print("  test koşulları, 0,01 (kal eşiği değil, eşit yanlış tespit), tek başına yakalama %:")
    for k in ANA:
        row = {r["det"]: r["pd_fa0.01"] * 100 for r in v if r["kosul"] == k and r["det"] != "FARK" and r["det"] != "OZET" and r.get("tohum") == 0}
        ag = np.mean([r["pd_fa0.01"] * 100 for r in v if r["kosul"] == k and r["det"] == "ag_genel"])
        print(f"    {k:11s} " + " ".join(f"{d.replace('komsu_', 'k_').replace('satir_sutun', 'ss')}={x:.1f}" for d, x in row.items()) + f" | ağ {ag:.1f}")
        kl = {d: x for d, x in row.items() if not d.startswith("ay_")}
        ay = {d: x for d, x in row.items() if d.startswith("ay_")}
        print(f"       en iyi klasik {max(kl, key=kl.get)} {max(kl.values()):.1f} | en iyi ayarlı {max(ay, key=ay.get)} {max(ay.values()):.1f}")
    print("  yanlış alarm denetimi (kal eşiğiyle yt/harita, dört koşul):")
    for k in ANA:
        print("    " + k + ": " + " ".join(f"{r['det']}={r['yt_kal']:.3f}" for r in v if r["kosul"] == k and r["det"] in AYLAR))


if __name__ == "__main__":
    main()
