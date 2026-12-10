"""Uyarlanabilir dizi dedektörleri, ayarlanabilir sürüm (OLCUTLER11.md). adaptif.py'ye dokunulmadan türetildi.

Ayar uzayı (hepsi parametre):
  on     : "ham" | "genel" (genel beyazlatma) | "satir_sutun" (menzil satırı + Doppler sütunu beyazlatma, ikinci.kuadratik ile aynı)
           Beyazlatma dönüşümü yönlendirme vektörlerine de uygulanır (dedektör dönüşüme göre değişmez kalsın diye).
  pencere, koruma : yerel kovaryans penceresi ve dışlanan merkez (koruma) penceresi
  yukleme: köşegen yükleme = yukleme * iz(R)/A
  aci    : sin(theta) ızgarası nokta sayısı
  topla  : "max" | "ort" (açılar üzerinde en büyük | ortalama)
  son    : "yok" | "k3" (3x3 ağırlıklı komşu toplamı) | "k3c" (k3 ardından CA-CFAR 15/7)
Dedektörler: amf, kelly, ace, mah (yönlendirme vektörsüz Mahalanobis, x^H R^-1 x).
Kovaryansın özayrışımı bir kez yapılır; yükleme/dedektör/toplama/son işlem kombinasyonları ucuza türetilir.
"""
import numpy as np
import torch
import torch.nn.functional as F
from scipy.ndimage import convolve, uniform_filter

CEKIRDEK = np.outer([0.5, 1, 0.5], [0.5, 1, 0.5]).astype(np.float32)
DEDEKTOR = ["amf", "kelly", "ace", "mah"]


def yonlendirme(A, aci):
    u = -1 + 2 * np.arange(aci) / aci
    return (np.exp(1j * np.pi * np.outer(u, np.arange(A))) / np.sqrt(A)).astype(np.complex64)      # (aci, A)


def _chol_ters(R):
    """R (..., A, A) karmaşık -> L^-1, R = L L^H."""
    L = torch.linalg.cholesky(R)
    I = torch.eye(R.shape[-1], dtype=R.dtype).expand_as(R)
    return torch.linalg.solve_triangular(L, I, upper=False)


