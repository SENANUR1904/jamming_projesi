"""Danışma raporunu (PDF) üretir: HTML kurar, Edge ile yazdırır. Grafik ve tablolar sonuç dosyalarından okunur.

Çalıştırma (proje kökünden): python -X utf8 scripts/rapor_pdf/olustur.py
Girdi: scripts/isac6g/cikti/sonuc.csv, sonuc2.csv; scripts/makale_kapi/cikti/huso_tekrar.json (git dışı;
deney betikleri çalıştırılınca oluşur). Çıktı: docs/6g_jamming_arastirma_raporu.pdf
"""
import html
import json
import pathlib
import subprocess
import sys

import pandas as pd

KOK = pathlib.Path(__file__).resolve().parents[2]
CIKTI = pathlib.Path(__file__).resolve().parent / "cikti"
CIKTI.mkdir(exist_ok=True)
PDF = KOK / "docs" / "6g_jamming_arastirma_raporu.pdf"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

MAVI, TURUNCU, YESIL = "#257de0", "#f47230", "#00b894"
MUREKKEP, SOLUK, IZGARA = "#191919", "#5f5f5f", "#e3e3e3"


def yuzde(x):
    return f"%{100 * x:.0f}"


def ondalik(x, n=2):
    return f"{x:.{n}f}".replace(".", ",")


def tablo(baslik, satirlar, sinif="", genislik=None):
    cg = "" if not genislik else "<colgroup>" + "".join(f'<col style="width:{g}%">' for g in genislik) + "</colgroup>"
    bas = "".join(f"<th>{h}</th>" for h in baslik)
    govde = "".join("<tr>" + "".join(h if str(h).startswith("<td") else f"<td>{h}</td>" for h in s) + "</tr>" for s in satirlar)
    return f'<table class="{sinif}">{cg}<thead><tr>{bas}</tr></thead><tbody>{govde}</tbody></table>'


def lejant(ogeler):
    return '<div class="lejant">' + "".join(f'<span><i style="background:{r}"></i>{a}</span>' for a, r in ogeler) + "</div>"


def cubuk(kategoriler, seriler, yukseklik=250, genislik=700):
    """Gruplu çubuk grafik; değerler 0-1, her çubuğun üstünde etiket."""
    sol, alt, ust = 40, 40, 16
    ic_g, ic_y = genislik - sol - 8, yukseklik - alt - ust
    s = [f'<svg viewBox="0 0 {genislik} {yukseklik}" width="100%" role="img">']
    for v in [0, .25, .5, .75, 1]:
        y = ust + ic_y * (1 - v)
        s.append(f'<line x1="{sol}" x2="{genislik - 8}" y1="{y:.1f}" y2="{y:.1f}" stroke="{IZGARA}" stroke-width="1"/>'
                 f'<text x="{sol - 6}" y="{y + 3.5:.1f}" text-anchor="end" font-size="10" fill="{SOLUK}">{yuzde(v)}</text>')
    grup = ic_g / len(kategoriler)
    bg = min(30, (grup - 18) / len(seriler) - 2)
    for i, kat in enumerate(kategoriler):
        x0 = sol + i * grup + (grup - len(seriler) * (bg + 2)) / 2
        for j, (_, renk, degerler) in enumerate(seriler):
            v = degerler[i]
            x, h = x0 + j * (bg + 2), max(ic_y * v, 1.5)
            y, r = ust + ic_y - h, min(4, h)
            s.append(f'<path d="M{x:.1f},{ust + ic_y} V{y + r:.1f} Q{x:.1f},{y:.1f} {x + r:.1f},{y:.1f} H{x + bg - r:.1f} '
                     f'Q{x + bg:.1f},{y:.1f} {x + bg:.1f},{y + r:.1f} V{ust + ic_y} Z" fill="{renk}"/>'
                     f'<text x="{x + bg / 2:.1f}" y="{y - 3:.1f}" text-anchor="middle" font-size="9.5" fill="{MUREKKEP}">{100 * v:.0f}</text>')
        for k, satir in enumerate(kat.split("\n")):
            s.append(f'<text x="{sol + i * grup + grup / 2:.1f}" y="{ust + ic_y + 15 + 11 * k}" text-anchor="middle" font-size="10.5" fill="{MUREKKEP}">{satir}</text>')
    return "".join(s) + "</svg>"


def sacilim(noktalar):
    g = 330
    sol, alt, ust, sag = 46, 40, 10, 10
    b = g - sol - sag
    x = lambda v: sol + b * (v - 0.1) / 0.9
    y = lambda v: ust + b * (1 - (v - 0.1) / 0.9)
    yuk = ust + b + alt
    s = [f'<svg viewBox="0 0 {g} {yuk}" width="62%" role="img">']
    for v in [.2, .4, .6, .8, 1.0]:
        s.append(f'<line x1="{sol}" x2="{sol + b}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{IZGARA}"/>'
                 f'<line y1="{ust}" y2="{ust + b}" x1="{x(v):.1f}" x2="{x(v):.1f}" stroke="{IZGARA}"/>'
                 f'<text x="{sol - 6}" y="{y(v) + 3.5:.1f}" text-anchor="end" font-size="10" fill="{SOLUK}">{ondalik(v, 1)}</text>'
                 f'<text x="{x(v):.1f}" y="{ust + b + 14}" text-anchor="middle" font-size="10" fill="{SOLUK}">{ondalik(v, 1)}</text>')
    s.append(f'<line x1="{x(.1)}" y1="{y(.1)}" x2="{x(1)}" y2="{y(1)}" stroke="{SOLUK}" stroke-dasharray="4 4"/>')
    for a, c in noktalar:
        s.append(f'<circle cx="{x(a):.1f}" cy="{y(c):.1f}" r="4.5" fill="{MAVI}" stroke="#fff" stroke-width="1.5"/>')
    s.append(f'<text x="{sol + b / 2}" y="{yuk - 6}" text-anchor="middle" font-size="11" fill="{MUREKKEP}">Makalede bildirilen AUC</text>'
             f'<text transform="translate(12 {ust + b / 2}) rotate(-90)" text-anchor="middle" font-size="11" fill="{MUREKKEP}">Bizim kurulumumuzda AUC</text>')
    return "".join(s) + "</svg>"


