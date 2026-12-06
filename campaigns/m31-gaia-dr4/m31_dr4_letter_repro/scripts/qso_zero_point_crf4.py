"""Gaia-CRF4 zero point around M31 and the M31 motion in that frame.

Gaia-CRF4 members within 20 degrees of M31 with finite proper motions are averaged in
cumulative circles of integer radius from 4 to 20 degrees (each with at least 1000 sources),
with no cut on the proper-motion value. The zero point is the mean of the circle means.
Its covariance is the covariance of the circle means plus a delete-one jackknife over twelve
equal azimuthal sectors. The corrected M31 motion adds the stellar covariance of the Blue fit
(Hessian, with its correlation) to the zero-point covariance; the scatter of the mock
catalogues is not added (see correct_pm.py).

Usage (from the package root):
    python -I -X utf8 scripts/qso_zero_point_crf4.py --raw data_raw --pm outputs/pm_dr4.json \
        --local outputs/pm_dr4_local.json [--export data]

Input : <raw>/gaia_crf4_20deg.csv (query in queries/gaia_dr4.adql), the raw Blue fit and the
        local-route result (only for the zero-point difference).
Output: outputs/pm_dr4_crf4.json; with --export, data/crf4_aperture_means.json (circle means
        and leave-one-sector-out means, enough to rebuild the zero point and its covariance).
"""
import argparse
import csv
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m31pm as m  # noqa: E402


def zero_point_from_means(means, loo_means):
    """Zero point and covariance from circle means (n_radii, 2) and leave-one-sector-out
    means (n_radii, 12, 2)."""
    means = np.asarray(means); loo = np.asarray(loo_means).mean(axis=0)
    zp = means.mean(axis=0)
    cov_radius = np.cov(means.T)
    cov_jk = (11 / 12) * (loo - loo.mean(axis=0)).T @ (loo - loo.mean(axis=0))
    return zp, cov_radius, cov_jk


def corrected_motion(blue, bias_mean, zp, cov_z, n=20000, seed=20261202):
    """Heliocentric and Galactocentric motion of the Blue sample in the frame defined by zp."""
    sig = np.array([blue["pmra_err"], blue["pmdec_err"]])
    cov_star = np.outer(sig, sig) * np.array([[1, blue["rho"]], [blue["rho"], 1]])
    helio = np.array([blue["pmra"], blue["pmdec"]]) - zp - np.asarray(bias_mean)
    cov_helio = cov_star + cov_z
    gal = helio - m.SUN
    cov_gal = cov_helio + np.diag([m.SUN_ERR[0]**2, m.SUN_ERR[1]**2])
    mcs = np.random.default_rng(seed).multivariate_normal(gal, cov_gal, size=n)
    speed = m.K * np.linalg.norm(mcs, axis=1)
    return dict(corr_pmra=float(helio[0]), corr_pmdec=float(helio[1]),
                corr_pmra_err=float(np.sqrt(cov_helio[0, 0])), corr_pmdec_err=float(np.sqrt(cov_helio[1, 1])),
                corr_cov=cov_helio.tolist(), gal_pmra=float(gal[0]), gal_pmdec=float(gal[1]),
                V_trans=float(m.K * np.linalg.norm(gal)), V_trans_err=float(speed.std()),
                V_trans_q16_50_84=[float(q) for q in np.percentile(speed, [16, 50, 84])])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data_raw")
    ap.add_argument("--pm", default="outputs/pm_dr4.json")
    ap.add_argument("--local", default="outputs/pm_dr4_local.json")
    ap.add_argument("--out", default="outputs")
    ap.add_argument("--export", default="")
    a = ap.parse_args()

    def boolean(s):
        s = s.strip().lower()
        assert s in ("t", "f", "true", "false", "1", "0"), repr(s)
        return s in ("t", "true", "1")

    rows = 0; seen = set(); raw = []
    with open(os.path.join(a.raw, "gaia_crf4_20deg.csv"), encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            rows += 1; uid = int(row["source_id"]); assert uid not in seen; seen.add(uid)
            if boolean(row["in_crf4"]):
                raw.append([float(row[k]) if row[k].strip() else np.nan for k in ("ra", "dec", "pmra", "pmdec")])
    raw = np.array(raw); n_members = len(raw)
    data = raw[np.isfinite(raw).all(axis=1)]
    ra, dec = np.deg2rad(data[:, :2]).T
    dra = ra - m.RA0
    angle = np.rad2deg(2 * np.arcsin(np.sqrt(np.sin((dec - m.DE0) / 2)**2
                                             + np.cos(dec) * np.cos(m.DE0) * np.sin(dra / 2)**2)))
    # second construction of the angular distance, as a check of the geometry
    unit = np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], axis=1)
    u0 = np.array([np.cos(m.DE0) * np.cos(m.RA0), np.cos(m.DE0) * np.sin(m.RA0), np.sin(m.DE0)])
    angle_alt = np.rad2deg(np.arctan2(np.linalg.norm(np.cross(unit, u0), axis=1), unit @ u0))
    assert np.max(np.abs(angle - angle_alt)) < 1e-9 and max(angle) < 20.00000001
    bearing = np.arctan2(np.sin(dra) * np.cos(dec),
                         np.cos(m.DE0) * np.sin(dec) - np.sin(m.DE0) * np.cos(dec) * np.cos(dra))
    sector = (np.floor((bearing % (2 * np.pi)) * 12 / (2 * np.pi)).astype(int)) % 12
    pm = data[:, 2:] * 1e3

    profile = []; means = []; loo = []
    for radius in range(4, 21):
        use = angle <= radius
        n = int(use.sum()); v = pm[use]
        record = {"radius": radius, "N": n}
        if n >= 1000:
            mean = v.mean(axis=0); means.append(mean)
            record.update(mean=mean.tolist(), median=np.median(v, axis=0).tolist())
            loo.append([pm[use & (sector != j)].mean(axis=0) for j in range(12)])
        profile.append(record)
    zp, cov_radius, cov_jk = zero_point_from_means(means, loo)
    cov_z = cov_radius + cov_jk

    with open(a.pm) as fh:
        fit = json.load(fh)
    res = corrected_motion(fit["samples"]["Blue"], fit["bias"]["mean"], zp, cov_z)
    out = dict(rows=rows, n_members=n_members, n_eligible=len(data), profile=profile,
               zp=zp.tolist(), zp_radius_sd=np.sqrt(np.diag(cov_radius)).tolist(),
               zp_jk_sd=np.sqrt(np.diag(cov_jk)).tolist(), zp_cov=cov_z.tolist(),
               zp_err=np.sqrt(np.diag(cov_z)).tolist(), Blue=res)
    if os.path.exists(a.local):
        with open(a.local) as fh:
            out["zp_minus_local"] = (zp - np.asarray(json.load(fh)["qso"]["off"])).tolist()
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "pm_dr4_crf4.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "profile"}, indent=1))
    if a.export:
        os.makedirs(a.export, exist_ok=True)
        with open(os.path.join(a.export, "crf4_aperture_means.json"), "w") as fh:
            json.dump(dict(description="Gaia-CRF4 members around M31: mean proper motion (uas/yr) in cumulative "
                                       "circles of the listed radii (deg) and the same means with each of twelve "
                                       "azimuthal sectors removed",
                           n_members=n_members, radii=[p["radius"] for p in profile if "mean" in p],
                           N=[p["N"] for p in profile if "mean" in p],
                           means=np.asarray(means).tolist(), leave_one_sector_out=np.asarray(loo).tolist()),
                      fh, indent=1)
