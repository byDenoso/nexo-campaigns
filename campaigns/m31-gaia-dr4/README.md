# M31 DR4: astrometry and orbits

Start here: `python analysis/recheck.py` checks file integrity and counts all stored direct integrations. The `m31_dr4_letter_repro` directory contains the exact files from the original archive. It carries its original licence. The additions are in `analysis/`. `tests.json` contains fits, covariances, velocity summaries and archived counts; `direct.json` and `complete_grid.json` give the new counts. Binary outputs contain times of first passage, in Gyr; non-finite values mean no event before 10 Gyr. The CSV files are the supplied selected samples, not the entire Gaia all-colour catalogue.

Reproduction: Python 3, NumPy, pandas, SciPy, Matplotlib; for original scripts also see the original requirements. Install a C++17 compiler with OpenMP (the commands call g++). From the root of a clean extraction:
```sh
(cd m31_dr4_letter_repro && python verify.py --mocks 1000)
python analysis/recheck.py
python analysis/revision_tests.py
python analysis/orbit_inputs.py
python analysis/direct.py
python analysis/complete_grid.py
python analysis/injection.py
python analysis/letter_figure.py
```
The last step writes `paper/figures/motion_orbits.pdf`. Re-running outputs can change binary bytes across platforms: verify the manifest on a fresh extraction before rebuilding. Do not pool the 12 input laws: many use common random numbers. `fetch_full.py` (requests) and `full_sample.adql` are separate acquisition utilities. They were not used to generate the quoted all-colour motion. A matching count alone cannot establish membership equivalence.
