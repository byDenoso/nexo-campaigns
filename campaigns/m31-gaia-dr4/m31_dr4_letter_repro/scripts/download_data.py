"""Retrieve the public input catalogues into data_raw/ (not bundled with the package).

    dr4    Gaia DR4 sources with proper motions within 2 deg of M31 (198 925 rows expected),
           from a TAP service hosting gaiadr4.gaia_source, in 0.25-deg declination tiles
    edr3   the same cone in Gaia EDR3 (163 634 rows expected), from the GAVO table gaia.edr3lite
    liao   the known-quasar compilation of Liao et al. (2019) within 20 deg of M31 (64 181 rows
           expected), VizieR table J/other/RAA/19.29/kqcg
    crf4   Gaia-CRF4 sources within 20 deg of M31 (134 305 rows expected, 89 279 with in_crf4),
           query block "crf4_20deg" of queries/gaia_dr4.adql

Tiles already on disk are skipped, so an interrupted run can be resumed. After the downloads the
tiles are merged into data_raw/dr4_cone.fits and data_raw/edr3_cone.fits.

Usage (from the package root):
    python -I -X utf8 scripts/download_data.py dr4 edr3 liao crf4 [--tap-dr4 URL] [--tap-crf4 URL]

The service addresses below are the public ones that answered when the measurement was made;
any TAP service with the same tables can be given instead. The EDR3 "lite" table has no
pmra_pmdec_corr and no image-parameter columns: the EDR3 control runs with zero correlation
and without the image-parameter cuts, and measure_pm.py reports the missing columns.
"""
import argparse
import glob
import os
import time

import numpy as np
import requests
from astropy.table import Table, unique, vstack

RA0, DE0 = 10.6847, 41.2690
TAP_DR4 = "https://gaia.ari.uni-heidelberg.de/tap/sync"
TAP_EDR3 = "https://dc.zah.uni-heidelberg.de/tap/sync"
TAP_CRF4 = "https://gaia.aip.de/tap/sync"
VIZIER = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"

COLS_DR4 = ("source_id,ra,dec,parallax,parallax_error,pmra,pmra_error,pmdec,pmdec_error,pmra_pmdec_corr,ruwe,"
            "ipd_gof_harmonic_amplitude,ipd_frac_multi_peak,phot_g_mean_mag,phot_g_mean_flux,phot_bp_mean_flux,"
            "phot_rp_mean_flux,bp_rp,astrometric_params,unreliable_astrometry,blended")
COLS_EDR3 = ("source_id,ra,dec,parallax,parallax_error,pmra,pmra_error,pmdec,pmdec_error,ruwe,phot_g_mean_mag,"
             "phot_bp_mean_mag,phot_rp_mean_mag,phot_bp_rp_excess_factor,astrometric_params_solved")
CRF4_QUERY = ("SELECT g.source_id,g.ra,g.dec,g.pmra,g.pmra_error,g.pmdec,g.pmdec_error,g.pmra_pmdec_corr,"
              "g.phot_g_mean_mag,c.in_crf4,c.in_crf3,c.source_category,c.source_id_dr3,"
              "c.in_dr3_astrometric_selection,c.found_in_catalogue FROM gaiadr4.gaia_source AS g "
              "JOIN gaiadr4.gaia_crf4 AS c ON g.source_id=c.source_id WHERE 1=CONTAINS(POINT('ICRS',g.ra,g.dec),"
              f"CIRCLE('ICRS',{RA0},{DE0},20.0)) AND g.pmra IS NOT NULL")


def tap(url, query, path, maxrec=2000000, tries=6):
    """Synchronous TAP query saved as CSV. Returns the number of rows, or None on failure."""
    for k in range(tries):
        try:
            r = requests.post(url, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
                                         "MAXREC": str(maxrec), "QUERY": query}, timeout=900)
            if r.status_code == 200 and r.text.startswith("source_id"):
                with open(path + ".part", "w", encoding="utf8") as fh:
                    fh.write(r.text)
                os.replace(path + ".part", path)
                return r.text.count("\n") - 1
            print(f"  HTTP {r.status_code}, attempt {k}: {r.text[:120]!r}", flush=True)
        except requests.RequestException as e:
            print(f"  attempt {k}: {type(e).__name__} {str(e)[:120]}", flush=True)
        time.sleep(30 * (k + 1))
    return None


