"""Apply a quasar zero point and the mock bias to a raw proper-motion fit, and convert to the
Galactocentric frame (solar reflex (37.6, -20.9) uas/yr at 785 kpc, Reid et al. 2019 solar motion).

Error budget of the corrected motion, per component:
    sigma^2 = sigma_stars^2 (Hessian of the stellar fit) + sigma_zp^2 (quasar zero point).
The scatter of the mock catalogues is NOT added: the mocks redraw the stellar noise of the same
stars, so their scatter is a second estimate of the Hessian error, not an independent term.
Only the mean mock bias is subtracted from the motion.

Usage (from the package root):
    python -I -X utf8 scripts/correct_pm.py outputs/pm_dr4.json --zp-json outputs/zp_local.json --out outputs/pm_dr4_local.json
    python -I -X utf8 scripts/correct_pm.py <raw.json> --zp <ra> <ra_err> <dec> <dec_err> --label <text> --out <file>
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m31pm as m  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("raw_json")
ap.add_argument("--zp-json", default="")
ap.add_argument("--zp", type=float, nargs=4, metavar=("RA", "RA_ERR", "DEC", "DEC_ERR"))
ap.add_argument("--label", default="Liao et al. (2019) quasars within 2 deg, Gaia DR4")
ap.add_argument("--out", required=True)
a = ap.parse_args()

with open(a.raw_json) as fh:
    out = json.load(fh)
if a.zp_json:
    with open(a.zp_json) as fh:
        z = json.load(fh)["dr4"]
    # zero point rounded to 1e-3 uas/yr, as tabulated
    zra, zde = round(z["wmean"][0], 3), round(z["wmean"][1], 3)
    zrae, zdee = round(z["wsem"][0], 3), round(z["wsem"][1], 3)
else:
    zra, zrae, zde, zdee = a.zp
rng = np.random.default_rng(20261202)
out["qso"] = dict(route=a.label, off=[zra, zde], off_err=[zrae, zdee])
for k, v in out["samples"].items():
    ca = v["pmra"] - zra - out["bias"]["mean"][0]
    cd = v["pmdec"] - zde - out["bias"]["mean"][1]
    ea = float(np.sqrt(v["pmra_err"]**2 + zrae**2))
    ed = float(np.sqrt(v["pmdec_err"]**2 + zdee**2))
    v.update(corr_pmra=ca, corr_pmra_err=ea, corr_pmdec=cd, corr_pmdec_err=ed)
    v.update(m.transverse_velocity((ca, cd), (ea, ed), rng))
with open(a.out, "w") as fh:
    json.dump(out, fh, indent=1, default=float)
for k, v in out["samples"].items():
    print(k, v["N"], "raw", round(v["pmra"], 1), round(v["pmra_err"], 1), round(v["pmdec"], 1), round(v["pmdec_err"], 1),
          "| corr", round(v["corr_pmra"], 2), round(v["corr_pmra_err"], 2), round(v["corr_pmdec"], 2), round(v["corr_pmdec_err"], 2),
          "| gal", round(v["gal_pmra"], 1), round(v["gal_pmdec"], 1), "| Vt", round(v["V_trans"], 1), "+-", round(v["V_trans_err"], 1),
          "q16/50/84", [round(x, 1) for x in v["V_trans_q16_50_84"]])
