"""Figures 2 (recovery) and 3 (population) of the manuscript from the stored counts."""
from pathlib import Path
import csv, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import beta
R = Path(__file__).parent
(R / 'figures').mkdir(exist_ok=True)
plt.rcParams.update({'font.size': 9, 'font.family': 'serif', 'text.usetex': True, 'text.latex.preamble': r'\usepackage{lmodern}'})
f = 0.6708984375
rec = list(csv.DictReader(open(R / 'ANALYTIC_LIMITS.csv')))
fig, ax = plt.subplots(figsize=(3.4, 2.7))
for s, m, ls in zip((0.5, 1.0, 2.0), 'os^', ('-', '--', ':')):
    rows = sorted([r for r in rec if float(r['sigma_deg']) == s], key=lambda r: float(r['A_uK']))
    A = [float(r['A_uK']) for r in rows]; k = [int(r['recovered']) for r in rows]; N = int(rows[0]['n'])
    p = [x / N for x in k]
    lo = [beta.ppf(.025, x, N - x + 1) if x > 0 else 0 for x in k]
    hi = [beta.ppf(.975, x + 1, N - x) if x < N else 1 for x in k]
    ax.errorbar(A, [100 * x for x in p], yerr=[[100 * (a - b) for a, b in zip(p, lo)], [100 * (h - a) for a, h in zip(p, hi)]],
                marker=m, ls=ls, color='k', ms=4, capsize=2, lw=.9, label=r'$\sigma = %.1f^{\circ}$' % s)
ax.axhline(80, color='gray', lw=.7)
ax.set_xlabel(r'Intrinsic peak amplitude $A$ ($\mu$K)'); ax.set_ylabel(r'Recovery (\%)')
ax.legend(frameon=False, loc='upper center', ncol=3, fontsize=8, columnspacing=0.8, handlelength=1.8); ax.set_xlim(80, 420); ax.set_ylim(-3, 118); ax.set_yticks([0,20,40,60,80,100])
fig.tight_layout(); fig.savefig(R / 'figures/fig2_recovery.pdf'); plt.close()
r1 = list(csv.DictReader(open(R / 'POPULATION_LIMITS.csv')))
r2 = json.load(open(R / 'population_results_set2.json'))['rows']
fig, axs = plt.subplots(1, 2, figsize=(6.8, 2.7), sharey=True)
for ax, s, eff in zip(axs, (1.0, 2.0), (.93, .82)):
    for rows, m, lab in ((r1, 'o', 'set 1'), (r2, 's', 'set 2')):
        L = [int(x['lambda_full_sky']) for x in rows if float(x['sigma_deg']) == s]
        P = [int(x['no_detection']) / 600 for x in rows if float(x['sigma_deg']) == s]
        ax.plot(L, P, m, color='k', mfc='none' if m == 's' else 'k', ms=4, label=lab)
    l = np.linspace(0, 12, 100); ax.plot(l, np.exp(-l * f * eff), '-', color='gray', lw=.8, label='independent thinning')
    ax.axhline(.05, color='k', lw=.6, ls=':'); ax.set_yscale('log'); ax.set_ylim(1e-3, 1.3)
    ax.set_xlabel(r'Mean abundance $\lambda$ over the full sky')
    ax.set_title(r'$\sigma = %.0f^{\circ}$, $A = 400\ \mu$K' % s, fontsize=9)
axs[0].set_ylabel('P(no global detection)'); axs[1].legend(frameon=False, fontsize=8)
fig.tight_layout(); fig.savefig(R / 'figures/fig3_population.pdf'); plt.close()
print('figures written')
