"""Figure 1: single-statistic p for the seven anomalies in four maps."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R = Path(__file__).parent
plt.rcParams.update({'font.size': 9, 'font.family': 'serif', 'text.usetex': True, 'text.latex.preamble': r'\usepackage{lmodern}'})
rows = list(csv.DictReader(open(R / 'anomaly_p_values.csv')))
names = ['Q2', 'ALIN', 'PAR', 'S12', 'VAR16', 'HEMI', 'COLD']; maps = ['smica', 'commander', 'nilc', 'sevem']
lab = {'Q2': 'quadrupole', 'ALIN': 'Q--O alignment', 'PAR': 'parity', 'S12': r'$S_{1/2}$', 'VAR16': 'low variance', 'HEMI': 'hemispheric asymmetry', 'COLD': 'Cold Spot'}
fig, ax = plt.subplots(figsize=(3.4, 2.9))
for mk, m in zip('osd^', maps):
    p = [float([r for r in rows if r['map'] == m and r['statistic'] == n][0]['p']) for n in names]
    ax.plot(range(7), p, mk, color='k', mfc='none' if mk in 'sd' else 'k', ms=4, ls='none', label={'smica':'SMICA','commander':'Commander','nilc':'NILC','sevem':'SEVEM'}[m])
ax.set_yscale('log'); ax.axhline(0.0027, color='gray', lw=.7, ls='--'); ax.axhline(0.05, color='gray', lw=.7, ls=':')
ax.set_xticks(range(7)); ax.set_xticklabels([lab[n] for n in names], rotation=45, ha='right', fontsize=8)
ax.set_ylabel('Single-statistic $p$'); ax.set_ylim(2e-3, 0.4); ax.legend(frameon=False, fontsize=7, ncol=4, loc='lower center', bbox_to_anchor=(0.5, 1.0), columnspacing=0.8, handletextpad=0.2); ax.text(6.45, 0.0027*1.08, '0.0027', ha='right', va='bottom', fontsize=6.5, color='gray'); ax.text(6.45, 0.05*1.08, '0.05', ha='right', va='bottom', fontsize=6.5, color='gray')
fig.tight_layout(); import sys
fig.savefig(Path(sys.argv[1]) / 'fig1_anomalies.pdf' if len(sys.argv) > 1 else R / 'fig1_anomalies.pdf')
