# The proper motion of M31 from Gaia DR4 blue supergiants

Status: finished. DOI: [10.5281/zenodo.24914787](https://doi.org/10.5281/zenodo.24914787).

## What was measured

The systemic proper motion of the Andromeda galaxy, from 1146 blue supergiants of its disc in Gaia DR4. The selection and the disc model follow Salomon et al. (2021), who made the same measurement with Gaia EDR3. The stellar motion is then placed in an inertial frame with two independent sets of quasars: 324 known quasars within 2° of M31, and the Gaia-CRF4 sources within 20°.

With the motion in hand, I ran four-body orbits (Milky Way, M31, M33 and the Large Magellanic Cloud) over 10 Gyr to ask how often the Milky Way and M31 pass within 20 kpc of each other.

## Results

| Quantity | Value |
|---|---|
| Motion in the Gaia frame (µas/yr) | (27.32 ± 2.67, −27.88 ± 2.89) |
| Heliocentric motion, local-quasar frame (µas/yr) | (27.55 ± 5.66, −25.71 ± 6.09) |
| Transverse velocity, local-quasar frame (km/s) | 41.5 ± 19.6 |
| Heliocentric motion, Gaia-CRF4 frame (µas/yr) | (34.38 ± 7.20, −26.95 ± 8.13) |
| Transverse velocity, Gaia-CRF4 frame (km/s) | 25.5 ± 23.0 |
| Close-passage fraction, EDR3 motion | 52.29 ± 0.50 per cent |
| Close-passage fraction, DR4 local frame | 63.76 ± 0.48 per cent |
| Close-passage fraction, DR4 Gaia-CRF4 frame | 73.86 ± 0.44 per cent |
| Close-passage fraction, full-sample motion of Gaia Collaboration (2026) | 0.17 ± 0.04 per cent |

The blue supergiants give a small transverse velocity in both quasar frames, and a close passage in most orbits. The full-sample motion published by the Gaia Collaboration gives almost none. Red and blue supergiants differ by (+11.90 ± 4.89, +3.18 ± 5.32) µas/yr in the Gaia frame.

`m31_dr4_letter_repro/README.md` has the complete table, including the runs with the M33 motion and M31 concentration of Wu et al. (2026).

## What is in the folder

- `m31_dr4_letter_repro/` is the package of the measurement: scripts, the selected samples, the expected outputs and `verify.py`.
- `analysis/` holds the tests added in revision: free disc rotation for each colour, leave-one-sector-out quasar frames, 120,000 direct orbit integrations with a half-step check, the asymmetric error law of the full-sample motion, and an injection test of foreground contamination.
- `analysis/PRE_REGISTRO.md` and `analysis/EMENDA.md` are the plan of those revision tests and its amendment, in Portuguese. The plan was written before the tests and after the main measurement. SHA-256: `1ec055a13e86d5179b43893182ebc3554029ca60c63f11db8b013f08963d2331` and `e0cf98d5496a8c53122f6142299e5c30fd96a15b4ea393043e644ca7c69b932b`.

## Data

Gaia DR4 and EDR3 sources within 2° of M31, the quasar list of Liao et al. (2019) and the Gaia-CRF4 table. The selected samples are in `m31_dr4_letter_repro/data/` (about 0.5 MB). The full catalogues (about 80 MB) are not stored here; `scripts/download_data.py` retrieves them and the README gives the expected row counts.

## How to run

```
python -m venv venv
venv/bin/pip install -r m31_dr4_letter_repro/requirements.txt pandas
(cd m31_dr4_letter_repro && ../venv/bin/python -I -X utf8 verify.py --mocks 1000)
venv/bin/python analysis/recheck.py
venv/bin/python analysis/revision_tests.py
venv/bin/python analysis/orbit_inputs.py
venv/bin/python analysis/direct.py
venv/bin/python analysis/complete_grid.py
venv/bin/python analysis/injection.py
venv/bin/python analysis/letter_figure.py
```

None of these needs a download. `direct.py` and `complete_grid.py` compile `analysis/orbit.cc`, so they need g++ with OpenMP. The whole list takes under two minutes on four cores. Run `recheck.py` before the others: it checks the file hashes, and the later steps rewrite some JSON outputs. `REPRODUCTION.md` has the record of the last rerun.

The full rerun from the public catalogues takes about one hour and is described in `m31_dr4_letter_repro/README.md`.

## How to cite

Pereira, D. (2026). The proper motion of M31 from Gaia DR4 blue supergiants: reproduction package. NEXO Research Institute. https://doi.org/10.5281/zenodo.24914787. See `m31_dr4_letter_repro/CITATION.cff`.
