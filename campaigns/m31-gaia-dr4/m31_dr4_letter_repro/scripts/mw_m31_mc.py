#!/usr/bin/env python3
"""
mw_m31_mc.py -- Monte Carlo orbit integration of the Local Group (MW, M31, M33, LMC).

Four-body orbit ensemble used to translate a proper motion of M31 into a close-passage fraction.
Default settings follow the public model of Sawala et al. 2025 (github.com/TillSawala/MW-M31),
except where noted below.

Reference model (DEFAULT dict):
  - rigid NFW haloes (M200, c), point-mass gravity with Plummer softening 20 kpc;
  - Chandrasekhar dynamical friction on the lighter body inside r200 of the heavier one,
    NFW host density, Zentner & Bullock 2003 dispersion, ln(Lambda) = ln(r/eps),
    eps = 2.2 r_s - 14 kpc (Jethwa et al. 2016, eq. 7; r_s = NFW scale radius of the satellite),
    floors r >= 10 kpc and v >= 5 km/s, force split in proportion to the masses;
  - halo structure frozen at t = 0; any pair closer than 20 kpc is merged;
  - leapfrog, dt = 1 Myr, 10 Gyr; masses and concentrations drawn from Gaussians truncated at 2 sigma,
    other inputs untruncated (trunc_all truncates every input, as the public code).

Switches (via --override JSON):
  lnL_mode   'clamp' (default, max(0, ln r/eps)), 'raw' (ln r/eps, may be negative, as the S25 code),
             'soft' (0.5 ln(1 + (r/eps)^2)), 'vdm_eq' (van der Marel+2012b App. A equal-mass
             calibration for the MW-M31 pair: max(0.02, 0.15 ln(r / 0.17 a_s)), a_s Hernquist scale)
  eps_factor multiplies eps; eps_mode 'nfw_rs' (default) or 'hernquist_a'
  df_factor  multiplies the friction; force/df 'sawala' (default) or 'ext' (overlapping Hernquist
             haloes / Hernquist friction with ln(r/1.6 a_s)); softening; lambda_on; mass_scale_pair;
  m31_pm, m33_pm, c_M31, ... any input of DEFAULT; diag (fraction of friction steps with r < eps;
             also restricted to steps before the MW-M31 separation first drops below 20 kpc).
Outputs: runs/run_<tag>.npz (samples, merger times, MW-M31 separation every 10 Myr) and
runs/res_<tag>.json (summary). Units: kpc, Gyr, Msun.
"""
import json, sys, time, hashlib, argparse
import numpy as np
from scipy.special import erf
import astropy, astropy.units as u
from astropy.coordinates import SkyCoord, Galactocentric, CartesianDifferential
import astropy.coordinates as coord

G = 4.498502151469554e-06          # kpc^3 / (Msun Gyr^2)
KMS = 1.0227121650537077           # km/s -> kpc/Gyr
H0 = 67.7                          # km/s/Mpc (only for rho_crit and Lambda term)
OML = 0.69
h = H0 / 100.0
RHO_C = 277.536627 * h**2          # Msun/kpc^3
HL2 = (H0 * KMS / 1000.0)**2 * OML # Gyr^-2 ; Lambda acceleration coeff
NAMES = ["MW", "M31", "M33", "LMC"]

