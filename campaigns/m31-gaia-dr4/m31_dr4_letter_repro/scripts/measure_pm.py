"""Systemic proper motion of M31 in the Gaia frame from supergiants (raw motion, before the quasar zero point).

Usage (from the package root):
    python -I -X utf8 scripts/measure_pm.py dr4  --raw data_raw --ellipse 1.747 --mocks 1000
    python -I -X utf8 scripts/measure_pm.py edr3 --raw data_raw --ellipse 1.747 --mocks 1000
    python -I -X utf8 scripts/measure_pm.py dr4  --raw data_raw --ellipse 1.747 --cuts-off excess --suffix _no_excess

Input : <raw>/<release>_cone.fits (2-degree cone around M31; see queries/ and README.md).
Output: outputs/pm_<release><suffix>.json with the cut counts, the fit of each sample
        (Blue is the primary sample) and the method bias from mock catalogues.
With --export DIR the stars of the Blue and Red samples (inner ellipse and outer fields)
are written to DIR as small CSV tables.

Columns missing from a catalogue copy (correlation coefficient, image-parameter columns) are
replaced by neutral values and listed under cuts["missing_columns"] in the output.
"""
import argparse
import json
import os
import sys

import numpy as np
from astropy.table import Table

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m31pm as m  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("release", choices=["dr4", "edr3"])
ap.add_argument("--raw", default="data_raw")
ap.add_argument("--ellipse", type=float, default=1.8 / 2, help="semi-major axis of the disc ellipse, degrees")
ap.add_argument("--mocks", type=int, default=300)
ap.add_argument("--cuts-off", default="", help="comma-separated: excess, ipd_gof")
ap.add_argument("--suffix", default="")
ap.add_argument("--out", default="outputs")
ap.add_argument("--export", default="", help="directory for the CSV tables of the selected samples")
a = ap.parse_args()
rel = a.release
os.makedirs(a.out, exist_ok=True)

t = Table.read(os.path.join(a.raw, f"{rel}_cone.fits"))
NEUTRAL = {"pmra_pmdec_corr": 0.0, "ipd_gof_harmonic_amplitude": 0.0, "ipd_frac_multi_peak": 0.0}
missing = [c for c in NEUTRAL if c not in t.colnames]
for c in missing:
    t[c] = np.full(len(t), NEUTRAL[c])
if "bp_rp" not in t.colnames and "phot_bp_mean_mag" in t.colnames:
    t["bp_rp"] = t["phot_bp_mean_mag"] - t["phot_rp_mean_mag"]
for c in ("phot_g_mean_flux", "phot_bp_mean_flux", "phot_rp_mean_flux"):
    if c not in t.colnames:
        t[c] = np.full(len(t), np.nan); missing.append(c)
d = {c: np.asarray(t[c].astype(float).filled(np.nan) if hasattr(t[c], "filled") else t[c], float) for c in
     ["ra", "dec", "parallax", "parallax_error", "pmra", "pmra_error", "pmdec", "pmdec_error",
      "pmra_pmdec_corr", "ruwe", "ipd_gof_harmonic_amplitude", "ipd_frac_multi_peak",
      "phot_g_mean_mag", "phot_g_mean_flux", "phot_bp_mean_flux", "phot_rp_mean_flux", "bp_rp"]}
n0 = len(t)
xi, eta = m.tangent_plane(d["ra"], d["dec"])
G, C = d["phot_g_mean_mag"], d["bp_rp"]
log = {"n_cone": n0, "missing_columns": missing}

# quality cuts
q = d["parallax"] - d["parallax_error"] < 0.1
log["distance"] = int(q.sum())
q &= (G > 16) & (C > -1) & (C < 4)
log["cmd"] = int(q.sum())
Cx = (d["phot_bp_mean_flux"] + d["phot_rp_mean_flux"]) / d["phot_g_mean_flux"]
if "phot_bp_rp_excess_factor" in t.colnames:  # EDR3: published factor; fluxes only where it is missing
    Cpub = np.asarray(t["phot_bp_rp_excess_factor"], float)
    log["excess_source"] = "phot_bp_rp_excess_factor"
    Cx = np.where(np.isfinite(Cpub), Cpub, Cx)
f, sig = m.riello_excess(C, G)
Cs = Cx - f
OFF = [c for c in a.cuts_off.split(",") if c]
log["cuts_off"] = OFF
if "excess" not in OFF:
    q &= np.abs(Cs) < 3 * sig
log["excess"] = int(q.sum())
q &= (d["ruwe"] <= 1.3) & (d["ipd_frac_multi_peak"] < 2)
if "ipd_gof" not in OFF:
    q &= d["ipd_gof_harmonic_amplitude"] < 0.1
log["ruwe_ipd"] = int(q.sum())

