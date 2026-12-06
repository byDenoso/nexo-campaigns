import os as _os
_ROOT=_os.path.abspath(_os.path.join(_os.path.dirname(__file__),'..'))+'/'
_HERE=_os.path.dirname(_os.path.abspath(__file__))+'/'
_PLANCK=_os.environ.get('PLANCK_DIR','planck')+'/'
_WORK=_os.environ.get('WORK_DIR','work')+'/'
import sys, numpy as np, json, healpy as hp, time
from scipy import sparse
from scipy.spatial import cKDTree
PK=_ROOT; sys.path.insert(0,PK)
import synthesis as S
P=S.P
s=S.Sky(); W=sparse.load_npz(P/'kernel.npz'); sd=np.load(P/'training.npz')['standard_deviation']
T=float(np.sort(np.load(P/'calibration.npz')['maximum'])[-100]); print('T',T)
inj=np.load(P/'injection_trials.npz'); loc=np.load(P/'injection_positions.npy'); fv=S.vectors(128)
geo=np.load(P/'kernel_geometry.npz'); cid=geo['center_id']
# centre vectors N_side 64 RING
cv=np.array(hp.pix2vec(64,cid)).T
widths=[0.5,1.0,2.0]; A=400.
prox=dict(np.load(_WORK+'proxies128.npz')); supp=np.diff(W.tocsc().indptr)>0; prox['R1']=np.where(supp,prox['R1'],0.0)
rng=np.random.default_rng(202612061900000)
def reals(m):
    out=[m,-m]
    for j in range(22):
        r=hp.Rotator(rot=[rng.uniform(0,360),rng.uniform(-90,90),rng.uniform(0,360)],inv=False)
        out.append(r.rotate_map_pixel(m))
    return out
real={k:reals(v) for k,v in prox.items()}
# M1
res={'T':T,'M1':{}}
for k,v in prox.items():
    z=-(W@v)/sd; res['M1'][k]=dict(map_rms_uK=float(v.std()),z_rms=float(z.std()),z_absmax=float(abs(z).max()),z_max=float(z.max()))
    print(k,res['M1'][k],flush=True)
tmpl=[]
for w in widths:
    t=np.load(P/f'template_sigma_{w:.1f}.npz'); tmpl.append((t['theta'],t['temperature_per_intrinsic_uK']))
N=400; base=np.empty((N,3)); bases={k:np.empty((N,3)) for k in prox}; locs={k:np.empty((N,3),bool) for k in prox}; locb=np.empty((N,3),bool); glob={k:np.empty((N,3),bool) for k in prox}
t0=time.time()
for i in range(N):
    bg=(-(W@s.batch(inj['seed'][i:i+1]))/sd[:,None])[:,0]
    for j,w in enumerate(widths):
        th=np.arccos(np.clip(fv@loc[i],-1,1)); src=A*np.interp(th,*tmpl[j])
        z0=bg+(-(W@src)/sd)
        if i<16: assert abs(z0.max()-inj['maximum'][i,j,3])<1e-6,(i,j,z0.max(),inj['maximum'][i,j,3])
        rad=np.radians(max(1.0,2*w)); sep=lambda r:np.arccos(np.clip(cv[r]@loc[i],-1,1))
        base[i,j]=z0.max()>T; locb[i,j]=(z0.max()>T) and sep(z0.argmax())<=rad
        for k in prox:
            zn=-(W@real[k][i%24])/sd; z=z0+zn
            glob[k][i,j]=z.max()>T; locs[k][i,j]=(z.max()>T) and sep(z.argmax())<=rad
    if i%50==0: print(i,time.time()-t0,flush=True)
from scipy.stats import beta
def cp(k,n): return [float(beta.ppf(.025,k,n-k+1)) if k>0 else 0.0, float(beta.ppf(.975,k+1,n-k))]
res['M2']={}
for j,w in enumerate(widths):
    kb=int(locb[:,j].sum()); res['M2'][f'sigma{w}']={'baseline':dict(k=kb,n=N,rec=kb/N,ci=cp(kb,N),global_k=int(base[:,j].sum()))}
    for k in prox:
        kk=int(locs[k][:,j].sum()); res['M2'][f'sigma{w}'][k]=dict(k=kk,rec=kk/N,ci=cp(kk,N),global_k=int(glob[k][:,j].sum()),delta_pp=100*(kk-kb)/N)
json.dump(res,open(_HERE+'resultado_M1_M2_v31_R1mascarado.json','w'),indent=1)
print(json.dumps(res['M2'],indent=1))
