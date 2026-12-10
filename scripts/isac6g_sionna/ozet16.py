"""SONUC16 için ek özet: cadde eşiği hedef ortamda; ağ ve dedektörler için 4 koşul ortalaması yanlış tespit/harita ve yakalama. python -X utf8 ozet16.py"""
import json, pathlib, numpy as np
KOK = pathlib.Path(__file__).resolve().parent
KOS = ["test", "genis_bant", "kismi_bant", "ton"]
cad = json.load(open(KOK / "cikti" / "d14" / "temel.json", encoding="utf8"))
def det(satir, ad, tohum=0):
    return [s for s in satir if s.get("det") == ad and s["kosul"] in KOS and s.get("tohum") == tohum]
def satirlar(env, mod):
    return json.load(open(KOK / "cikti" / "d16" / f"{env}_{mod}.json", encoding="utf8"))
ADLAR = [s["det"] for s in satirlar("M1", "sokak") if s.get("det") not in ("FARK", "OZET", "ag_genel") and s["kosul"] == "test"]
liste = [("M1", "sokak"), ("E1", "sokak"), ("F1", "sokak"), ("K1", "sokak"), ("A1", "kendi"), ("A1", "sokak")]
print("Cadde eşiği (0,01 hedef) yanlış tespit/harita, 4 koşul ortalaması; en sağda yakalama %")
print(f"{'ortam':10s}" + "".join(f"{a[:14]:>16s}" for a in ["ag(8 tohum)", "ay_amf", "komsu_genel", "ay_ca", "dedektor ort(14)", "dedektor maks"]))
cikt = {}
for env, mod in liste:
    try:
        s = satirlar(env, mod)
    except FileNotFoundError:
        continue
    ag = np.mean([np.mean([x["yt_sokak0.01"] for x in s if x.get("det") == "ag_genel" and x["kosul"] == k]) for k in KOS])
    agpd = np.mean([np.mean([x["pd_sokak0.01"] for x in s if x.get("det") == "ag_genel" and x["kosul"] == k]) for k in KOS]) * 100
    ytl, pdl = {}, {}
    for a in ADLAR:
        ytl[a] = np.mean([x["yt_sokak0.01"] for x in det(s, a)])
        pdl[a] = np.mean([x["pd_sokak0.01"] for x in det(s, a)]) * 100
    v = list(ytl.values())
    print(f"{env + '/' + mod:10s}{ag:16.4f}{ytl['ay_amf']:16.4f}{ytl['komsu_genel']:16.4f}{ytl['ay_ca']:16.4f}{np.mean(v):16.4f}{np.max(v):16.4f}   pd: ağ {agpd:.1f} amf {pdl['ay_amf']:.1f} komsu_genel {pdl['komsu_genel']:.1f} en iyi {max(pdl.values()):.1f} ({max(pdl, key=pdl.get)})")
# cadde referansı: d14 temel.json yt_kal
ag = np.mean([np.mean([x["yt_kal"] for x in cad if x.get("det") == "ag_genel" and x["kosul"] == k]) for k in KOS])
ytl = {a: np.mean([x["yt_kal"] for x in det(cad, a)]) for a in ADLAR}
print(f"{'cadde':10s}{ag:16.4f}{ytl['ay_amf']:16.4f}{ytl['komsu_genel']:16.4f}{ytl['ay_ca']:16.4f}{np.mean(list(ytl.values())):16.4f}{np.max(list(ytl.values())):16.4f}")
