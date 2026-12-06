"""Derived quantities quoted in the Letter, computed from the outputs of the other scripts.

    error budget      stellar and zero-point terms of the corrected motion in each frame
    red minus blue    difference between the red and blue supergiant motions in the Gaia frame
                      (a common zero point cancels), for EDR3 and DR4
    EDR3 control      raw EDR3 fit against the published fit of Salomon et al. (2021)
    frames            shift between the Gaia-CRF4 and the local-quasar zero points
    literature        differences to published motions and the transverse speed that each
                      published vector gives with the same solar reflex and distance
    selection         largest shifts of the raw motion and range of the speed when the
                      flux-excess and image-parameter cuts are released

Usage (from the package root):
    python -I -X utf8 scripts/derived.py
Output: outputs/derived.json
"""
import argparse
import json
import os
import sys

import numpy as np
from scipy.stats import chi2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m31pm as m  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--out", default="outputs")
ap.add_argument("--data", default="data")
a = ap.parse_args()


def load(name):
    with open(os.path.join(a.out, name)) as fh:
        return json.load(fh)


raw = load("pm_dr4.json"); loc = load("pm_dr4_local.json"); crf = load("pm_dr4_crf4.json"); edr = load("pm_edr3.json")
with open(os.path.join(a.data, "literature.json")) as fh:
    lit = json.load(fh)
B = loc["samples"]["Blue"]; C = crf["Blue"]
out = {}

# ---- error budget (per component, uas/yr) ----
star = np.array([B["pmra_err"], B["pmdec_err"]])
zl = np.array(loc["qso"]["off_err"]); zc = np.array(crf["zp_err"])
mock = np.array(raw["bias"]["sd"])
out["error_budget"] = dict(
    stars=star.tolist(), mock_scatter=mock.tolist(), mock_bias_mean=raw["bias"]["mean"],
    zp_local=zl.tolist(), total_local=np.hypot(star, zl).tolist(),
    zp_share_local=(zl**2 / (star**2 + zl**2)).tolist(),
    zp_crf4=zc.tolist(), zp_crf4_between_apertures=crf["zp_radius_sd"], zp_crf4_jackknife=crf["zp_jk_sd"],
    total_crf4=np.hypot(star, zc).tolist(), zp_share_crf4=(zc**2 / (star**2 + zc**2)).tolist(),
    legacy_total_local=np.sqrt(star**2 + zl**2 + mock**2).tolist(),
    legacy_total_crf4=np.sqrt(star**2 + zc**2 + mock**2).tolist())


# ---- red minus blue in the Gaia frame ----
def contrast(S):
    b, r = S["Blue"], S["Red"]
    d = np.array([r["pmra"] - b["pmra"], r["pmdec"] - b["pmdec"]])
    cov = np.zeros((2, 2))
    for s in (b, r):
        e = np.array([s["pmra_err"], s["pmdec_err"]])
        cov += np.outer(e, e) * np.array([[1, s["rho"]], [s["rho"], 1]])
    e = np.sqrt(np.diag(cov)); q2 = float(d @ np.linalg.solve(cov, d))
    return dict(N_blue=b["N"], N_red=r["N"], red_raw=[r["pmra"], r["pmra_err"], r["pmdec"], r["pmdec_err"]],
                d_pmra=float(d[0]), d_pmra_err=float(e[0]), d_pmdec=float(d[1]), d_pmdec_err=float(e[1]),
                nsig=[float(d[0] / e[0]), float(d[1] / e[1])], Q2=q2, p=float(chi2.sf(q2, 2)),
                stream_kms_pmdec=float(m.K * d[1]))


out["red_minus_blue"] = dict(dr4=contrast(raw["samples"]), edr3=contrast(edr["samples"]))

# ---- EDR3 control against the published raw fit ----
s21 = lit["salomon21_blue_raw"]; eb = edr["samples"]["Blue"]
out["edr3_control"] = dict(
    N=eb["N"], pm=[eb["pmra"], eb["pmra_err"], eb["pmdec"], eb["pmdec_err"]], N_published=s21["N"],
    diff=[eb["pmra"] - s21["pmra"], eb["pmdec"] - s21["pmdec"]],
    diff_in_published_sigma=[(eb["pmra"] - s21["pmra"]) / s21["pmra_err"], (eb["pmdec"] - s21["pmdec"]) / s21["pmdec_err"]],
    cut_counts=edr["cuts"])

