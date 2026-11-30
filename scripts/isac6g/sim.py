"""Küçük OFDM-ISAC benzetimi: aynı baz istasyonu alıcısında haberleşme (uplink) ve monostatik algılama gözlemi.

28 GHz, 256 alt taşıyıcı x 120 kHz, 64 sembol, 4 antenli doğrusal dizi. Kanal: açılı, gecikmeli, Doppler'li çok yollu
(CDL benzeri basit model; 3GPP TR 38.901 DEĞİL). Her sahne rastgeledir: SNR, hız, gecikme yayılımı, hedef sayısı,
yankı clutter'ı, alıcı gürültü seviyesi (+-3 dB) ve %30 olasılıkla zayıf komşu hücre girişimi (normal sayılır).
"""
import numpy as np

N, M, A = 256, 64, 4
DF, FC = 120e3, 28e9
T = 1 / DF * 1.07
LAM = 3e8 / FC
PILOT_SEMBOL = np.arange(0, M, 8)
VERI_SEMBOL = np.setdiff1d(np.arange(M), PILOT_SEMBOL)
TAP = 24  # kanal kestiriminde tutulan gecikme dilimi
n_idx, m_idx = np.arange(N), np.arange(M)
QPSK = np.exp(1j * (np.pi / 4 + np.pi / 2 * np.arange(4)))

AILELER = ["genis_bant", "kismi_bant", "darbeli", "ton", "pilot_hedefli", "sahte_hedef"]
UL_VURAN = {"genis_bant", "kismi_bant", "darbeli", "ton", "pilot_hedefli", "ul_genis", "ul_darbeli"}
ALGI_VURAN = {"genis_bant", "kismi_bant", "darbeli", "ton", "sahte_hedef", "algi_genis", "algi_darbeli"}
# yalnız bir tarafı vuran ailelerin zaman-frekans biçimi
BICIM = {"ul_genis": "genis_bant", "ul_darbeli": "darbeli", "algi_genis": "genis_bant", "algi_darbeli": "darbeli"}


def cn(rng, *sekil):
    return (rng.standard_normal(sekil) + 1j * rng.standard_normal(sekil)) / np.sqrt(2)


def dizi(aci):
    return np.exp(1j * np.pi * np.arange(A) * np.sin(aci))


def yol(tau, fd, aci):
    """(N, M, A) tek yolun frekans-zaman-anten yanıtı."""
    return (np.exp(-2j * np.pi * n_idx * DF * tau)[:, None] * np.exp(2j * np.pi * m_idx * T * fd)[None, :])[:, :, None] * dizi(aci)


def ul_kanal(rng):
    yayilim = rng.uniform(30e-9, 300e-9)
    hiz = rng.uniform(0, 30)
    merkez = rng.uniform(-1.0, 1.0)
    L = 8
    tau = np.sort(rng.exponential(yayilim, L))
    tau -= tau[0]
    guc = np.exp(-tau / yayilim)
    guc /= guc.sum()
    H = 0
    for l in range(L):
        H = H + np.sqrt(guc[l]) * cn(rng)[()] * yol(tau[l], hiz / LAM * np.cos(rng.uniform(0, 2 * np.pi)),
                                                  merkez + rng.normal(0, 0.15))
    return H


def jammer(rng, aile, guc):
    """(N, M, A) jammer katkısı; 'guc' = ızgara üzerinde ortalama eleman gücü. Nokta kaynak: tek geliş açısı."""
    maske = np.zeros((N, M))
    aile = BICIM.get(aile, aile)
    if aile == "genis_bant":
        maske[:] = 1
    elif aile == "kismi_bant":
        g = int(N * rng.uniform(0.1, 0.4))
        b = rng.integers(0, N - g)
        maske[b:b + g] = 1
    elif aile == "darbeli":
        k = max(1, int(M * rng.uniform(0.1, 0.3)))
        b = rng.integers(0, M)
        maske[:, (b + np.arange(k)) % M] = 1
    elif aile == "ton":
        maske[rng.choice(N, rng.integers(1, 4), replace=False)] = 1
    elif aile == "pilot_hedefli":
        maske[:, PILOT_SEMBOL] = 1
    maske *= guc / maske.mean()
    s = cn(rng, N, M) * np.sqrt(maske)
    return s[:, :, None] * dizi(rng.uniform(-1.2, 1.2))


def ozdeger_ozellik(R):
    w = np.linalg.eigvalsh(R).real
    en_buyuk = w[-1] / w.sum()
    hadamard = -(np.sum(np.log(w + 1e-30)) - np.sum(np.log(np.diag(R).real + 1e-30)))
    return en_buyuk, hadamard