# ---------------- inputs ----------------
DEFAULT = dict(
    # Baseline = inputs of Sawala+2025 (arXiv:2408.00064, Extended Data Table 1)
    # M31: mu0 = 24.407 +- 0.032 (Li+2021) -> 761 +- 11 kpc ; v_los -301 +- 1 ; PM Salomon+2021 (blue)
    m31_ra=10.68470833, m31_dec=41.26875,
    m31_D=(761.0, 11.2),
    m31_vlos=(-301.0, 1.0),
    m31_pm=dict(pmra=(48.9, 10.5), pmdec=(-36.9, 8.1)),   # uas/yr (mu_alpha*, mu_delta)
    # M33: mu = 24.67 +- 0.07 (Ou+2023 via Sawala) -> 859 +- 28 kpc ; v_los -179.2 +- 1.8 ; PM DR2+VLBA (vdM+2019)
    m33_ra=23.46208, m33_dec=30.66017,
    m33_D=(859.0, 27.7), m33_vlos=(-179.2, 1.8),
    m33_pm=dict(pmra=(31.0, 19.0), pmdec=(-29.0, 16.0)),   # Gaia DR2 (vdM+2019), as in S25 public code
    # LMC: Kallivayalil+2013 PM, Pietrzynski+2019 distance, v_los 262.2 +- 3.4
    lmc_ra=80.894, lmc_dec=-69.756,
    lmc_D=(49.59, 0.54), lmc_vlos=(262.2, 3.4),
    lmc_pm=dict(pmra=(1910.0, 20.0), pmdec=(229.0, 47.0)),
    # masses M200 (Msun): normal (mean, sigma) truncated at +-2 sigma (Sawala+2025)
    M_MW=(1.0e12, 0.2e12), M_M31=(1.3e12, 0.4e12),
    M_M33=(3.0e11, 1.0e11), M_LMC=(1.5e11, 0.5e11),
    c_mode="sawala", c_sawala=(10.0, 2.0), c_M31=None, c_scatter_dex=0.11, freeze_halo=True,
    vsun_err=(1.0, 1.4, 0.4),     # km/s, perturbation on astropy v4.0 solar velocity
    model="sawala", softening=20.0,
    df_factor=1.0, lambda_on=False,
    R_SAT_MERGE=20.0,
)
R_MERGE = [10.0, 20.0, 30.0, 50.0]


def c200(M):  # Dutton & Maccio 2014, NFW c200 at z=0 (M in Msun/h)
    return 10**(0.905 - 0.101 * np.log10(M * h / 1e12))


def hernquist_a(M, c):
    r200 = (3 * M / (4 * np.pi * 200 * RHO_C))**(1 / 3)
    rs = r200 / c
    a = rs * np.sqrt(2 * (np.log(1 + c) - c / (1 + c)))
    return a, r200


def sample_inputs(cfg, N, rng):
    S = {}
    def nrm(p):
        if cfg.get("trunc_all", False):        # truncate every Gaussian input at +-2 sigma, as the S25 code
            x = rng.normal(0, 1, N); bad = np.abs(x) > 2
            while bad.any():
                x[bad] = rng.normal(0, 1, bad.sum()); bad = np.abs(x) > 2
            return p[0] + p[1] * x
        return rng.normal(p[0], p[1], N)
    for g in ["m31", "m33", "lmc"]:
        S[g + "_D"] = nrm(cfg[g + "_D"]); S[g + "_vlos"] = nrm(cfg[g + "_vlos"])
        S[g + "_pmra"] = nrm(cfg[g + "_pm"]["pmra"]); S[g + "_pmdec"] = nrm(cfg[g + "_pm"]["pmdec"])
    def tn(mu, sg):
        x = rng.normal(0, 1, N)
        bad = np.abs(x) > 2
        while bad.any():
            x[bad] = rng.normal(0, 1, bad.sum()); bad = np.abs(x) > 2
        return mu + sg * x
    for k in ["M_MW", "M_M31", "M_M33", "M_LMC"]:
        S[k] = tn(*cfg[k])
    S["M_MW"] *= cfg.get("mass_scale_pair", 1.0); S["M_M31"] *= cfg.get("mass_scale_pair", 1.0)
    for k in ["MW", "M31", "M33", "LMC"]:
        if cfg["c_mode"] == "sawala":
            S["c_" + k] = tn(*(cfg["c_M31"] if (k == "M31" and cfg.get("c_M31")) else cfg["c_sawala"]))
        else:
            S["c_" + k] = c200(S["M_" + k]) * 10**rng.normal(0, cfg["c_scatter_dex"], N)
    for i, ax in enumerate("xyz"):
        S["dvsun_" + ax] = nrm((0.0, cfg["vsun_err"][i]))
    return S


def to_galcen(ra, dec, D, vlos, pmra_uas, pmdec_uas):
    gc_frame = Galactocentric()  # astropy v4.0 defaults: R0=8.122 kpc, z=20.8 pc, vsun=(12.9,245.6,7.78)
    c = SkyCoord(ra=np.full_like(D, ra) * u.deg, dec=np.full_like(D, dec) * u.deg,
                 distance=D * u.kpc, pm_ra_cosdec=pmra_uas * 1e-3 * u.mas / u.yr,
                 pm_dec=pmdec_uas * 1e-3 * u.mas / u.yr, radial_velocity=vlos * u.km / u.s)
    g = c.transform_to(gc_frame)
    x = np.stack([g.x.to_value(u.kpc), g.y.to_value(u.kpc), g.z.to_value(u.kpc)], -1)
    v = np.stack([g.v_x.to_value(u.km / u.s), g.v_y.to_value(u.km / u.s), g.v_z.to_value(u.km / u.s)], -1)
    return x, v


