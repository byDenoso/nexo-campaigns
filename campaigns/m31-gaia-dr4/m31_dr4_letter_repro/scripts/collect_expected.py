"""Freeze a full run as the reference: copy the small outputs into expected/ and write
expected/headline.json with the numbers quoted in the Letter.

Usage (from the package root, after the full pipeline of README.md):
    python -I -X utf8 scripts/collect_expected.py
"""
import glob
import json
import os
import shutil

OUT, EXP = "outputs", "expected"
os.makedirs(os.path.join(EXP, "orbits"), exist_ok=True)
for f in glob.glob(os.path.join(OUT, "*.json")):
    shutil.copy2(f, EXP)
for pat in ("compact_*.npz", "res_*.json"):
    for f in glob.glob(os.path.join(OUT, "orbits", pat)):
        shutil.copy2(f, os.path.join(EXP, "orbits"))


def load(name):
    with open(os.path.join(OUT, name)) as fh:
        return json.load(fh)


raw, loc, crf, edr = load("pm_dr4.json"), load("pm_dr4_local.json"), load("pm_dr4_crf4.json"), load("pm_edr3.json")
zp, fr, der = load("zp_local.json")["dr4"], load("fractions.json"), load("derived.json")
B, C, R = loc["samples"]["Blue"], crf["Blue"], raw["samples"]["Red"]
head = {
    "units": "proper motions in uas/yr, speeds in km/s, fractions in per cent",
    "blue_raw": [raw["samples"]["Blue"][k] for k in ("pmra", "pmra_err", "pmdec", "pmdec_err")],
    "blue_N": raw["samples"]["Blue"]["N"],
    "red_raw": [R[k] for k in ("pmra", "pmra_err", "pmdec", "pmdec_err")],
    "red_N": R["N"],
    "red_minus_blue_dr4": [der["red_minus_blue"]["dr4"][k] for k in ("d_pmra", "d_pmra_err", "d_pmdec", "d_pmdec_err")],
    "red_minus_blue_edr3": [der["red_minus_blue"]["edr3"][k] for k in ("d_pmra", "d_pmra_err", "d_pmdec", "d_pmdec_err")],
    "edr3_blue_raw": [edr["samples"]["Blue"][k] for k in ("pmra", "pmra_err", "pmdec", "pmdec_err")],
    "edr3_blue_N": edr["samples"]["Blue"]["N"],
    "mock_bias_mean": raw["bias"]["mean"], "mock_scatter": raw["bias"]["sd"],
    "zp_local": zp["wmean"], "zp_local_err": zp["wsem"], "zp_local_n": [zp["n_match"], zp["n_good"]],
    "zp_crf4": crf["zp"], "zp_crf4_err": crf["zp_err"], "zp_crf4_cov_offdiag": crf["zp_cov"][0][1],
    "pm_local": [B[k] for k in ("corr_pmra", "corr_pmra_err", "corr_pmdec", "corr_pmdec_err")],
    "pm_crf4": [C[k] for k in ("corr_pmra", "corr_pmra_err", "corr_pmdec", "corr_pmdec_err")],
    "vt_local": dict(mean_vector=B["V_trans"], sd=B["V_trans_err"], q16_50_84=B["V_trans_q16_50_84"]),
    "vt_crf4": dict(mean_vector=C["V_trans"], sd=C["V_trans_err"], q16_50_84=C["V_trans_q16_50_84"]),
    "fractions": {k: [v["f20"], v["f20_err"]] for k, v in fr.items()},
    "tolerance": dict(pm=0.02, vt=0.05, fraction=0.005),
}
with open(os.path.join(EXP, "headline.json"), "w") as fh:
    json.dump(head, fh, indent=1)
print(json.dumps(head, indent=1))
