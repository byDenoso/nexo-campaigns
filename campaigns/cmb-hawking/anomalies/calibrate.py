"""Per-statistic p-values and family-calibrated p (min-p) from the null matrix and map statistics."""
import sys, json, csv, numpy as np
from pathlib import Path
from scipy.stats import beta
R = Path(__file__).parent
sys.path.insert(0, str(R))
from anomalias import NAMES, TAIL
null = np.load(sys.argv[1]); data = json.load(open(R / 'data_stats.json'))['stats']
N = len(null); sign = np.array([1.0 if TAIL[n] == 'upper' else -1.0 for n in NAMES])
nul = null * sign                                   # extreme = large
order = np.argsort(nul, axis=0)
rank = np.empty_like(order); 
for k in range(nul.shape[1]): rank[order[:, k], k] = np.arange(N)
p_null = (N - rank) / N                             # fraction of nulls >= own value (includes itself)
pmin_null = p_null.min(1)
srt = np.sort(pmin_null)
rows = []; summary = {}
for name, v in data.items():
    s = np.array(v) * sign
    k_ge = np.array([(nul[:, k] >= s[k]).sum() for k in range(len(NAMES))])
    p = (k_ge + 1) / (N + 1)
    pmin = p.min(); kfam = int((pmin_null <= pmin).sum()); pfam = (kfam + 1) / (N + 1)
    for i, nme in enumerate(NAMES):
        rows.append(dict(map=name, statistic=nme, tail=TAIL[nme], value=v[i], k=int(k_ge[i]), N=N, p=p[i],
                         cp_low=float(beta.ppf(.025, k_ge[i], N - k_ge[i] + 1)) if k_ge[i] > 0 else 0.0,
                         cp_high=float(beta.ppf(.975, k_ge[i] + 1, N - k_ge[i]))))
    summary[name] = dict(p_min=pmin, k_family=kfam, p_family=pfam, smallest=NAMES[int(p.argmin())])
with open(R / 'anomaly_p_values.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
json.dump(summary, open(R / 'family_p.json', 'w'), indent=1)
print(json.dumps(summary, indent=1))
for r in rows: print(r['map'], r['statistic'], round(r['value'], 4), r['k'], round(r['p'], 5))
