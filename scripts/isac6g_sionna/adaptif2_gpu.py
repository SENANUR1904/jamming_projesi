"""adaptif2.py'nin aygıt-bilinçli kopyası (OLCUTLER23.md, G3): hesap aynı, tensörler AYGIT'ta (varsayılan cuda) tutulur.
adaptif2.py'ye dokunulmadı. Son işlem (k3, k3c) scipy yerine torch ile aygıtta yapılır (dairesel sınır, aynı çekirdek).
"""
import numpy as np
import torch
import torch.nn.functional as F

AYGIT = "cuda"
CEKIRDEK = torch.tensor(np.outer([0.5, 1, 0.5], [0.5, 1, 0.5]), dtype=torch.float32)


def yonlendirme(A, aci):
    u = -1 + 2 * np.arange(aci) / aci
    return (np.exp(1j * np.pi * np.outer(u, np.arange(A))) / np.sqrt(A)).astype(np.complex64)


def _chol_ters(R):
    L = torch.linalg.cholesky(R)
    I = torch.eye(R.shape[-1], dtype=R.dtype, device=R.device).expand_as(R)
    return torch.linalg.solve_triangular(L, I, upper=False)


def on_isle(RD, on, A):
    N, M, _ = RD.shape
    x = torch.from_numpy(np.ascontiguousarray(RD / np.sqrt((np.abs(RD) ** 2).mean()))).to(torch.complex64).to(AYGIT)
    if on == "ham":
        return x, None
    if on == "genel":
        xx = x.reshape(-1, A)
        R = (xx.T @ xx.conj()) / len(xx)
        R = R + 1e-6 * R.diagonal().real.mean() * torch.eye(A, dtype=R.dtype, device=AYGIT)
        Li = _chol_ters(R)
        return (x.reshape(-1, A) @ Li.T).reshape(N, M, A), ("sabit", Li)
    if on == "satir_sutun":
        def asama(X, atilan):
            guc = (X.abs() ** 2).sum(2)
            sinir = guc.sort(dim=1).values[:, -atilan - 1][:, None]
            w = (guc <= sinir)[:, :, None].to(X.dtype)
            R = torch.einsum("ska,skb->sab", X * w, X.conj()) / w.sum(1)[:, :, None]
            iz = R.diagonal(dim1=1, dim2=2).real.mean(1)
            R = 0.95 * R + 0.05 * iz[:, None, None] * torch.eye(A, dtype=R.dtype, device=AYGIT)
            return _chol_ters(R)
        Bi = asama(x, 4)
        y = torch.einsum("nab,nmb->nma", Bi, x)
        Ci = asama(y.transpose(0, 1), N // 10)
        z = torch.einsum("mab,nmb->nma", Ci, y)
        return z, ("hucre", Bi, Ci)
    raise ValueError(on)


def _kutu_toplami(g, k):
    a, b = (k - 1) // 2, k // 2
    for ek in (1, 2):
        n = g.shape[ek]
        idx = (torch.arange(-a, n + b, device=g.device) % n)
        gg = g.index_select(ek, idx)
        c = torch.cumsum(gg, ek)
        c = F.pad(c, (1, 0) if ek == 2 else (0, 0, 1, 0))
        g = c.narrow(ek, k, n) - c.narrow(ek, 0, n)
    return g


def yerel_kovaryans(x, pencere, koruma):
    N, M, A = x.shape
    iu = torch.triu_indices(A, A, device=x.device)
    dis = x[:, :, iu[0]] * x[:, :, iu[1]].conj()
    g = torch.cat([dis.real, dis.imag], -1).permute(2, 0, 1).to(torch.float64)
    fark = (_kutu_toplami(g, pencere) - _kutu_toplami(g, koruma)) / (pencere ** 2 - koruma ** 2)
    fark = fark.permute(1, 2, 0).to(torch.float32)
    h = iu.shape[1]
    ust = torch.complex(fark[..., :h], fark[..., h:])
    R = torch.zeros(N, M, A, A, dtype=torch.complex64, device=x.device)
    R[:, :, iu[0], iu[1]] = ust
    R[:, :, iu[1], iu[0]] = ust.conj()
    return R, pencere ** 2 - koruma ** 2


def _son(S, son):
    """S (N, M) float32 tensör (aygıtta)."""
    if son == "yok":
        return S
    k = CEKIRDEK.to(S.device)[None, None]
    k3 = F.conv2d(F.pad(S[None, None], (1, 1, 1, 1), mode="circular"), k)[0, 0]
    if son == "k3":
        return k3
    kd = k3[None].to(torch.float64)
    buyuk = _kutu_toplami(kd, 15)[0]
    ic = _kutu_toplami(kd, 7)[0]
    return (k3.to(torch.float64) / ((buyuk - ic) / (225 - 49))).to(torch.float32)


def haritalar(RD, on, pencere, koruma, yuklemeler, aci, topla, sonlar, dedektorler, chunk=32):
    """adaptif2.haritalar ile aynı sözleşme; değerler aygıtta float32 (N, M) tensör."""
    N, M, A = RD.shape
    x, T = on_isle(RD, on, A)
    R, L = yerel_kovaryans(x, pencere, koruma)
    lam, U = torch.linalg.eigh(R)
    lam = lam.clamp_min(0)
    ort = lam.mean(-1, keepdim=True)
    a = torch.einsum("nmji,nmj->nmi", U.conj(), x)
    a2 = a.abs() ** 2
    S0 = torch.from_numpy(yonlendirme(A, aci)).to(x.device)
    cikti = {}
    ters_lam = {g: 1.0 / (lam + g * ort + 1e-30) for g in yuklemeler}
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
                Bs = torch.einsum("nab,tb->nta", T[1][n0:n1], S0)
                Sp = torch.einsum("mab,ntb->nmta", T[2], Bs)
            B = U[n0:n1].conj().transpose(-1, -2) @ Sp.transpose(-1, -2)
            B2 = B.abs() ** 2
            for g in yuklemeler:
                d = ters_lam[g][n0:n1]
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
            m = torch.cat(parca, 0).to(torch.float32)
            for s in sonlar:
                cikti[(dd, g, t, s)] = _son(m, s)
    if "mah" in dedektorler:
        for g in yuklemeler:
            m = (ters_lam[g] * a2).sum(-1).to(torch.float32)
            for s in sonlar:
                cikti[("mah", g, None, s)] = _son(m, s)
    return cikti
