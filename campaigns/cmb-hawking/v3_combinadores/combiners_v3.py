"""Explicit combiners on the seven-statistic family (post hoc, requested by referee 2 round; v3).
Inputs: pacote_reproducao_v2/anomalies (null_stats_100000.npy, data_stats.json). Run with python -I."""
import sys, json, numpy as np
from pathlib import Path
A = Path(sys.argv[1]); sys.path.insert(0, str(A))
from anomalias import NAMES, TAIL
from scipy.stats import norm
null = np.load(A/'null_stats_100000.npy'); data = json.load(open(A/'data_stats.json'))['stats']
N = len(null); sign = np.array([1. if TAIL[n]=='upper' else -1. for n in NAMES]); nul = null*sign
srt = np.sort(nul, axis=0)
# p_null_k for each null sky: fraction of nulls >= own value (includes itself)
p_null = np.empty_like(nul)
for k in range(nul.shape[1]):
    r = np.argsort(np.argsort(nul[:,k])); p_null[:,k] = (N-r)/N
def comb(p):  # p: (...,7)
    return dict(tippett=-np.log(p.min(-1)), fisher=-2*np.log(p).sum(-1), stouffer=norm.isf(p).sum(-1)/np.sqrt(p.shape[-1]))
cn = comb(p_null); out = {}
for m, v in data.items():
    s = np.array(v)*sign; p = np.array([((nul[:,k]>=s[k]).sum()+1)/(N+1) for k in range(7)])
    c = comb(p); out[m] = {'p_k': p.tolist()}
    for name in c:
        kk = int((cn[name] >= c[name]).sum()); out[m][name] = dict(value=float(c[name]), k=kk, p=(kk+1)/(N+1))
json.dump(out, open('combiners_v3.json','w'), indent=1)
for m in out: print(m, {n: round(out[m][n]['p'],4) for n in ('tippett','fisher','stouffer')})
