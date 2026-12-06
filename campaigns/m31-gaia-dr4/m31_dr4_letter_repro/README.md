# The proper motion of M31 from Gaia DR4 blue supergiants: reproduction package

Code, derived tables and expected outputs for the Letter

> D. Pereira, "The proper motion of M31 from Gaia DR4 blue supergiants: a transverse velocity of 41 ± 20 km/s".

The package rebuilds every number, table and figure of the Letter. It has two levels:

1. **Quick check** (about ten seconds, no download). `verify.py` refits the supergiants and the quasar zero points from the small tables in `data/` and compares the headline numbers with `expected/headline.json`.
2. **Full rerun** (about one hour, needs the public catalogues). The scripts in `scripts/` go from the Gaia catalogues to the figure.

## Headline numbers

| Quantity | Value |
|---|---|
| Blue supergiants in the disc ellipse | 1146 |
| Motion in the Gaia frame (µas/yr) | (27.32 ± 2.67, −27.88 ± 2.89) |
| Local quasar zero point, 324 quasars (µas/yr) | (−0.20 ± 5.00, −2.12 ± 5.36) |
| Heliocentric motion, local-quasar frame (µas/yr) | (27.55 ± 5.66, −25.71 ± 6.09) |
| Transverse velocity, local-quasar frame (km/s) | 41.5 ± 19.6; median 47.2, 16th to 84th percentiles 27.9 to 67.7 |
| Gaia-CRF4 zero point (µas/yr) | (−7.03 ± 6.69, −0.88 ± 7.60) |
| Heliocentric motion, Gaia-CRF4 frame (µas/yr) | (34.38 ± 7.20, −26.95 ± 8.13) |
| Transverse velocity, Gaia-CRF4 frame (km/s) | 25.5 ± 23.0; median 39.1, 16th to 84th percentiles 19.0 to 65.4 |
| Red minus blue supergiants, Gaia frame (µas/yr) | (+11.90 ± 4.89, +3.18 ± 5.32) |
| Close-passage fraction, EDR3 motion | 52.29 ± 0.50 per cent |
| Close-passage fraction, DR4 local frame | 63.76 ± 0.48 per cent (77.75 ± 0.42 with the second input set) |
| Close-passage fraction, DR4 Gaia-CRF4 frame | 73.86 ± 0.44 per cent (83.31 ± 0.37 with the second input set) |
| Close-passage fraction, DR4 full-sample motion of Gaia Collaboration (2026) | 0.17 ± 0.04 per cent |

The error of each corrected motion is the quadrature sum of the stellar term (Hessian of the fit) and the quasar zero-point term. The scatter of the mock catalogues is a second estimate of the stellar term and is not added.

## Requirements

Python 3.12 with the packages of `requirements.txt` (NumPy, SciPy, Astropy, Matplotlib, Requests). The numbers in `expected/` were produced with Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1, Astropy 8.0.3 and Matplotlib 3.11.2 on Windows 11.

```
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt      # Windows
.venv/bin/python -m pip install -r requirements.txt          # Linux, macOS
```

All commands below are run from the package root with the interpreter of that environment, written here as `python -I -X utf8`.

## Quick check

```
python -I -X utf8 verify.py
```

Expected last line: `22 of 22 checks passed` (exit code 0). The tolerances are 0.02 µas/yr for proper motions, 0.5 km/s for the Monte Carlo transverse speeds and 0.005 percentage points for the fractions. `verify.py --mocks 1000` also redoes the mock catalogues (about two minutes).

## Full rerun

### 1. Public catalogues

```
python -I -X utf8 scripts/download_data.py dr4 edr3 liao crf4
```

This fills `data_raw/` (about 80 MB, not bundled). The queries are in `queries/gaia_dr4.adql`. Expected row counts:

