from pathlib import Path
import sys,json,numpy as np,pandas as pd
h=Path(__file__).resolve().parent;root=h.parent/'m31_dr4_letter_repro';sys.path.insert(0,str(root/'scripts'));import m31pm as m
b=pd.read_csv(root/'data/dr4_blue_sample.csv');b=b[b.field=='in'];r=pd.read_csv(root/'data/dr4_red_sample.csv');r=r[r.field!='in'];z=1000*b.pmdec.to_numpy()-m.model_disk(*m.tangent_plane(b.ra,b.dec))[1];z=np.asarray(z);f=1000*r.pmdec.to_numpy();rng=np.random.default_rng(52190);dv=[]
for i in range(1000):
 y=z.copy();y[rng.choice(len(y),23,replace=False)]=rng.choice(f,23);dv.append([y.mean()-z.mean(),np.median(y)-np.median(z)])
out=dict(n=len(b),n_off=len(r),replaced=23,iterations=1000,q16_50_84_mean_median=np.percentile(dv,[16,50,84],axis=0).tolist());(h/'injection.json').write_text(json.dumps(out,indent=2));print(out)
