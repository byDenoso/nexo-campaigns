"""E9: CAMB boost 1 vs 2 (both computed to lmax=3000), window l=30..2500, and figure of CLASS-CAMB residuals (boost 1)."""
import numpy as np,sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d=sys.argv[1]; s=slice(30,2501); L=np.arange(3001)
for k in 'abcde':
    a=np.load(f'{d}/camb_{k}_b1.npz')['cl'];b=np.load(f'{d}/camb_{k}_b2.npz')['cl']
    tt=100*np.abs(b[s,0]/a[s,0]-1);ee=100*np.abs(b[s,1]/a[s,1]-1);te=100*np.abs((b[s,3]-a[s,3])/np.sqrt(a[s,0]*a[s,1]))
    print(f'CAMB boost2 vs boost1 {k}: TT {tt.max():.3f}% (l={30+tt.argmax()}) EE {ee.max():.3f}% (l={30+ee.argmax()}) TE {te.max():.3f}% (l={30+te.argmax()}) | l=545 TT {tt[545-30]:.3f} EE {ee[545-30]:.3f}')
fig,ax=plt.subplots(1,2,figsize=(10,3.2),sharex=True)
lab={'a':r'$\Lambda$CDM','b':'CPL','c':r'$\Omega_k=-0.01$','e':r'$N_{\rm eff}=3.5$'}
for k,col in zip('abce',['C0','C1','C2','C3']):
    c=np.load(f'{d}/camb_{k}_b1.npz')['cl'];n=np.load(f'{d}/class_{k}.npz')
    ax[0].plot(L[30:2501],100*(n['tt'][s]/c[s,0]-1),lw=.7,color=col,label=lab[k]);ax[1].plot(L[30:2501],100*(n['ee'][s]/c[s,1]-1),lw=.7,color=col)
for a_,t,cr in zip(ax,['TT','EE'],[0.3,0.5]):
    a_.axhspan(-cr,cr,color='0.88',zorder=0);a_.set_xlabel(r'$\ell$');a_.set_ylabel(f'{t}: CLASS/CAMB $-1$ (%)');a_.set_xscale('log')
ax[0].legend(fontsize=7,ncol=2,frameon=False);plt.tight_layout();plt.savefig(f'{d}/class_camb_residuals_r3.pdf')
