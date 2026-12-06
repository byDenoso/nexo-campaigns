from synthesis import Sky,vectors,P
from scipy import sparse
from scipy.spatial import cKDTree
from scipy.stats import beta
import numpy as np, json, hashlib, time
from pathlib import Path
ROOT=Path(__file__).parent
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=json.loads((ROOT/'PRE_REGISTRO_POP.json').read_text()); spec.update(json.loads((ROOT/'PARAMS_set2.json').read_text())); assert spec['n']==600
# Freeze a computational implementation only; all model, grid, seeds and decision rules unchanged.
freeze=dict(parent_sha256=sha(ROOT/'PRE_REGISTRO_POP.json'),code_sha256=sha(__file__),algorithm='exact stored template interpolation in local spherical cap; outside cap use fitted constant+dipole; bound discarded interpolated residual and cosine interpolation error via row L1 norm; direct replay of all previous checkpoint trials; no changed statistic or thresholds',radii_deg=[10,18],replay_tolerance=1e-8,ambiguous='if within analytic bound of threshold recompute exact map',prior_checkpoint_sha256=sha(ROOT/'direct_partial.npz'))
p=ROOT/'ACCEL_IMPLEMENTATION_set2.json'; p.write_text(json.dumps(freeze,indent=2)+'\n');print('ACCEL',sha(p),flush=True)
s=Sky(); W=sparse.load_npz(P/'kernel.npz'); sd=np.load(P/'training.npz')['standard_deviation']; fv=vectors(128); tree=cKDTree(fv); std=lambda m: -(W@m)/sd[:,None]
Q=W.multiply((-1/sd)[:,None]).tocsc(); qvec=Q@fv; qconst=np.asarray(Q.sum(axis=1)).ravel(); normmax=float(np.asarray(abs(Q).sum(axis=1)).max()); th=float(np.sort(np.load(P/'calibration.npz')['maximum'])[-100]); widths=spec['widths_deg']; lam=np.array(spec['lambda_full_sky']); n=spec['n']; A=spec['A_uK']; prior=np.load(ROOT/'direct_partial.npz'); prior_m=prior['maxima']; prior_c=prior['counts'];
profiles=[]
for w,r in zip(widths,freeze['radii_deg']):
 t=np.load(P/f'template_sigma_{w:.1f}.npz'); x=t['theta']; y=t['temperature_per_intrinsic_uK']; idx=x>np.radians(30); c=np.linalg.lstsq(np.column_stack([np.ones(sum(idx)),np.cos(x[idx])]),y[idx],rcond=None)[0];res=y-c[0]-c[1]*np.cos(x); step=x[1]-x[0]; tail=float(abs(res[x>=np.radians(r)-step]).max()); err=normmax*A*(tail+abs(c[1])*step**2/8+1e-13); profiles.append((x,y,res,c,2*np.sin(np.radians(r)/2),err));print('width',w,'per_source_error_bound',err,'tail',tail,flush=True)

def source(v,j):
 x,y,res,c,r,err=profiles[j]; inds=np.asarray(tree.query_ball_point(v,r),dtype=int); theta=np.arccos(np.clip(fv[inds]@v,-1,1)); local=np.interp(theta,x,res);return A*(c[0]*qconst+c[1]*(qvec@v)+Q[:,inds]@local)

# Check all archived single-injection replay scores, using first 16 samples as frozen.
inj=np.load(P/'injection_trials.npz'); loc=np.load(P/'injection_positions.npy'); qa=[]
for i in range(16):
 bg=std(s.batch(inj['seed'][i:i+1]))[:,0]
 for j,w in enumerate(widths):
  z=bg+source(loc[i],j); qa.append(abs(z.max()-inj['maximum'][i,j+1,-1]))
assert max(qa)<1e-8, max(qa)
print('single replay error',max(qa),flush=True)
maxima=np.empty((n,len(widths),len(lam)));counts=np.empty((n,len(lam)),int);clock=time.monotonic(); replayerr=0.; direct_ambig=0; old=0
for start in range(0,n,16):
 stop=min(start+16,n); bgs=std(s.batch(np.arange(spec['seed_background']+start,spec['seed_background']+stop,dtype=np.int64)))
 for i in range(start,stop):
  rng=np.random.default_rng(spec['seed_population']+i); K=np.cumsum(rng.poisson(np.diff(lam,prepend=0))); counts[i]=K; count=K[-1]; bg=bgs[:,i-start]; maxima[i,:,0]=bg.max()
  if count==0: maxima[i,:,:]=bg.max(); continue
  z=rng.uniform(-1,1,count); phi=rng.uniform(0,2*np.pi,count); st=np.sqrt(1-z*z);pos=np.column_stack([st*np.cos(phi),st*np.sin(phi),z]);
  for j,w in enumerate(widths):
   response=np.zeros(len(bg)); values=[bg.max()]; u,inv=np.unique(K,return_inverse=True); needed=set(u[1:].tolist())
   for k,v in enumerate(pos,1):
    response+=source(v,j)
    if k in needed:
     score=float((bg+response).max()); bound=k*profiles[j][-1]
     if abs(score-th)<=bound:
      x,y,*_=profiles[j]; theta=np.arccos(np.clip(fv@pos[:k].T,-1,1)); score=float((bg+std((A*np.interp(theta,x,y).sum(axis=1))[:,None])[:,0]).max());direct_ambig+=1
     values.append(score)
   maxima[i,j]=np.asarray(values)[inv]
  if i<old:
   assert np.array_equal(K,prior_c[i]); e=float(abs(maxima[i]-prior_m[i]).max());replayerr=max(replayerr,e); assert e<1e-8, (i,e);assert np.array_equal(maxima[i]<=th,prior_m[i]<=th)
 if stop%64==0 or stop==n: print('POP',stop,'of',n,'seconds',round(time.monotonic()-clock,1),'direct_replay_maxerr',replayerr,flush=True)
 np.savez_compressed(ROOT/'population_trials_set2.npz',maxima=maxima[:stop],counts=counts[:stop],lambda_full_sky=lam,widths_deg=widths,threshold=th)
rows=[]; alpha_mc=.025/(len(widths)*(len(lam)-1))
for j,w in enumerate(widths):
 for h,l in enumerate(lam):
  k=int(np.sum(maxima[:,j,h]<=th)); up=lambda a:1. if k==n else float(beta.ppf(1-a,k+1,n-k)); rows.append(dict(sigma_deg=w,A_uK=A,lambda_full_sky=int(l),no_detection=k,n=n,p_no_detection=k/n,p_add_one=(k+1)/(n+1),upper95=up(.05),upper_simultaneous=up(alpha_mc),exclude_nominal=bool((k+1)/(n+1)<.05),exclude_conservative=bool(l>0 and up(alpha_mc)<.025)))
result=dict(prereg_sha256=sha(ROOT/'PRE_REGISTRO_POP.json'),accel_sha256=sha(p),threshold=th,direct_replay_n=old,direct_replay_maxerr=replayerr,single_injection_replay_error=max(qa),per_source_bound=[a[-1] for a in profiles],direct_ambiguous_count=direct_ambig,rows=rows,elapsed_s=time.monotonic()-clock)
(ROOT/'population_results_set2.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2),flush=True)
