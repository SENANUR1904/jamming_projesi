"""OLCUTLER16 karar kuralları ve özet tablolar. Normal Python:  python -X utf8 karar16.py [MOD]   (MOD = sokak | kendi; varsayılan sokak)
Girdi: cikti/d16/ENV_MOD.json (deney16.py), cadde referansı cikti/d14/temel.json. Çıktı: ekrana + cikti/d16/karar_MOD.log
"""
import json
import pathlib
import sys

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent
MOD = sys.argv[1] if len(sys.argv) > 1 else "sokak"
ENVLER = ["M1", "E1", "F1", "A1", "K1"]
ADLAR = {"M1": "Munich (en kapalı)", "E1": "Etoile (en kapalı)", "F1": "Floransa (en kapalı)", "A1": "Açık alan (yalnız zemin)", "K1": "Dar sürekli kanyon"}
KOS = ["test", "genis_bant", "kismi_bant", "ton"]
KISA = dict(test="saldırısız", genis_bant="geniş bant", kismi_bant="kısmi bant", ton="ton")
cikti = []


def yaz(s=""):
    print(s)
    cikti.append(s)


def yukle(yol):
    return json.load(open(yol, encoding="utf8"))


def fark(satir, kosul, havuz, olcu="fa0.01", tohum="s8"):
    for s in satir:
        if s.get("det") == "FARK" and s["kosul"] == kosul and s.get("havuz") == havuz and s.get("tohumlar") == tohum and s["olcu"] == olcu:
            return s


def s_kural(satir, havuz):
    r = [fark(satir, k, havuz) for k in KOS]
    return sum(1 for x in r if x["fark"] >= 5 and x["alt"] > 0), r


def ag_satirlari(satir, kosul):
    return [s for s in satir if s.get("det") == "ag_genel" and s["kosul"] == kosul]


def dedektor(satir, kosul, ad):
    return next(s for s in satir if s.get("det") == ad and s["kosul"] == kosul and s.get("tohum") == 0)


def kalibrasyon(satir, kosul, alan="yt_sokak0.01"):
    ag = [s[alan] for s in ag_satirlari(satir, kosul)]
    return float(np.mean(ag)), float(np.max(ag)), float(np.min(ag))


# --- cadde referansı (d14, kendi eşiğiyle; eşit yanlış tespit D)
cad = yukle(KOK / "cikti" / "d14" / "temel.json")
yaz(f"## Cadde (eğitim ortamı) referansı: d14 h14, 8 tohum, 1000+1000 sahne")
for hv in ("h6", "h10", "h14"):
    n, r = s_kural(cad, hv)
    yaz(f"{hv}: S {n}/4 | " + " | ".join(f"{KISA[k]} {x['fark']:+.1f} [{x['alt']:+.1f}, {x['ust']:+.1f}] ({x['ref']})" for k, x in zip(KOS, r)))
ozet_c = next(s for s in cad if s.get("det") == "OZET")
yaz(f"cadde G6 {ozet_c['G_h6']:.1f} G10 {ozet_c['G_h10']:.1f} G14 {ozet_c['G_h14']:.1f} | tepe SNR {ozet_c['tepe_snr_db']:.1f} dB")
yt_cad = {k: float(np.mean([dedektor(cad, k, "ag_genel")["yt_kal"] if False else s["yt_kal"] for s in ag_satirlari(cad, k)])) for k in KOS}
yaz("cadde, kendi eşiği (0,01 hedef): ağ yanlış tespit/harita " + " | ".join(f"{KISA[k]} {v:.4f}" for k, v in yt_cad.items()))
D_cad = {k: fark(cad, k, "h14")["fark"] for k in KOS}
yaz()