# disc ellipse and the two outer comparison fields
A = a.ellipse
sh = m.outer_field_shift(A)
fin = q & m.in_ellipse(xi, eta, A)
fo1 = q & m.in_ellipse(xi - sh * m.N_AXIS[0], eta - sh * m.N_AXIS[1], A)  # north-west
fo2 = q & m.in_ellipse(xi + sh * m.N_AXIS[0], eta + sh * m.N_AXIS[1], A)  # south-east
log.update(ell_in=int(fin.sum()), ell_out1=int(fo1.sum()), ell_out2=int(fo2.sum()), A_deg=A)

pmra, pmde = d["pmra"] * 1000, d["pmdec"] * 1000  # uas/yr
sa, sd, rho = d["pmra_error"] * 1000, d["pmdec_error"] * 1000, d["pmra_pmdec_corr"]


def sample_masks(fid_mu=None):
    S = {}
    S["Blue"] = (C < 0.5) & (G > 16) & (G < 20)
    S["B_G"] = (C < 0.5) & (G > 16) & (G < 21)
    S["Red"] = (C > 1.6) & (G > -1.4 * C + 20.65) & (G < 20)
    if fid_mu is not None:
        lim = lambda: (np.abs(pmra - fid_mu[0]) < 190 + 3 * sa) & (np.abs(pmde - fid_mu[1]) < 190 + 3 * sd)
        S["B_pm"] = S["Blue"] & lim()
        S["R_pm"] = S["Red"] & lim()
    return S


def contam(Ssel):
    o = (fo1 | fo2) & Ssel
    return m.contaminants(pmra[o], pmde[o], (fin & Ssel).sum())


def fit(sel, ctm, mock=None):
    aa, dd = (pmra[sel], pmde[sel]) if mock is None else mock
    return m.fit(xi[sel], eta[sel], aa, dd, sa[sel], sd[sel], rho[sel], ctm)


out = {"release": rel, "cuts": log, "samples": {}}
S = sample_masks()
ctB = contam(S["Blue"])
thB, _, _ = fit(fin & S["Blue"], ctB)
S = sample_masks(thB)
for k, Ssel in S.items():
    sel = fin & Ssel
    ct = contam(Ssel)
    th, er, cov = fit(sel, ct)
    out["samples"][k] = dict(N=int(sel.sum()), eta_c=round(float(ct[0]), 4), pmra=th[0], pmra_err=er[0],
                             pmdec=th[1], pmdec_err=er[1], rho=cov[0, 1] / (er[0] * er[1]),
                             contam_median_uas=[float(ct[1][0]), float(ct[1][1])],
                             contam_sd_mas=[ct[2][0] / 1000, ct[2][1] / 1000])

# method bias: mock catalogues with the observed positions, errors and contaminant fraction (Blue sample)
rng = np.random.default_rng(20261202)
sel = fin & S["Blue"]
mx, my = m.model_disk(xi[sel], eta[sel])
s1, s2 = sa[sel], sd[sel]
diffs = []
for _ in range(a.mocks):
    com = rng.normal(0, 150, 2)
    aa = mx + com[0] + rng.normal(0, s1)
    dd = my + com[1] + rng.normal(0, s2)
    nc = rng.random(sel.sum()) < ctB[0]
    aa[nc] = rng.normal(ctB[1][0], np.hypot(ctB[2][0], s1[nc]))
    dd[nc] = rng.normal(ctB[1][1], np.hypot(ctB[2][1], s2[nc]))
    th, _, _ = fit(sel, ctB, mock=(aa, dd))
    diffs.append(th - com)
diffs = np.array(diffs)
out["bias"] = dict(n_mocks=a.mocks, mean=diffs.mean(0).tolist(), sd=diffs.std(0).tolist())

dst = os.path.join(a.out, f"pm_{rel}{a.suffix}.json")
with open(dst, "w") as fh:
    json.dump(out, fh, indent=1, default=float)
print(json.dumps({k: {kk: (round(v[kk], 1) if isinstance(v[kk], float) else v[kk])
                      for kk in ("N", "eta_c", "pmra", "pmra_err", "pmdec", "pmdec_err")}
                  for k, v in out["samples"].items()}, indent=0))
print("cuts", log)
print("bias", out["bias"])

if a.export:
    os.makedirs(a.export, exist_ok=True)
    sid = np.asarray(t["source_id"])
    for name in ("Blue", "Red"):
        keep = (fin | fo1 | fo2) & S[name]
        field = np.where(fin, "in", np.where(fo1, "out_nw", "out_se"))
        tab = Table(dict(source_id=sid[keep], ra=d["ra"][keep], dec=d["dec"][keep],
                         pmra=d["pmra"][keep], pmra_error=d["pmra_error"][keep],
                         pmdec=d["pmdec"][keep], pmdec_error=d["pmdec_error"][keep],
                         pmra_pmdec_corr=d["pmra_pmdec_corr"][keep],
                         phot_g_mean_mag=G[keep], bp_rp=C[keep], field=field[keep]))
        tab.write(os.path.join(a.export, f"{rel}_{name.lower()}_sample.csv"), format="ascii.csv", overwrite=True)
        print("exported", name, len(tab))
