"""Recount the second set of population skies from the stored maxima and
compare with population_results_set2.json (counts and Clopper-Pearson bounds)."""
from pathlib import Path
import json
import numpy as np
from scipy.stats import binom
from scipy.optimize import brentq
R = Path(__file__).parent
res = json.loads((R / 'population_results_set2.json').read_text())
z = np.load(R / 'population_trials_set2.npz')
cut = float(sorted(np.load(R / 'cmb_work/hawking_power/calibration.npz')['maximum'])[-100])
assert float(z['threshold']) == cut
mm, lam, widths = z['maxima'], list(z['lambda_full_sky']), list(z['widths_deg'])
N = len(mm)
ntest = len(widths) * (len(lam) - 1)
worst = 0.0
for row in res['rows']:
    j, h = widths.index(row['sigma_deg']), lam.index(row['lambda_full_sky'])
    k = int(np.sum(mm[:, j, h] <= cut))
    assert k == row['no_detection']
    up = 1.0 if k == N else brentq(lambda p: binom.cdf(k, N, p) - 0.025 / ntest, 0.0, 1.0, xtol=1e-14)
    worst = max(worst, abs(up - row['upper_simultaneous']))
    assert row['exclude_conservative'] == (row['lambda_full_sky'] > 0 and up < 0.025)
print('set 2: counts and conservative exclusions reproduced; max CP difference', worst)
