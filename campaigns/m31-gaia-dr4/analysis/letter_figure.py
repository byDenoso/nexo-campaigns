from pathlib import Path
import json,numpy as np,matplotlib as mpl
mpl.use('Agg');import matplotlib.pyplot as plt
h=Path(__file__).resolve().parent; o=json.loads((h/'direct.json').read_text()); ast=json.loads((h/'tests.json').read_text()); fdir=h.parent/'paper/figures';fdir.mkdir(exist_ok=True,parents=True)
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.labelsize':8,'legend.fontsize':7,'pdf.fonttype':42,'xtick.labelsize':7,'ytick.labelsize':7,'axes.spines.right':False,'axes.spines.top':False});fig=plt.figure(figsize=(7,2.55));a,b=fig.subplots(1,2,gridspec_kw={'width_ratios':[1,1.15]});fig.subplots_adjust(left=.11,right=.985,top=.88,bottom=.22,wspace=.6)
cols=['#51565c','#db840d','#2375a4','#63578a'];labels=['EDR3','DR4 local','Local, sectors','Gaia-CRF4'];keys=['EDR3','local','local_JK8','CRF4'];marks=['s','o','D','^'];
for i,k in enumerate(keys):
 v=ast['velocities'][k];lo,m,hi=v['q'];a.errorbar(m,3-i,xerr=[[m-lo],[hi-m]],fmt=marks[i],color=cols[i],capsize=2,ms=4);a.plot(v['norm'],3-i,marker='|',color='black',ms=8)
a.set(yticks=range(4),yticklabels=labels[::-1],xlabel=r'Transverse speed (km s$^{-1}$)',xlim=(0,125),ylim=(-.55,3.6));a.set_title('(a) Motion of M31',loc='left',fontsize=9)
labels2=['Full, asymmetric','EDR3','DR4 local','Local, sectors','Gaia-CRF4'];y=np.arange(5);b.set(yticks=y,yticklabels=labels2,xlim=(-3,100),ylim=(-.52,4.6),xlabel='Passages within 20 kpc in 10 Gyr (%)');b.set_title('(b) MW–M31 close passages',loc='left',fontsize=9);b.axvline(50,color='.8',ls=':',lw=.8)
for j,(s,mark,off) in enumerate([('S25','o',-.12),('W26','s',.12)]):
 col=['#2375a4','#db840d'][j];b.plot([],[],mark,color=col,label=['Sawala inputs','Wu inputs'][j],ms=4)
 for yi,tag,law in [(0,'GC26full','asym'),(1,'EDR3','original'),(2,'DR4local','local'),(3,'DR4local','local_JK8'),(4,'DR4crf4','CRF4')]:
  if s=='W26' and yi==0:
   frac=100*json.loads((h/'complete_grid.json').read_text())['full_asym_W26']['f20'];b.plot(frac,yi+off,marker=mark,color=col,ms=4);continue
  if yi==0:
   b.plot(o['GC26full_S25/asym']['upper95_one']*100,yi+off,marker='<' ,color=col,ms=4);b.text(3,yi,'<0.030% / 0.010%',va='center',fontsize=7);continue
  if yi==1:
   if s=='S25':t=ast['orbits']['EDR3_S25'];v=t['f20']*100;lo,hi=np.array(t['CI95'])*100
   else:
    from scipy.stats import beta
    t=json.loads((h/'complete_grid.json').read_text())['EDR3_W26'];k=t['k'];n=t['N'];v=100*k/n;lo,hi=beta.ppf([.025,.975],[k,k+1],[n-k+1,n-k])*100
  else:t=o[f'{tag}_{s}/{law}'];v=t['f20']*100;lo,hi=np.array(t['ci95'])*100
  b.errorbar(v,yi+(off if yi>=1 else 0),xerr=[[v-lo],[hi-v]],fmt=mark,color=col,ms=4,capsize=2)
b.legend(frameon=False,loc='lower right',handlelength=.8);fig.savefig(fdir/'motion_orbits.pdf');plt.close(fig)
