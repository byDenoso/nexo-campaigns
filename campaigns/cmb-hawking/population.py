from synthesis import Sky,vectors,P
from scipy import sparse
from scipy.stats import beta, poisson
import numpy as np, json, hashlib, time
from pathlib import Path
ROOT=Path(__file__).parent
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
files=['preregister.json','kernel.npz','kernel_geometry.npz','training.npz','calibration.npz','validation.npz','injection_trials.npz','template_sigma_1.0.npz','template_sigma_2.0.npz','results.json']
spec=dict(question='Can an isotropic Poisson population of identical positive Gaussian spots escape the frozen annular-gradient maximum search?',widths_deg=[1.,2.],A_uK=400,lambda_full_sky=[0,2,3,4,5,6,8,10,12],n=600,seed_background=202612049100000,seed_population=202612049200000,threshold='original fixed 100th largest calibration max, strict >',event='no global detection, any location; no localization required for counting a sky-level rejection',population='Poisson process on full sphere, uniform independent positions, includes masked centers, exact sum of archived beam-convolved templates; coupled lambda increments, same backgrounds/positions across widths',decision='pointwise nominal p=(k+1)/(n+1); exact one-sided 95% MC upper; conservative exclusion at tested grid uses simultaneous one-sided upper with Bonferroni .025/(2*8) and upper < .025, not extrapolating to untested lambda',limit_scope='idealized Gaussian lensed TT, same observed sky and already-exposed statistics; not a physical CCC population limit; not independent data',qa='replay 32 calibration seeds + 16 original single-injection scores, tolerance 1e-8 for maxima; compare sparse combined responses with summed sparse responses; validation k at lambda=0',input_sha256={f:sha(P/f) for f in files},source_sha256={f:sha(ROOT/f) for f in ['synthesis.py','population.py']})
path=ROOT/'PRE_REGISTRO_POP.json'; payload=json.dumps(spec,indent=2,sort_keys=True)+'\n'
if path.exists(): assert path.read_text()==payload
else: path.write_text(payload)
(ROOT/'PRE_REGISTRO_POP.sha256').write_text(sha(path)+'  PRE_REGISTRO_POP.json\n');print('PRE',sha(path),flush=True)
s=Sky(); W=sparse.load_npz(P/'kernel.npz'); sd=np.load(P/'training.npz')['standard_deviation']; geom=np.load(P/'kernel_geometry.npz'); fv=vectors(128); cv=vectors(64)[geom['center_id']]; assert np.allclose(np.linalg.norm(fv,axis=1),1); orig=np.load(P/'calibration.npz'); th=float(np.sort(orig['maximum'])[-100]);
std=lambda m: -(W@m)/sd[:,None]
replay=std(s.batch(orig['seeds'][:32])).max(axis=0); err=float(np.max(abs(replay-orig['maximum'][:32]))); assert err<1e-8
inj=np.load(P/'injection_trials.npz'); loc=np.load(P/'injection_positions.npy'); templates={w:np.load(P/f'template_sigma_{w:.1f}.npz') for w in spec['widths_deg']};
qa=[]
for i in range(16):
 bg=std(s.batch(inj['seed'][i:i+1]))[:,0]; theta=np.arccos(np.clip(fv@loc[i],-1,1));
 for j,w in enumerate(spec['widths_deg']):
  t=templates[w]; signal=np.interp(theta,t['theta'],t['temperature_per_intrinsic_uK']); z=bg+400*std(signal[:,None])[:,0]; ix=int(np.argmax(z)); qa.append(abs(z[ix]-inj['maximum'][i,j+1,-1]));
assert max(qa)<1e-8; print('QA',err,max(qa),'threshold',th,flush=True)
lam=np.array(spec['lambda_full_sky']); n=spec['n']; widths=spec['widths_deg']; shape=(n,len(widths),len(lam)); maxima=np.empty(shape); counts=np.empty((n,len(lam)),int); maxerr=0.; clock=time.monotonic()
# Poisson increments and source positions all independent of Gaussian background.
for start in range(0,n,16):
 stop=min(start+16,n); bgs=std(s.batch(np.arange(spec['seed_background']+start,spec['seed_background']+stop,dtype=np.int64)))
 for i in range(start,stop):
  rng=np.random.default_rng(spec['seed_population']+i); inc=rng.poisson(np.diff(lam,prepend=0)); K=np.cumsum(inc); counts[i]=K; count=K[-1]; bg=bgs[:,i-start]; maxima[i,:,0]=bg.max()
  if count==0: maxima[i,:,:]=bg.max(); continue
  z=rng.uniform(-1,1,count); phi=rng.uniform(0,2*np.pi,count); st=np.sqrt(1-z*z); pos=np.column_stack([st*np.cos(phi),st*np.sin(phi),z]); theta=np.arccos(np.clip(fv@pos.T,-1,1));
  # Only evaluate distinct nonzero source counts (zero increments repeat a map).
  u,inv=np.unique(K,return_inverse=True); nz=u[u>0];
  for j,w in enumerate(widths):
   t=templates[w]; vals=np.interp(theta,t['theta'],t['temperature_per_intrinsic_uK']); cumulative=np.cumsum(vals,axis=1); v=std(400*cumulative[:,nz-1]); scores=(bg[:,None]+v).max(axis=0); maxima[i,j]=np.r_[bg.max(),scores][inv]
   if i<5:
    direct=400*std(vals).cumsum(axis=1)[:,nz-1]; maxerr=max(maxerr,float(np.max(abs(v-direct))))
 if stop%64==0 or stop==n: print('POP',stop,'of',n,'s',round(time.monotonic()-clock,1),flush=True)
 # save checkpoint each batch
 np.savez_compressed(ROOT/'population_trials.npz',maxima=maxima[:stop],counts=counts[:stop],lambda_full_sky=lam,widths_deg=widths,threshold=th)
assert maxerr<1e-8
rows=[]; alpha_mc=.025/(len(widths)*(len(lam)-1))
for j,w in enumerate(widths):
 for h,l in enumerate(lam):
  k=int(np.sum(maxima[:,j,h]<=th)); up=lambda a:1. if k==n else float(beta.ppf(1-a,k+1,n-k)); r=dict(sigma_deg=w,A_uK=400,lambda_full_sky=int(l),no_detection=k,n=n,p_no_detection=k/n,p_add_one=(k+1)/(n+1),upper95=up(.05),upper_simultaneous=up(alpha_mc),exclude_nominal=bool((k+1)/(n+1)<.05),exclude_conservative=bool(l>0 and up(alpha_mc)<.025)); rows.append(r)
result=dict(prereg_sha256=sha(path),threshold=th,replay_error=err,single_injection_replay_error=max(qa),linearity_error=maxerr,rows=rows,elapsed_s=time.monotonic()-clock)
(ROOT/'population_results.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2),flush=True)