# ---- the two frames ----
shift = np.array(crf["zp_minus_local"])
out["frames"] = dict(
    zp_local=loc["qso"]["off"], zp_local_err=loc["qso"]["off_err"], zp_crf4=crf["zp"], zp_crf4_err=crf["zp_err"],
    zp_crf4_corr=crf["zp_cov"][0][1] / (crf["zp_err"][0] * crf["zp_err"][1]),
    crf4_minus_local=shift.tolist(), shift_in_sigma=(shift / np.hypot(zl, zc)).tolist(),
    pm_shift=[C["corr_pmra"] - B["corr_pmra"], C["corr_pmdec"] - B["corr_pmdec"]],
    n_crf4=crf["n_members"], n_local=None)
zp = load("zp_local.json")["dr4"]
out["frames"]["n_local"] = [zp["n_match"], zp["n_good"]]


# ---- published motions ----
def speed(pmra, pmdec):
    g = np.array([pmra, pmdec]) - m.SUN
    return dict(gal=g.tolist(), V_t=float(m.K * np.linalg.norm(g)))


mine = {"local": (B["corr_pmra"], B["corr_pmra_err"], B["corr_pmdec"], B["corr_pmdec_err"]),
        "crf4": (C["corr_pmra"], C["corr_pmra_err"], C["corr_pmdec"], C["corr_pmdec_err"])}
comp = {}
for key, L in lit.items():
    if not isinstance(L, dict):
        continue
    rec = dict(ref=L["ref"])
    if key.endswith("_raw"):  # Gaia-frame motion, compared with the raw EDR3 control above
        continue
    rec.update(speed(L["pmra"], L["pmdec"]))
    for frame, (a1, e1, d1, e2) in mine.items():
        d = np.array([a1 - L["pmra"], d1 - L["pmdec"]])
        if "pmra_err" in L:
            el = np.array([L["pmra_err"], L["pmdec_err"]])
        else:
            # asymmetric published errors [upper, lower]: use the side that faces this measurement
            el = []
            for comp_name, dd in (("pmra", d[0]), ("pmdec", d[1])):
                side = 0 if dd > 0 else 1
                tot = L[comp_name + "_stat"][side]
                if comp_name + "_sys" in L:
                    tot = np.hypot(tot, L[comp_name + "_sys"][side])
                el.append(tot)
            el = np.array(el)
        tot = np.hypot(np.array([e1, e2]), el)
        rec[frame] = dict(diff=d.tolist(), published_err_used=el.tolist(), nsig=(d / tot).tolist())
    comp[key] = rec
out["literature"] = comp
out["this_work_speed_of_mean_vector"] = {k: speed(v[0], v[2]) for k, v in mine.items()}

# ---- selection variants ----
var = {}
for tag in ("no_excess", "no_ipd_gof", "no_excess_ipd_gof"):
    fn = os.path.join(a.out, f"pm_dr4_{tag}_local.json")
    if os.path.exists(fn):
        with open(fn) as fh:
            v = json.load(fh)
        vb = v["samples"]["Blue"]
        var[tag] = dict(N=vb["N"], raw=[vb["pmra"], vb["pmra_err"], vb["pmdec"], vb["pmdec_err"]],
                        raw_shift=[vb["pmra"] - B["pmra"], vb["pmdec"] - B["pmdec"]],
                        corr=[vb["corr_pmra"], vb["corr_pmra_err"], vb["corr_pmdec"], vb["corr_pmdec_err"]],
                        V_t=vb["V_trans"], V_t_err=vb["V_trans_err"], n_mocks=v["bias"]["n_mocks"])
if var:
    out["selection_variants"] = dict(
        variants=var, max_abs_raw_shift=[max(abs(v["raw_shift"][i]) for v in var.values()) for i in (0, 1)],
        V_t_range=[min(v["V_t"] for v in var.values()), max(v["V_t"] for v in var.values())])
for k in ("B_G", "B_pm", "Red", "R_pm"):
    s = loc["samples"][k]
    out.setdefault("other_samples_local", {})[k] = dict(
        N=s["N"], corr=[s["corr_pmra"], s["corr_pmra_err"], s["corr_pmdec"], s["corr_pmdec_err"]], V_t=s["V_trans"])

with open(os.path.join(a.out, "derived.json"), "w") as fh:
    json.dump(out, fh, indent=1)
print(json.dumps(out, indent=1))
