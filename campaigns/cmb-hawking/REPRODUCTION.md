# Rerun on a clean install

Done on 2026-12-06, from a fresh copy of this folder and a new virtual environment, on one core (`OMP_NUM_THREADS=1`).

| Software | Version |
|---|---|
| Python | 3.13.18 (Linux x86_64) |
| numpy | 2.5.5 |
| scipy | 1.18.1 |
| matplotlib | 3.11.2 |
| healpy | 1.20.1 |

## What was run

| Step | Outcome |
|---|---|
| `sha256sum -c MANIFEST.sha256` | All files match |
| `verify_population.py` | Counts, Clopper–Pearson bounds and exclusions recomputed. Largest difference in a bound: 1.1e-15 |
| `verify_set2.py` | Counts and exclusions reproduced. Largest difference in a bound: 1.5e-15 |
| `population_set2.py` | Took 32 s. `population_trials_set2.npz` came out bit for bit identical (SHA-256 `3f3e3699…c123`). The results JSON differs in the run time and in two recorded hashes, `prereg_sha256` and `accel_sha256`, explained in the v3.1 notes of `README.md` |
| `anomalies/calibrate.py` | `anomaly_p_values.csv` and `family_p.json` came out byte for byte identical |
| `v3_1/inpainted_p.py` | Output identical to the stored log |

## What was not run

- `make_figures.py` and `anomalies/make_figure3.py`. They need a TeX installation, which the test machine did not have.
- `anomalies/run_nulls.py`, which generates the 100,000 null skies and takes about 15 minutes on 4 cores.
- `anomalies/data_stats.py`, the scripts in `v3_robustez/` and the map-reading scripts in `v3_1/`. They need the Planck FITS files.
- `population.py`, `accelerated.py` and `narrow.py`, which produce the first set and the σ = 0.5° family. `verify_population.py` recounts their stored trials.

## Differences from the working copy

In `v3_robustez/*.py` and `v3_1/*.py`, absolute paths became paths relative to the package, plus the environment variables `PLANCK_DIR` and `WORK_DIR`. I added `requirements.txt` and regenerated `MANIFEST.sha256`. The numerical code is unchanged.