def sahne(rng, aile=None, jnr_db=None):
    """Döndürür: (haberleşme öznitelikleri, algılama öznitelikleri)."""
    gurultu = 10 ** (rng.uniform(-3, 3) / 10)
    snr = 10 ** (rng.uniform(5, 25) / 10) * gurultu
    jg = 0 if aile is None else gurultu * 10 ** ((rng.uniform(0, 15) if jnr_db is None else jnr_db) / 10)

    # --- uplink ---
    X = QPSK[rng.integers(0, 4, (N, M))]
    Y = np.sqrt(snr) * ul_kanal(rng) * X[:, :, None] + np.sqrt(gurultu) * cn(rng, N, M, A)
    komsu = rng.random() < 0.3
    if komsu:
        ig = gurultu * 10 ** (rng.uniform(-10, 3) / 10)
        Y += np.sqrt(ig) * QPSK[rng.integers(0, 4, (N, M))][:, :, None] * yol(rng.uniform(0, 3e-7), 0, rng.uniform(-1.2, 1.2))
    if aile in UL_VURAN:
        Y += jammer(rng, aile, jg)

    # --- monostatik algılama (aynı alıcı, kendi downlink yankısı) ---
    S = QPSK[rng.integers(0, 4, (N, M))]
    E = np.sqrt(gurultu) * cn(rng, N, M, A)
    for _ in range(rng.integers(0, 4)):
        g = gurultu * 10 ** (rng.uniform(-20, 0) / 10)
        E += np.sqrt(g) * S[:, :, None] * yol(rng.uniform(20, 400) * 2 / 3e8, rng.uniform(-40, 40) * 2 / LAM, rng.uniform(-1, 1))
    for _ in range(6):  # durağan clutter
        g = gurultu * 10 ** (rng.uniform(-15, 5) / 10)
        E += np.sqrt(g) * S[:, :, None] * yol(rng.uniform(10, 300) * 2 / 3e8, rng.normal(0, 30), rng.uniform(-1.2, 1.2))
    if komsu:
        E += np.sqrt(ig) * cn(rng, N, M)[:, :, None] * dizi(rng.uniform(-1.2, 1.2))
    if aile == "sahte_hedef":
        g = gurultu * 10 ** (rng.uniform(-20, 0) / 10)
        E += np.sqrt(g) * S[:, :, None] * yol(rng.uniform(20, 400) * 2 / 3e8, rng.uniform(-40, 40) * 2 / LAM, rng.uniform(-1.2, 1.2))
    elif aile in ALGI_VURAN:
        E += jammer(rng, aile, jg)

    return haberlesme(Y, X), algilama(E, S)


def haberlesme(Y, X):
    Hp = Y[:, PILOT_SEMBOL] / X[:, PILOT_SEMBOL, None]
    h = np.fft.ifft(Hp, axis=0)
    h[TAP:-4] = 0
    Hs = np.fft.fft(h, axis=0)
    pilot_art = Hp - Hs
    t = np.clip(np.searchsorted(PILOT_SEMBOL, VERI_SEMBOL, side="right") - 1, 0, len(PILOT_SEMBOL) - 2)
    w = ((VERI_SEMBOL - PILOT_SEMBOL[t]) / (PILOT_SEMBOL[t + 1] - PILOT_SEMBOL[t]))[None, :, None]
    H = Hs[:, t] * (1 - w) + Hs[:, t + 1] * w
    Yd = Y[:, VERI_SEMBOL]
    z = (np.conj(H) * Yd).sum(2) / ((np.abs(H) ** 2).sum(2) + 1e-12)
    karar = (np.sign(z.real) + 1j * np.sign(z.imag)) / np.sqrt(2)
    art = Yd - H * karar[:, :, None]
    p = (np.abs(art) ** 2).mean(2)
    pp = (np.abs(pilot_art) ** 2).mean(2)
    R = art.reshape(-1, A).T @ np.conj(art.reshape(-1, A)) / p.size
    eb, had = ozdeger_ozellik(R)
    fk, zm = p.mean(1), p.mean(0)
    return {
        "enerji": np.log((np.abs(Y) ** 2).mean()),
        "artik_guc": np.log(p.mean()),
        "pilot_artik": np.log(pp.mean()),
        "alt_tasiyici_tepe": np.log(fk.max() / np.median(fk)),
        "sembol_tepe": np.log(zm.max() / np.median(zm)),
        "pilot_sembol_tepe": np.log(pp.mean(0).max() / np.median(pp.mean(0))),
        "uzamsal_ozdeger": eb,
        "uzamsal_hadamard": had,
        "evm": np.log(np.mean(np.abs(z - karar) ** 2) + 1e-12),
        "pilot_veri_orani": np.log(pp.mean() / p.mean()),
    }


def algilama(E, S):
    D = E * np.conj(S)[:, :, None]
    D = D - D.mean(1, keepdims=True)  # durağan clutter bastırma
    RD = np.fft.ifft(np.fft.fft(D, axis=1), axis=0) * np.sqrt(N / M)
    P = (np.abs(RD) ** 2).sum(2)
    taban = np.median(P)
    zayif = P < 3 * taban
    c = RD[zayif]
    R = c.T @ np.conj(c) / len(c)
    eb, had = ozdeger_ozellik(R)
    ham = (np.abs(E) ** 2).mean(2)
    zm, fk = ham.mean(0), ham.mean(1)
    menzil, doppler = np.median(P, axis=1), np.median(P, axis=0)
    return {
        "enerji": np.log(ham.mean()),
        "rd_taban": np.log(taban),
        "menzil_taban_tepe": np.log(menzil.max() / np.median(menzil)),
        "doppler_taban_tepe": np.log(doppler.max() / np.median(doppler)),
        "tepe_taban": np.log(P.max() / taban),
        "guclu_hucre": np.log1p((P > 8 * taban).sum()),
        "sembol_tepe": np.log(zm.max() / np.median(zm)),
        "alt_tasiyici_tepe": np.log(fk.max() / np.median(fk)),
        "uzamsal_ozdeger": eb,
        "uzamsal_hadamard": had,
    }
