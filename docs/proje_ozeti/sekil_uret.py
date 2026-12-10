"""Proje özeti raporunun Türkçe şekilleri. Çalıştırma: python -X utf8 sekil_uret.py  -> sekiller/*.png
Sayılar scripts/isac6g_sionna/SONUC*.md ve makale metninden alınmıştır (burada yeni deney yoktur)."""
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

KLASOR = pathlib.Path(__file__).resolve().parent
SEKIL = KLASOR / "sekiller"
SEKIL.mkdir(exist_ok=True)
DERGI = KLASOR.parent / "taslak" / "dergi"
MAVI, TURUNCU, GRI, KOYU = "#257de0", "#f47230", "#8a8a8a", "#191919"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})


def zaman():
    adimlar = [
        ("23-25 Kas", "Ders projesi\n(GNU Radio,\nSenanur)", "#9aa5b1"),
        ("26-29 Kas", "Literatür +\nkapı testi", "#9aa5b1"),
        ("29-30 Kas", "6G ISAC\nilk deneyler", MAVI),
        ("1 Ara", "Yapay zekâlı\nhedef tespiti", MAVI),
        ("2-3 Ara", "Işın izleme\n(Sionna),\ndoğrulama", MAVI),
        ("4-7 Ara", "Sınırlar:\nyerleşke,\ntek direk", TURUNCU),
        ("8-9 Ara", "Adil klasik,\nbaşka ortam,\ngerçek veri", TURUNCU),
        ("9 Ara", "Makale:\n5 bölüm,\n12 sayfa", "#2a9d6f"),
    ]
    fig, ax = plt.subplots(figsize=(12.5, 3.0))
    ax.set_xlim(-0.6, len(adimlar) - 0.4)
    ax.set_ylim(-1.5, 1.5)
    ax.axis("off")
    ax.plot([-0.4, len(adimlar) - 0.6], [0, 0], color="#cccccc", lw=3, zorder=1)
    for i, (tarih, ad, renk) in enumerate(adimlar):
        ax.scatter([i], [0], s=330, color=renk, zorder=3, edgecolor="white", linewidth=2)
        ax.text(i, 0, str(i + 1), ha="center", va="center", color="white", fontsize=10, fontweight="bold", zorder=4)
        ax.text(i, 0.62, tarih, ha="center", va="center", fontsize=9, color="#555555", fontweight="bold")
        ax.text(i, -0.78, ad, ha="center", va="center", fontsize=8.6, color=KOYU, linespacing=1.15)
    fig.savefig(SEKIL / "zaman.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def paneller():
    z = np.load(DERGI / "uretilen" / "sema_veri.npz")
    M = z["ham"].shape[1]
    hed = [tuple(x) for x in z["hedef"]]
    ag = z["ag"]
    veri = [
        ("1) Ham harita\n(karıştırıcı yatay şerit olarak görünür)", z["ham"][:64], 0, 30, "dB"),
        ("2) Ön işlemden sonra\n(şerit bastırılır)", z["beyaz"][:64], 0, 18, "dB"),
        ("3) Ağın çıktısı\n(hedefler parlar)", ag[:64], float(np.percentile(ag, 50)), float(ag.max()), "skor"),
    ]
    fig, eks = plt.subplots(1, 3, figsize=(10.5, 3.7))
    for ax, (baslik, P, lo, hi, etiket) in zip(eks, veri):
        im = ax.imshow(np.fft.fftshift(P, axes=1), origin="lower", aspect="auto", cmap="YlGnBu", vmin=lo, vmax=hi,
                       extent=[-M // 2 - 0.5, M // 2 - 0.5, -0.5, 63.5])
        for r, dd in hed:
            dd = (dd + M // 2) % M - M // 2
            ax.plot(dd, r, "o", ms=14, mfc="none", mec="white", mew=3.2)
            ax.plot(dd, r, "o", ms=14, mfc="none", mec="#d62728", mew=1.8)
        ax.set_title(baslik, fontsize=9.5, color=KOYU)
        ax.set_xlabel("Doppler (hız) →", fontsize=8.5)
        ax.set_ylabel("Menzil (uzaklık) →", fontsize=8.5)
        ax.set_xticks([])
        ax.set_yticks([])
        cb = fig.colorbar(im, ax=ax, fraction=0.05, pad=0.03)
        cb.set_label(etiket, fontsize=8)
        cb.ax.tick_params(labelsize=7)
    fig.text(0.5, -0.02, "Kırmızı halkalar gerçek hedeflerin yeridir. Amaç, halkaların içini bulmak, şeridi hedef sanmamaktır.",
             ha="center", fontsize=8.8, color="#555555")
    fig.tight_layout()
    fig.savefig(SEKIL / "paneller.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def kazanc():
    """Ağın klasik dedektöre göre kazancı (puan): aynı ağ, klasik taraf güçlendikçe küçülüyor."""
    satir = [
        ("Basit benzetim\nzayıf klasiğe karşı", 6.0, 12.9, GRI),
        ("Basit benzetim\nGÜÇLENDİRİLMİŞ klasiğe karşı", 1.2, 5.0, MAVI),
        ("Sokak sahnesi, sıkı nokta (0,01)\neski altı klasiğe karşı", 11.6, 19.7, GRI),
        ("Sokak sahnesi, sıkı nokta (0,01)\nAYARLI uyarlanabilire karşı", 5.0, 9.0, MAVI),
    ]
    fig, ax = plt.subplots(figsize=(9.5, 3.6))
    for i, (ad, a, b, renk) in enumerate(satir[::-1]):
        ax.plot([a, b], [i, i], color=renk, lw=9, solid_capstyle="round")
        ax.text(b + 0.45, i, f"{a:.1f} – {b:.1f}".replace(".", ","), va="center", fontsize=9.5, color=KOYU)
    ax.set_yticks(range(len(satir)))
    ax.set_yticklabels([s[0] for s in satir[::-1]], fontsize=9)
    ax.axvline(5, color="#d62728", lw=1.2, ls="--")
    ax.text(5.1, 3.55, "önceden yazdığımız\n'anlamlı' eşiği: 5 puan", fontsize=8, color="#d62728", va="top")
    ax.set_xlim(0, 24)
    ax.set_ylim(-0.6, 3.7)
    ax.set_xlabel("Ağın hedef yakalamada klasik dedektöre kazancı (yüzde puan)", fontsize=9)
    ax.grid(axis="x", color="#eeeeee")
    ax.set_axisbelow(True)
    fig.savefig(SEKIL / "kazanc.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def dogrulama():
    """SONUC3.md: 16 anten, eşit yanlış tespit 0,01; ağ - en iyi klasik, puan ve %95 aralık."""
    kos = ["Saldırısız", "Geniş bant", "Kısmi bant", "Ton"]
    d28 = [(12.4, 5.4, 18.9), (18.6, 14.2, 27.3), (16.2, 10.7, 24.0), (15.9, 12.3, 19.3)]
    d78 = [(11.6, 5.1, 17.4), (17.2, 9.3, 25.1), (14.4, 10.0, 23.2), (15.3, 9.7, 25.1)]
    fig, ax = plt.subplots(figsize=(8.5, 3.4))
    for i in range(4):
        y = 3 - i
        for dy, veri, renk, ad in ((0.16, d28, MAVI, "28 GHz"), (-0.16, d78, TURUNCU, "7,8 GHz")):
            m, lo, hi = veri[i]
            ax.plot([lo, hi], [y + dy, y + dy], color=renk, lw=2.2)
            ax.plot([m], [y + dy], "o", color=renk, ms=8, label=ad if i == 0 else None)
    ax.axvline(0, color="#555555", lw=1)
    ax.axvline(5, color="#d62728", lw=1.2, ls="--")
    ax.text(5.3, 3.6, "5 puan ölçütü", color="#d62728", fontsize=8.5)
    ax.set_yticks(range(4))
    ax.set_yticklabels(kos[::-1], fontsize=10)
    ax.set_xlim(-5, 30)
    ax.set_ylim(-0.6, 3.8)
    ax.set_xlabel("Ağ − klasik dedektör (yüzde puan, çizgi: %95 aralık)", fontsize=9)
    ax.grid(axis="x", color="#eeeeee")
    ax.set_axisbelow(True)
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    fig.savefig(SEKIL / "dogrulama.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def kirp(kaynak, hedef, kutu=None):
    im = Image.open(kaynak).convert("RGB")
    if kutu is None:
        a = np.array(im)
        m = (a < 245).any(axis=2)
        ys, xs = np.where(m)
        kutu = (max(xs.min() - 10, 0), max(ys.min() - 10, 0), min(xs.max() + 10, im.width), min(ys.max() + 10, im.height))
    im.crop(kutu).save(hedef)


def main():
    zaman()
    paneller()
    kazanc()
    dogrulama()
    kok = KLASOR.parent.parent
    kirp(kok / "docs" / "rapor_gorselleri" / "sekil4_iki_asamali_sistem.png", SEKIL / "iki_asama.png")
    kirp(kok / "docs" / "rapor_gorselleri" / "saldiri_turleri.png", SEKIL / "saldiri_turleri.png")
    Image.open(DERGI / "uretilen" / "kampus_tek_ust.png").convert("RGB").save(SEKIL / "kampus.png")
    Image.open(DERGI / "uretilen" / "sahne.png").convert("RGB").save(SEKIL / "sokak.png")
    print("tamam:", sorted(p.name for p in SEKIL.iterdir()))


if __name__ == "__main__":
    main()
