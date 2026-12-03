"""Eğitimi çöken tek bir ağı farklı başlangıçla yeniden eğitir, yalnız onun satırlarını yeniler.

Çökme ölçütü (klasik yöntemle karşılaştırmadan bağımsız): saldırısız testte yakalama sıfır.
  python -X utf8 onar2.py BANT ANTEN TOHUM AG      örn. onar2.py f28 4 3 ag_genel
Eski sonuç dosyası *.json.cokmus adıyla saklanır.
"""
import concurrent.futures as cf
import importlib.util
import json
import pathlib
import shutil
import sys

import numpy as np

# 'deney2' adında eski bir dosya daha var (scripts/isac6g/); doğrusu yoluyla yüklenir.
_tanim = importlib.util.spec_from_file_location("deney2_sionna", pathlib.Path(__file__).resolve().parent / "deney2.py")
d = importlib.util.module_from_spec(_tanim)
_tanim.loader.exec_module(d)
d1, p = d.d1, d.p


def isle(is_):
    """Alt süreçler bu işlevi onar2 üzerinden bulur."""
    return d.isle(is_)


def calistir(bant, A, tohum, ag):
    import torch

    torch.set_num_threads(6)
    aygit = "cuda" if torch.cuda.is_available() else "cpu"
    yol = d.CIKTI / f"{bant}_{A}_{tohum}.json"
    eski = json.load(open(yol, encoding="utf8"))
    test = next(r for r in eski if r["det"] == ag and r["kosul"] == "test")
    if test["pd"] > 0:
        sys.exit("Bu ağ çökme ölçütünü sağlamıyor; dokunulmadı.")
    sira = d.AGLAR.index(ag)
    sigma2 = d.gurultu_gucu(bant)
    temel = (bant, A, sigma2)
    with cf.ProcessPoolExecutor(8) as h:
        def topla(isler):
            return d1.topla(list(h.map(isle, isler)))

        egitim = topla([(*temel, "egitim", c, None, tohum, t, False, None) for t in (0, 1) for c in range(60)])
        print("eğitim verisi hazır", flush=True)
        m = d.egit(egitim[0][:, sira], egitim[1], tohum + 30, aygit)
        torch.save(m.state_dict(), d.CIKTI / f"{bant}_{A}_{tohum}_{ag}_onarim.pt")
        del egitim
        yeni, esik = {}, None
        for ad, kume, aile in [("kal", "kal", None), ("test", "test", None)] + [(a, "test", a) for a in p.AILELER]:
            q, hed, _ = topla([(*temel, kume, c, aile, tohum, 0, False, None) for c in range(20)])
            y, hs, n = p.tepeler(d.ag_haritasi(m, q[:, sira], aygit), hed)
            if ad == "kal":
                esik = p.esik_sec(y, n)
                continue
            sirali = np.sort(y)[::-1]
            egri = {f"pd_fa{f}": float((hs > sirali[min(int(round(f * n)), len(sirali) - 1)]).mean()) for f in d.FA}
            yeni[ad] = dict(bant=bant, anten=A, tohum=tohum, det=ag, kosul=ad, yt=float((y > esik).sum() / n),
                            pd=float((hs > esik).mean()), pd_esit_yt=egri["pd_fa0.1"], **egri)
            print(ad, f"yakalama(eşit y.t.)={100 * egri['pd_fa0.1']:.1f}", flush=True)
    shutil.copy(yol, str(yol) + ".cokmus")
    json.dump([yeni[r["kosul"]] if r["det"] == ag and r["kosul"] in yeni else r for r in eski], open(yol, "w", encoding="utf8"))
    print("bitti", flush=True)


if __name__ == "__main__":
    calistir(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
