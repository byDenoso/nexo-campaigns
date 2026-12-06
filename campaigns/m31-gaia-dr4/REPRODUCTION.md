# Rerun on a clean install

Done on 2026-12-06, from a fresh copy of this folder and a new virtual environment, on four cores.

| Software | Version |
|---|---|
| Python | 3.13.18 (Linux x86_64) |
| numpy | 2.5.5 |
| scipy | 1.18.1 |
| astropy | 8.0.3 |
| matplotlib | 3.11.2 |
| pandas | 3.1.2 |
| g++ | 13.3.0 |

The reference outputs were produced with Python 3.12.10 on Windows 11.

## What was run

| Step | Outcome |
|---|---|
| `sha256sum -c MANIFEST.sha256` | All files match |
| `verify.py` | 22 of 22 checks passed, 1 s |
| `verify.py --mocks 1000` | 24 of 24 checks passed, 4 s |
| `analysis/recheck.py` | Pass: hashes, 120,000 direct classifications and 5,120 archival controls |
| `analysis/revision_tests.py` | `tests.json` regenerated; largest relative difference over 470 values is 3e-10 |
| `analysis/orbit_inputs.py` | `orbit_weights.json` regenerated; largest relative difference 5e-12 |
| `analysis/direct.py` | 21 s. `direct.json` identical in value; first-passage times in `crossings.npz` identical |
| `analysis/complete_grid.py` | 13 s. `complete_grid.json` identical in value; `grid_crossings.npz` identical |
| `analysis/injection.py` | `injection.json` regenerated; largest relative difference 6e-14 |
| `analysis/letter_figure.py` | Figure written to `paper/figures/motion_orbits.pdf` |

After the rerun, three JSON files (`tests.json`, `orbit_weights.json`, `injection.json`) no longer match their hashes, because the last digits of a few floating-point values depend on the platform. The differences are the ones in the table.

## What was not run

The full rerun from the public catalogues: `download_data.py`, `calibrate_ellipse.py`, `measure_pm.py`, the two quasar zero-point scripts, `run_orbits.py`, `derived.py` and `make_figure.py`. It needs about 80 MB of downloads and about one hour.
