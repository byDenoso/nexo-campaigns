"""Geometry, selection and likelihood shared by the M31 proper-motion scripts.

The method follows Salomon et al. (2021, MNRAS 507, 2592): blue supergiants inside an
ellipse aligned with the M31 disc, a tilted-ring rotation model, a Gaussian contaminant
population constrained by two outer fields, and a two-parameter maximum-likelihood fit of
the centre-of-mass proper motion with errors from the Hessian.

Units: proper motions in micro-arcsec per year (uas/yr), angles in degrees, speeds in km/s.
"""
import numpy as np
from scipy.optimize import minimize

RA0_DEG, DE0_DEG = 10.6847, 41.2690          # M31 centre (ICRS)
RA0, DE0 = np.radians(RA0_DEG), np.radians(DE0_DEG)
INC, PA = np.radians(77.5), np.radians(37.5)  # disc inclination and position angle
D = 785.0                                     # kpc, distance used for the transverse velocity
K = 4.74047 * D / 1000.0                      # km/s per (uas/yr) at D: 3.72
SUN = np.array([37.6, -20.9])                 # solar reflex at M31 (Reid et al. 2019 solar motion), uas/yr
SUN_ERR = (0.6, 0.4)                          # its uncertainty, uas/yr

U_AXIS = np.array([np.sin(PA), np.cos(PA)])   # major axis on the sky (east, north)
N_AXIS = np.array([-np.cos(PA), np.sin(PA)])  # projected minor axis (towards the north-west)


def tangent_plane(ra_deg, dec_deg):
    """Gnomonic offsets (xi, eta) in degrees from the M31 centre."""
    ra, de = np.radians(ra_deg), np.radians(dec_deg)
    cosc = np.sin(de) * np.sin(DE0) + np.cos(de) * np.cos(DE0) * np.cos(ra - RA0)
    xi = np.degrees(np.cos(de) * np.sin(ra - RA0) / cosc)
    eta = np.degrees((np.sin(de) * np.cos(DE0) - np.cos(de) * np.sin(DE0) * np.cos(ra - RA0)) / cosc)
    return xi, eta


def disk_xy(x, y):
    """Coordinates in the disc plane (degrees): along the major axis and deprojected minor axis."""
    return x * U_AXIS[0] + y * U_AXIS[1], (x * N_AXIS[0] + y * N_AXIS[1]) / np.cos(INC)


def in_ellipse(x, y, A):
    """True inside the projected disc ellipse of semi-major axis A (degrees)."""
    b = A * np.cos(INC)
    p, q = disk_xy(x, y)
    return p**2 + (q * np.cos(INC))**2 * (A / b)**2 <= A**2


def outer_field_shift(A):
    """Offset of the two comparison fields along the projected minor axis (degrees)."""
    return 2.2 * A * np.cos(INC)


def riello_excess(C, G):
    """Expected BP/RP flux-excess factor f(C) and its 1-sigma scatter (Riello et al. 2021)."""
    f = np.where(C < 0.5, 1.154360 + 0.033772 * C + 0.032277 * C**2,
         np.where(C < 4, 1.162004 + 0.011464 * C + 0.049255 * C**2 - 0.005879 * C**3, 1.057572 + 0.140537 * C))
    sig = 0.0059898 + 8.817481e-12 * G**7.618399
    return f, sig


def model_disk(x, y):
    """Rotation proper motion (uas/yr) of a disc star at (xi, eta), without the centre-of-mass motion.
    Circular speed 250 km/s with a linear rise inside 5 kpc; north-east side receding."""
    p, q = disk_xy(x, y)
    R = np.hypot(p, q) * np.radians(1) * D  # kpc
    V = 250.0 * np.minimum(1.0, R / 5.0)
    phi = np.arctan2(q, p)
    vp, vq = V * np.sin(phi), -V * np.cos(phi)
    vx = vp * U_AXIS[0] + vq * np.cos(INC) * N_AXIS[0]
    vy = vp * U_AXIS[1] + vq * np.cos(INC) * N_AXIS[1]
    return vx / K, vy / K


def gauss2(da, dd, sa, sd, r):
    """Bivariate normal density with standard deviations (sa, sd) and correlation r."""
    z = (da / sa)**2 + (dd / sd)**2 - 2 * r * da * dd / (sa * sd)
    return np.exp(-z / (2 * (1 - r**2))) / (2 * np.pi * sa * sd * np.sqrt(1 - r**2))


