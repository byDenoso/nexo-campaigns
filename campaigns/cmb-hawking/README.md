# Reproduction package: calibrated large-angle anomalies and abundance limits on Hawking-point hot spots in Planck maps

Companion to the manuscript "Calibrated large-angle anomalies and abundance limits on Hawking-point hot spots in Planck CMB maps" (draft v3.1, 2026-12-06). Author: Dener Pereira (Universidade Federal do Rio de Janeiro; NEXO Research Institute), phys@denerpereira.com.br.

## Contents
| Path | What it is |
|---|---|
| `cmb_work/hawking_power/` | Inputs of the search: sparse estimator kernel, centre geometry, training standard deviations, 1,999 calibration maxima, 1,000 validation maxima, 400 injection trials and positions, Gaussian templates for σ = 0.5°, 1°, 2°, and the search specification (`preregister.json`) |
| `cmb_work/legacy/multi_zip/` | Planck 2018 minimum-theory TT spectrum used to generate the Gaussian skies |
| `synthesis.py` | HEALPix-compatible synthesis of Gaussian skies (N_side 128, ℓ_max 300, 2° FWHM beam) |
| `population.py`, `accelerated.py` | Population simulation, direct and accelerated implementations (first set of 600 skies per cell, σ = 1°, 2°) |
| `population_set2.py`, `PARAMS_set2.json` | Second independent set (new backgrounds and Poisson draws), same model and decision rule |
| `narrow.py` | σ = 0.5° family, λ = 10…100 |
| `verify_population.py`, `verify_set2.py` | Recount every k from the stored maxima, recompute Clopper–Pearson bounds by inverting the binomial CDF, recount the single-injection recovery |
| `make_figures.py` | Figures 1 and 2 |
| `population_*.npz/json`, `narrow_*`, `POPULATION_LIMITS.csv`, `ANALYTIC_LIMITS.csv`, `QA_POP.json` | Stored results |
| `CMB_Hawking_evidencia.json` | Large-angle battery: exceedances and p-values for five Planck maps |
| `results/` | Run logs |
| `PRE_REGISTRO_*.json`, `ACCEL_IMPLEMENTATION*.json` | Specifications fixed before each run, with SHA-256 of inputs and code |

## Large-angle family (folder `anomalies/`)
| File | What it is |
|---|---|
| `PREREG_ANOMALIAS_v2.md` (+ `.sha256`) | Statistics, tails, calibration rule and null specification, fixed before the maps were analysed |
| `anomalias.py` | The seven estimators on full-sky alm (ℓ ≤ 100) and the Gaussian null sampler |
| `run_nulls.py` | 100,000 null skies in 100 blocks → `null_stats_100000.npy` (about 15 min on 4 cores; set `OMP_NUM_THREADS=1`) |
| `data_stats.py` | Statistics of the four Planck PR3 maps from the FITS files listed in `planck_maps.csv` (download separately, ~7 GB) |
| `calibrate.py` | Single-statistic p and family p (min-p) → `anomaly_p_values.csv`, `family_p.json` |
| `check_stats_40000.npy` | Second, independent set of 40,000 null skies used to check the single-statistic p |
| `make_figure3.py` | Figure 3 |

```
python anomalies/data_stats.py <folder with the FITS files> smica commander nilc sevem
python anomalies/calibrate.py anomalies/null_stats_100000.npy
```
Requires `healpy` in addition to numpy and scipy. The map statistics use `map2alm` with pixel weights and 3 iterations in `data_stats.py`; the difference from no weights is below 2e-7 relative. Full-sky estimators: the cut-sky estimators of the Planck and Jones analyses are a different calibration. The S_1/2 integration was checked against numerical quadrature of C(θ); the alignment against a direct search over axes.