def build_ic(cfg, S):
    N = len(S["M_MW"])
    X = np.zeros((N, 4, 3)); V = np.zeros((N, 4, 3))
    for j, g in [(1, "m31"), (2, "m33"), (3, "lmc")]:
        x, v = to_galcen(cfg[g + "_ra"], cfg[g + "_dec"], S[g + "_D"], S[g + "_vlos"],
                         S[g + "_pmra"], S[g + "_pmdec"])
        dv = np.stack([S["dvsun_x"], S["dvsun_y"], S["dvsun_z"]], -1)
        X[:, j] = x; V[:, j] = (v + dv) * KMS
    for j, g in [(1, "M31"), (2, "M33")]:
        o = cfg.get("ic_override", {}).get(g)
        if o:
            X[:, j] = np.array(o["x"], float); V[:, j] = np.array(o["v"], float) * KMS
    M = np.stack([S["M_MW"], S["M_M31"], S["M_M33"], S["M_LMC"]], -1)
    A = np.zeros((N, 4)); R200 = np.zeros((N, 4))
    for j, k in enumerate(NAMES):
        A[:, j], R200[:, j] = hernquist_a(M[:, j], S["c_" + k])
    C = np.stack([S["c_" + k] for k in NAMES], -1)
    S["a_MW"] = A[:, 0]; S["a_M31"] = A[:, 1]
    return X, V, M, C, R200


DIAG = {"n": 0, "neg": 0, "n_pre": 0, "neg_pre": 0, "pre": None}
PAIRS = [(i, j) for i in range(4) for j in range(i + 1, 4)]


def mfun(c): return np.log(1 + c) - c / (1 + c)


def halo(M, C):
    """r200, NFW rs, Hernquist a, Vmax for each body (recomputed every step: M changes on mergers)."""
    r200 = (3 * M / (4 * np.pi * 200 * RHO_C))**(1 / 3)
    rs = r200 / C
    ah = rs * np.sqrt(2 * mfun(C))
    vmax = np.sqrt(G * M / r200 * 0.216 * C / mfun(C))
    return r200, rs, ah, vmax


def vdm_params(M0, C, cfg):
    """Hernquist (M_H, a) with the NFW central density and the mass inside r200 (vdM+2012b Sec. 2.1)."""
    if cfg.get("vdm_a") is not None:
        a = np.broadcast_to(np.array(cfg["vdm_a"], float), M0.shape).copy()
        MH = np.broadcast_to(np.array(cfg["vdm_MH"], float), M0.shape).copy()
        return MH, a
    r200 = (3 * M0 / (4 * np.pi * 200 * RHO_C))**(1 / 3)
    rs = r200 / C; sq = np.sqrt(2 * mfun(C))
    a = rs * sq / (1 - sq / C)
    return M0 * (1 + a / r200)**2, a


def sigma_hern(r, M, a):
    """Isotropic 1D velocity dispersion of a Hernquist sphere (Hernquist 1990, eq. 10)."""
    x = r / a
    xs = np.minimum(x, 200.0)
    s2 = G * M / (12 * a) * (12 * xs * (1 + xs)**3 * np.log1p(1 / xs)
                            - xs / (1 + xs) * (25 + 52 * xs + 42 * xs**2 + 12 * xs**3))
    s2 = np.where(x > 200.0, G * M / (5 * r), s2)
    return np.sqrt(np.maximum(s2, 1e-12))


VDM_EQ = (0.15, 0.17, 0.02)    # (alpha, C, L) equal-mass MW-M31, vdM+2012b App. A
VDM_UN = (1.0, 1.22, 0.0)      # unequal mass (satellites)


def vdm_lnL(r, a_sec, consts):
    al, Cc, L = consts
    return np.maximum(L, al * np.log(r / (Cc * a_sec)))