def sema():
    def kutu(x, y, w, h, baslik, alt, dolgu="#f4f6f9", cizgi="#9aa3b2"):
        s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{dolgu}" stroke="{cizgi}"/>'
        s += f'<text x="{x + w / 2}" y="{y + 20}" text-anchor="middle" font-size="12.5" font-weight="600" fill="{MUREKKEP}">{baslik}</text>'
        for k, t in enumerate(alt):
            s += f'<text x="{x + w / 2}" y="{y + 36 + 13 * k}" text-anchor="middle" font-size="10.5" fill="{SOLUK}">{t}</text>'
        return s

    def ok(x1, y1, x2, y2, renk, etiket, ex, ey, kesik=False):
        d = ' stroke-dasharray="5 4"' if kesik else ""
        ucu = {MAVI: "m", TURUNCU: "t", MUREKKEP: "k"}[renk]
        return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{renk}" stroke-width="2"{d} marker-end="url(#{ucu})"/>'
                f'<text x="{ex}" y="{ey}" text-anchor="middle" font-size="10.5" fill="{MUREKKEP}">{etiket}</text>')

    tanim = "<defs>" + "".join(
        f'<marker id="{i}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="{r}"/></marker>' for i, r in [("m", MAVI), ("t", TURUNCU), ("k", MUREKKEP)]) + "</defs>"
    return ('<svg viewBox="0 0 700 240" width="100%" role="img">' + tanim
            + kutu(260, 70, 180, 100, "ISAC baz istasyonu", ["4 antenli alıcı", "haberleşme görünümü", "+ algılama görünümü"], "#eaf2fc", MAVI)
            + kutu(10, 20, 140, 60, "Kullanıcı", ["uplink verisi + pilot"])
            + kutu(550, 20, 140, 60, "Hedefler ve", ["çevre yansımaları"])
            + kutu(260, 192, 180, 44, "Saldırgan", ["jammer veya sahte hedef"], "#fdeee6", TURUNCU)
            + ok(150, 55, 258, 95, MAVI, "haberleşme (uplink)", 205, 58)
            + ok(440, 90, 548, 50, MAVI, "gönderilen sinyal", 487, 50)
            + ok(550, 78, 442, 125, MAVI, "yankı", 515, 118)
            + ok(350, 191, 350, 172, TURUNCU, "", 0, 0, True)
            + "</svg>")


# ---------------------------------------------------------------- veri
def veri():
    t = pd.read_csv(KOK / "scripts" / "isac6g" / "cikti" / "sonuc.csv")
    o = t.groupby(["gorunum", "yontem", "istatistik", "aile"], dropna=False).yakalama.mean().reset_index()
    banka = o[o.yontem == "klasik_banka"].groupby("aile").yakalama.max()
    ogrenen = o[~o.yontem.isin(["klasik_tek", "klasik_banka"])].groupby("aile").yakalama.max()
    mah = o[o.yontem == "mahalanobis"].pivot_table(index="aile", columns="gorunum", values="yakalama")
    fa = t.groupby(["gorunum", "yontem"]).fa.mean()
    t2 = pd.read_csv(KOK / "scripts" / "isac6g" / "cikti" / "sonuc2.csv")
    rf = t2[(t2.karisim == "T1") & (t2.model == "rf")].groupby(["aile", "gorunum"]).yakalama.mean().unstack()
    sys.path.insert(0, str(KOK / "scripts" / "makale_kapi"))
    from huso_tekrar import MAKALE_AUC
    r = json.load(open(KOK / "scripts" / "makale_kapi" / "cikti" / "huso_tekrar.json", encoding="utf8"))
    a = pd.DataFrame(r["auc"])
    g = a[a.det == "raw_ae"].groupby(["senaryo", "tur", "deger"]).auc.mean()
    noktalar = [(m, float(g.loc[k])) for k, m in MAKALE_AUC.items()]
    return banka, ogrenen, mah, fa, rf, noktalar


YZ_SIRA = ["test", "genis_bant", "kismi_bant", "darbeli", "ton", "menzil_seridi", "doppler_seridi"]
YZ_AD = {"test": "Saldırı yok", "genis_bant": "Geniş bant", "kismi_bant": "Kısmi bant", "darbeli": "Darbeli", "ton": "Ton",
         "menzil_seridi": "Menzil şeridi", "doppler_seridi": "Doppler şeridi"}


def yz_veri():
    """Yapay zekâ deneyleri: (ilk pilot tablosu, ikinci deney tablosu). Girdi: scripts/isac6g_yz/cikti/*.json"""
    c = KOK / "scripts" / "isac6g_yz" / "cikti"
    oku = lambda ad: json.load(open(c / ad, encoding="utf8"))
    ag = pd.DataFrame(oku("pilot.json")["tespit"])
    ag = ag[ag.det == "ag"].groupby("kosul")[["yt", "pd"]].mean()
    bz = pd.DataFrame(oku("beyazlatma.json"))
    bz = bz[bz.det == "beyaz_cfar"].groupby("kosul")[["yt", "pd"]].mean()
    ilk = pd.DataFrame({"ag_yt": ag.yt, "bz_yt": bz.yt, "ag_pd": ag["pd"], "bz_pd": bz["pd"]}).reindex(YZ_SIRA)
    iki = pd.DataFrame([s for i in [1, 2, 3] for s in oku(f"ikinci_{i}.json")])
    guclu = pd.DataFrame(oku("guclu_klasik.json"))
    es = pd.concat([iki, guclu]).groupby(["kosul", "det"]).pd_esit_yt.mean().unstack().reindex(YZ_SIRA)
    son = pd.DataFrame({"ilk_klasik": es[["cfar_genel", "cfar_satir_sutun"]].max(axis=1),
                        "guclu": es[list(guclu.det.unique())].max(axis=1),
                        "ag": es[["ag_genel", "ag_satir_sutun"]].max(axis=1)})
    return ilk, son


