"""
Geliştirme planı için ÖN ÖLÇÜM: hedeflenen değerlendirme protokolünü bugünkü veride dener.

Protokol:
  * Dedektör yalnızca NORMAL pencerelerle eğitilir (hiçbir saldırı görmez -> her tür "bilinmeyen").
  * Eşik yalnızca ayrı bir NORMAL kalibrasyon kümesinden seçilir (hedef yanlış alarm = FPR).
  * Yanlış alarm, üçüncü bir normal test kümesinde ölçülür. Bölme zaman sırasıyladır (rastgele değil).
  * Metrikler: AUROC ve sabit FPR'da yakalama oranı (TPR).

Veri: scripts/rapor_verisi/cikti/pencereler.npz (GNU Radio topolojisiyle YENİDEN ÜRETİLEN veri; yazarın
orijinal kaydı değil). Çalıştırma:  python scripts/gelistirme/on_olcum.py
Çıktı: scripts/gelistirme/cikti/on_olcum.json
"""
import json
import pathlib
import sys
import time

import numpy as np
from sklearn.covariance import EmpiricalCovariance
from sklearn.ensemble import IsolationForest
from sklearn.metrics import roc_auc_score
from sklearn.neighbors import LocalOutlierFactor
from sklearn.preprocessing import StandardScaler
from sklearn.svm import OneClassSVM

KOK = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(KOK.parent / "rapor_verisi"))
from ozellik_ve_model import feat  # noqa: E402  (notebook ile birebir aynı öznitelikler)

CIKTI = KOK / "cikti"
CIKTI.mkdir(exist_ok=True)
SALDIRI = ["constant", "tone", "sweep", "pulse"]
FPRLER = [0.01, 0.05]


def feat_iq(w):
    """I ve Q için ayrı ayrı aynı 10 öznitelik (20 boyut)."""
    return feat(w.real) + feat(w.imag)


def ozellik_matrisi(pencereler, fonk):
    return np.array([fonk(w) for w in pencereler], dtype=float)


def skorlayicilar(Xtr):
    """Her biri: X -> anomali skoru (büyük = daha anormal)."""
    olc = StandardScaler().fit(Xtr)
    Z = olc.transform(Xtr)
    iso = IsolationForest(n_estimators=200, random_state=42).fit(Xtr)
    lof = LocalOutlierFactor(n_neighbors=35, novelty=True).fit(Z)
    svm = OneClassSVM(nu=0.05, gamma="scale").fit(Z)
    cov = EmpiricalCovariance().fit(Z)
    enerji_ort = Xtr[:, 3].mean()
    return {
        "Enerji eşiği": lambda X: np.abs(X[:, 3] - enerji_ort),
        "Isolation Forest": lambda X: -iso.score_samples(X),
        "LOF": lambda X: -lof.score_samples(olc.transform(X)),
        "One-class SVM": lambda X: -svm.score_samples(olc.transform(X)),
        "Mahalanobis": lambda X: cov.mahalanobis(olc.transform(X)),
    }, iso


def main():
    d = np.load(KOK.parent / "rapor_verisi" / "cikti" / "pencereler.npz")
    normal = d["iq_normal"]
    n = len(normal)
    # zaman sırasıyla: %50 eğitim, %25 kalibrasyon, %25 test
    a, b = int(n * 0.5), int(n * 0.75)
    sonuc = {"bolme": {"egitim": a, "kalibrasyon": b - a, "test": n - b}, "temsil": {}}
    ornek_skor = {}
    for temsil_ad, fonk in [("I (bugünkü 10 öznitelik)", feat), ("I + Q (20 öznitelik)", feat_iq)]:
        Xn = ozellik_matrisi(normal, fonk)
        Xs = {s: ozellik_matrisi(d[f"iq_{s}"], fonk) for s in SALDIRI}
        S, iso = skorlayicilar(Xn[:a])
        tablo = {}
        for ad, skor in S.items():
            kal, test = skor(Xn[a:b]), skor(Xn[b:])
            satir = {}
            for s in SALDIRI:
                sk = skor(Xs[s])
                y = np.r_[np.zeros(len(test)), np.ones(len(sk))]
                r = {"auroc": round(float(roc_auc_score(y, np.r_[test, sk])), 4)}
                for f in FPRLER:
                    esik = np.quantile(kal, 1 - f)
                    r[f"tpr@{int(f*100)}"] = round(float((sk > esik).mean()) * 100, 1)
                    r[f"gercek_fpr@{int(f*100)}"] = round(float((test > esik).mean()) * 100, 2)
                satir[s] = r
            tablo[ad] = satir
            if temsil_ad.startswith("I (") and ad == "Isolation Forest":
                esik5 = np.quantile(kal, 0.95)
                amp_egri = {}
                for s in SALDIRI:
                    sk, amp = skor(Xs[s]), d[f"amp_{s}"]
                    sev = sorted(set(np.round(amp, 1)))
                    amp_egri[s] = [[float(v), round(float((sk[np.isclose(amp, v)] > esik5).mean()) * 100, 1)] for v in sev]
                sonuc["amp_egrisi"] = amp_egri
                rng = np.random.default_rng(1)
                ornek_skor = {"kalibrasyon": np.round(kal, 4).tolist(), "normal_test": np.round(test, 4).tolist()}
                for s in SALDIRI:
                    sk = skor(Xs[s])
                    ornek_skor[s] = np.round(rng.choice(sk, 600, replace=False), 4).tolist()
        sonuc["temsil"][temsil_ad] = tablo
        print(f"\n=== {temsil_ad}")
        for ad, satir in tablo.items():
            print(f"  {ad:17s} " + " | ".join(f"{s}: AUROC {r['auroc']:.3f} TPR@5 {r['tpr@5']:5.1f}" for s, r in satir.items()))
    sonuc["skorlar"] = ornek_skor

    # hesap maliyeti: bir pencere için öznitelik + Isolation Forest skoru (tek çekirdek, bu bilgisayar)
    Xn = ozellik_matrisi(normal[:2000], feat)
    iso = IsolationForest(n_estimators=200, random_state=42, n_jobs=1).fit(Xn)
    t0 = time.perf_counter()
    for w in normal[:100]:
        feat(w)
    t_feat = (time.perf_counter() - t0) / 100 * 1000
    t0 = time.perf_counter()
    for i in range(50):
        iso.score_samples(Xn[i:i + 1])
    t_iso = (time.perf_counter() - t0) / 50 * 1000
    sonuc["gecikme_ms"] = {"oznitelik": round(t_feat, 3), "isolation_forest": round(t_iso, 2), "pencere_suresi": 32.0}
    print("\ngecikme (ms/pencere):", sonuc["gecikme_ms"])
    (CIKTI / "on_olcum.json").write_text(json.dumps(sonuc, ensure_ascii=False, separators=(",", ":")), encoding="utf8")
    print("yazıldı:", CIKTI / "on_olcum.json")


if __name__ == "__main__":
    main()