def vdm_accel(X, V, M, C, M0, alive, cfg):
    """Full semi-analytic scheme of van der Marel+2012b: Hernquist haloes, asymmetric forces with
    COM correction, Chandrasekhar friction on each galaxy in the field of the other (MW<->M31,
    equal-mass constants) and on satellites from the hosts (unequal-mass constants)."""
    N = X.shape[0]; n = np.arange(N)
    MH0, a = vdm_params(M0, C, cfg)
    MH = MH0 * (M / M0)                      # hosts grow when a satellite merges
    acc = np.zeros_like(X)
    for i in range(4):
        for j in range(4):
            if i == j: continue
            d = X[:, j] - X[:, i]
            r = np.maximum(np.linalg.norm(d, axis=-1), cfg.get("vdm_soft", 2.0))
            on = alive[:, i] & alive[:, j]
            acc[:, j] -= (G * MH[:, i] / (r + a[:, i])**2 / r * on)[:, None] * d
    w = MH * alive
    acc -= (np.sum(w[:, :, None] * acc, 1) / np.sum(w, 1)[:, None])[:, None, :]
    if cfg["df_factor"] != 0:
        for i, j, consts in [(0, 1, VDM_EQ), (1, 0, VDM_EQ), (0, 2, VDM_UN), (1, 2, VDM_UN), (0, 3, VDM_UN), (1, 3, VDM_UN)]:
            d = X[:, j] - X[:, i]
            r = np.maximum(np.linalg.norm(d, axis=-1), cfg.get("vdm_soft", 2.0))
            on = alive[:, i] & alive[:, j]
            vrel = V[:, j] - V[:, i]
            vv = np.maximum(np.linalg.norm(vrel, axis=-1), 5.0 * KMS)
            rho = MH[:, i] * a[:, i] / (2 * np.pi * r * (r + a[:, i])**3)
            sig = sigma_hern(r, MH[:, i], a[:, i])
            X_ = vv / (np.sqrt(2) * sig)
            br = erf(X_) - 2 * X_ / np.sqrt(np.pi) * np.exp(-X_**2)
            lnL = vdm_lnL(r, a[:, j], consts)
            adf = -4 * np.pi * G**2 * MH[:, j] * rho * lnL * br / vv**3 * on * cfg["df_factor"]
            acc[:, j] += adf[:, None] * vrel
    if cfg["lambda_on"]:
        acc += HL2 * X
    return acc


