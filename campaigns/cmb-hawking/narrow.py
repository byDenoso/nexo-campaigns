from synthesis import Sky,vectors,P
from scipy import sparse
from scipy.spatial import cKDTree
from scipy.stats import beta
import numpy as np, json, hashlib, time
from pathlib import Path
ROOT=Path(__file__).parent; sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=dict(parent_sha256=sha(ROOT/'PRE_REGISTRO_POP.json'),code_sha256=sha(__file__),width_deg=.5,A_uK=400,lambda_full_sky=[0,10,20,30,40,50,60,80,100],n=600,seed_background=202612049300000,seed_population=202612049400000,cap_deg=8,model='same frozen sky-level statistic; new narrow-width exploratory population family; independent full-sphere Poisson positions; analytic bound on discarded template residual; exact replay near threshold',decision='same conservative two-part error budget; .025/8 one-sided simultaneous MC upper and <.025 for exclusion; separate family from original two widths; no interpolation/extrapolation',qa='exact direct replay of all grid points for first 4 skies, all threshold ambiguous points exact; bound maximum per count; preserve prior low individual recovery status',input_sha256={f:sha(P/f) for f in ['kernel.npz','kernel_geometry.npz','training.npz','calibration.npz','template_sigma_0.5.npz','injection_trials.npz']})
path=ROOT/'PRE_REGISTRO_NARROW.json';path.write_text(json.dumps(spec,indent=2,sort_keys=True)+'\n');print('PRE',sha(path),flush=True)
s=Sky(); W=sparse.load_npz(P/'kernel.npz'); sd=np.load(P/'training.npz')['standard_deviation']; fv=vectors(128); tree=cKDTree(fv); std=lambda m: -(W@m)/sd[:,None]
Q=W.multiply((-1/sd)[:,None]).tocsr(); qvec=Q@fv; qconst=np.asarray(Q.sum(axis=1)).ravel(); normmax=float(np.asarray(abs(Q).sum(axis=1)).max()); th=float(np.sort(np.load(P/'calibration.npz')['maximum'])[-100]); lam=np.array(spec['lambda_full_sky']); n=spec['n']; A=spec['A_uK'];t=np.load(P/'template_sigma_0.5.npz');x=t['theta'];y=t['temperature_per_intrinsic_uK'];idx=x>np.radians(30);c=np.linalg.lstsq(np.column_stack([np.ones(sum(idx)),np.cos(x[idx])]),y[idx],rcond=None)[0];res=y-c[0]-c[1]*np.cos(x);step=x[1]-x[0];tail=float(abs(res[x>=np.radians(spec['cap_deg'])-step]).max());err=normmax*A*(tail+abs(c[1])*step**2/8+1e-13);radius=2*np.sin(np.radians(spec['cap_deg'])/2); print('per source bound',err,flush=True)
maxima=np.empty((n,len(lam)));counts=np.empty_like(maxima,dtype=int);replayerr=0.; ambiguities=0; clock=time.monotonic()
for start in range(0,n,16):
 stop=min(start+16,n); bgs=std(s.batch(np.arange(spec['seed_background']+start,spec['seed_background']+stop,dtype=np.int64)))
 for i in range(start,stop):
  rng=np.random.default_rng(spec['seed_population']+i);K=np.cumsum(rng.poisson(np.diff(lam,prepend=0)));counts[i]=K;count=K[-1];bg=bgs[:,i-start];u,inv=np.unique(K,return_inverse=True);nz=u[u>0];maxima[i,0]=bg.max()
  if count==0:maxima[i]=bg.max();continue
  z=rng.uniform(-1,1,count);phi=rng.uniform(0,2*np.pi,count);st=np.sqrt(1-z*z);pos=np.column_stack([st*np.cos(phi),st*np.sin(phi),z]);
  ind=tree.query_ball_point(pos,radius);cur=np.zeros(len(fv));saved=[];needed=set(nz.tolist());possum=np.cumsum(pos,axis=0)
  for k,(v,ids) in enumerate(zip(pos,ind),1):
   ii=np.asarray(ids,dtype=int);ang=np.arccos(np.clip(fv[ii]@v,-1,1));cur[ii]+=np.interp(ang,x,res)
   if k in needed: saved.append(cur.copy())
  signal=A*(Q@np.column_stack(saved)+c[0]*qconst[:,None]*nz[None,:]+c[1]*(qvec@possum[nz-1].T)); scores=(bg[:,None]+signal).max(axis=0)
  for h,k in enumerate(nz):
   if i<4 or abs(scores[h]-th)<=k*err:
    total=np.zeros(len(fv));
    for a in range(0,k,8):
     theta=np.arccos(np.clip(fv@pos[a:min(a+8,k)].T,-1,1));total+=np.interp(theta,x,y).sum(axis=1)
    exact=float((bg+std((A*total)[:,None])[:,0]).max());de=abs(exact-scores[h]);replayerr=max(replayerr,de);assert de<=k*err+1e-9,(i,k,de,k*err);ambiguities+=int(abs(scores[h]-th)<=k*err);scores[h]=exact
  maxima[i]=np.r_[bg.max(),scores][inv]
 if stop%64==0 or stop==n:print('POP',stop,'of',n,'seconds',round(time.monotonic()-clock,1),'exact_check_error',replayerr,flush=True)
 np.savez_compressed(ROOT/'narrow_trials.npz',maxima=maxima[:stop],counts=counts[:stop],lambda_full_sky=lam,threshold=th)
rows=[]
for h,l in enumerate(lam):
 k=int(np.sum(maxima[:,h]<=th));up=lambda a:1. if k==n else float(beta.ppf(1-a,k+1,n-k));rows.append(dict(sigma_deg=.5,A_uK=A,lambda_full_sky=int(l),no_detection=k,n=n,p_no_detection=k/n,p_add_one=(k+1)/(n+1),upper95=up(.05),upper_simultaneous=up(.025/(len(lam)-1)),exclude_nominal=bool((k+1)/(n+1)<.05),exclude_conservative=bool(l>0 and up(.025/(len(lam)-1))<.025)))
r=dict(prereg_sha256=sha(path),threshold=th,per_source_bound=err,exact_replay_maxerr=replayerr,ambiguous_count=ambiguities,rows=rows,elapsed_s=time.monotonic()-clock);(ROOT/'narrow_results.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2),flush=True)
