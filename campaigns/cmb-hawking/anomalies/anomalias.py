"""Seven large-angle anomaly statistics on full-sky alm (l<=100); null sampling and map statistics.
Definitions are fixed in PREREG_ANOMALIAS_v2.md."""
import numpy as np, healpy as hp
from pathlib import Path
from numpy.polynomial.legendre import leggauss, legval

LMAX = 100
ROOT = Path(__file__).parent
ELL, EM = hp.Alm.getlm(LMAX)
NALM = len(ELL)

# fiducial D_l -> C_l (uK^2)
_raw = np.loadtxt(ROOT / 'planck_fiducial_TT.txt')
CL = np.zeros(LMAX + 1)
_l = _raw[:, 0].astype(int); _s = (_l >= 2) & (_l <= LMAX)
CL[_l[_s]] = 2 * np.pi * _raw[_s, 1] / (_l[_s] * (_l[_s] + 1))

W_M = np.where(EM == 0, 1.0, 2.0)
ONEHOT = np.zeros((NALM, LMAX + 1)); ONEHOT[np.arange(NALM), ELL] = 1.0
def cl_hat(alm):
    return ((np.abs(alm) ** 2 * W_M) @ ONEHOT) / (2 * np.arange(LMAX + 1) + 1)

# S_{1/2}: matrix of int_{-1}^{1/2} P_l P_l' dx for l,l'=2..LMAX
_x, _w = leggauss(LMAX + 2)
_xs = -0.25 + 0.75 * _x; _ws = 0.75 * _w           # map [-1,1] -> [-1,1/2]
_P = np.array([legval(_xs, np.eye(LMAX + 1)[l]) for l in range(LMAX + 1)])
_I = (_P * _ws) @ _P.T
_L = np.arange(LMAX + 1)
_Sk = ((2 * _L + 1)[:, None] * (2 * _L + 1)[None, :]) * _I / (16 * np.pi ** 2)
_Sk[:2, :] = 0; _Sk[:, :2] = 0
def s_half(chat):
    return np.einsum('bi,ij,bj->b', chat, _Sk, chat)

def parity(chat, lmax=28):
    d = _L * (_L + 1) * chat / (2 * np.pi)
    ev = np.arange(2, lmax + 1, 2); od = np.arange(3, lmax + 1, 2)
    return d[:, ev].mean(1) / d[:, od].mean(1)

# angular-momentum dispersion axes (l=2,3)
def _lmats(l):
    m = np.arange(-l, l + 1); d = 2 * l + 1
    Lp = np.zeros((d, d)); 
    for i in range(d - 1): Lp[i + 1, i] = np.sqrt(l * (l + 1) - m[i] * (m[i] + 1))
    Lm = Lp.T
    Lx = (Lp + Lm) / 2; Ly = (Lp - Lm) / (2j); Lz = np.diag(m).astype(complex)
    return [Lx, Ly, Lz]
_LM = {l: _lmats(l) for l in (2, 3)}
_PAIR = {l: {(i, j): (_LM[l][i] @ _LM[l][j] + _LM[l][j] @ _LM[l][i]) / 2 for i in range(3) for j in range(3)} for l in (2, 3)}
def _vec(alm, l):
    idx = [hp.Alm.getidx(LMAX, l, abs(mm)) for mm in range(-l, l + 1)]
    v = alm[:, idx].astype(complex)
    for k, mm in enumerate(range(-l, l + 1)):
        if mm < 0: v[:, k] = (-1) ** mm * np.conj(v[:, k])
    return v
def axis(alm, l):
    v = _vec(alm, l); n = np.einsum('bi,bi->b', v.conj(), v).real
    mean = np.stack([np.einsum('bi,ij,bj->b', v.conj(), _LM[l][i], v).real / n for i in range(3)], 1)
    D = np.empty((len(v), 3, 3))
    for i in range(3):
        for j in range(3):
            D[:, i, j] = np.einsum('bi,ij,bj->b', v.conj(), _PAIR[l][(i, j)], v).real / n - mean[:, i] * mean[:, j]
    w, e = np.linalg.eigh(D)
    return e[:, :, -1]
def alignment(alm):
    return np.abs(np.einsum('bi,bi->b', axis(alm, 2), axis(alm, 3)))

# map-based statistics
_SEL47 = np.array([hp.Alm.getidx(LMAX, l, m) for m in range(48) for l in range(m, 48)])  # order of Alm(47)
_ELL47, _ = hp.Alm.getlm(47)
_B640 = np.exp(-0.5 * _ELL47 * (_ELL47 + 1) * (np.radians(640 / 60) / (2 * np.sqrt(2 * np.log(2)))) ** 2)
_V16 = np.array(hp.pix2vec(16, np.arange(hp.nside2npix(16)))).T
_H = (_V16 @ _V16.T > 0).astype(np.float64); _HN = _H.sum(1); _HM = (1 - _H).sum(1)
_X = ELL * (ELL + 1) * np.radians(5.0) ** 2
_WSM = _X * np.exp(-_X / 2); _WSM /= _WSM.max(); _WSM[ELL < 2] = 0
def map_stats(alm):
    """alm: (B,NALM). returns var16, hemi, cold"""
    out = np.empty((len(alm), 3))
    for b, a in enumerate(alm):
        a47 = a[_SEL47].copy(); a47[_ELL47 < 2] = 0; a47 *= _B640
        t = hp.alm2map(a47, 16, lmax=47, pol=False, verbose=False) if 'verbose' in hp.alm2map.__code__.co_varnames else hp.alm2map(a47, 16, lmax=47, pol=False)
        t = t - t.mean()
        out[b, 0] = np.mean(t ** 2)
        s2 = t ** 2; sp = (_H @ s2) / _HN; sm = ((1 - _H) @ s2) / _HM
        out[b, 1] = np.max(np.abs(sp - sm) / (sp + sm))
        c = hp.alm2map(a * _WSM, 64, lmax=LMAX, pol=False)
        out[b, 2] = c.min()
    return out

NAMES = ['Q2', 'ALIN', 'PAR', 'S12', 'VAR16', 'HEMI', 'COLD']
TAIL = {'Q2': 'lower', 'ALIN': 'upper', 'PAR': 'lower', 'S12': 'lower', 'VAR16': 'lower', 'HEMI': 'upper', 'COLD': 'lower'}
def all_stats(alm):
    alm = alm.copy(); alm[:, ELL < 2] = 0
    ch = cl_hat(alm)
    q2 = 6 * ch[:, 2] / (2 * np.pi)
    ms = map_stats(alm)
    return np.column_stack([q2, alignment(alm), parity(ch), s_half(ch), ms[:, 0], ms[:, 1], ms[:, 2]])

def null_alm(rng, n):
    a = np.zeros((n, NALM), complex)
    s = np.sqrt(CL[ELL])
    re = rng.standard_normal((n, NALM)); im = rng.standard_normal((n, NALM))
    a[:] = (re + 1j * im) * s / np.sqrt(2)
    a[:, EM == 0] = re[:, EM == 0] * s[EM == 0]
    return a
