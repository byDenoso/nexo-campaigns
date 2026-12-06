import os as _os
_ROOT=_os.path.abspath(_os.path.join(_os.path.dirname(__file__),'..'))+'/'
_HERE=_os.path.dirname(_os.path.abspath(__file__))+'/'
_PLANCK=_os.environ.get('PLANCK_DIR','planck')+'/'
_WORK=_os.environ.get('WORK_DIR','work')+'/'
import json, numpy as np
from scipy.stats import norm, rankdata
A = _ROOT+'anomalies'
null = np.load(A + '/null_stats_100000.npy'); d = json.load(open(A + '/data_stats.json')); names = d['names']
V = json.load(open(_HERE+'inpainted_stats_variants.json'))
tail = {'Q2': -1, 'ALIN': 1, 'PAR': -1, 'S12': -1, 'VAR16': -1, 'HEMI': 1, 'COLD': -1}
sg = np.array([tail[n] for n in names]); X = null * sg; N = len(X)
P0 = np.column_stack([rankdata(-X[:, k], method='max') / N for k in range(7)])
def comb(p):
    return {'tippett': -np.log(p.min(-1)), 'fisher': -2 * np.log(p).sum(-1), 'stouffer': norm.isf(np.clip(p, 1e-12, 1 - 1e-12)).sum(-1) / np.sqrt(7)}
C0 = comb(P0)
maxdiff = 0
for m in ['smica', 'commander', 'nilc', 'sevem']:
    for var in ['pkg_weights_iter3', 'noweights_iter3', 'inpainted_weights_iter3']:
        s = np.array(V[m][var]) * sg
        if var != 'inpainted_weights_iter3':
            maxdiff = max(maxdiff, float(np.max(np.abs(np.array(V[m][var]) - np.array(d['stats'][m])) / np.abs(np.array(d['stats'][m])))))
        p = np.array([((X[:, k] >= s[k]).sum() + 1) / (N + 1) for k in range(7)])
        c = comb(p); res = {k: ((C0[k] >= c[k]).sum() + 1) / (N + 1) for k in c}
        if var in ('pkg_weights_iter3', 'inpainted_weights_iter3'):
            print(f'{m:9s} {var:24s} p_k=', ' '.join(f'{x:.4f}' for x in p), '| family(Tip)=%.4f Fisher=%.5f Stouffer=%.5f' % (res['tippett'], res['fisher'], res['stouffer']))
print('max relative difference of recomputed stats vs data_stats.json (non-inpainted variants):', maxdiff)
print('names', names)