tablo = {}
for env in ENVLER:
    yol = KOK / "cikti" / "d16" / f"{env}_{MOD}.json"
    if not yol.exists():
        yaz(f"## {env} ({ADLAR[env]}): sonuç yok")
        continue
    satir = yukle(yol)
    oz = next(s for s in satir if s.get("det") == "OZET")
    yaz(f"## {env}: {ADLAR[env]} | mod {MOD} | hedef {oz['hedef']} (kal) | tepe SNR {oz['tepe_snr_db']:.1f} dB (cadde gürültüsüyle {oz['tepe_snr_db_sokak_gurultusu']:.1f}; cadde {ozet_c['tepe_snr_db']:.1f})"
        f" | sigma2 {oz['sigma2']:.2e}")
    yaz(f"G (eşik sahneleri): h6 {oz['G_h6']:.1f} h10 {oz['G_h10']:.1f} h14 {oz['G_h14']:.1f} | en iyi dedektör 0,01/0,03/0,1 (h14): "
        + " / ".join(f"{oz['klasik_h14'][str(f)]:.1f}" for f in (0.01, 0.03, 0.1))
        + " | ağ (8 tohum ort.) " + " / ".join(f"{np.mean([oz['ag'][str(t)][str(f)] for t in range(1, 9)]):.1f}" for f in (0.01, 0.03, 0.1)))
    for hv in ("h6", "h10", "h14"):
        n, r = s_kural(satir, hv)
        tablo[(env, hv)] = n
        yaz(f"  {hv}: S {n}/4 | " + " | ".join(f"{KISA[k]} {x['fark']:+.1f} [{x['alt']:+.1f}, {x['ust']:+.1f}] ({x['ref']}, ref {x['pd_ref']:.1f}, ağ {x['pd_ag']:.1f})"
                                           for k, x in zip(KOS, r)))
    r14 = [fark(satir, k, "h14") for k in KOS]
    yaz("  h14 D - cadde D (aynı koşul): " + " | ".join(f"{KISA[k]} {x['fark'] - D_cad[k]:+.1f}" for k, x in zip(KOS, r14)))
    for hv in ("h14",):
        for olcu in ("fa0.03", "fa0.1", "kal"):
            rr = [fark(satir, k, hv, olcu) for k in KOS]
            yaz(f"  {hv} {olcu}: " + " | ".join(f"{KISA[k]} {x['fark']:+.1f}" for k, x in zip(KOS, rr)))
    # kalibrasyon: cadde eşiği hedef ortamda
    yaz("  KALİBRASYON: cadde eşiği (0,01) hedef ortamda; yanlış tespit/harita (oran = /0,01):")
    for k in KOS:
        m, mx, mn = kalibrasyon(satir, k)
        pd_ag = float(np.mean([s["pd_sokak0.01"] for s in ag_satirlari(satir, k)])) * 100
        # dedektörler
        yt_det = {a: dedektor(satir, k, a)["yt_sokak0.01"] for a in dict.fromkeys(s["det"] for s in satir if s.get("tohum") == 0 and s.get("det") not in ("FARK", "OZET"))}
        pd_det = {a: dedektor(satir, k, a)["pd_sokak0.01"] * 100 for a in yt_det}
        en = max(yt_det, key=lambda a: pd_det[a])
        # dedektörlerin oran ortancası
        oran_det = np.median(list(yt_det.values())) / 0.01
        yaz(f"    {KISA[k]:11s} ağ yt ort {m:.4f} (tohum min {mn:.4f}, maks {mx:.4f}; oran {m / 0.01:.2f}) pd {pd_ag:.1f} | dedektör yt ortanca oran {oran_det:.2f} (aralık "
            f"{min(yt_det.values()) / 0.01:.2f}-{max(yt_det.values()) / 0.01:.2f}) | cadde-eşik pd en iyi dedektör {en} yt {yt_det[en]:.4f} pd {pd_det[en]:.1f}")
    ort = float(np.median([kalibrasyon(satir, k)[0] / 0.01 for k in KOS]))
    kayma = ort > 2 or ort < 0.5
    tablo[(env, "oran")] = ort
    yaz(f"  -> ağ yanlış alarm oranı (dört koşul ortancası) {ort:.2f} x hedef: " + ("KAYMA var" if kayma else "kayma yok (0,5-2 aralığında)"))
    yaz(f"  kendi 'kal' eşiğiyle (hedef ortamın kal sahneleri) ağ yt: " + " | ".join(f"{KISA[k]} {np.mean([s['yt_kal'] for s in ag_satirlari(satir, k)]):.4f}" for k in KOS))
    yaz()

yaz("## Özet (karar kuralı, h14)")
for env in ENVLER:
    if (env, "h14") in tablo:
        n = tablo[(env, "h14")]
        yaz(f"{env}: S {n}/4 ({'korunuyor' if n >= 3 else 'kısmen' if n >= 1 else 'yok/geride'}) | ağ yanlış alarm oranı {tablo[(env, 'oran')]:.2f}")
open(KOK / "cikti" / "d16" / f"karar_{MOD}.log", "w", encoding="utf8").write("\n".join(cikti))
