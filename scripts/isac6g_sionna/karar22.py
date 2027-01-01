"""OLCUTLER22 kararı: cikti/d22/temel.json (+ ayar_*.json) -> özet. Etiket yok, sayı var: S4 = x/4, S7 = y/7."""
import json
import pathlib

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent / "cikti"
D22, D11 = KOK / "d22", KOK / "d11"
ANA = ["test", "genis_bant", "kismi_bant", "ton"]
TUM = ANA + ["darbeli", "menzil_seridi", "doppler_seridi"]
AYLAR = ["ay_amf", "ay_kelly", "ay_ace", "ay_mah"]


def yukle(y, d=D22):
    return json.load(open(d / y, encoding="utf8"))


def fark(v, kosul, havuz, tohum, olcu="fa0.01"):
    return next((r for r in v if r["det"] == "FARK" and r["kosul"] == kosul and r.get("havuz") == havuz
                 and r.get("tohumlar") == tohum and r["olcu"] == olcu), None)


def sayi(v, kosullar, havuz, tohum):
    f = [fark(v, k, havuz, tohum) for k in kosullar]
    return sum(x["fark"] >= 5 and x["alt"] > 0 for x in f), f


def main():
    sec_dosya = D22 / "ayar_son.json"
    sec = yukle("ayar_son.json")["secilen"] if sec_dosya.exists() else yukle("ayar_secilen.json")
    print("SEÇİLEN AYARLAR (donduruldu):")
    for a, s in sec.items():
        print(f"  {a}: on={s['on']} pencere/koruma={s['pencere']}/{s['koruma']} yükleme={s['yukleme']} aci={s['aci']} topla={s['topla']} son={s['son']}"
              f" | aşama-2 puanı 0,01: {s['puan_a2'] if 'puan_a2' in s else s.get('puan_ek_tur')}")
    v = yukle("temel.json")
    v11 = yukle("temel.json", D11)
    o = next(r for r in v if r["det"] == "OZET")
    o11 = next(r for r in v11 if r["det"] == "OZET")
    print(f"\nDEĞERLENDİRME (veri3, 8 tohum) | tepe SNR {o['tepe_snr_db']:.1f} dB | hedef {o['hedef']} | G_h6 {o['G_h6']:.1f} G_h10 {o['G_h10']:.1f}"
          f" (SONUC11: G_h10 {o11['G_h10']:.1f})")
    print("  eşik sahneleri, en iyi dedektör (0,1 / 0,03 / 0,01) h6:", {k: round(x, 1) for k, x in o["klasik_h6"].items()},
          "h10:", {k: round(x, 1) for k, x in o["klasik_h10"].items()})
    print("  tek başına yakalama (eşik sahneleri, 0,01 / 0,1): yeni | SONUC11")
    for det, x in o["tek"].items():
        y = o11["tek"].get(det)
        print(f"    {det:22s} {x['0.01']:5.1f} / {x['0.1']:5.1f}" + (f" | {y['0.01']:5.1f} / {y['0.1']:5.1f}" if y else ""))
    print("  ağ (8 tohum ortalama) 0,01 / 0,1:", f"{np.mean([x['0.01'] for x in o['ag'].values()]):.1f} / {np.mean([x['0.1'] for x in o['ag'].values()]):.1f}")
    print()
    for hv in ("h6", "h10"):
        for t in ("s8", "s3"):
            n4, f4 = sayi(v, ANA, hv, t)
            n7, f7 = sayi(v, TUM, hv, t)
            print(f"{hv}/{t}: S4 = {n4}/4, S7 = {n7}/7")
            for k, x in zip(TUM, f7):
                if x:
                    print(f"    {k:14s} D {x['fark']:+6.1f} [{x['alt']:+.1f},{x['ust']:+.1f}] ref {x['ref']:18s} ref %{x['pd_ref']:.1f} ağ %{x['pd_ag']:.1f}")
            if t == "s8":
                for olcu, ad in (("fa0.03", "oracle 0,03"), ("fa0.1", "oracle 0,1"), ("kal", "sabit eşik (yalnız saldırısız sahneler, 0,01)")):
                    print(f"    [{ad}]: " + " ".join(f"{k}:{fark(v, k, hv, t, olcu)['fark']:+.1f}" for k in TUM if fark(v, k, hv, t, olcu)))
    print("\nSONUC11 ile yan yana (h10/s8, 0,01, aralıklı D; eski ayar 0,03'te seçilmişti):")
    for k in ANA:
        a, b = fark(v, k, "h10", "s8"), fark(v11, k, "h10", "s8")
        print(f"    {k:11s} yeni D {a['fark']:+5.1f} [{a['alt']:+.1f},{a['ust']:+.1f}] ref {a['ref']}  |  eski D {b['fark']:+5.1f} [{b['alt']:+.1f},{b['ust']:+.1f}] ref {b['ref']}")
    print("\n  0,01'de eşit yanlış tespitle tek başına yakalama % (oracle; eşik test etiketlerinden):")
    for k in TUM:
        row = {r["det"]: r["pd_fa0.01"] * 100 for r in v if r["kosul"] == k and r["det"] not in ("FARK", "OZET") and r.get("tohum") == 0}
        if not row:
            continue
        ag = np.mean([r["pd_fa0.01"] * 100 for r in v if r["kosul"] == k and r["det"] == "ag_genel"])
        kl = {d: x for d, x in row.items() if not d.startswith("ay_")}
        ay = {d: x for d, x in row.items() if d.startswith("ay_")}
        print(f"    {k:14s} en iyi klasik {max(kl, key=kl.get)} {max(kl.values()):.1f} | en iyi ayarlı {max(ay, key=ay.get)} {max(ay.values()):.1f} | ağ {ag:.1f}")
    print("\n  sabit eşik (kal, 0,01): yakalama % ve yanlış tespit/harita (ağ 8 tohum ortalama | en iyi klasik | ayarlı)")
    for k in TUM:
        ag_pd = np.mean([r["pd_kal"] * 100 for r in v if r["kosul"] == k and r["det"] == "ag_genel"])
        ag_yt = np.mean([r["yt_kal"] for r in v if r["kosul"] == k and r["det"] == "ag_genel"])
        satir = [r for r in v if r["kosul"] == k and r["det"] not in ("FARK", "OZET", "ag_genel") and r.get("tohum") == 0]
        ay = " ".join(f"{r['det']}={r['pd_kal'] * 100:.1f}/{r['yt_kal']:.2f}" for r in satir if r["det"] in AYLAR)
        kl = max((r for r in satir if r["det"] not in AYLAR), key=lambda r: r["pd_kal"])
        print(f"    {k:14s} ağ {ag_pd:5.1f}/{ag_yt:.2f} | {kl['det']} {kl['pd_kal'] * 100:.1f}/{kl['yt_kal']:.2f} | {ay}")


if __name__ == "__main__":
    main()