def accel(X, V, M, C, M0, alive, cfg):
    if cfg.get("model", "sawala") == "vdm":
        return vdm_accel(X, V, M, C, M0, alive, cfg)
    N = X.shape[0]
    acc = np.zeros_like(X)
    # S25 code freezes halo structure (rs, r200, vmax) at t=0; 'freeze_halo' reproduces that
    r200, rs, ah_, vmax = halo(M0 if cfg.get("freeze_halo", True) else M, C)
    mode = cfg.get("model", "sawala")
    eps = cfg.get("softening", 20.0)
    n = np.arange(N)
    for i, j in PAIRS:
        d = X[:, j] - X[:, i]
        r = np.linalg.norm(d, axis=-1) + 1e-9
        on = alive[:, i] & alive[:, j]
        if cfg.get("force", mode) == "sawala":      # Plummer-softened point masses
            f = G / (r**2 + eps**2)**1.5 * on
        else:                     # 'ext': overlapping Hernquist haloes, combined scale
            aij = np.sqrt(ah_[:, i]**2 + ah_[:, j]**2)
            f = G / (r + aij)**2 / r * on
        acc[:, i] += (f * M[:, j])[:, None] * d
        acc[:, j] -= (f * M[:, i])[:, None] * d
        if cfg["df_factor"] == 0: continue
        hi = M[:, i] >= M[:, j]
        h_ = np.where(hi, i, j); s_ = np.where(hi, j, i)
        Mh, Ms = M[n, h_], M[n, s_]
        vrel = V[n, s_] - V[n, h_]
        vv = np.maximum(np.linalg.norm(vrel, axis=-1), 5.0 * KMS)   # S25 floor 5 km/s
        r = np.maximum(r, 10.0)                                       # S25 floor 10 kpc
        if cfg.get("df", mode) == "sawala":      # NFW host density + Zentner&Bullock03 sigma ; eps_C from Sawala eq.2
            rsh = rs[n, h_]; x = r / rsh
            rho = Mh / (4 * np.pi * rsh**3 * mfun(C[n, h_])) / (x * (1 + x)**2)
            sig = vmax[n, h_] * 1.4393 * x**0.354 / (1 + 1.1756 * x**0.725)
            rss = rs[n, s_]
            if cfg.get("eps_mode", "nfw_rs") == "hernquist_a":   # same eps relation, Hernquist a of the satellite
                rss = ah_[n, s_]
            epsC = np.where(rss >= 8.0, 2.2 * rss - 14.0, 0.45 * rss) * cfg.get("eps_factor", 1.0)
            lmode = cfg.get("lnL_mode", "clamp")
            if lmode == "raw":        # exactly as the S25 public code: ln(r/eps), may be negative (anti-friction)
                lnL = np.log(r / epsC)
            elif lmode == "soft":     # regular at small r: 0.5 ln(1 + (r/eps)^2)
                lnL = 0.5 * np.log1p((r / epsC)**2)
            else:                     # 'clamp' (and default): max(0, ln(r/eps))
                lnL = np.maximum(0.0, np.log(r / epsC))
            if lmode == "vdm_eq" or cfg.get("vdm_pair", False):
                # van der Marel+2012b App. A, N-body calibration for the near-equal MW-M31 pair:
                # lnL = max(L, alpha * ln(r / (C a_s))), alpha=0.15, C=0.17, L=0.02, a_s = Hernquist scale of the lighter halo
                if (i, j) == (0, 1):
                    lnL = np.maximum(0.02, 0.15 * np.log(r / (0.17 * ah_[n, s_])))
            if cfg.get("diag", False) and (i, j) == (0, 1):
                act = on & (r < r200[n, h_])
                DIAG["n"] += int(act.sum()); DIAG["neg"] += int((act & (r < epsC)).sum())
                pre = DIAG["pre"][n] if DIAG.get("pre") is not None else np.ones_like(act)   # MW-M31 not yet within 20 kpc
                DIAG["n_pre"] += int((act & pre).sum()); DIAG["neg_pre"] += int((act & pre & (r < epsC)).sum())
        else:                     # Hernquist host, sigma = Vc/sqrt2, Hashimoto lnL
            a_h = ah_[n, h_]
            rho = Mh * a_h / (2 * np.pi * r * (r + a_h)**3)
            sig = np.sqrt(G * Mh * r) / (r + a_h) / np.sqrt(2)
            lnL = np.maximum(0.0, np.log(r / (1.6 * ah_[n, s_])))
        X_ = vv / (np.sqrt(2) * sig)
        bracket = erf(X_) - 2 * X_ / np.sqrt(np.pi) * np.exp(-X_**2)
        adf = -4 * np.pi * G**2 * Ms * rho * lnL * bracket / vv**3
        adf = adf * (r < r200[n, h_]) * on * cfg["df_factor"]
        if (i, j) == (0, 1) and cfg.get("vdm_lnL_both", False):
            # vdM equal-mass logarithm applied to EACH galaxy in the field of the other (as calibrated),
            # NFW density / ZB dispersion of the respective host; satellites keep the reference law
            for sec, hst in ((0, 1), (1, 0)):
                xh = r / rs[:, hst]
                rho2 = M[:, hst] / (4 * np.pi * rs[:, hst]**3 * mfun(C[:, hst])) / (xh * (1 + xh)**2)
                sig2 = vmax[:, hst] * 1.4393 * xh**0.354 / (1 + 1.1756 * xh**0.725)
                X2 = vv / (np.sqrt(2) * sig2)
                br2 = erf(X2) - 2 * X2 / np.sqrt(np.pi) * np.exp(-X2**2)
                lnL2 = np.maximum(0.02, 0.15 * np.log(r / (0.17 * ah_[:, sec])))
                vr2 = V[:, sec] - V[:, hst]
                a2 = -4 * np.pi * G**2 * M[:, sec] * rho2 * lnL2 * br2 / vv**3 * (r < r200[:, hst]) * on * cfg["df_factor"]
                acc[:, sec] += a2[:, None] * vr2
            continue
        aDF = adf[:, None] * vrel                       # relative deceleration
        # proportional split (Sawala eqs 3-4): conserves momentum, relative accel = aDF
        acc[n, s_] += aDF * (Mh / (Ms + Mh))[:, None]
        acc[n, h_] -= aDF * (Ms / (Ms + Mh))[:, None]
    if cfg["lambda_on"]:
        acc += HL2 * X
    return acc


