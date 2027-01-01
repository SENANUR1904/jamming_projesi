"""Ağ sağlık denetimi (BASARISIZ_AG_KAYDI.md): manşet ağları (ag_genel, tohum 1-8) için deney 20'nin çöküş kuralı.

Kural (OLCUTLER20.md, ön kayıtlı): (a) çıktı sd <= 1e-4 ya da (b) sahnelerin >= %20'sinde harita maksimumu aynı hücrede => "ölü".
Ek ölçü (SONUC19.md): en sık sahne-maksimumunun oranı. Veri: deney 24'ün önbellekteki ön işlenmiş test sahneleri (ilk 4 parça, 200 sahne).
Keşifsel denetim; yeni ağ eğitilmez, hiçbir şey seçilmez. Çıktı: cikti/d26/denetim.json ve .md
"""
import collections
import importlib.util
import json
import pathlib
import pickle
import sys

import numpy as np

KOK = pathlib.Path(__file__).resolve().parent
_t = importlib.util.spec_from_file_location("deney3_sionna", KOK / "deney3.py")
d3 = importlib.util.module_from_spec(_t)
sys.modules["deney3_sionna"] = d3
_t.loader.exec_module(d3)
d, k = d3.d, d3.k


def main():
    import torch

    torch.set_num_threads(3)
    tmp = KOK / "cikti" / "d24" / "deney_tmp"
    q = np.concatenate([pickle.load(open(sorted(tmp.glob(f"test_None_{c}_*.pkl"))[0], "rb"))[0] for c in range(4)])
    sonuc = []
    for t in range(1, 9):
        m = k.ag_kur()
        m.load_state_dict(torch.load(d.CIKTI / f"f28_16_{t}_ag_genel.pt", map_location="cpu", weights_only=True))
        m.eval()
        H = d.ag_haritasi(m, q, "cpu")
        en = H.reshape(len(H), -1).argmax(1)
        sayi = collections.Counter(en.tolist()).most_common(1)[0][1] / len(en)
        sd = float(H.std())
        olu = bool(sd <= 1e-4 or sayi >= 0.20)
        sonuc.append(dict(tohum=t, cikti_sd=sd, en_sik_maks_orani=float(sayi), olu=olu, sahne=len(H)))
        print(t, f"sd {sd:.3f} en sık maksimum oranı {sayi:.3f} ölü={olu}", flush=True)
    out = KOK / "cikti" / "d26"
    out.mkdir(parents=True, exist_ok=True)
    json.dump(sonuc, open(out / "denetim.json", "w", encoding="utf8"), indent=1)
    satir = ["| tohum | çıktı sd | en sık maksimum oranı | sonuç (deney 20 kuralı) |", "|---|---|---|---|"]
    for r in sonuc:
        satir.append(f"| {r['tohum']} | {r['cikti_sd']:.2f} | {r['en_sik_maks_orani']:.3f} | {'ölü' if r['olu'] else 'sağlıklı'} |")
    (out / "denetim.md").write_text("\n".join(satir), encoding="utf8")


if __name__ == "__main__":
    main()