| File | Content | Rows |
|---|---|---|
| `data_raw/dr4_cone.fits` | Gaia DR4 sources with proper motions within 2° of M31 | 198 925 |
| `data_raw/edr3_cone.fits` | the same cone in Gaia EDR3 (GAVO table `gaia.edr3lite`) | 163 634 |
| `data_raw/liao19_r20.csv` | known quasars of Liao et al. (2019) within 20° of M31 | 64 181 |
| `data_raw/gaia_crf4_20deg.csv` | Gaia-CRF4 table joined to DR4 within 20° of M31 | 134 305 (89 279 with `in_crf4`) |

The retrieval was run once, in separate pieces, when the measurement was made; `download_data.py` gathers those queries in one script, and the row counts above let you check a fresh retrieval. Any TAP service that hosts the same tables can be given with `--tap-dr4`, `--tap-edr3` and `--tap-crf4`. The EDR3 "lite" table has no correlation coefficients and no image-parameter columns, so the EDR3 control runs with zero correlation and without the image-parameter cuts.

### 2. Stellar fits

```
python -I -X utf8 scripts/calibrate_ellipse.py --raw data_raw
python -I -X utf8 scripts/measure_pm.py edr3 --raw data_raw --ellipse 1.747 --mocks 1000
python -I -X utf8 scripts/measure_pm.py dr4  --raw data_raw --ellipse 1.747 --mocks 1000 --export data
python -I -X utf8 scripts/measure_pm.py dr4  --raw data_raw --ellipse 1.747 --mocks 200 --cuts-off excess --suffix _no_excess
python -I -X utf8 scripts/measure_pm.py dr4  --raw data_raw --ellipse 1.747 --mocks 200 --cuts-off ipd_gof --suffix _no_ipd_gof
python -I -X utf8 scripts/measure_pm.py dr4  --raw data_raw --ellipse 1.747 --mocks 200 --cuts-off excess,ipd_gof --suffix _no_excess_ipd_gof
```

`calibrate_ellipse.py` sets the semi-major axis of the disc ellipse (1.747°) on EDR3. `measure_pm.py` applies the selection of Salomon et al. (2021, their table 1), fits the mixture likelihood and measures the estimator bias on mock catalogues. The three variants release the flux-excess cut, the image-parameter cut or both, with 200 mocks each.

### 3. Quasar zero points and corrected motions

```
python -I -X utf8 scripts/qso_zero_point_local.py --raw data_raw --export data
python -I -X utf8 scripts/correct_pm.py outputs/pm_dr4.json --zp-json outputs/zp_local.json --out outputs/pm_dr4_local.json
python -I -X utf8 scripts/correct_pm.py outputs/pm_dr4_no_excess.json --zp-json outputs/zp_local.json --out outputs/pm_dr4_no_excess_local.json
python -I -X utf8 scripts/correct_pm.py outputs/pm_dr4_no_ipd_gof.json --zp-json outputs/zp_local.json --out outputs/pm_dr4_no_ipd_gof_local.json
python -I -X utf8 scripts/correct_pm.py outputs/pm_dr4_no_excess_ipd_gof.json --zp-json outputs/zp_local.json --out outputs/pm_dr4_no_excess_ipd_gof_local.json
python -I -X utf8 scripts/qso_zero_point_crf4.py --raw data_raw --pm outputs/pm_dr4.json --local outputs/pm_dr4_local.json --export data
```

### 4. Orbits

```
python -I -X utf8 scripts/run_orbits.py --jobs 3
```

Six ensembles of 10 000 four-body orbits (Milky Way, M31, M33, Large Magellanic Cloud) over 10 Gyr, about six minutes each. `mw_m31_mc.py` is an independent implementation of the public model of Sawala et al. (2025). The full outputs (`outputs/orbits/run_<tag>.npz`, about 37 MB each) stay local; the per-draw minimum distances are kept in `compact_<tag>.npz`.

