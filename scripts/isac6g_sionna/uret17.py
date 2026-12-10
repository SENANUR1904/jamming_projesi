"""Yeni bozucu türleri (OLCUTLER17.md): yalnız sinyal modeli düzeyinde, akademik benzetim.

Her tür, (N alt taşıyıcı, M sembol) ızgarasında bir karmaşık "bozucu ızgarası" üretir. Izgara ortalama gücü TAM 1'e normalleştirilir; sonra
mevcut koşullarla (deney.maske / deney2.sahne_rd) aynı biçimde  gur * 10^(JNR/10),  JNR ~ U(0, 15) dB  ile ölçeklenir ve
jammer->baz kanalıyla (alt taşıyıcıya bağlı, antenlere göre) çarpılır. Yani toplam bozucu gücü (ızgara ortalaması) eski koşullarla aynı dağılımdadır;
türler yalnız gücün zaman-frekans düzlemine nasıl dağıldığı ve faz yapısı bakımından farklıdır.

Türler:
  chirp_yavas / chirp_hizli : taramalı (testere dişi FM) bozucu. Zaman tanımlı örnek dizisi üretilir, her OFDM sembolü için
        döngüsel önek atılıp N noktalı FFT alınır (alıcının yaptığı gibi). Tarama periyodu yavaş=16 sembol, hızlı=0.5 sembol
        (her sahnede x U(0.85,1.15) saat sapması), yön rastgele, başlangıç evresi/zaman kayması rastgele (eşzamansız bozucu).
  darbe_50 / darbe_25 : periyodik açık/kapalı (kapı) geniş bant gürültü. Kapı periyodu U(6,10) sembol, görev oranı 0.5 ya da 0.25, evre rastgele.
  tepkili : tepkili/akıllı bozucu yaklaşığı. Bozucu, radar yankısının hareketli (Doppler'i sıfır olmayan) bileşeninin alt taşıyıcı güç profilini
        "dinler", genişliği U(0.1, 0.3)*N olan kayan pencereyle en çok yankı enerjisi taşıyan bandı seçer ve enerjiyi yalnız o banda bindirir;
        dinleme gecikmesi nedeniyle yalnız m0 ~ U(0.1, 0.3)*M. sembolden sonra açıktır. (Sahte hedef/DRFM taklidi YOKTUR; yalnız bant seçimi.)
"""
import numpy as np

NCP = 18                      # döngüsel önek örnek sayısı (sembol = 1.07/DF => 256*1.07 ~ 274)
YENI = ["chirp_yavas", "chirp_hizli", "darbe_50", "darbe_25", "tepkili"]
NO = {a: 10 + i for i, a in enumerate(YENI)}           # rng tohum numarası (eski AILE_NO 0..6 ile çakışmaz)
JAM_SIRA = {a: i for i, a in enumerate(YENI)}          # jammer->baz kanal dosyası ailesi (veri3 jammer_{(1000+1000*sira)//50 + c}.npz)


def cn(rng, *s):
    return (rng.standard_normal(s) + 1j * rng.standard_normal(s)) / np.sqrt(2)


def chirp_izgara(rng, N, M, sembol_periyot):
    """Testere dişi FM: anlık frekans [-0.5, 0.5) döngü/örnek aralığını periyot_sembol sembolde bir tarar."""
    uz = N + NCP
    periyot = sembol_periyot * uz * rng.uniform(0.85, 1.15)       # örnek
    yon = rng.choice([-1.0, 1.0])
    f0 = rng.random()
    kay = int(rng.integers(0, uz))
    k = np.arange(M * uz + uz)
    f = ((yon * k / periyot + f0) % 1.0) - 0.5
    x = np.exp(2j * np.pi * np.cumsum(f) + 2j * np.pi * rng.random())
    x = x[kay:kay + M * uz].reshape(M, uz)[:, NCP:]               # (M, N) döngüsel önek atıldı
    return np.fft.fft(x, axis=1).T                                # (N, M)


def darbe_izgara(rng, N, M, gorev):
    P = rng.uniform(6, 10)
    ph = rng.uniform(0, P)
    kapi = (((np.arange(M) + ph) / P) % 1.0) < gorev
    if not kapi.any():
        kapi[int(rng.integers(M))] = True
    return cn(rng, N, M) * kapi[None, :]


def tepkili_izgara(rng, N, M, H):
    """H: (A, N, M) radar yankısı (bozucunun dinlediği)."""
    Hh = H - H.mean(2, keepdims=True)                              # hareketli bileşen
    profil = (np.abs(Hh) ** 2).mean((0, 2))                       # (N,)
    w = max(2, int(round(N * rng.uniform(0.1, 0.3))))
    c = np.concatenate([[0.0], np.cumsum(np.concatenate([profil, profil[:w - 1]]))])
    toplam = c[w:w + N] - c[:N]                                   # b'den başlayan w'lik pencere (sarmal)
    b = int(np.argmax(toplam))
    m0 = int(round(rng.uniform(0.1, 0.3) * M))
    mu = np.zeros((N, M))
    mu[(b + np.arange(w)) % N, m0:] = 1
    return cn(rng, N, M) * np.sqrt(mu)


def bozucu_izgara(rng, aile, N, M, H):
    if aile == "chirp_yavas":
        x = chirp_izgara(rng, N, M, 16.0)
    elif aile == "chirp_hizli":
        x = chirp_izgara(rng, N, M, 0.5)
    elif aile == "darbe_50":
        x = darbe_izgara(rng, N, M, 0.5)
    elif aile == "darbe_25":
        x = darbe_izgara(rng, N, M, 0.25)
    elif aile == "tepkili":
        x = tepkili_izgara(rng, N, M, H)
    else:
        raise ValueError(aile)
    return x / np.sqrt((np.abs(x) ** 2).mean())                   # ızgara ortalama gücü tam 1


def sahne_rd17(rng, H, G, aile, A, sigma2, d, p):
    """deney2.sahne_rd ile aynı (gürültü, komşu girişim, jammer->baz kanalı, ortalama çıkarma, pencere, 2B FFT); jammer yalnız yeni türlerden.
    d: deney2 modülü, p: pilot modülü. aile None ise saldırısız (eski sahne_rd ile aynı rng akışı)."""
    N, M = p.N, p.M
    gur = sigma2 * 10 ** (rng.uniform(-3, 3) / 10)
    D = np.transpose(H, (1, 2, 0)).astype(np.complex128) + np.sqrt(gur) * p.cn(rng, N, M, A)
    if rng.random() < 0.3:
        ig = gur * 10 ** (rng.uniform(-10, 3) / 10)
        D += np.sqrt(ig) * p.cn(rng, N, M)[:, :, None] * d.dizi(A, rng.uniform(-1.2, 1.2))
    if aile is not None:
        oran = rng.uniform(0, 15)
        x = bozucu_izgara(rng, aile, N, M, H)
        D += np.sqrt(gur * 10 ** (oran / 10)) * x[:, :, None] * G.T[:, None, :]
    D = D - D.mean(1, keepdims=True)
    return np.fft.ifft(np.fft.fft(D * p.W, axis=1), axis=0) * np.sqrt(N / M)
