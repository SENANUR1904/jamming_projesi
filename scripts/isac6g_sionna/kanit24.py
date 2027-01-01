"""Ön kayıt zaman damgası kanıtı (OLCUTLER24.md): her deney için ölçüt dosyasının yazıldığı an ile ilk sonuç çıktısının anını karşılaştırır.

Kaynaklar (ve güvenilirlikleri, ayrıntı ON_KAYIT_KANITI.md):
  git      : ölçüt dosyasını ilk içeren commit zamanı (yalnız "o tarihte vardı" kanıtı; 4-18 tek commit'te)
  dosya    : OLCUTLERn.md ve çıktı dosyalarının işletim sistemi değişiklik zamanı (mtime)
  oturum   : yapay zekâ asistanı oturum kayıtlarındaki (.jsonl) Write/Edit/Bash araç çağrılarının zaman damgası (yerel saat UTC+3)
Çalıştırma:  python -X utf8 kanit24.py "<oturum kayıt klasörü>"     Çıktı: cikti/d24/on_kayit_kanit.csv, on_kayit_kanit.md
"""
import csv
import datetime
import glob
import json
import os
import pathlib
import re
import subprocess
import sys

KOK = pathlib.Path(__file__).resolve().parent
OTURUM = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path.home() / ".claude" / "projects"     # yapay zekâ asistanı oturum kayıtlarının bulunduğu klasör (argüman olarak verilmesi önerilir)
CIKTI = KOK / "cikti" / "d24"
YER = datetime.timedelta(hours=3)
SONUC_UZ = {".json", ".pkl", ".pt", ".npz", ".csv", ".md", ".txt"}
ATLA = ("duman", "smoke", "tmp_dene")            # hata-arama koşuları sonuç sayılmaz

# deney no -> çıktı klasörü (bazıları kökte)
KLASOR = {n: KOK / "cikti" / f"d{n}" for n in range(2, 24)}


def yerel(ts):
    return datetime.datetime.fromisoformat(ts.replace("Z", "+00:00")) + YER


def oturum_olaylari():
    """{dosya: [(zaman, araç, tür)]}; tür: yazim / ek."""
    ev = {}
    pat = re.compile(r"(OLCUTLER\d*\.md|SONUC\d*\.md)")
    for fn in glob.glob(str(OTURUM / "**" / "*.jsonl"), recursive=True):
        with open(fn, encoding="utf8", errors="replace") as f:
            for line in f:
                if "OLCUTLER" not in line and "SONUC" not in line:
                    continue
                if '"tool_use"' not in line:
                    continue
                try:
                    o = json.loads(line)
                except Exception:
                    continue
                ts = o.get("timestamp")
                c = o.get("message", {}).get("content")
                if not ts or not isinstance(c, list):
                    continue
                for b in c:
                    if b.get("type") != "tool_use":
                        continue
                    i, ad = b.get("input", {}), b["name"]
                    if ad in ("Write", "Edit"):
                        m = pat.search(i.get("file_path", "").replace("/", "\\").split("\\")[-1])
                        if m:
                            ev.setdefault(m.group(1), []).append((yerel(ts), ad, "yazim" if ad == "Write" else "ek"))
                    elif ad == "Bash":
                        cmd = i.get("command", "")
                        m = re.search(r">{1,2}\s*\S*?(OLCUTLER\d*\.md|SONUC\d*\.md)", cmd)
                        if m:
                            ev.setdefault(m.group(1), []).append((yerel(ts), "Bash", "ek" if ">>" in cmd[:m.end()] else "yazim"))
    for k in ev:
        ev[k] = sorted(set(ev[k]))
    return ev


def git_ilk(dosya):
    try:
        cikti = subprocess.run(["git", "log", "--diff-filter=A", "--format=%h %ad", "--date=format:%m-%d %H:%M", "--", dosya], cwd=KOK, capture_output=True, text=True).stdout.strip().splitlines()
        return cikti[-1] if cikti else ""
    except Exception:
        return ""


def ilk_cikti(n):
    """Deneyin çıktı klasöründeki en eski dosya ve en eski 'sonuç' dosyası (json/pkl/pt/npz...; hata-arama koşuları hariç)."""
    d = KLASOR.get(n)
    if d is None or not d.exists():
        return None, None
    tum, sonuc = [], []
    for r, _, ff in os.walk(d):
        for f in ff:
            p = pathlib.Path(r) / f
            t = datetime.datetime.fromtimestamp(p.stat().st_mtime)
            if any(a in str(p).lower() for a in ATLA):
                continue
            tum.append((t, p.name))
            if p.suffix in SONUC_UZ and not f.endswith("zincir.log"):
                sonuc.append((t, p.name))
    return (min(tum) if tum else None), (min(sonuc) if sonuc else None)


def bicim(t):
    return t.strftime("%m-%d %H:%M") if t else ""


def main():
    ev = oturum_olaylari()
    satirlar = []
    adlar = ["" ] + [str(n) for n in range(2, 24)]
    for ad in adlar:
        olc, son = f"OLCUTLER{ad}.md", f"SONUC{ad}.md"
        n = int(ad) if ad else 1
        e = ev.get(olc, [])
        ilk_yaz = min((x[0] for x in e if x[2] == "yazim"), default=None)
        son_duz = max((x[0] for x in e), default=None)
        mt = datetime.datetime.fromtimestamp((KOK / olc).stat().st_mtime) if (KOK / olc).exists() else None
        ilk_c, ilk_s = ilk_cikti(n) if 2 <= n <= 23 else (None, None)
        sonuc_yaz = min((x[0] for x in ev.get(son, []) if x[2] == "yazim"), default=None)
        satirlar.append(dict(deney=n, olcut_ilk_yazim=bicim(ilk_yaz), olcut_son_duzenleme_oturum=bicim(son_duz), olcut_mtime=bicim(mt),
                             git_ilk_commit=git_ilk(olc), ilk_cikti_dosyasi=bicim(ilk_c[0]) if ilk_c else "", ilk_cikti_adi=ilk_c[1] if ilk_c else "",
                             ilk_sonuc_dosyasi=bicim(ilk_s[0]) if ilk_s else "", sonuc_md_ilk_yazim_oturum=bicim(sonuc_yaz),
                             duzenleme_sayisi=len(e)))
    CIKTI.mkdir(parents=True, exist_ok=True)
    with open(CIKTI / "on_kayit_kanit.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(satirlar[0].keys()))
        w.writeheader()
        w.writerows(satirlar)
    with open(CIKTI / "on_kayit_kanit.md", "w", encoding="utf8") as f:
        f.write("| Deney | Ölçüt ilk yazım (oturum) | Son düzenleme (oturum) | Ölçüt mtime | Git ilk commit | İlk çıktı dosyası | İlk sonuç dosyası | SONUÇ.md ilk yazım (oturum) |\n|---|---|---|---|---|---|---|---|\n")
        for s in satirlar:
            f.write(f"| {s['deney']} | {s['olcut_ilk_yazim']} | {s['olcut_son_duzenleme_oturum']} | {s['olcut_mtime']} | {s['git_ilk_commit']} | {s['ilk_cikti_dosyasi']} ({s['ilk_cikti_adi'][:24]}) | {s['ilk_sonuc_dosyasi']} | {s['sonuc_md_ilk_yazim_oturum']} |\n")
    print(open(CIKTI / "on_kayit_kanit.md", encoding="utf8").read())


if __name__ == "__main__":
    main()