def cone_tiles(url, table, cols, prefix, tiles, radius=2.0, step=0.25):
    for d0 in np.arange(DE0 - radius, DE0 + radius, step):
        d1 = d0 + step
        path = os.path.join(tiles, f"{prefix}_dec{d0:+.3f}.csv")
        if os.path.exists(path):
            continue
        q = (f"SELECT {cols} FROM {table} WHERE 1=CONTAINS(POINT('ICRS',ra,dec),"
             f"CIRCLE('ICRS',{RA0},{DE0},{radius})) AND dec>={d0:.4f} AND dec<{d1:.4f} AND pmra IS NOT NULL")
        n = tap(url, q, path)
        print(f"{prefix} dec[{d0:.2f},{d1:.2f}) -> {n} rows", flush=True)
        if n is None:
            raise SystemExit(f"{prefix}: tile failed; run again to resume")


def merge(pattern, out):
    files = sorted(glob.glob(pattern))
    t = vstack([Table.read(f, format="ascii.csv", fill_values=[("", "nan")]) for f in files])
    t = unique(t, keys="source_id")
    pm = np.asarray(t["pmra"].filled(np.nan) if hasattr(t["pmra"], "filled") else t["pmra"], float)
    t = t[np.isfinite(pm)]
    for c in t.colnames:
        if hasattr(t[c], "filled"):
            t[c] = t[c].filled(np.nan) if t[c].dtype.kind == "f" else t[c].filled(0)
    t.write(out, overwrite=True)
    print(f"{out}: {len(t)} rows from {len(files)} tiles")


def liao(path, radius=20.0):
    p = {"-source": "J/other/RAA/19.29/kqcg", "-out": "Name RAJ2000 DEJ2000 z Ref", "-out.max": "unlimited",
         "-c": f"{RA0} +{DE0}", "-c.rd": f"{radius}"}
    r = requests.get(VIZIER, params=p, timeout=900)
    r.raise_for_status()
    lines = [ln for ln in r.text.splitlines() if ln and not ln.startswith("#")]
    rows = [ln.split("\t") for ln in lines[3:]]  # names, units and dashes come first
    with open(path, "w", encoding="utf8") as fh:
        fh.write(",".join(lines[0].split("\t")) + "\n")
        fh.write("\n".join(",".join(c.strip() for c in row) for row in rows) + "\n")
    print(f"{path}: {len(rows)} rows")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", nargs="+", choices=["dr4", "edr3", "liao", "crf4"])
    ap.add_argument("--raw", default="data_raw")
    ap.add_argument("--tap-dr4", default=TAP_DR4)
    ap.add_argument("--tap-edr3", default=TAP_EDR3)
    ap.add_argument("--tap-crf4", default=TAP_CRF4)
    a = ap.parse_args()
    tiles = os.path.join(a.raw, "tiles")
    os.makedirs(tiles, exist_ok=True)
    if "dr4" in a.what:
        cone_tiles(a.tap_dr4, "gaiadr4.gaia_source", COLS_DR4, "dr4", tiles)
        merge(os.path.join(tiles, "dr4_dec*.csv"), os.path.join(a.raw, "dr4_cone.fits"))
    if "edr3" in a.what:
        cone_tiles(a.tap_edr3, "gaia.edr3lite", COLS_EDR3, "edr3", tiles)
        merge(os.path.join(tiles, "edr3_dec*.csv"), os.path.join(a.raw, "edr3_cone.fits"))
    if "liao" in a.what:
        liao(os.path.join(a.raw, "liao19_r20.csv"))
    if "crf4" in a.what:
        n = tap(a.tap_crf4, CRF4_QUERY, os.path.join(a.raw, "gaia_crf4_20deg.csv"))
        print(f"gaia_crf4_20deg.csv: {n} rows")