| Tag | M31 motion | Other inputs |
|---|---|---|
| `EDR3_S25` | Salomon et al. (2021) | Sawala et al. (2025) |
| `DR4local_S25` | this work, local-quasar frame | Sawala et al. (2025) |
| `DR4local_W26` | this work, local-quasar frame | M33 motion and M31 concentration of Wu et al. (2026) |
| `DR4crf4_S25` | this work, Gaia-CRF4 frame | Sawala et al. (2025) |
| `DR4crf4_W26` | this work, Gaia-CRF4 frame | M33 motion and M31 concentration of Wu et al. (2026) |
| `GC26full_S25` | full-sample motion of Gaia Collaboration (2026) | Sawala et al. (2025) |

### 5. Derived numbers, figure and comparison

```
python -I -X utf8 scripts/derived.py
python -I -X utf8 scripts/make_figure.py
python -I -X utf8 verify.py --mocks 1000 --outputs outputs
```

`derived.py` writes the error budget, the red-minus-blue contrast, the EDR3 control and the comparisons with published motions to `outputs/derived.json`. `make_figure.py` draws Figure 1; without a full rerun it can read the stored vectors:

```
python -I -X utf8 scripts/make_figure.py --outputs expected --orbits expected/orbits
```

With `--outputs outputs`, `verify.py` also compares every JSON file of the rerun with its copy in `expected/` (38 checks in total). `scripts/collect_expected.py` is the script that froze the reference run into `expected/`; it is not needed to reproduce the results.

## Contents

| Path | Content |
|---|---|
| `verify.py` | recomputes the headline numbers and compares them with `expected/headline.json` |
| `scripts/m31pm.py` | selection, disc model, mixture likelihood, zero point and transverse velocity |
| `scripts/measure_pm.py` | stellar fits and mock catalogues |
| `scripts/qso_zero_point_local.py`, `scripts/qso_zero_point_crf4.py` | the two quasar frames |
| `scripts/correct_pm.py` | zero-point correction, error budget, Galactocentric motion |
| `scripts/mw_m31_mc.py`, `scripts/run_orbits.py` | four-body orbit ensembles |
| `scripts/derived.py`, `scripts/make_figure.py` | derived numbers and Figure 1 |
| `scripts/download_data.py`, `queries/gaia_dr4.adql` | retrieval of the public catalogues |
| `data/dr4_blue_sample.csv` | 1181 blue supergiants: 1146 inside the disc ellipse (`field = in`) and 35 in the two outer fields |
| `data/dr4_red_sample.csv` | 1510 red supergiants: 932 inside the ellipse and 578 in the outer fields |
| `data/dr4_liao_quasars.csv` | 338 quasars of Liao et al. (2019) matched to Gaia DR4 within 2° of M31 |
| `data/crf4_aperture_means.json` | mean Gaia-CRF4 motions in the 17 cumulative circles and the leave-one-sector-out means |
| `data/literature.json` | published motions of M31 used for comparison |
| `expected/` | JSON outputs of the reference run, per-draw orbit vectors and `headline.json` |
| `figures/fig1_pm_orbits.pdf` | Figure 1 of the Letter |
| `MANIFEST.sha256` | SHA-256 of every file of the package |

Proper motions in the CSV tables are in mas/yr, as in the Gaia catalogue; the JSON files use µas/yr.

## Data credit and licence

The code is released under the MIT licence (`LICENSE`). The tables in `data/` are extracts of public catalogues and keep the terms of their sources.

This work has made use of data from the European Space Agency (ESA) mission Gaia (https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium (DPAC, https://www.cosmos.esa.int/web/gaia/dpac/consortium). Funding for the DPAC has been provided by national institutions, in particular the institutions participating in the Gaia Multilateral Agreement. The quasar list is from Liao et al. (2019, Res. Astron. Astrophys., 19, 029), retrieved through VizieR (CDS, Strasbourg).

## Contact

Dener Pereira, Universidade Federal do Rio de Janeiro and NEXO Research Institute, phys@denerpereira.com.br
