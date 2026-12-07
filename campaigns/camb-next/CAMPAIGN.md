# CAMB Next 0.3.1.dev1: verifiable CAMB runs, checked against CLASS

Status: finished for version 0.3.1.dev1. DOI: [10.5281/zenodo.24914948](https://doi.org/10.5281/zenodo.24914948).

## What this is

CAMB Next is a Python package that wraps the CAMB 1.6.6 Boltzmann solver. Each calculation comes with a manifest: the hash of the experiment, the native parameters actually used, and the SHA-256 of the solver binary and its dependencies. A second machine with the same build can rerun the experiment and check every output array.

This folder holds the source snapshot, a one-file patch to CAMB 1.6.6, the script that rebuilds everything from public sources, and the tests I ran on that build. The criteria for those tests were written down beforehand and are in `prereg/`.

## Results

| Test | Result |
|---|---|
| Package test suite on the rebuilt environment | 78 passed, 2 skipped (they need external data) |
| CAMB 1.6.6 compiled with bounds checking, 256 + 50 matter-power redshifts | stock source reads index 257 of a 256-element array; with the patch, 8 of 8 cases pass |
| CAMB 1.6.6 against CLASS 3.4.5, ΛCDM, ℓ = 30 to 2500 | TT 0.18, EE 0.23, TE 0.23 per cent |
| Same, w0 = −0.9, wa = 0.1 | TT 0.17, EE 0.24, TE 0.17 per cent |
| Same, Ωk = −0.01 | TT 0.17, EE 0.22, TE 0.24 per cent |
| Same, Σmν = 0.30 eV | TT 0.15, EE 0.23, TE 0.23 per cent; linear P(k) 0.38 per cent, above the 0.3 per cent criterion |
| Same, Neff = 3.5 | TT 0.13, EE 0.37, TE 0.22 per cent |
| Sound horizon at the drag epoch, all five cases | 0.002 per cent |
| Non-linear P(k), k ≤ 1 h/Mpc, z = 0, 0.5, 2 | 0.32 to 0.47 per cent (criterion 1 per cent) |
| Background cache, 15 parameter changes plus one identical request | 5 hits, each with arrays equal to a fresh run; 11 misses |

Spectra are lensed and both codes were computed to ℓ = 3000 before comparing. The numbers above are the maximum over the stated range. One pre-fixed criterion is missed: linear P(k) for Σmν = 0.30 eV.

## What is in the folder

- `build.sh`: downloads the CAMB 1.6.6 source distribution, checks its SHA-256, applies the patch, compiles with GNU Fortran, installs CAMB Next and runs its tests.
- `source/`: the CAMB Next 0.3.1.dev1 snapshot, the same file published at github.com/byDenoso/camb-next.
- `patches/`: the change to `fortran/results.f90`.
- `evidence/`: the drivers for CAMB and CLASS, the comparison and convergence scripts, the cache test, the bounds-check logs, and the outputs I obtained.
- `prereg/`: the pre-registration and its four addenda, in Portuguese, with the hash taken before the runs.

## Licence

CAMB Next is under the MIT licence. The patch contains material derived from CAMB and follows the CAMB licence, reproduced inside the snapshot.
