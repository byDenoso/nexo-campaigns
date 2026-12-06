# Large-angle CMB anomalies and Hawking points in the Planck maps

Status: finished. DOI: [10.5281/zenodo.24908847](https://doi.org/10.5281/zenodo.24908847).

## What was tested

Two things, on the four Planck PR3 CMB maps (SMICA, Commander, NILC, SEVEM).

First, seven of the large-angle anomalies discussed in the literature, such as the quadrupole–octopole alignment. Each one was compared with 100,000 simulated Gaussian skies, and then all seven were assessed together as one family, with a threshold of p < 0.0027.

Second, a search for Hawking points, the warm spots predicted by conformal cyclic cosmology. The search looks for the temperature gradient of a Gaussian spot around 68,458 centre–ring pairs, at 2° resolution. From the absence of a detection I derive upper limits on how many such spots the sky can hold.

## Results

No anomaly passes the family threshold. The family p-value is 0.076 for SMICA, 0.173 for Commander, 0.029 for NILC and 0.074 for SEVEM. The quadrupole–octopole alignment is the smallest single p-value in SMICA and NILC.

The Hawking-point search finds nothing above the global threshold.

For spots of 400 µK, a Poisson population with a full-sky mean of 8 or more spots is excluded at σ = 1°, and 10 or more at σ = 2°. At σ = 0.5° the search is much less sensitive, and only a mean of 100 is excluded.

These limits hold for the population model and the simulated skies described in `README.md`, section Scope: Gaussian skies, a fixed mask (f_sky = 0.8343) and a 2° beam.

## Analysis plan

The plan files were written before the corresponding runs. Departures from them are listed in `README.md`, in the v3 and v3.1 notes.

| File | Content | SHA-256 |
|---|---|---|
| `anomalies/PREREG_ANOMALIAS_v2.md` | The seven statistics, their tails, the null model and the family threshold | `667c345f4db5d49138203887fd403556141986adf04808475896219438fa97c7` |
| `PRE_REGISTRO_POP.json` | Population model and exclusion rule (Clopper–Pearson bound at 0.025, simultaneous over the cells) | `26befd09e9a1e2b4b8955fd9f7180fccd29545eb7721fae5da3757307e08757e` |
| `v3_robustez/PREREG_ROBUSTEZ_INSTRUMENTAL_v3_20261206.md` | Instrumental robustness test | `695cf72c52af2e3488b67328842addc1a72c54d27fb7f1ef0d64a68f663e1d08` |

## Data

- Planck PR3 CMB maps, listed in `anomalies/planck_maps.csv`. They add up to about 7 GB and are not in this package. Download them from the Planck Legacy Archive or from IRSA.
- Planck 2018 best-fit TT spectrum, in `cmb_work/legacy/`.
- Statistics of the 100,000 null skies, in `anomalies/null_stats_100000.npy`, and 600 simulated skies per population cell.

## How to run

```
python -m venv venv && venv/bin/pip install -r requirements.txt
venv/bin/python verify_population.py   # recounts and bounds, about 2 s
venv/bin/python verify_set2.py         # second independent set, under 1 s
venv/bin/python population_set2.py     # regenerates set 2 from the seeds, about 30 s on one core
venv/bin/python anomalies/calibrate.py anomalies/null_stats_100000.npy
```

These four scripts run without any download. Recomputing the statistics of the maps themselves requires the Planck FITS files. `REPRODUCTION.md` has the record of the last full rerun.

## How to cite

Pereira, D. (2026). Reproduction package: large-angle CMB anomalies and abundance limits on Hawking-point hot spots in Planck maps. NEXO Research. https://doi.org/10.5281/zenodo.24908847. See `CITATION.cff`.