def on_isle(RD, on, A):
    """RD (N, M, A) numpy karmaşık. Döndürür: x (N,M,A) complex64 tensor, T: ('sabit', (A,A)) | ('hucre', Binv (N,A,A), Cinv (M,A,A)) | None."""
    N, M, _ = RD.shape
    x = torch.from_numpy(np.ascontiguousarray(RD / np.sqrt((np.abs(RD) ** 2).mean()))).to(torch.complex64)
    if on == "ham":
        return x, None
    if on == "genel":
        xx = x.reshape(-1, A)
        R = (xx.T @ xx.conj()) / len(xx)                                           # E[x x^H]
        R = R + 1e-6 * R.diagonal().real.mean() * torch.eye(A, dtype=R.dtype)
        Li = _chol_ters(R)
        return (x.reshape(-1, A) @ Li.T).reshape(N, M, A), ("sabit", Li)
    if on == "satir_sutun":
        def asama(X, atilan):                      # X (S, K, A): satır başına kovaryans, en güçlü 'atilan' örnek dışarıda
            guc = (X.abs() ** 2).sum(2)
            sinir = guc.sort(dim=1).values[:, -atilan - 1][:, None]
            w = (guc <= sinir)[:, :, None].to(X.dtype)
            R = torch.einsum("ska,skb->sab", X * w, X.conj()) / w.sum(1)[:, :, None]
            iz = R.diagonal(dim1=1, dim2=2).real.mean(1)
            R = 0.95 * R + 0.05 * iz[:, None, None] * torch.eye(A, dtype=R.dtype)
            return _chol_ters(R)                    # (S, A, A)
        Bi = asama(x, 4)                            # satırlar: n
        y = torch.einsum("nab,nmb->nma", Bi, x)
        Ci = asama(y.transpose(0, 1), N // 10)      # sütunlar: m
        z = torch.einsum("mab,nmb->nma", Ci, y)
        return z, ("hucre", Bi, Ci)
    raise ValueError(on)


def _kutu_toplami(g, k):
    """g (C, N, M) float64; son iki eksende dairesel k x k kutu toplamı (cumsum ile, O(1)/hücre)."""
    a, b = (k - 1) // 2, k // 2
    for ek in (1, 2):
        n = g.shape[ek]
        idx = torch.arange(-a, n + b) % n
        gg = g.index_select(ek, idx)
        c = torch.cumsum(gg, ek)
        c = F.pad(c, (1, 0) if ek == 2 else (0, 0, 1, 0))
        g = c.narrow(ek, k, n) - c.narrow(ek, 0, n)
    return g


def yerel_kovaryans(x, pencere, koruma):
    """x (N,M,A) -> R (N,M,A,A), (pencere^2 - koruma^2) örnekten (merkez ve koruma dışarıda). Hermitsel simetriden yalnız üst üçgen."""
    N, M, A = x.shape
    iu = torch.triu_indices(A, A)
    dis = x[:, :, iu[0]] * x[:, :, iu[1]].conj()                                     # (N, M, A(A+1)/2)
    g = torch.cat([dis.real, dis.imag], -1).permute(2, 0, 1).to(torch.float64)
    fark = (_kutu_toplami(g, pencere) - _kutu_toplami(g, koruma)) / (pencere ** 2 - koruma ** 2)
    fark = fark.permute(1, 2, 0).to(torch.float32)
    h = iu.shape[1]
    ust = torch.complex(fark[..., :h], fark[..., h:])
    R = torch.zeros(N, M, A, A, dtype=torch.complex64)
    R[:, :, iu[0], iu[1]] = ust
    R[:, :, iu[1], iu[0]] = ust.conj()
    return R, pencere ** 2 - koruma ** 2


def _son(S, son):
    if son == "yok":
        return S
    k3 = convolve(S, CEKIRDEK, mode="wrap")
    if son == "k3":
        return k3
    buyuk = uniform_filter(k3, 15, mode="wrap") * 225
    ic = uniform_filter(k3, 7, mode="wrap") * 49
    return k3 / ((buyuk - ic) / (225 - 49))


def haritalar(RD, on, pencere, koruma, yuklemeler, aci, topla, sonlar, dedektorler=DEDEKTOR, chunk=32):
    """Bir sahne için tüm kombinasyonlar: {(dedektör, yükleme, topla, son): (N, M) float32}. 'mah' için topla = None."""
    N, M, A = RD.shape
    x, T = on_isle(RD, on, A)
    R, L = yerel_kovaryans(x, pencere, koruma)
    lam, U = torch.linalg.eigh(R)                                                   # (N,M,A), (N,M,A,A)
    lam = lam.clamp_min(0)
    ort = lam.mean(-1, keepdim=True)
    a = torch.einsum("nmji,nmj->nmi", U.conj(), x)                                  # U^H x
    a2 = a.abs() ** 2
    S0 = torch.from_numpy(yonlendirme(A, aci))
    cikti = {}
    ters_lam = {g: 1.0 / (lam + g * ort + 1e-30) for g in yuklemeler}
    amfler = {}                                                                      # (g, topla) -> haritalar
    ihtiyac = [d for d in dedektorler if d != "mah"]
    if ihtiyac:
        ara = {(g, d, t): [] for g in yuklemeler for d in ihtiyac for t in topla}
        for n0 in range(0, N, chunk):
            n1 = min(N, n0 + chunk)
            if T is None:
                Sp = S0[None, None].expand(n1 - n0, M, aci, A)
            elif T[0] == "sabit":
                Sp = (S0 @ T[1].T)[None, None].expand(n1 - n0, M, aci, A)
            else:
                Bs = torch.einsum("nab,tb->nta", T[1][n0:n1], S0)                    # (n, aci, A)
                Sp = torch.einsum("mab,ntb->nmta", T[2], Bs)                          # (n, M, aci, A)
            B = U[n0:n1].conj().transpose(-1, -2) @ Sp.transpose(-1, -2)             # (n, M, A, aci): U^H s'
            B2 = B.abs() ** 2
            for g in yuklemeler:
                d = ters_lam[g][n0:n1]                                                # (n, M, A)
                z = torch.einsum("nmit,nmi->nmt", B.conj(), d.to(B.dtype) * a[n0:n1])
                pay = z.abs() ** 2
                payda = torch.einsum("nmit,nmi->nmt", B2, d)
                xrx = (d * a2[n0:n1]).sum(-1)[..., None]
                amf = pay / payda
                v = dict(amf=amf, kelly=amf / (L + xrx), ace=amf / xrx)
                for dd in ihtiyac:
                    for t in topla:
                        ara[(g, dd, t)].append(v[dd].max(-1).values if t == "max" else v[dd].mean(-1))
        for (g, dd, t), parca in ara.items():
            m = torch.cat(parca, 0).numpy().astype(np.float32)
            for s in sonlar:
                cikti[(dd, g, t, s)] = _son(m, s).astype(np.float32)
    if "mah" in dedektorler:
        for g in yuklemeler:
            m = (ters_lam[g] * a2).sum(-1).numpy().astype(np.float32)
            for s in sonlar:
                cikti[("mah", g, None, s)] = _son(m, s).astype(np.float32)
    return cikti
