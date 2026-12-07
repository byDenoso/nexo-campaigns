# Reproducing the CAMB Next campaign

Tested on Linux x86_64 with Python 3.13 and GNU Fortran 13.3.0, four cores.

## 1. Build

```
./build.sh
```

This takes about a minute and a half. It ends with the test summary `78 passed, 2 skipped`. The environment is left in `_build/venv`.

The SHA-256 of the compiled `camblib.so` depends on the machine and will not match the one printed in my logs. The numerical results below do.

## 2. CAMB against CLASS

```
source _build/venv/bin/activate
pip install classy==3.4.5
cd evidence/e9
mkdir out
python camb_side.py out a_b1 b_b1 c_b1 d_b1 e_b1
python class_side.py out a b c d e
python compare.py out a:a_b1 b:b_b1 c:c_b1 d:d_b1 e:e_b1
```

About 20 seconds after CLASS is installed. The five lines printed should equal the corresponding lines of `compare_out.txt`. On my rerun they were identical to the last printed digit, and the CLASS output files had the same SHA-256 as in `npz.sha256`.

The higher-precision rows of `compare_out.txt` use the cases with suffix `_b2` (CAMB) and `_hp` (CLASS) and take longer.

## 3. Cache test

```
python cache_test.py base_cpl.json
```

The output should be identical to `cache_resultado.txt`.

## 4. Bounds check

`evidence/e4/` has the logs of CAMB 1.6.6 compiled with bounds checking, with and without the patch. The driver is `validation/fortran_redshift_merge.sh` inside the snapshot. I did not rerun this step for this deposit.

## What I reran

Steps 1, 2 (standard precision) and 3, from an empty directory. The `e3`, `e3b`, `e5b` and `e6` outputs are the original runs.
