"""Recompute the headline numbers of the Letter from the tables shipped in data/ and compare
them with expected/headline.json.

What is recomputed here (about ten seconds, no download):
    1. the maximum-likelihood motion of the blue and red supergiants in the Gaia frame,
       from data/dr4_blue_sample.csv and data/dr4_red_sample.csv;
    2. the local quasar zero point, from data/dr4_liao_quasars.csv;
    3. the Gaia-CRF4 zero point and its covariance, from data/crf4_aperture_means.json;
    4. the corrected motions, their errors (stellar and zero-point terms in quadrature)
       and the transverse speeds in both frames;
    5. the close-passage fractions, from the per-draw minimum distances in expected/orbits/.
The mean bias of the mock catalogues (below 0.06 uas/yr) is read from expected/pm_dr4.json;
give --mocks 1000 to redo the mocks (about two minutes).

With --outputs DIR the JSON files of a full rerun (see README.md) are also compared with the
copies in expected/.

Usage (from the package root):
    python -I -X utf8 verify.py [--mocks N] [--outputs outputs]
Exit code 0 when every check passes, 1 otherwise.
"""
import argparse
import csv
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import m31pm as m  # noqa: E402
from qso_zero_point_crf4 import corrected_motion, zero_point_from_means  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--mocks", type=int, default=0)
ap.add_argument("--outputs", default="")
a = ap.parse_args()

with open(os.path.join(ROOT, "expected", "headline.json")) as fh:
    H = json.load(fh)
TOL = H["tolerance"]
results = []


def check(name, got, want, tol):
    got, want = np.atleast_1d(np.asarray(got, float)), np.atleast_1d(np.asarray(want, float))
    ok = bool(got.shape == want.shape and np.all(np.abs(got - want) <= tol))
    results.append(ok)
    fmt = lambda v: "[" + ", ".join(f"{x:.3f}" for x in v) + "]"
    print(f"{'PASS' if ok else 'FAIL'}  {name:44s} got {fmt(got)}  expected {fmt(want)}  (tol {tol})")


def read_sample(name):
    with open(os.path.join(ROOT, "data", name), newline="") as fh:
        rows = list(csv.DictReader(fh))
    col = lambda k: np.array([float(r[k]) for r in rows])
    field = np.array([r["field"] for r in rows])
    return dict(ra=col("ra"), dec=col("dec"), pmra=col("pmra") * 1000, pmdec=col("pmdec") * 1000,
                s1=col("pmra_error") * 1000, s2=col("pmdec_error") * 1000, rho=col("pmra_pmdec_corr"),
                inner=field == "in")


def fit_sample(name):
    s = read_sample(name)
    i, o = s["inner"], ~s["inner"]
    ctm = m.contaminants(s["pmra"][o], s["pmdec"][o], int(i.sum()))
    xi, eta = m.tangent_plane(s["ra"][i], s["dec"][i])
    th, err, cov = m.fit(xi, eta, s["pmra"][i], s["pmdec"][i], s["s1"][i], s["s2"][i], s["rho"][i], ctm)
    return dict(N=int(i.sum()), pmra=th[0], pmra_err=err[0], pmdec=th[1], pmdec_err=err[1],
                rho=cov[0, 1] / (err[0] * err[1]), ctm=ctm, xi=xi, eta=eta, s1=s["s1"][i], s2=s["s2"][i],
                rho_i=s["rho"][i])


# 1. stellar fits
blue, red = fit_sample("dr4_blue_sample.csv"), fit_sample("dr4_red_sample.csv")
check("blue supergiants, N", blue["N"], H["blue_N"], 0)
check("blue supergiants, raw motion and errors", [blue[k] for k in ("pmra", "pmra_err", "pmdec", "pmdec_err")],
      H["blue_raw"], TOL["pm"])
check("red supergiants, N", red["N"], H["red_N"], 0)
check("red supergiants, raw motion and errors", [red[k] for k in ("pmra", "pmra_err", "pmdec", "pmdec_err")],
      H["red_raw"], TOL["pm"])
d = np.array([red["pmra"] - blue["pmra"], red["pmdec"] - blue["pmdec"]])
e = np.hypot([red["pmra_err"], red["pmdec_err"]], [blue["pmra_err"], blue["pmdec_err"]])
check("red minus blue (Gaia frame)", [d[0], e[0], d[1], e[1]], H["red_minus_blue_dr4"], TOL["pm"])

# mock bias
if a.mocks:
    rng = np.random.default_rng(20261202)
    mx, my = m.model_disk(blue["xi"], blue["eta"])
    ctB, s1, s2 = blue["ctm"], blue["s1"], blue["s2"]
    diffs = []
    for _ in range(a.mocks):
        com = rng.normal(0, 150, 2)
        aa = mx + com[0] + rng.normal(0, s1)
        dd = my + com[1] + rng.normal(0, s2)
        nc = rng.random(len(s1)) < ctB[0]
        aa[nc] = rng.normal(ctB[1][0], np.hypot(ctB[2][0], s1[nc]))
        dd[nc] = rng.normal(ctB[1][1], np.hypot(ctB[2][1], s2[nc]))
        th, _, _ = m.fit(blue["xi"], blue["eta"], aa, dd, s1, s2, blue["rho_i"], ctB)
        diffs.append(th - com)
    diffs = np.array(diffs)
    bias = diffs.mean(0)
    check(f"mock bias, mean of {a.mocks}", bias, H["mock_bias_mean"], 0.3 if a.mocks < 1000 else TOL["pm"])
    check(f"mock scatter (second estimate of the stellar error)", diffs.std(0), H["mock_scatter"],
          0.3 if a.mocks < 1000 else TOL["pm"])
    if a.mocks < 1000:
        bias = np.array(H["mock_bias_mean"])