def merge_sats(X, V, M, C, R200, alive, cfg):
    Rm = cfg["R_SAT_MERGE"]
    for s in (3, 2):
        for hst in (0, 1, 2):
            if hst == s: continue
            d = np.linalg.norm(X[:, s] - X[:, hst], axis=-1)
            m = alive[:, s] & alive[:, hst] & (d < Rm)
            if m.any():
                Mt = M[m, s] + M[m, hst]
                V[m, hst] = (M[m, s, None] * V[m, s] + M[m, hst, None] * V[m, hst]) / Mt[:, None]
                X[m, hst] = (M[m, s, None] * X[m, s] + M[m, hst, None] * X[m, hst]) / Mt[:, None]
                C[m, hst] = np.where(M[m, s] > M[m, hst], C[m, s], C[m, hst])
                M[m, hst] = Mt
                alive[m, s] = False; M[m, s] = 1e-30
    return X, V, M, alive


def integrate(X, V, M, A, R200, cfg, T=10.0, dt=1e-3, rec_every=10):
    N = X.shape[0]
    alive = np.ones((N, 4), bool)
    if cfg.get("no_lmc", False):
        alive[:, 3] = False
    nst = int(round(T / dt))
    tmerge = {R: np.full(N, np.inf) for R in R_MERGE}
    tperi = np.full(N, np.inf); rperi = np.full(N, np.nan)
    tsat = {"LMC": np.full(N, np.inf), "M33": np.full(N, np.inf)}
    d_prev = np.linalg.norm(X[:, 1] - X[:, 0], axis=-1); dd_prev = np.full(N, -1.0)
    rmin = d_prev.copy()
    traj = []
    M0 = M.copy(); C0 = A.copy()
    acc = accel(X, V, M, C0, M0, alive, cfg)
    for k in range(1, nst + 1):
        V += 0.5 * dt * acc
        X += dt * V
        DIAG["pre"] = ~np.isfinite(tmerge[20.0]) if cfg.get("diag", False) else None
        acc = accel(X, V, M, A, M0, alive, cfg)
        V += 0.5 * dt * acc
        al_before = alive.copy()
        X, V, M, alive = merge_sats(X, V, M, A, R200, alive, cfg)
        for s, nm in ((3, "LMC"), (2, "M33")):
            new = al_before[:, s] & ~alive[:, s]
            tsat[nm][new] = k * dt
        t = k * dt
        d = np.linalg.norm(X[:, 1] - X[:, 0], axis=-1)
        rmin = np.minimum(rmin, d)
        dd = d - d_prev
        peri = (dd_prev < 0) & (dd >= 0) & ~np.isfinite(tperi)
        tperi[peri] = t - dt; rperi[peri] = d_prev[peri]
        for R in R_MERGE:
            hit = (d < R) & ~np.isfinite(tmerge[R]); tmerge[R][hit] = t
        d_prev = d; dd_prev = dd
        if k % rec_every == 0:
            traj.append(d.copy())
    return dict(tmerge=tmerge, tperi=tperi, rperi=rperi, rmin=rmin, tsat=tsat,
                traj=np.array(traj))


