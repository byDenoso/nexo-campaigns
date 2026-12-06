import sys, json, numpy as np
from scipy.stats import norm, rankdata, spearmanr
A = sys.argv[1]
null = np.load(A + '/null_stats_100000.npy'); d = json.load(open(A + '/data_stats.json'))
names = d['names']; tail = {'Q2': -1, 'ALIN': 1, 'PAR': -1, 'S12': -1, 'VAR16': -1, 'HEMI': 1, 'COLD': -1}
sg = np.array([tail[n] for n in names], float); X = null * sg; N = len(X)
P0 = np.column_stack([rankdata(-X[:, k], method='max') / (N + 1) for k in range(7)])  # avoid p=1
Z0 = norm.isf(P0)
C = np.corrcoef(Z0.T)
print('names', names)
print('Correlation of null z-scores (tail-signed):'); print(np.round(C, 3))
TS = Z0.sum(1) / np.sqrt(7)
print('Var(T_S) null =', TS.var(), ' expected from corr =', C.sum() / 7)
print('effective number of independent tests (Nyholt-like, 7/var):', 7 / (C.sum() / 7) )
ev = np.linalg.eigvalsh(C); print('eigenvalues', np.round(ev, 3))
Meff = 1 + (7 - 1) * (1 - ev.var(ddof=1) / 7); print('Nyholt Meff', Meff)
# which data statistics drive Stouffer
for m, v in d['stats'].items():
    s = np.array(v) * sg
    srt = np.sort(X, axis=0)
    n_ge = np.array([N - np.searchsorted(srt[:, k], s[k], side='left') for k in range(7)])
    p = (n_ge + 1) / (N + 1); z = norm.isf(p)
    TSd = z.sum() / np.sqrt(7)
    # leave-one-out Stouffer: drop each statistic, recalibrate
    loo = {}
    for j in range(7):
        keep = [i for i in range(7) if i != j]
        t0 = Z0[:, keep].sum(1); td = z[keep].sum()
        loo[names[j]] = ((t0 >= td).sum() + 1) / (N + 1)
    # only the 'power deficit' group (Q2,S12,VAR16,PAR) vs the rest
    g1 = [0, 2, 3, 4]; g2 = [1, 5, 6]
    pg1 = ((Z0[:, g1].sum(1) >= z[g1].sum()).sum() + 1) / (N + 1)
    pg2 = ((Z0[:, g2].sum(1) >= z[g2].sum()).sum() + 1) / (N + 1)
    print(m, 'z=', np.round(z, 2), 'T_S=', round(TSd, 3), 'p_S=', ((TS >= TSd).sum() + 1) / (N + 1))
    print('   leave-one-out Stouffer p:', {k: round(v, 5) for k, v in loo.items()})
    print('   Stouffer on power-deficit group (Q2,PAR,S12,VAR16):', round(pg1, 5), ' on ALIN,HEMI,COLD:', round(pg2, 5))