else:
    bias = np.array(H["mock_bias_mean"])

# 2. local quasar zero point
with open(os.path.join(ROOT, "data", "dr4_liao_quasars.csv"), newline="") as fh:
    Q = list(csv.DictReader(fh))
qc = lambda k: np.array([float(r[k]) for r in Q]) * 1000
zl = m.weighted_zero_point(qc("pmra"), qc("pmra_error"), qc("pmdec"), qc("pmdec_error"))
check("local quasars, matched and kept", [len(Q), zl["n_good"]], H["zp_local_n"], 0)
check("local zero point", zl["wmean"], H["zp_local"], TOL["pm"])
check("local zero-point error", zl["wsem"], H["zp_local_err"], TOL["pm"])

# 3. Gaia-CRF4 zero point
with open(os.path.join(ROOT, "data", "crf4_aperture_means.json")) as fh:
    A = json.load(fh)
zc, cov_r, cov_j = zero_point_from_means(A["means"], A["leave_one_sector_out"])
cov_z = cov_r + cov_j
check("Gaia-CRF4 zero point", zc, H["zp_crf4"], TOL["pm"])
check("Gaia-CRF4 zero-point error", np.sqrt(np.diag(cov_z)), H["zp_crf4_err"], TOL["pm"])

# 4. corrected motions, errors and transverse speeds
zra, zde = round(zl["wmean"][0], 3), round(zl["wmean"][1], 3)
zrae, zdee = round(zl["wsem"][0], 3), round(zl["wsem"][1], 3)
ca, cd = blue["pmra"] - zra - bias[0], blue["pmdec"] - zde - bias[1]
ea, ed = np.hypot(blue["pmra_err"], zrae), np.hypot(blue["pmdec_err"], zdee)
check("M31 motion, local-quasar frame", [ca, ea, cd, ed], H["pm_local"], TOL["pm"])
vt = m.transverse_velocity((ca, cd), (ea, ed), np.random.default_rng(20261202))
check("V_t, local frame (mean vector, scatter)", [vt["V_trans"], vt["V_trans_err"]],
      [H["vt_local"]["mean_vector"], H["vt_local"]["sd"]], 0.5)
check("V_t, local frame (16th, 50th, 84th percentiles)", vt["V_trans_q16_50_84"], H["vt_local"]["q16_50_84"], 0.5)
res = corrected_motion(dict(pmra=blue["pmra"], pmdec=blue["pmdec"], pmra_err=blue["pmra_err"],
                            pmdec_err=blue["pmdec_err"], rho=blue["rho"]), bias, zc, cov_z)
check("M31 motion, Gaia-CRF4 frame", [res[k] for k in ("corr_pmra", "corr_pmra_err", "corr_pmdec", "corr_pmdec_err")],
      H["pm_crf4"], TOL["pm"])
check("V_t, Gaia-CRF4 frame (mean vector, scatter)", [res["V_trans"], res["V_trans_err"]],
      [H["vt_crf4"]["mean_vector"], H["vt_crf4"]["sd"]], 0.5)
check("V_t, Gaia-CRF4 frame (percentiles)", res["V_trans_q16_50_84"], H["vt_crf4"]["q16_50_84"], 0.5)

# 5. close-passage fractions from the stored per-draw minimum distances
for tag, (f20, f20_err) in H["fractions"].items():
    fn = os.path.join(ROOT, "expected", "orbits", f"compact_{tag}.npz")
    r = np.load(fn)["rmin"]
    f = 100 * np.mean(r < 20.0)
    err = 100 * np.sqrt(max(f / 100 * (1 - f / 100), 0) / len(r))
    check(f"close-passage fraction, {tag}", [f, err], [f20, f20_err], TOL["fraction"])

# optional: a full rerun against the frozen copies
if a.outputs:
    def walk(x, y, path, tol=1e-6):
        if isinstance(x, dict):
            return all(walk(x[k], y.get(k), f"{path}/{k}", tol) for k in x if k not in ("runtime_s", "versions"))
        if isinstance(x, list):
            return isinstance(y, list) and len(x) == len(y) and all(walk(p, q, path, tol) for p, q in zip(x, y))
        if isinstance(x, float) and isinstance(y, (int, float)):
            return abs(x - y) <= tol * max(1.0, abs(x))
        return x == y
    for name in sorted(os.listdir(os.path.join(ROOT, "expected"))):
        if not name.endswith(".json") or name == "headline.json":
            continue
        fn = os.path.join(a.outputs, name)
        if not os.path.exists(fn):
            print(f"SKIP  {name} (not in {a.outputs})"); continue
        with open(fn) as f1, open(os.path.join(ROOT, "expected", name)) as f2:
            ok = walk(json.load(f2), json.load(f1), name)
        results.append(ok)
        print(f"{'PASS' if ok else 'FAIL'}  full rerun: {name}")

n_ok = sum(results)
print(f"\n{n_ok} of {len(results)} checks passed")
sys.exit(0 if n_ok == len(results) else 1)