def run(cfg, N, seed, T=10.0, dt=1e-3, chunk=2000):
    rng = np.random.default_rng(seed)
    S = sample_inputs(cfg, N, rng)
    X, V, M, A, R200 = build_ic(cfg, S)
    out = {"tmerge": {R: [] for R in R_MERGE}, "tperi": [], "rperi": [], "rmin": [],
           "tsat_LMC": [], "tsat_M33": [], "traj": []}
    for s in range(0, N, chunk):
        sl = slice(s, s + chunk)
        r = integrate(X[sl].copy(), V[sl].copy(), M[sl].copy(), A[sl].copy(), R200[sl], cfg, T, dt)
        for R in R_MERGE: out["tmerge"][R].append(r["tmerge"][R])
        for k in ["tperi", "rperi", "rmin", "traj"]: out[k].append(r[k] if k != "traj" else r[k].T)
        out["tsat_LMC"].append(r["tsat"]["LMC"]); out["tsat_M33"].append(r["tsat"]["M33"])
    for R in R_MERGE: out["tmerge"][R] = np.concatenate(out["tmerge"][R])
    for k in ["tperi", "rperi", "rmin", "tsat_LMC", "tsat_M33"]: out[k] = np.concatenate(out[k])
    out["traj"] = np.concatenate(out["traj"], 0)
    # first MW-M31 pericenter: first local minimum of the separation (sampled every 10 Myr) below 300 kpc
    tr = out["traj"].astype(float)
    lm = (tr[:, 1:-1] < tr[:, :-2]) & (tr[:, 1:-1] <= tr[:, 2:]) & (tr[:, 1:-1] < 300.0)
    has = lm.any(1); first = np.argmax(lm, 1) + 1
    out["tperi"] = np.where(has, 0.01 * (first + 1), np.inf)
    out["rperi"] = np.where(has, tr[np.arange(len(tr)), first], np.nan)
    # derived IC quantities
    rel = X[:, 1] - X[:, 0]; vrel = (V[:, 1] - V[:, 0]) / KMS
    r = np.linalg.norm(rel, axis=-1)
    vr = np.sum(rel * vrel, -1) / r
    vt = np.sqrt(np.maximum(np.sum(vrel**2, -1) - vr**2, 0))
    S["IC_r"] = r; S["IC_vr"] = vr; S["IC_vt"] = vt
    return S, out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--N", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=20261103)
    ap.add_argument("--dt", type=float, default=1e-3)
    ap.add_argument("--T", type=float, default=10.0)
    ap.add_argument("--override", type=str, default="{}")
    ap.add_argument("--tag", type=str, default="baseline")
    ap.add_argument("--outdir", type=str, default=".")
    a = ap.parse_args()
    cfg = json.loads(json.dumps(DEFAULT))
    for k, v in json.loads(a.override).items():
        if isinstance(v, dict) and isinstance(cfg.get(k), dict): cfg[k].update(v)
        else: cfg[k] = v
    t0 = time.time()
    S, out = run(cfg, a.N, a.seed, a.T, a.dt)
    np.savez_compressed(f"{a.outdir}/run_{a.tag}.npz",
                        **{k: v for k, v in S.items()},
                        **{f"tmerge_{int(R)}": out["tmerge"][R] for R in R_MERGE},
                        tperi=out["tperi"], rperi=out["rperi"], rmin=out["rmin"],
                        tsat_LMC=out["tsat_LMC"], tsat_M33=out["tsat_M33"], traj=out["traj"].astype(np.float32))
    res = {"tag": a.tag, "N": a.N, "seed": a.seed, "dt": a.dt, "T": a.T, "cfg": cfg,
           "versions": dict(numpy=np.__version__, astropy=astropy.__version__, python=sys.version.split()[0]),
           "runtime_s": round(time.time() - t0, 1)}
    for R in R_MERGE:
        tm = out["tmerge"][R]
        res[f"P_merge_R{int(R)}_5Gyr"] = float(np.mean(tm <= 5.0))
        res[f"P_merge_R{int(R)}_10Gyr"] = float(np.mean(tm <= 10.0))
        fin = tm[np.isfinite(tm)]
        res[f"tmerge_R{int(R)}_q16_50_84"] = [float(x) for x in np.percentile(fin, [16, 50, 84])] if fin.size else None
    tp = out["tperi"]; fin = np.isfinite(tp)
    res["P_peri_10Gyr"] = float(fin.mean())
    res["tperi_q16_50_84"] = [float(x) for x in np.percentile(tp[fin], [16, 50, 84])] if fin.any() else None
    res["rperi_q16_50_84"] = [float(x) for x in np.percentile(out["rperi"][fin], [16, 50, 84])] if fin.any() else None
    res["IC_vt_q16_50_84"] = [float(x) for x in np.percentile(S["IC_vt"], [16, 50, 84])]
    res["IC_vr_q16_50_84"] = [float(x) for x in np.percentile(S["IC_vr"], [16, 50, 84])]
    res["IC_r_q16_50_84"] = [float(x) for x in np.percentile(S["IC_r"], [16, 50, 84])]
    res["P_LMC_merged_MW_10Gyr"] = float(np.mean(np.isfinite(out["tsat_LMC"])))
    res["tLMC_q50"] = float(np.median(out["tsat_LMC"][np.isfinite(out["tsat_LMC"])])) if np.isfinite(out["tsat_LMC"]).any() else None
    # binomial MC error on headline
    res["diag_frac_steps_r_lt_eps"] = (DIAG["neg"] / DIAG["n"]) if DIAG["n"] else None
    res["diag_frac_steps_r_lt_eps_premerger"] = (DIAG["neg_pre"] / DIAG["n_pre"]) if DIAG["n_pre"] else None
    p = res["P_merge_R20_10Gyr"]; res["P_merge_R20_10Gyr_mcerr"] = float(np.sqrt(p * (1 - p) / a.N))
    with open(f"{a.outdir}/res_{a.tag}.json", "w") as f: json.dump(res, f, indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "cfg"}, indent=1))