def yz_bolumu():
    ilk, son = yz_veri()
    fark = 100 * (son.ag - son.guclu)
    ilk_tablo = tablo(["Koşul", "Yanlış tespit / harita: ağ", "beyazlatma + CFAR", "Yakalama: ağ", "beyazlatma + CFAR"],
                      [[YZ_AD[k], ondalik(r.ag_yt), ondalik(r.bz_yt), yuzde(r.ag_pd), yuzde(r.bz_pd)] for k, r in ilk.iterrows()],
                      "say", [24, 22, 20, 16, 18])
    son_tablo = tablo(["Koşul", "İlk klasik", "Güçlendirilmiş klasik", "Yapay zekâ", "Ağ - güçlendirilmiş (puan)"],
                      [[YZ_AD[k], yuzde(r.ilk_klasik), yuzde(r.guclu), yuzde(r.ag), ondalik(fark[k], 1)] for k, r in son.iterrows()],
                      "say", [24, 16, 22, 16, 22])
    sekil = cubuk([YZ_AD[k].replace(" ", "\n", 1) for k in YZ_SIRA],
                  [("İlk klasik", SOLUK, list(son.ilk_klasik)), ("Güçlendirilmiş klasik", MAVI, list(son.guclu)),
                   ("Yapay zekâ", TURUNCU, list(son.ag))])
    return f"""
<h2>7. Deney hattı IV: jamming altında yapay zekâlı hedef tespiti</h2>
<p><b>Soru.</b> ISAC baz istasyonunun menzil-Doppler haritasında hedef arayan bir sinir ağı, eğitimde hiç görmediği jamming
altında klasik dedektörlerden (CFAR) daha mı iyidir? Genel fikir radarda yapılmıştır [19]-[21]; dar OFDM-ISAC biçimini
aramalarımızda bulamadık. Benzetim Tablo 5'teki algılama sahnesidir; hedefler zayıf seçildi (eleman başına -40 ile -22 dB).
Jammer aileleri: geniş bant, kısmi bant, darbeli, ton ve iki yapılı tekrarlayıcı (menzil ve Doppler şeridi). Ağlar yalnız
jamming'siz sahnelerle eğitildi; eşik yine yalnız normal veriden, harita başına 0,1 yanlış tespit. Her deney 3 tohum.</p>

<h3>7.1 İlk pilot: eksik klasik taban çizgisi</h3>
<p>Küçük bir evrişimli ağ, jamming altında yanlış alarm kontrolünü kaybetti; ama karşılaştırdığımız CFAR da kaybediyordu.
Nedeni klasik tarafta en temel çarenin, antenler arası uzamsal beyazlatmanın, olmamasıydı. Eklenince öğrenme içermeyen yöntem
düz jammer'larda ağı açık farkla geçti.</p>
{ilk_tablo}
<div class="tb">Tablo 8. İlk pilot. Beyazlatma sonradan eklendi; şeritli jammer'da iki yöntem de başarısız.</div>

<h3>7.2 İkinci deney: aynı ön işlem, daha güçlü ağ</h3>
<p>Adil olması için iki öğrenmesiz ön işlemin (genel beyazlatma; satır ve sütun boyunca ayrı beyazlatma) her biri hem CFAR'a hem
daha büyük bir ağa (5 evrişim katmanı, 32 kanal) verildi. Ölçütler önceden yazıldı. İlk sonuç ağın lehineydi: altı jamming
ailesinin altısında 6-13 puan. Bunu bulgu saymadan klasik tarafa baktık: CFAR tek hücreye bakıyordu, oysa hedefin enerjisi komşu
hücrelere yayılır. Komşu hücreleri toplayan ve haritayı sık örnekleyen öğrenmesiz dedektörler <b>sonradan</b> eklenince fark
büyük ölçüde kapandı.</p>
<figure>{lejant([("İlk klasik", SOLUK), ("Güçlendirilmiş klasik", MAVI), ("Yapay zekâ", TURUNCU)])}{sekil}
<figcaption>Şekil 5. Eşit yanlış tespitte hedef yakalama (%). Her sütunda ilgili seçeneklerin en iyisi.</figcaption></figure>
{son_tablo}
<div class="tb">Tablo 9. İkinci deney (3 tohum ortalaması).</div>
<p><b>Sonuç.</b> Ağın güçlendirilmiş klasik yönteme üstünlüğü küçüktür ({ondalik(fark.min(), 1)} ile {ondalik(fark.max(), 1)} puan).
Küçük olsa da çoğunlukla tohumlar arasında aynı yöndedir. Klasik tarafı ayrıca ayarlamadık; daha iyi bir klasik dedektör farkı
daha da azaltabilir. Yan gözlem: satır-sütun beyazlatma, şeritli jammer'da klasik yöntemin yanlış tespitini harita başına
7-9'dan 0,1'e indirdi. Koşu sırasında bir ağın eğitimi çöktü; yalnız o ağ farklı başlangıçla yeniden eğitildi.</p>
"""


STIL = """
@page { size: A4; margin: 17mm 16mm 18mm 16mm;
  @bottom-center { content: counter(page); font: 9pt 'Segoe UI', sans-serif; color: #777; } }
* { box-sizing: border-box; }
body { font: 10.2pt/1.5 'Segoe UI', Calibri, sans-serif; color: #191919; margin: 0; }
h1 { font-size: 19pt; line-height: 1.22; margin: 0 0 6px; letter-spacing: -.2px; }
h2 { font-size: 13.5pt; margin: 20px 0 7px; padding-bottom: 3px; border-bottom: 1.5px solid #257de0; break-after: avoid; }
h3 { font-size: 11pt; margin: 13px 0 5px; break-after: avoid; }
p { margin: 0 0 7px; text-align: justify; hyphens: auto; }
ul, ol { margin: 0 0 8px; padding-left: 19px; } li { margin-bottom: 3px; }
.alt { color: #5f5f5f; font-size: 10pt; margin-bottom: 10px; }
.ozet { background: #f4f6f9; border-left: 4px solid #257de0; padding: 9px 13px; margin: 10px 0; }
.ozet p:last-child { margin: 0; }
.soru { border: 1.5px solid #f47230; border-radius: 8px; padding: 9px 13px; margin: 10px 0; break-inside: avoid; }
.soru h3 { margin-top: 0; }
table { width: 100%; border-collapse: collapse; font-size: 9pt; line-height: 1.35; margin: 5px 0 4px; break-inside: avoid; }
th { text-align: left; background: #eef1f6; padding: 4px 6px; border-bottom: 1.2px solid #9aa3b2; }
td { padding: 3.5px 6px; border-bottom: 1px solid #e3e3e3; vertical-align: top; }
table.say td:not(:first-child), table.say th:not(:first-child) { text-align: right; font-variant-numeric: tabular-nums; }
figure { margin: 9px 0; break-inside: avoid; text-align: center; }
figcaption, .tb { font-size: 8.8pt; color: #5f5f5f; text-align: left; margin: 3px 0 9px; }
.lejant { font-size: 9pt; display: flex; gap: 16px; justify-content: center; margin-bottom: 3px; flex-wrap: wrap; }
.lejant i { display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 5px; }
.kay { font-size: 8.6pt; line-height: 1.38; } .kay li { margin-bottom: 2px; }
a { color: #1b62b3; text-decoration: none; word-break: break-all; }
code { font: 8.8pt Consolas, monospace; background: #f1f1f1; padding: 0 3px; border-radius: 3px; }
.bolme { break-inside: avoid; }
"""


