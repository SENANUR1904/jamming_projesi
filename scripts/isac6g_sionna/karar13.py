"""OLCUTLER13.md kararı: cikti/d13/sokak.json (+ kayip json'ları) -> S kuralı, temelle aynı yön, tablolar."""
import json
import pathlib

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent / "cikti"
ANA = ["test", "genis_bant", "kismi_bant", "ton"]
DIGER = ["darbeli", "menzil_seridi", "doppler_seridi"]
MIM = ["temel", "artik", "unet"]


def yukle(y):
    return json.load(open(y, encoding="utf8"))


def fark(v, kosul, mim, olcu="fa0.01"):
    return next(r for r in v if r["det"] == "FARK" and r["kosul"] == kosul and r["mimari"] == mim and r["olcu"] == olcu)


def main():
    v = yukle(KOK / "d13" / "sokak.json")
    o = next(r for r in v if r["det"] == "OZET")
    print(f"G (en iyi klasik 0,1 -> 0,01): {o['G_h6']:.1f} | klasik eşik sahneleri: " + " ".join(f"{k} {x:.1f}" for k, x in o["klasik_h6"].items()))
    print("eşik sahnelerinde ağ yakalaması (0,01 | 0,1):")
    for mim in MIM:
        print("  " + mim + ": " + " ".join(f"t{t}={o['ag'][f'{mim}/{t}']['0.01']:.1f}|{o['ag'][f'{mim}/{t}']['0.1']:.1f}" for t in (1, 2, 3)))
    print("\n== D(0,01) = ağ (3 tohum ort.) - en iyi klasik; [%95 aralık]")
    S = {}
    for mim in MIM:
        f = [fark(v, k, mim) for k in ANA]
        S[mim] = sum(x["fark"] >= 5 and x["alt"] > 0 for x in f)
        print(f"{mim:6s} S {S[mim]}/4 | " + " | ".join(f"{k} {x['fark']:+.1f} [{x['alt']:+.1f},{x['ust']:+.1f}]" for k, x in zip(ANA, f)))
        print("       diğer: " + " | ".join(f"{k} {fark(v, k, mim)['fark']:+.1f} [{fark(v, k, mim)['alt']:+.1f},{fark(v, k, mim)['ust']:+.1f}]" for k in DIGER))
    print("\n== yakalama (%): en iyi klasik | temel | artik | unet  (0,01)")
    for k in ANA + DIGER:
        f = {m: fark(v, k, m) for m in MIM}
        print(f"  {k:15s} {f['temel']['ref']:20s} {f['temel']['pd_ref']:5.1f} | " + " | ".join(f"{m} {f[m]['pd_ag']:5.1f}" for m in MIM))
    for olcu in ("fa0.03", "fa0.1", "kal"):
        print(f"== D({olcu}) " + ("(kal: eşik eşik sahnelerinden; yt = test sahnelerinde harita başına yanlış tespit)" if olcu == "kal" else ""))
        for k in ANA + DIGER:
            f = {m: fark(v, k, m, olcu) for m in MIM}
            print(f"  {k:15s} ref {f['temel']['ref']:20s} {f['temel']['pd_ref']:5.1f} | " + " | ".join(
                f"{m} {f[m]['fark']:+.1f}" + (f" (yt {f[m]['yt_ag']:.3f})" if olcu == "kal" else "") for m in MIM))
    print("\n== temelle aynı yön ve büyüklük farkı (D(0,01) yeni - temel)")
    for mim in ("artik", "unet"):
        farklar = [fark(v, k, mim)["fark"] - fark(v, k, "temel")["fark"] for k in ANA]
        ayni = all(fark(v, k, mim)["fark"] > 0 and fark(v, k, "temel")["fark"] > 0 for k in ANA)
        buyuk = [k for k, x in zip(ANA, farklar) if abs(x) > 10]
        print(f"  {mim}: aynı yön (4 koşulda da D>0 her ikisinde) {ayni} | fark " + " ".join(f"{k} {x:+.1f}" for k, x in zip(ANA, farklar))
              + f" | |fark|>10: {buyuk or 'yok'}")
    print("\n== GENEL KARAR")
    n = sum(S[m] >= 3 for m in ("artik", "unet"))
    print("  S (temel/artik/unet):", S["temel"], S["artik"], S["unet"], "->",
          {2: "bulgu bu üç mimaride korunuyor", 1: "kısmen", 0: "bulgu temel mimariye özgü"}[n])
    print("\n== tohum başına ağ yakalaması 0,01 (%): " + ", ".join(ANA))
    for mim in MIM:
        for t in (1, 2, 3):
            print(f"  {mim}/{t}: " + " ".join(f"{next(r for r in v if r['det'] == mim and r['tohum'] == t and r['kosul'] == k)['pd_fa0.01'] * 100:5.1f}" for k in ANA + DIGER))
    print("\n== eğitim")
    for mim in ("artik", "unet"):
        for t in (1, 2, 3):
            y = KOK / "d13" / f"f28_16_{t}_{mim}_kayip.json"
            if y.exists():
                k = yukle(y)
                print(f"  {mim}/{t}: parametre {k['parametre']} deneme {k['deneme']} tur-ort-kayıp " + " ".join(f"{e['ortalama']:.4f}" for e in k["egri"])
                      + f" | süre {k['egri'][-1]['sn'] / 60:.0f} dk | sağlık sd {k['cikti_sd']:.3f} marj {k['hedef_marji']:+.2f}")
    # tutarlılık: temel ağ yeniden hesabı SONUC8'in h6/s3 satırlarıyla eşleşmeli
    y8 = KOK / "d8" / "temel.json"
    if y8.exists():
        v8 = yukle(y8)
        print("\n== tutarlılık (deney8 temel h6/s3 D(0,01) | burada temel)")
        for k in ANA + DIGER:
            a = next(r for r in v8 if r["det"] == "FARK" and r["kosul"] == k and r.get("havuz") == "h6" and r.get("tohumlar") == "s3" and r["olcu"] == "fa0.01")
            print(f"  {k:15s} {a['fark']:+.2f} | {fark(v, k, 'temel')['fark']:+.2f} (ref {a['ref']} | {fark(v, k, 'temel')['ref']})")


if __name__ == "__main__":
    main()
