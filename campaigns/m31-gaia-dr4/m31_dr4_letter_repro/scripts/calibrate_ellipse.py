"""Calibrate the semi-major axis A of the disc ellipse on Gaia EDR3.

A is the only selection parameter tuned on data. It is set so that the fraction of sources
inside the central ellipse after the quality cuts equals that of Table 1 of Salomon et al.
(2021): 18 173 of 53 768 = 0.3380. The same A is then used unchanged in DR4.

Usage (from the package root):
    python -I -X utf8 scripts/calibrate_ellipse.py --raw data_raw
Output: outputs/ellipse_calibration.json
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
ap.add_argument("--raw", default="data_raw")
ap.add_argument("--out", default="outputs")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)

t = Table.read(os.path.join(a.raw, "edr3_cone.fits"))
g = lambda c: np.asarray(t[c], float)
xi, eta = m.tangent_plane(g("ra"), g("dec"))
G = g("phot_g_mean_mag")
C = g("bp_rp") if "bp_rp" in t.colnames else g("phot_bp_mean_mag") - g("phot_rp_mean_mag")
q = (g("parallax") - g("parallax_error") < 0.1) & (G > 16) & (C > -1) & (C < 4)
if "phot_bp_rp_excess_factor" in t.colnames:
    Cx = g("phot_bp_rp_excess_factor")
else:
    Cx = (g("phot_bp_mean_flux") + g("phot_rp_mean_flux")) / g("phot_g_mean_flux")
f, sig = m.riello_excess(C, G)
q &= np.abs(Cx - f) < 3 * sig
q &= g("ruwe") <= 1.3
if "ipd_gof_harmonic_amplitude" in t.colnames:
    q &= (g("ipd_gof_harmonic_amplitude") < 0.1) & (g("ipd_frac_multi_peak") < 2)


def inell(x, y, A):
    p = x * m.U_AXIS[0] + y * m.U_AXIS[1]
    qq = (x * m.N_AXIS[0] + y * m.N_AXIS[1]) / np.cos(m.INC)
    return p**2 + qq**2 <= A**2


N = int(q.sum()); rows = []
for A in np.arange(0.9, 2.01, 0.05):
    sh = m.outer_field_shift(A)
    fin = (q & inell(xi, eta, A)).sum()
    o1 = (q & inell(xi - sh * m.N_AXIS[0], eta - sh * m.N_AXIS[1], A)).sum()
    o2 = (q & inell(xi + sh * m.N_AXIS[0], eta + sh * m.N_AXIS[1], A)).sum()
    blue = (q & inell(xi, eta, A) & (C < 0.5) & (G > 16) & (G < 20)).sum()
    rows.append(dict(A=round(float(A), 3), n_quality=N, ell_in=int(fin), frac=round(fin / N, 4),
                     out1=int(o1), out2=int(o2), blue=int(blue)))
    print(rows[-1])
target = 18173 / 53768
fr = np.array([r["frac"] for r in rows]); As = np.array([r["A"] for r in rows])
A_cal = float(np.interp(target, fr, As))
print("calibrated A (fraction 0.3380):", round(A_cal, 3))
with open(os.path.join(a.out, "ellipse_calibration.json"), "w") as fh:
    json.dump(dict(target=target, A_cal=A_cal, grid=rows), fh, indent=1)