def govde():
    banka, ogrenen, mah, fa, rf, noktalar = veri()
    fark = [abs(a - b) for a, b in noktalar]
    sira = ["genis_bant", "kismi_bant", "darbeli", "ton", "pilot_hedefli", "sahte_hedef"]
    ad = {"genis_bant": "Geniş bant", "kismi_bant": "Kısmi bant", "darbeli": "Darbeli", "ton": "Ton",
          "pilot_hedefli": "Pilot hedefli", "sahte_hedef": "Sahte hedef"}

    def hucre(v):
        a = 0.06 + 0.5 * v
        return f'<td style="background:rgba(37,125,224,{a:.2f});text-align:right">{yuzde(v)}</td>'

    sekil_isac = cubuk(["Geniş\nbant", "Kısmi\nbant", "Darbeli", "Ton", "Pilot\nhedefli", "Sahte\nhedef"],
                       [("Klasik testler birlikte", MAVI, [banka[a] for a in sira]),
                        ("En iyi öğrenen model", TURUNCU, [ogrenen[a] for a in sira])])
    s2 = ["pilot_hedefli", "ul_genis", "ul_darbeli", "algi_genis", "algi_darbeli"]
    sekil_iki = cubuk(["Pilot hedefli\n(yalnız hab.)", "Geniş bant\n(yalnız hab.)", "Darbeli\n(yalnız hab.)",
                       "Geniş bant\n(yalnız algı)", "Darbeli\n(yalnız algı)"],
                      [("Yalnız ilgili görünüm", MAVI, [rf.loc[a, "haberlesme" if i < 3 else "algilama"] for i, a in enumerate(s2)]),
                       ("İki görünüm tek modelde", TURUNCU, [rf.loc[a, "ikisi"] for a in s2]),
                       ("Ayrı modeller + VEYA", YESIL, [rf.loc[a, "veya"] for a in s2])])
    gorunum_tablo = tablo(["Saldırı", "Yalnız haberleşme", "Yalnız algılama", "İkisi birlikte"],
                          [[ad[a], hucre(mah.loc[a, "haberlesme"]), hucre(mah.loc[a, "algilama"]), hucre(mah.loc[a, "ikisi"])] for a in sira],
                          "say", [34, 22, 22, 22])

    return f"""
<h1>6G'ye Doğru Fiziksel Katman Jamming Tespiti:<br>Literatür, Deneyler ve Açık Sorular</h1>
<div class="alt">Araştırma durum raporu, görüş almak için &nbsp;·&nbsp; 1 Aralık 2026<br>
Hazırlayan: Nurhat Baydağ &nbsp;·&nbsp; Başlangıç projesi: Senanur Çolayır (Bingöl Üniversitesi)<br>
Literatür taraması, benzetimler, analiz ve metin bir yapay zekâ asistanı (Claude) yardımıyla hazırlandı.
Bu bir dergiye gönderilmiş makale değildir; atıf yapmadan önce sayılar ve kaynaklar doğrulanmalıdır.</div>

<div class="ozet">
<p><b>Özet.</b> Amacımız, GNU Radio ile yapılmış bir jamming tespiti ders projesinden güçlü bir 6G makalesine giden bir yol
bulmaktı. Literatürü taradık ve dört ana deney hattı kurduk: (i) gerçek uydu bağlantısı (Iridium) verisinde alarm eşiğinin zamana ve
ortama dayanıklılığı, (ii) 6G'nin bütünleşik algılama ve haberleşme (ISAC) senaryosunda daha önce görülmemiş saldırıların
yakalanması, (iii) bu sırada görünen bir etkinin çürütülmesi denemesi, (iv) jamming altında yapay zekâ ile hedef tespiti. Yayımlanmış bir çalışmanın dedektörünü yüksek uyumla
yeniden kurabildik (ortalama AUC farkı {ondalik(sum(fark) / len(fark), 3)}). Ancak <b>güçlü bir makaleyi taşıyacak yeni bir yöntem
ya da bulgu elde edemedik</b>: umut veren iddialar ya daha önce çalışılmıştı ya da sınamada tutmadı. Bu belge neyi denediğimizi,
neyin neden elendiğini ve nerede yardıma ihtiyacımız olduğunu anlatır.</p>
</div>

<div class="soru">
<h3>Senden istediğim</h3>
<ol>
<li>Bu sonuçlarda yayımlanmaya değer bulduğun bir şey var mı? Varsa hangisi, hangi tür mecra için?</li>
<li>6G'de jamming ya da ISAC güvenliği alanında bildiğin, gerçekten açık ve önemli bir problem var mı?</li>
<li>Benzetimde seni en çok rahatsız eden varsayım hangisi (Bölüm 5.3)?</li>
<li>Gerçek ölçüm için SDR ya da laboratuvar erişimi bulmanın bir yolu var mı?</li>
<li>Bu konuda bize yol gösterebilecek bir hoca ya da grup önerebilir misin?</li>
</ol>
<div class="tb" style="margin:0">Vaktin azsa: Özet, Şekil 5 ve Bölüm 8 yeterli.</div>
</div>

<h2>1. Giriş ve bağlam</h2>
<p>Jamming (karıştırma), alıcıya bilerek girişim göndererek haberleşmeyi ya da algılamayı bozma saldırısıdır. Fiziksel katman
tespiti bu saldırıyı doğrudan alınan sinyalden fark etmeye çalışır. Alan olgundur ve geniş derlemeleri vardır [1], [2].</p>
<p>6G için ITU'nun IMT-2030 çerçevesi, kullanım senaryoları arasında <b>bütünleşik algılama ve haberleşmeyi (ISAC)</b> sayar [3]:
baz istasyonu aynı dalga biçimiyle hem veri taşır hem radar gibi çevreyi algılar. Bu, saldırgana yeni bir hedef (algılama), savunana
ise ikinci bir gözlem kaynağı verir. Dalga biçimi tarafında 3GPP'nin 6G için indirme yönünde CP-OFDM, yükleme yönünde CP-OFDM ve
DFT-s-OFDM üzerinde anlaştığı bildirilmektedir [4]; bu yüzden benzetimlerimiz OFDM tabanlıdır ve OTFS gibi aday dalga biçimlerini
ana eksen yapmadık.</p>
<p><b>Kısıtlarımız.</b> Kendi radyo donanımımız (SDR) yok; kendi gerçek ölçümümüzü alamıyoruz. Yalnız benzetim ve herkese açık veri
kullanabildik.</p>

<h2>2. Başlangıç projesi</h2>
<p>Ders projesi, GNU Radio ile beş sınıf sinyal üretir (normal, sürekli, ton, süpürmeli ve darbeli jammer; çok yollu kanal),
1024 örneklik pencerelerden 10 istatistiksel/spektral öznitelik çıkarır ve iki aşamalı bir sistem kurar: Isolation Forest ile
saldırı var mı kararı, Random Forest ile tür sınıflandırması. Ayrıca darbeli jammer eğitimden saklanarak "görülmemiş saldırı"
sınanır. Defterdeki sonuçlar Tablo 1'dedir.</p>
{tablo(["Ölçü (özgün defter)", "Sonuç"], [
    ["Yalnız normalle eğitilen Isolation Forest: saldırı yakalama / yanlış alarm", "%95,7 / %4,8"],
    ["Denetimli ikili Random Forest: doğruluk", "%98,8"],
    ["Jammer türü sınıflandırma doğruluğu (4 sınıf)", "%89,1"],
    ["Saklanan darbeli jammer: Isolation Forest yakalama", "%98,2"],
    ["Saklanan darbeli jammer: denetimli modelin onu ne sandığı", "%98,1 'sürekli jammer', %1,7 'normal'"]], genislik=[66, 34])}
<div class="tb">Tablo 1. Başlangıç projesinin sonuçları.</div>
<p>Bunlar düşük örnekleme hızlı (32 kHz) öğretici bir kurulumdan gelir ve saldırılar güç bakımından belirgindir. Makale için
daha gerçekçi bir problem gerekiyordu.</p>

<h2>3. İlgili çalışmalar</h2>
<p>Taramalar Kasım 2026'da web aramaları, arXiv ve OpenAlex ile yapıldı. <b>Sistematik derleme değildir</b>; birçok kayıt yalnız
özet düzeyinde görüldü. Aşağıda "bulunamadı" ifadesi "yok" anlamına gelmez.</p>

<h3>3.1 6G fiziksel katman tehdit manzarası</h3>
{tablo(["Başlık", "Dedektörün görebileceği iz", "Doluluk (yargımız)"], [
    ["ISAC algılamasına jamming / sahte hedef", "Menzil-Doppler haritasında taban yükselmesi, sahte hedef", "orta"],
    ["Kötü niyetli yeniden yapılandırılabilir yüzey (RIS)", "Kanal bilgisinde kararsızlık; ek güç yok", "orta"],
    ["Hüzme (beam) saldırıları, mmWave / THz", "Açı tutarsızlığı, ek yol", "orta"],
    ["Büyük / hücresiz (cell-free) MIMO pilot saldırıları", "Uzamsal kovaryansta ek yön", "çok"],
    ["Karasal olmayan ağlar (alçak yörünge uydu)", "Gürültü tabanında artış", "seyrek"],
    ["O-RAN ve yapay zekâ yerel erişim ağı", "KPI serileri, I/Q spektrogramı", "orta"],
    ["OTFS / AFDM gibi aday dalga biçimleri", "Gecikme-Doppler ızgarasında yayılma", "seyrek"],
    ["Öğrenen (RL / GAN) jammer", "Zamanla değişen güç ve zamanlama", "orta"],
    ["Anlamsal (semantic) haberleşme", "Göreve özel küçük bozulmalar", "orta"]], genislik=[42, 42, 16])}
<div class="tb">Tablo 2. Tehdit başlıkları ve 25 Kasım taramasındaki yoğunluk yargımız.</div>

<h3>3.2 ISAC'ta jamming ve saldırı tespiti: en yakın çalışmalar</h3>
{tablo(["Çalışma", "Ne yapıyor", "Bizim soruya yakınlığı"], [
    ["Arcangeloni vd., 2024 [5]", "MIMO-OFDM ISAC'ta jammersız yankıyla eğitilen VAE", "Yalnız algılama; tek aldatıcı jammer"],
    ["Meftah vd., 2025-2026 [6]", "ISAC'ta jammer; zaman-frekans temsilleri, federe görü modeli", "Denetimli; açık-küme gelecek iş"],
    ["Secure-ISAC kod deposu, 2026 [7]", "Haberleşme + radar + kamera; altı saldırı sınıfı; sınıf saklama seçeneği", "En yakını; yayımlanmış sonuç görülmedi"],
    ["Yıldırım vd., 2025 [8]", "Ucuz SDR ile algılamaya aldatıcı jamming ve spoofing", "Saldırı tarafı"],
    ["Bouferroum vd. (CITADEL), 2026 [9]", "Kanal bilgisinden bilinen ve sıfır-gün jamming", "ISAC değil"],
    ["Schösser vd., 2026 [10]", "OFDMA spektrum anomalisi için benzetim çerçevesi ve veri seti", "Algılama görünümü yok"],
    ["Aissou vd., 2026 [11]", "Öğrenen jammer ve sıfır-gün keşfi", "ISAC değil"]], genislik=[28, 44, 28])}
<div class="tb">Tablo 3. Yakın çalışmalar. "ISAC'ta saldırı tespiti" genel fikir olarak yeni değildir.</div>

<h3>3.3 Sahte hedef savunmaları</h3>
<p>Kopyalanıp geri gönderilen bir yankı, tek bakışta gerçek hedeften ayırt edilemez. Aklımıza gelen iki savunma önceden
çalışılmış: iz/zaman tutarlılığı (ISAC'ta RIS kaynaklı sahtecilik için [12]) ve ikinci baz istasyonu ya da sanal alıcıyla
konum tutarlılığı [13], [14]. Çok istasyonlu radarda da yerleşik bir konudur. [13]'ü okuyamadık.</p>

<h2>4. Deney hattı I: gerçek veride alarm eşiği</h2>
<p>Huso vd. [15] Iridium uydu mesajlarının ham I/Q kayıtlarını, jamming'li ve jamming'siz, dört ortamda (yüksek/düşük çok yollu x
sabit/hareketli alıcı) açık yayımlamıştır. Dedektör yalnız jamming'siz veriyle eğitilen küçük bir otoenkoderdir.</p>

<h3>4.1 Yeniden kurulum</h3>
<p>İşlem hattını (bozuk örnek temizleme, SNR geçerlilik süzgeci, SNR sınıfı dengeleme, 1072 parametreli otoenkoder, 1000
örneklik parçalar) Python'da yeniden kurduk. Makaledeki 17 koşulun tamamında AUC farkı 0,05'in içinde kaldı; ortalama mutlak fark
{ondalik(sum(fark) / len(fark), 3)}. Ortamlar arası eşik aktarımında da uyum var (yanlış alarm: bizde %63, makalede %61).</p>
<figure>{sacilim(noktalar)}<figcaption>Şekil 1. Yeniden kurulumun doğrulanması: 17 jamming koşulu. Kesik çizgi tam uyum.</figcaption></figure>

<h3>4.2 Üç iddiamızın sınanması</h3>
<p>Önceki, daha basit dedektörlerle gördüğümüz üç sonucu bir bildirinin ana mesajı yapmayı düşünüyorduk. Sadık dedektörle
yeniden sınamadan önce "ayakta kalır" ölçütlerini yazdık (hedef yanlış alarm %5).</p>
{tablo(["İddia", "Ölçüt", "Sonuç", "Durum"], [
    ["Eşik başka ortama taşınmıyor", "12 ortam çiftinin çoğunda yanlış alarm > %10", "5 çift > %10; 7 çift %7 ve altı", "<b>Tutmadı</b>"],
    ["Veriyi karışık bölmek sorunu gizliyor", "Zaman sıralı yanlış alarm, karışığın 2 katından fazla", "Dört senaryonun hiçbirinde", "<b>Tutmadı</b>"],
    ["Sürekli güncellenen eşik uzun süren jammer'ı yutuyor", "Yakalama, ideal eşiğin yarısından az", "%5; ideal %88 (10 koşul)", "Tuttu, ama beklenen"]], genislik=[28, 31, 27, 14])}
<div class="tb">Tablo 4. Son 200 parçaya bakan bir eşiğin 1000 parça süren jammer'ı "normal" sayması yapı gereğidir.</div>
<p><b>Düzeltme notu.</b> İlk deneylerde kayıtları dosya adına göre sıralayıp "zaman sırası" saymıştık; dosya numaraları kayıt
sırasını göstermiyor. O sürümden çıkan zaman sırası sonuçları geçersizdir.</p>
<p><b>Yeniden sınanmamış ön gözlem.</b> Alıcının raporladığı gürültü tabanı, veri setinin yaklaşık 40 MB'lık bir örnekleminde
sabit alıcılı iki ortamda oturumlar arasında 15-20 dB oynuyor ve zaman sıralı yanlış alarm (%14-57) karışık bölmeden (%2-6) belirgin yüksek çıkıyor. Bu
fark alıcı kazanç ayarından kaynaklanıyor olabilir; yazarlara sorulmadan bulgu sayılamaz.</p>

<h2>5. Deney hattı II: 6G ISAC'ta görülmemiş saldırılar</h2>
<p><b>Soru.</b> ISAC baz istasyonu, yalnız normal veriden (ya da başka saldırılardan) öğrenerek daha önce görmediği bir saldırıyı
yakalayabilir mi? Haberleşme ve algılama görünümleri neyi görüyor?</p>
<p>Daha önce küçük bir öğretici modelde iki görünümü birleştirmenin tek haberleşme görünümünü geçemediğini görmüştük
(yakalama: yalnız haberleşme %93, "VEYA" %91, skor birleştirme %88, ortak model %85, yalnız algılama %22; sahte hedef türü saldırılar hariç). Bunun üzerine daha
fiziksel, OFDM tabanlı bir benzetim kurduk.</p>

<h3>5.1 Sistem modeli</h3>
<figure>{sema()}<figcaption>Şekil 2. Aynı alıcıda iki gözlem: uplink haberleşmesi ve monostatik algılama (kendi sinyalinin yankısı).</figcaption></figure>
{tablo(["Öğe", "Ayar"], [
    ["Taşıyıcı / bant", "28 GHz; 256 alt taşıyıcı x 120 kHz (yaklaşık 31 MHz); 64 OFDM sembolü; QPSK"],
    ["Anten", "4 elemanlı doğrusal dizi"],
    ["Haberleşme kanalı", "8 yollu, açılı ve Doppler'li; gecikme yayılımı 30-300 ns; hız 0-30 m/s; SNR 5-25 dB; her 8 sembolde pilot"],
    ["Algılama sahnesi", "0-3 hareketli hedef, 6 durağan yansıtıcı; durağan yansıma ortalama çıkarılarak bastırılır"],
    ["Normal değişkenlik", "Alıcı gürültü seviyesi ±3 dB; %30 olasılıkla zayıf komşu hücre girişimi"],
    ["Saldırı gücü", "Jammer / gürültü oranı 0-15 dB; sahte hedef gücü gerçek hedefler düzeyinde"],
    ["Saldırılar", "Geniş bant, kısmi bant, darbeli, ton, yalnız pilot sembollerini vuran, sahte hedef"],
    ["Veri", "Normal: 3000 eğitim, 1500 eşik ayarı, 2000 test; her saldırı 800 sahne; 3 rastgele tohum"]], genislik=[22, 78])}
<div class="tb">Tablo 5. Benzetim ayarları. Kanal modeli 3GPP TR 38.901 değildir.</div>

<h3>5.2 Yöntemler ve sonuç</h3>
<p>Her görünümden yaklaşık on istatistik çıkarılır (alınan güç, artık gücü, alt taşıyıcı ve sembol bazında tepe oranları,
antenler arası kovaryansın öz değer ölçüleri vb.). <b>Klasik testler birlikte:</b> her istatistik ayrı eşiklenir, en olağandışı olan
karar verir. <b>Öğrenen modeller:</b> Mahalanobis uzaklığı ve Isolation Forest (yalnız normalle); Random Forest (sınanan saldırı
eğitimden çıkarılarak). Eşikler yalnız normal veriden, hedef yanlış alarm %5 (gerçekleşen %4,8-5,8).</p>
<figure>{lejant([("Klasik testler birlikte", MAVI), ("En iyi öğrenen model", TURUNCU)])}{sekil_isac}
<figcaption>Şekil 3. Saldırı yakalama oranı (%); her saldırı için üç görünümün en iyisi.</figcaption></figure>
<p>Deneyden önce yazdığımız kural şuydu: klasik testlerin %70'in altında kaldığı bir saldırıda öğrenen yöntem en az 10 puan
kazandırmıyorsa <b>yöntem katkısı yoktur</b>. Klasik testler hiçbir jammer'da %82'nin altına düşmedi; kural gereği yöntem katkısı
iddia edemiyoruz. Sahte hedefin yakalanamaması beklenen bir sonuçtur: işaret düzeyinde gerçek hedefle aynıdır.</p>
{gorunum_tablo}
<div class="tb">Tablo 6. Hangi görünüm neyi görüyor (yalnız normalle eğitilen Mahalanobis dedektörü).</div>

<h3>5.3 Bu benzetimin zayıf yerleri</h3>
<ul>
<li>Standart kanal modeli (TR 38.901 CDL/TDL) ve Sionna kullanılmadı; donanım bozulmaları (faz gürültüsü, kazanç kontrolü, doyma) yok.</li>
<li>Jammer tek noktadan, tek açıdan gelir; bu, çok antenli testlerin işini kolaylaştırır.</li>
<li>Haberleşme ve algılama sahneleri bağımsız üretilir; ortak geometri yoktur.</li>
<li>Normal girişim modeli basittir; yoğun bir hücresel ortam daha zor olabilir.</li>
</ul>

<h2>6. Deney hattı III: bir bulguyu çürütme denemesi</h2>
<p>İlk ISAC deneyinde ilginç bir şey gördük: yalnız pilotları vuran saldırı eğitimde yokken, iki görünümü tek modelde birleştiren
Random Forest onu neredeyse hiç yakalamıyor, yalnız haberleşme görünümünü kullanan aynı model yakalıyordu. Bunu bulgu saymadan
önce saldırı kümesini değiştirip sınadık (yalnız haberleşmeyi ya da yalnız algılamayı vuran jammer'lar eklendi; eğitimde yalnız
iki tarafı vuranlar var).</p>
<figure>{lejant([("Yalnız ilgili görünüm", MAVI), ("İki görünüm tek modelde", TURUNCU), ("Ayrı modeller + VEYA", YESIL)])}{sekil_iki}
<figcaption>Şekil 4. Eğitimde olmayan tek taraflı saldırılarda yakalama oranı (%), Random Forest.</figcaption></figure>
{tablo(["Önceden yazılan ölçüt", "Sonuç"], [
    ["Etki iki yönde de görülmeli", "<b>Hayır.</b> Yalnız haberleşme saldırıları gizlenebiliyor, yalnız algılama saldırıları gizlenmiyor"],
    ["En az iki model türünde iki yönde görülmeli (RF, lojistik regresyon, küçük sinir ağı)", "<b>Hayır</b>"],
    ["Basit bir çare kaybı kapatmamalı", "<b>Kapatıyor</b>: ayrı modeller + VEYA ve yalnız-normal Mahalanobis, etkili 8 durumun 8'inde"],
    ["Eğitime tek taraflı örnek eklenince etki bitiyor mu?", "Çoğunlukla bitmiyor (8 durumun 2'sinde fark 10 puanın altında)"]], genislik=[45, 55])}
<div class="tb">Tablo 7. Bulgu, önceden yazılan ölçütü geçemedi.</div>
<p>Geriye bir <b>uyarı niteliğinde gözlem</b> kalıyor: farklı kaynaklardan gelen gözlemleri tek bir denetimli modelde birleştirmek,
görülmemiş bir saldırıyı gizleyebilir; kaynakları ayrı tutmak bunu önler. Çok kipli öğrenmede bir kipin baskın gelmesine benzer;
bu ilişkiyi ayrıca taramadık.</p>

{yz_bolumu()}
<h2>8. Tartışma: neden hâlâ güçlü bir makalemiz yok</h2>
{tablo(["Denenen yön", "Neden bırakıldı"], [
    ["Sahte hedefe karşı iz tutarlılığı / ikinci baz istasyonu", "Daha önce çalışılmış [12]-[14]"],
    ["Gizlice boş bırakılan alt taşıyıcılarla tespit", "Temel fikir 2021'de yayımlanmış [16]"],
    ["Hücresiz (cell-free) ağda uzamsal referans", "Bu ağlarda jamming tespiti çalışılmış [17]; bizim açımızı sınamadık"],
    ["Kuramsal tespit sınırı (gürültü belirsizliği)", "Çekirdek sonuç biliniyor [18]; jamming/kayma uyarlaması yapılmadı"],
    ["Yeni sahada eşiği yeniden kalibre etmek", "Basit dedektörlerde umut verdi; sadık dedektörle iddialar tutmadı"],
    ["ISAC'ta iki görünümü birleştirmek", "Küçük modelde tek görünümü geçemedi"],
    ["ISAC'ta görülmemiş saldırı için öğrenen yöntem", "Klasik testler zaten güçlü; ölçüt sağlanmadı"],
    ["Görünüm birleştirmenin saldırıyı gizlemesi", "Tek yönlü ve basit çaresi var"],
    ["Jamming altında yapay zekâlı hedef tespiti", "Güçlendirilmiş klasik yönteme üstünlük küçük (Tablo 9)"]], genislik=[48, 52])}
<div class="tb">Tablo 10. Elenen yönler.</div>
<p>Eksik olan dört şey görüyoruz: (1) alanı bilen birinin işaret edeceği <b>açık ve önemli bir problem</b>; (2) <b>yeni bir yöntem
ya da kuramsal sonuç</b>; (3) <b>güçlü doğrulama</b> (standart kanal modeli, ciddi kıyaslar, mümkünse kendi ölçümü); (4) bunlar
için <b>zaman</b>.</p>

<h2>9. Olası yollar (hiçbiri sınanmadı)</h2>
{tablo(["Yol", "Gerekenler", "Beklenti ve risk"], [
    ["Mütevazı bir 6G ISAC karşılaştırma bildirisi: jamming altında öğrenme ne katıyor (Bölüm 7)",
     "Sionna ile standart kanalda tekrar; gözlemler için ayrı tarama; danışman okuması", "En gerçekçi; güçlü dergi değil; sonuçlar tekrarda değişebilir"],
    ["Benzetimden gerçeğe: SDR ile ölçülen ISAC ya da jamming verisinde açık-küme tespit",
     "En az bir verici ve bir alıcı SDR; yasal ve güvenli (tercihen kablolu) düzenek", "Taramamıza göre yeniliği daha yüksek; donanımımız yok"],
    ["Sahte hedefe karşı çok istasyonlu tespit, senkron ve konum hatası altında",
     "Okuyamadığımız yakın çalışmaların [13] incelenmesi", "Kısmen belirsiz; çakışma riski yüksek"],
    ["Kayma altında jamming tespitinin kuramsal sınırı", "İstatistiksel tespit kuramı bilgisi", "Yüksek risk; güçlü matematik ister"],
    ["İşbirlikli ISAC'ta ele geçirilmiş bir istasyonun sahte raporu",
     "Daha derin tarama ve güçlü klasik taban çizgisi", "Yakın çalışmalar var; örtüşme riski yüksek"],
    ["Danışmanın üzerinde çalıştığı açık problem", "Bir hoca ya da grup", "Güçlü makale için en makul başlangıç"]], genislik=[40, 31, 29])}
<div class="tb">Tablo 11. Yenilik ve zorluk yargıları sınırlı taramalara dayanır.</div>

<h2>10. Sınırlılıklar</h2>
<ul>
<li>Taramalar sistematik değildir; IEEE Xplore ve Scopus taranmadı, bazı kaynaklar yalnız özet ya da künye düzeyinde görüldü.</li>
<li>Gerçek veri tek bir veri setinden ve tek bir uydu sisteminden gelir; 6G ile bağı yalnız karasal olmayan ağlar üzerinden dolaylıdır.</li>
<li>ISAC sonuçları basitleştirilmiş benzetimden gelir ve donanımda doğrulanmamıştır.</li>
<li>Metin ve kodun büyük kısmı yapay zekâ yardımıyla üretildi; bağımsız bir uzman gözden geçirmedi.</li>
</ul>

<h2>Kaynaklar</h2>
<div class="tb">(Ö) = yalnız özet, künye ya da arama özeti görüldü. (X) = okunamadı.</div>
<ol class="kay">
<li>H. Pirayesh, H. Zeng, "Jamming Attacks and Anti-Jamming Strategies in Wireless Networks: A Comprehensive Survey", IEEE Commun. Surveys &amp; Tutorials 24(2), 2022. <a href="https://arxiv.org/abs/2101.00292">arXiv:2101.00292</a></li>
<li>P. Lohan, B. Kantarci, M. A. Ferrag, N. Tihanyi, Y. Shi, "From 5G to 6G Networks: A Survey on AI-Based Jamming and Interference Detection and Mitigation", IEEE OJ-COMS 5, 2024. <a href="https://doi.org/10.1109/OJCOMS.2024.3416808">doi:10.1109/OJCOMS.2024.3416808</a></li>
<li>ITU-R Recommendation M.2160, "Framework and overall objectives of the future development of IMT for 2030 and beyond", 2023. (Ö)</li>
<li>D. C. Larsson, R. Blasco, P. Emanuelsson, "6G standardization key milestones and RAN decisions", Ericsson blog, Haziran 2026. <a href="https://www.ericsson.com/en/blog/2026/6/6g-standardization-key-milestones-and-ran-decisions">ericsson.com</a></li>
<li>L. Arcangeloni, E. Testi, A. Giorgetti, "Jamming Detection in MIMO-OFDM ISAC Systems Using Variational Autoencoders", IEEE ISSE 2024. <a href="https://arxiv.org/abs/2410.01632">arXiv:2410.01632</a></li>
<li>A. Meftah, "Federated learning empowered reliable jamming detection in the context of heterogeneous wireless ad-hoc networks", ÉTS tezi, 2026. <a href="https://espace.etsmtl.ca/id/eprint/4145/1/MEFTAH_Aida.pdf">tez</a>; ilgili bildiri: DRCN 2025, doi:10.1109/DRCN65040.2025.11046058 (Ö)</li>
<li>Secure-ISAC kod deposu, 2026. <a href="https://github.com/yifanzhang369/Secure-ISAC">github.com/yifanzhang369/Secure-ISAC</a></li>
<li>H. C. Yildirim, M. F. Keskin, H. Wymeersch, F. Horlin, "OFDM-based JCAS under Attack: The Dual Threat of Spoofing and Jamming in WLAN Sensing", 2025. <a href="https://arxiv.org/abs/2501.06798">arXiv:2501.06798</a></li>
<li>A. Bouferroum, I. Alla, V. Loscrì, A. Benslimane, V. Lenders, "CITADEL: CSI-Based Jamming Detection and Open-Set Classification for IIoT Networks", 2026. <a href="https://arxiv.org/abs/2606.22939">arXiv:2606.22939</a> (Ö)</li>
<li>A. Schösser, M. Salehi, S. Ma, P. Schulz, G. P. Fettweis, "Spectrum Anomaly Detection in OFDMA Systems: Simulation Framework and Benchmark Dataset", 2026. <a href="https://arxiv.org/abs/2606.02102">arXiv:2606.02102</a> (Ö)</li>
<li>Aissou, Chou, Kim, "Co-Evolving Zero-Day Jamming: Adaptive Attack Synthesis and Graph Attention-Based Online Detection", 2026. <a href="https://arxiv.org/abs/2609.21334">arXiv:2609.21334</a> (Ö)</li>
<li>Shui, Chou, Saad, Chen, "Analysis and Detection of RIS-based Spoofing in ISAC", 2025. <a href="https://arxiv.org/abs/2508.18100">arXiv:2508.18100</a></li>
<li>Ali, Blefari Melazzi, Bartoletti, "Cooperative ISAC Under Spoofing Attacks", IEEE Wireless Commun. Letters, 2025. (X)</li>
<li>S. B. H. Natanzi, B. Tang, "Physical Sensing Verification for Cognitive ISAC against UAV Spoofing via Digital Twins", 2026. <a href="https://arxiv.org/abs/2611.08658">arXiv:2611.08658</a></li>
<li>Huso, Fliescher, Sciancalepore, Oligeri, "Cloudy Skies: Early Detection of Jamming Against Iridium LEO Satellite-IoT Links", 2026. <a href="https://arxiv.org/abs/2611.08118">arXiv:2611.08118</a>; <a href="https://github.com/GiuliaFliescher/LEOSatelliteWeakJammingDetectionDataset">veri seti</a></li>
<li>L. Chiarello, P. Baracca, K. Upadhya, S. R. Khosravirad, T. Wild, "Jamming Detection With Subcarrier Blanking for 5G and Beyond in Industry 4.0 Scenarios", IEEE PIMRC 2021. <a href="https://arxiv.org/abs/2106.07970">arXiv:2106.07970</a> (Ö)</li>
<li>A. Hossary, L. Crosara, S. Tomasin, "Jamming Detection in Cell-Free MIMO with Dynamic Graphs", 2025. <a href="https://arxiv.org/abs/2601.06075">arXiv:2601.06075</a> (Ö)</li>
<li>R. Tandra, A. Sahai, "SNR Walls for Signal Detection", IEEE J. Sel. Topics Signal Process., 2008. <a href="https://people.eecs.berkeley.edu/~sahai/Papers/jstsp_final_sub.pdf">yazar nüshası</a> (Ö)</li>
<li>Chen, Liu, "TSMF-Det", Sensors 26(20):6419, 2026. <a href="https://www.mdpi.com/1424-8220/26/20/6419">mdpi.com</a> (Ö)</li>
<li>Zhao vd., "JointHRRP-Net", 2026. <a href="https://arxiv.org/abs/2605.22857">arXiv:2605.22857</a> (Ö)</li>
<li>Y. A. Rouzoumka vd., "Out-of-Distribution Radar Detection with Complex VAEs: Theory, Whitening, and ANMF Fusion", 2026. <a href="https://arxiv.org/abs/2601.18677">arXiv:2601.18677</a></li>
</ol>

<h2>Ek: kod ve dosyalar</h2>
<p>Depo: <a href="https://github.com/SENANUR1904/jamming_projesi">github.com/SENANUR1904/jamming_projesi</a></p>
{tablo(["Konum", "İçerik"], [
    ["<code>gnuradio/</code>, <code>notebooks/</code>", "Başlangıç projesi"],
    ["<code>docs/literatur/</code>", "Taramalar ve inceleme notları"],
    ["<code>scripts/makale_kapi/</code>, <code>docs/kapi_testi_sonuclari.md</code>", "Iridium deneyleri ve yeniden kurulum"],
    ["<code>scripts/isac6g/</code>", "ISAC benzetimi, ölçütler ve sonuçlar"],
    ["<code>scripts/isac6g_yz/</code>", "Yapay zekâ deneyleri, ölçütler, sapmalar ve sonuçlar"]], genislik=[46, 54])}
<p>İndirilen veri ve ham deney çıktıları depoda yoktur; betikler çalıştırılınca yeniden oluşur.</p>
"""


def main():
    sayfa = f'<!doctype html><html lang="tr"><head><meta charset="utf-8"><title>6G Jamming Tespiti: Araştırma Durum Raporu</title><style>{STIL}</style></head><body>{govde()}</body></html>'
    h = CIKTI / "rapor.html"
    h.write_text(sayfa, encoding="utf8")
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={CIKTI / 'edge_profil'}",
                    f"--print-to-pdf={PDF}", h.as_uri()], check=True, timeout=180)
    from pypdf import PdfReader
    print("yazıldı:", PDF, "| sayfa:", len(PdfReader(PDF).pages), "|", round(PDF.stat().st_size / 1024), "KB")


if __name__ == "__main__":
    main()