## Method in one paragraph
The statistic is the maximum over 68,458 centre–ring pairs of the standardised negative OLS slope; the global threshold T = 4.8262960915 is the 100th largest of 1,999 Gaussian-sky maxima. Populations are homogeneous Poisson processes on the full sphere (masked centres included) of identical Gaussian spots (A = 400 µK), added as the exact sum of beam-convolved templates. The event is "no global detection". Pointwise p = (k+1)/(N+1); conservative exclusion requires the exact one-sided Clopper–Pearson upper bound, simultaneous over the cells of the family (α = 0.025 divided by the number of cells), to lie below 0.025.

## Requirements and use
Python ≥ 3.10, `numpy`, `scipy`, `matplotlib` (see `requirements.txt`). The figure scripts use LaTeX text rendering and need a TeX installation with `lmodern`. Work in a copy of the folder, because scripts write their outputs next to themselves.

```
python verify_population.py     # hashes, recounts, CP bounds, set 1 and σ = 0.5° family
python verify_set2.py           # recount of set 2
python population_set2.py       # regenerates set 2 (~40 s on 4 cores); compare with population_results_set2.json
python make_figures.py
```

Note: the σ = 0.5° family (`narrow.py`) and set 2 use the same background and Poisson seeds (`PARAMS_set2.json`, `PRE_REGISTRO_NARROW.json`), so their skies are not independent of each other. Set 1 uses different seeds.

## Scope
Idealised lensed-TT Gaussian skies, fixed analysis mask (f_sky = 0.8343, 67.09% of the sky with valid centres), 2° FWHM beam. Instrumental noise, the exact HEALPix window and component-separation residuals are not simulated. Limits are conditional on the stated population model.

## Licence and citation
Code: MIT. Derived data, figures and text: CC BY 4.0. Planck products keep their own terms. See `LICENSE` and `CITATION.cff`.

## v3 additions (2026-12-06)
- `v3_combinadores/combiners_v3.py`: Tippett, Fisher and Stouffer combiners of the seven statistics, calibrated on the 100,000 skies (`python -I combiners_v3.py anomalies/` ; writes `combiners_v3.json`). Exploratory, factor 3.
- `v3_robustez/`: pre-registration with SHA-256 (written before any calculation), `proxies.py` (noise from HM1-HM2 of SMICA and NILC; SMICA-NILC residual; needs the PR3 FITS files from IRSA in the folder given by `PLANCK_DIR`), `m2.py` (recovery with proxies added), `m3.py` (pixel-window ratio), result JSONs. FFP10 was unreachable on 2026-12-06 (NERSC and PLA answered 503); proxies are not FFP10.

## v3.1 notes (2026-12-06)
- `CMB_Hawking_evidencia.json` holds the values of the earlier masked N_side=128 statistic sets (p_A=2e-5 in five maps, p_B=0.0023-0.0029). Their combiner code is not in this package; the file is SUPERSEDED and not a result of the manuscript, kept for transparency.
- `v3_1/`: inpainted-map statistics (`I_STOKES_INP`, field 5 of the same FITS), comparison with the raw column (`inpainted_p.py`, log), Cold Spot location, null correlation of the seven statistics, rank of the An et al. leading pair.
- `v3_robustez/m2_v31.py`, `fp_r1.py`: SMICA-NILC proxy masked outside the kernel support before rotation (an unmasked rotation moves the Galactic-plane residual into the search area and raises the false-positive rate from 6.1% to 19.1%).
- The robustness and v3.1 scripts read the Planck FITS files from the folder in the environment variable `PLANCK_DIR` (default `planck/`) and write intermediate files to `WORK_DIR` (default `work/`). The search code (degradation, mask, kernel construction) is not part of this package: only the kernel, its geometry and the inputs are. `results.json` records the hash of the code that produced it.
- Pre-registration of the v3 robustness test: header time is nominal; the file was written at 19:42:10Z and the results files are later (M3 19:45Z, M1/M2 19:47Z). T was not recalibrated on noisy nulls (deviation from the 04/12 draft, declared in the manuscript).
- `population_results_set2.json` records `prereg_sha256` 1618ae2d..., the hash of the pre-registration text of set 2 before the pack was assembled; `PRE_REGISTRO_POP.json` in this package has hash 26befd09... Contents agree (set 2 regenerates bit by bit).
