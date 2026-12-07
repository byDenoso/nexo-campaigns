"""E9 comparison: window l=30..2500 (solvers computed to 3000). Usage: compare.py dir class_case:camb_case ..."""
import numpy as np,sys,os
d=sys.argv[1]; s=slice(30,2501)
for pr in sys.argv[2:]:
    cn,kn=pr.split(':'); a=np.load(f'{d}/camb_{kn}.npz'); b=np.load(f'{d}/class_{cn}.npz'); c=a['cl']
    tt=100*np.abs(b['tt'][s]/c[s,0]-1); ee=100*np.abs(b['ee'][s]/c[s,1]-1); te=100*np.abs((b['te'][s]-c[s,3])/np.sqrt(c[s,0]*c[s,1]))
    rd=100*abs(b['rs']/a['rdrag']-1); kh=a['kh']; z=list(a['z']); m={}
    for nm,km in (('lin',0.5),('nl',1.0),('nl5',5.0)):
        mm=0;ka=0
        for i,zz in enumerate((2.0,0.5,0.0)):
            j=z.index(zz);A=a['pklin'][j] if nm=='lin' else a['pknl'][j];B=b['pklin'][i] if nm=='lin' else b['pknl'][i]
            sel=(kh>=1e-3)&(kh<=km);r=100*np.abs(B[sel]/A[sel]-1)
            if r.max()>mm: mm=r.max();ka=kh[sel][r.argmax()]
        m[nm]=(mm,ka)
    print(f"CLASS {cn:6s} vs CAMB {kn:6s}: TT {tt.max():.3f}% (l={30+tt.argmax()}) EE {ee.max():.3f}% (l={30+ee.argmax()}) TE {te.max():.3f}% (l={30+te.argmax()}) rdrag {rd:.4f}% | Pk lin<=0.5 {m['lin'][0]:.3f}% (k={m['lin'][1]:.3g}) nl<=1 {m['nl'][0]:.3f}% (k={m['nl'][1]:.3g}) nl<=5 {m['nl5'][0]:.3f}% (k={m['nl5'][1]:.3g}) Neff_class {float(b['neff']):.4f}")
