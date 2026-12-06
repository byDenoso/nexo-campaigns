"""Close-passage fractions of the MW-M31 pair for the Gaia DR4 proper motion of M31.

Runs the four-body ensemble of mw_m31_mc.py (10^4 draws, seed 20261103, 10 Gyr) for:
    EDR3_S25       published EDR3 motion of Salomon et al. (2021) with the inputs of Sawala et al. (2025)
    DR4local_S25   DR4 motion, local-quasar frame, inputs of Sawala et al. (2025)
    DR4local_W26   DR4 motion, local-quasar frame, M33 motion and M31 concentration of Wu et al. (2026)
    DR4crf4_S25    DR4 motion, Gaia-CRF4 frame, inputs of Sawala et al. (2025)
    DR4crf4_W26    DR4 motion, Gaia-CRF4 frame, M33 motion and M31 concentration of Wu et al. (2026)
    GC26full_S25   full-sample DR4 motion of Gaia Collaboration (2026), inputs of Sawala et al. (2025);
                   its asymmetric errors (statistical and systematic in quadrature) are replaced by
                   the mean of the upper and lower values
The M31 motion is drawn with independent Gaussian component errors, rounded to 0.01 uas/yr.

Usage (from the package root):
    python -I -X utf8 scripts/run_orbits.py [--N 10000] [--only TAG] [--jobs 3]

Input : outputs/pm_dr4_local.json, outputs/pm_dr4_crf4.json and data/literature.json
Output: outputs/orbits/res_<tag>.json, run_<tag>.npz (full, about 37 MB each) and
        outputs/orbits/compact_<tag>.npz (per-draw r_min, first time below 20 kpc, initial V_t),
        outputs/fractions.json (summary table).
"""
import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("--N", type=int, default=10000)
ap.add_argument("--seed", type=int, default=20261103)
ap.add_argument("--only", default="")
ap.add_argument("--jobs", type=int, default=3)
ap.add_argument("--out", default="outputs")
a = ap.parse_args()
odir = os.path.join(a.out, "orbits")
os.makedirs(odir, exist_ok=True)

with open(os.path.join(a.out, "pm_dr4_local.json")) as fh:
    B = json.load(fh)["samples"]["Blue"]
with open(os.path.join(a.out, "pm_dr4_crf4.json")) as fh:
    Cf = json.load(fh)["Blue"]


def pm_block(b):
    return {"pmra": [round(b["corr_pmra"], 2), round(b["corr_pmra_err"], 2)],
            "pmdec": [round(b["corr_pmdec"], 2), round(b["corr_pmdec_err"], 2)]}


with open(os.path.join(HERE, "..", "data", "literature.json")) as fh:
    G26 = json.load(fh)["gaia26_full"]


def symmetric(stat, sys_):
    """Mean of the upper and lower total errors (statistical and systematic in quadrature)."""
    return round(0.5 * (np.hypot(stat[0], sys_[0]) + np.hypot(stat[1], sys_[1])), 2)


GC = {"pmra": [G26["pmra"], symmetric(G26["pmra_stat"], G26["pmra_sys"])],
      "pmdec": [G26["pmdec"], symmetric(G26["pmdec_stat"], G26["pmdec_sys"])]}
W26 = {"m33_pm": {"pmra": [30.6, 5.7], "pmdec": [19.0, 5.7]}, "c_M31": [15.0, 2.5]}
RUNS = {
    "EDR3_S25": {},
    "DR4local_S25": {"m31_pm": pm_block(B)},
    "DR4local_W26": dict(W26, m31_pm=pm_block(B)),
    "DR4crf4_S25": {"m31_pm": pm_block(Cf)},
    "DR4crf4_W26": dict(W26, m31_pm=pm_block(Cf)),
    "GC26full_S25": {"m31_pm": GC},
}
if a.only:
    RUNS = {k: v for k, v in RUNS.items() if k == a.only}


def one(tag):
    res = os.path.join(odir, f"res_{tag}.json")
    if not os.path.exists(res):
        with open(os.path.join(odir, f"log_{tag}.txt"), "w") as log:
            subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(HERE, "mw_m31_mc.py"), "--N", str(a.N),
                            "--seed", str(a.seed), "--override", json.dumps(RUNS[tag]), "--tag", tag,
                            "--outdir", odir], check=True, stdout=log)
    z = np.load(os.path.join(odir, f"run_{tag}.npz"))
    np.savez_compressed(os.path.join(odir, f"compact_{tag}.npz"), rmin=z["rmin"].astype(np.float32),
                        tmerge_20=z["tmerge_20"].astype(np.float32), IC_vt=z["IC_vt"].astype(np.float32))
    with open(res) as fh:
        r = json.load(fh)
    return tag, dict(m31_pm=r["cfg"]["m31_pm"], m33_pm=r["cfg"]["m33_pm"], c_M31=r["cfg"]["c_M31"],
                     N=r["N"], seed=r["seed"],
                     f20=100 * r["P_merge_R20_10Gyr"], f20_err=100 * r["P_merge_R20_10Gyr_mcerr"],
                     f10=100 * r["P_merge_R10_10Gyr"], f50=100 * r["P_merge_R50_10Gyr"],
                     t20_q16_50_84=r["tmerge_R20_q16_50_84"], IC_vt_q16_50_84=r["IC_vt_q16_50_84"])


with ThreadPoolExecutor(max_workers=a.jobs) as ex:
    table = dict(ex.map(one, list(RUNS)))
dst = os.path.join(a.out, "fractions.json")
if a.only and os.path.exists(dst):
    with open(dst) as fh:
        old = json.load(fh)
    old.update(table); table = old
with open(dst, "w") as fh:
    json.dump(table, fh, indent=1)
for k, v in table.items():
    print(f"{k:14s} f20 = {v['f20']:.2f} +- {v['f20_err']:.2f} per cent   t20 = {v['t20_q16_50_84']}   Vt0 = {v['IC_vt_q16_50_84']}")