def contaminants(pmra_out, pmdec_out, n_in):
    """Contaminant fraction, mean and dispersion from the stars of the two outer fields.
    Returns (eta_c, (median_ra, median_dec), (sd_ra, sd_dec))."""
    n_out = len(pmra_out)
    eta_c = min(0.5 * n_out / max(n_in, 1), 0.95)
    if n_out < 3:
        return eta_c, (0.0, 0.0), (1000.0, 1000.0)
    med = (np.median(pmra_out), np.median(pmdec_out))
    sdv = (1.4826 * np.median(np.abs(pmra_out - med[0])) * 1.0, 1.4826 * np.median(np.abs(pmdec_out - med[1])))
    sdv = (max(np.std(pmra_out), sdv[0]), max(np.std(pmdec_out), sdv[1]))
    return eta_c, med, sdv


def fit(x, y, pmra, pmdec, s1, s2, rho, ctm):
    """Maximum-likelihood centre-of-mass motion of the stars at (x, y).
    ctm = (eta_c, contaminant mean, contaminant dispersion). Returns (theta, errors, covariance)."""
    mx, my = model_disk(x, y)
    r = np.clip(rho, -0.999, 0.999)
    eta_c, cm, cs = ctm
    gc = gauss2(pmra - cm[0], pmdec - cm[1], np.hypot(s1, cs[0]), np.hypot(s2, cs[1]), 0 * r)

    def nll(th):
        fm = gauss2(pmra - mx - th[0], pmdec - my - th[1], s1, s2, r)
        return -np.sum(np.log((1 - eta_c) * fm + eta_c * gc + 1e-300))

    th0 = np.array([np.average(pmra - mx, weights=1 / s1**2), np.average(pmdec - my, weights=1 / s2**2)])
    res = minimize(nll, th0, method="Nelder-Mead", options=dict(xatol=1e-3, fatol=1e-4))
    th = res.x
    h = 0.5
    H = np.zeros((2, 2))
    for i in range(2):
        for j in range(2):
            e1, e2 = np.eye(2)[i] * h, np.eye(2)[j] * h
            H[i, j] = (nll(th + e1 + e2) - nll(th + e1 - e2) - nll(th - e1 + e2) + nll(th - e1 - e2)) / (4 * h * h)
    cov = np.linalg.inv(H)
    return th, np.sqrt(np.diag(cov)), cov


def weighted_zero_point(pmra, pmra_err, pmdec, pmdec_err, nsig=5.0):
    """Inverse-variance weighted mean motion of quasars after an |mu|/sigma < nsig cut per component.
    Returns dict with the number kept, the weighted mean and its standard error (uas/yr)."""
    good = (np.abs(pmra / pmra_err) < nsig) & (np.abs(pmdec / pmdec_err) < nsig) & np.isfinite(pmra)
    pa, pd, ea, ed = pmra[good], pmdec[good], pmra_err[good], pmdec_err[good]
    wa, wd = 1 / ea**2, 1 / ed**2
    return dict(n_good=int(good.sum()),
                mean=[float(pa.mean()), float(pd.mean())],
                sem=[float(pa.std() / np.sqrt(len(pa))), float(pd.std() / np.sqrt(len(pd)))],
                wmean=[float((pa * wa).sum() / wa.sum()), float((pd * wd).sum() / wd.sum())],
                wsem=[float(wa.sum() ** -0.5), float(wd.sum() ** -0.5)],
                median_err=[float(np.median(ea)), float(np.median(ed))])


def transverse_velocity(helio, helio_err, rng, n=20000):
    """Galactocentric motion and transverse speed for a heliocentric motion with independent
    component errors. Returns a dict; the speed quoted first is K*D*|mean vector|."""
    ga, gd = helio[0] - SUN[0], helio[1] - SUN[1]
    ega, egd = np.hypot(helio_err[0], SUN_ERR[0]), np.hypot(helio_err[1], SUN_ERR[1])
    sm = rng.normal([ga, gd], [ega, egd], size=(n, 2))
    v = K * np.hypot(sm[:, 0], sm[:, 1])
    return dict(gal_pmra=float(ga), gal_pmra_err=float(ega), gal_pmdec=float(gd), gal_pmdec_err=float(egd),
                V_alpha=float(K * ga), V_delta=float(K * gd), V_trans=float(K * np.hypot(ga, gd)),
                V_trans_err=float(np.std(v)),
                V_trans_q16_50_84=[float(q) for q in np.percentile(v, [16, 50, 84])])
