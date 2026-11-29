"""
Geliştirme planı raporunu üretir: docs/gelistirme_plani_raporu.html

ÖNCE:  python scripts/gelistirme/on_olcum.py   (scripts/rapor_verisi/cikti/pencereler.npz gerekir)
SONRA: python scripts/gelistirme/olustur.py
"""
import json
import pathlib

KOK = pathlib.Path(__file__).resolve().parents[2]
BURA = pathlib.Path(__file__).resolve().parent
ORTAK = KOK / "scripts" / "rapor_verisi" / "sablon"
HEDEF = KOK / "docs" / "gelistirme_plani_raporu.html"


def oku(p):
    return pathlib.Path(p).read_text(encoding="utf8")


def main():
    olc = json.loads(oku(BURA / "cikti" / "on_olcum.json"))
    html = oku(BURA / "sablon.html")
    for isaret, icerik in [
        ("/*@@STIL@@*/", oku(ORTAK / "stil.css")),
        ("/*@@SIM@@*/", oku(ORTAK / "sim_core.js")),
        ("@@OLC@@", json.dumps(olc, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")),
        ("/*@@JS@@*/", oku(BURA / "plan.js")),
        ("/*@@ISAC@@*/", oku(BURA / "isac_core.js")),
        ("/*@@ISACUI@@*/", oku(BURA / "isac_arayuz.js")),
        ("/*@@KAL@@*/", oku(BURA / "kalibrasyon.js")),
    ]:
        assert isaret in html, isaret
        html = html.replace(isaret, icerik)
    HEDEF.write_text(html, encoding="utf8", newline="\n")
    print(f"yazıldı: {HEDEF} ({HEDEF.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
