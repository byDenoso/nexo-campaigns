"""Local quasar zero point: Liao et al. (2019) quasars inside the 2-degree cone around M31.

The quasar list is matched to the Gaia cone by mutual nearest neighbour within 1.5 arcsec.
The zero point is the inverse-variance weighted mean proper motion, after rejecting sources
with |mu|/sigma >= 5 in either component (misclassified stars).

Usage (from the package root):
    python -I -X utf8 scripts/qso_zero_point_local.py --raw data_raw [--export data]

Input : <raw>/liao19_r20.csv, <raw>/dr4_cone.fits and (optional) <raw>/edr3_cone.fits
Output: outputs/zp_local.json; with --export, the matched DR4 quasars as data/dr4_liao_quasars.csv
"""
import argparse
import json
import os
import sys

import numpy as np
import astropy.units as u
from astropy.coordinates import SkyCoord
from astropy.table import Table

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m31pm as m  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--raw", default="data_raw")
ap.add_argument("--out", default="outputs")
ap.add_argument("--export", default="")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)

liao = Table.read(os.path.join(a.raw, "liao19_r20.csv"), format="ascii.csv")
cl = SkyCoord(np.asarray(liao["RAJ2000"], float) * u.deg, np.asarray(liao["DEJ2000"], float) * u.deg)
out = {}
for rel in ("edr3", "dr4"):
    path = os.path.join(a.raw, f"{rel}_cone.fits")
    if not os.path.exists(path):
        continue
    t = Table.read(path)
    cg = SkyCoord(np.asarray(t["ra"], float) * u.deg, np.asarray(t["dec"], float) * u.deg)
    i, d2, _ = cg.match_to_catalog_sky(cl)
    j, _, _ = cl.match_to_catalog_sky(cg)
    ok = (d2.arcsec <= 1.5) & (j[i] == np.arange(len(t)))
    q = t[ok]
    pa, pd = np.asarray(q["pmra"], float) * 1000, np.asarray(q["pmdec"], float) * 1000
    ea, ed = np.asarray(q["pmra_error"], float) * 1000, np.asarray(q["pmdec_error"], float) * 1000
    res = m.weighted_zero_point(pa, ea, pd, ed)
    res["n_match"] = int(ok.sum())
    out[rel] = res
    if a.export and rel == "dr4":
        os.makedirs(a.export, exist_ok=True)
        tab = Table(dict(source_id=np.asarray(q["source_id"]), liao_name=np.asarray(liao["Name"])[i[ok]],
                         ra=np.asarray(q["ra"], float), dec=np.asarray(q["dec"], float),
                         pmra=np.asarray(q["pmra"], float), pmra_error=np.asarray(q["pmra_error"], float),
                         pmdec=np.asarray(q["pmdec"], float), pmdec_error=np.asarray(q["pmdec_error"], float),
                         phot_g_mean_mag=np.asarray(q["phot_g_mean_mag"], float)))
        tab.write(os.path.join(a.export, "dr4_liao_quasars.csv"), format="ascii.csv", overwrite=True)
print(json.dumps(out, indent=1))
with open(os.path.join(a.out, "zp_local.json"), "w") as fh:
    json.dump(out, fh, indent=1)
