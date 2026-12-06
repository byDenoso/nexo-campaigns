from pathlib import Path
import hashlib,json,csv
import numpy as np
from scipy.stats import beta,binom
from scipy.optimize import brentq
R=Path(__file__).parent; P=R/'cmb_work/hawking_power'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
base=json.loads((R/'PRE_REGISTRO_POP.json').read_text()); assert sha(R/'PRE_REGISTRO_POP.json')==json.loads((R/'population_results.json').read_text())['prereg_sha256']
for f,h in base['input_sha256'].items(): assert sha(P/f)==h,f
for f,h in base['source_sha256'].items(): assert sha(R/f)==h,f
acc=json.loads((R/'ACCEL_IMPLEMENTATION.json').read_text());assert sha(R/'accelerated.py')==acc['code_sha256'];assert sha(R/'direct_partial.npz')==acc['prior_checkpoint_sha256']
# Independently count all no-detections, invert binomial lower-tail CDF for CP upper,
# rather than using beta quantiles; check Poisson sample means and threshold.
results=[]; qa={};cut=float(sorted(np.load(P/'calibration.npz')['maximum'])[-100]);assert cut==4.8262960914658395
for prefix,filename in [('population','population_trials.npz'),('narrow','narrow_trials.npz')]:
 result=R/f'{prefix}_results.json'
 if not result.exists():continue
 r=json.loads(result.read_text()); z=np.load(R/filename); mm=z['maxima'];
 if prefix=='narrow':
  spec=json.loads((R/'PRE_REGISTRO_NARROW.json').read_text()); assert sha(R/'PRE_REGISTRO_NARROW.json')==r['prereg_sha256']; assert sha(R/'narrow.py')==spec['code_sha256'];
  for f,h in spec['input_sha256'].items():assert sha(P/f)==h,f
  mm=mm[:,None,:]; widths=[.5]
 else:widths=base['widths_deg']
 assert len(mm)==600 and float(z['threshold'])==cut and np.all(np.isfinite(mm));N=len(mm); ntest=len(widths)*(len(z['lambda_full_sky'])-1)
 counts=z['counts'];lam=z['lambda_full_sky']; assert (counts[:,0]==0).all() and (np.diff(counts,axis=1)>=0).all()
 qa[prefix]={'N':N,'mean_source_counts':counts.mean(0).tolist(),'source_count_variances':counts.var(0,ddof=1).tolist(),'detection_reversal_counts':((mm[:,:,:-1]>cut)&(mm[:,:,1:]<=cut)).sum(0).tolist(),'max_CP_disagreement':0.}
 for row in r['rows']:
  j=widths.index(row['sigma_deg']);h=list(lam).index(row['lambda_full_sky']);k=sum(float(t)<=cut for t in mm[:,j,h]); assert k==row['no_detection'];
  cdf=lambda p,a:binom.cdf(k,N,p)-a
  up=1. if k==N else brentq(lambda p:cdf(p,.025/ntest),0.,1.,xtol=1e-14);up95=1. if k==N else brentq(lambda p:cdf(p,.05),0.,1.,xtol=1e-14)
  e=max(abs(up-row['upper_simultaneous']),abs(up95-row['upper95']));qa[prefix]['max_CP_disagreement']=max(qa[prefix]['max_CP_disagreement'],e);assert e<1e-10
  assert row['exclude_conservative']==(row['lambda_full_sky']>0 and up<.025)
  assert row['exclude_nominal']==((k+1)/(N+1)<.05)
  # Use an optional stronger correction across all three width families (24 nonzero grid cells).
  global_up=1. if k==N else brentq(lambda p:cdf(p,.025/24),0.,1.,xtol=1e-14)
  results.append({**row,'upper_MC_all_24_cells':global_up,'exclude_conservative_all_24_cells':row['lambda_full_sky']>0 and global_up<.025})
# Recount single injections with same global threshold + localization.
injs=np.load(P/'injection_trials.npz');f=len(np.load(P/'kernel_geometry.npz')['common_centers'])/49152;rows=[]
for j,w in enumerate(injs['intrinsic_sigma_deg']):
 for h,A in enumerate(injs['intrinsic_amplitude_uK']):
  k=int(np.sum((injs['maximum'][:,j,h]>cut)&(injs['separation_deg'][:,j,h]<=max(1.,2*w))));N=len(injs['maximum']);e=k/N;lo=0. if k==0 else float(beta.ppf(.025,k,N-k+1)); rows.append(dict(sigma_deg=float(w),A_uK=int(A),recovered=k,n=N,efficiency=e,coverage=f,efficiency_lower97_5=lo,mean_limit95_independent_thinning=None if not e else float(-np.log(.05)/(f*e)),mean_limit95_conservative_independent_thinning=None if not lo else float(-np.log(.025)/(f*lo))))
qa['source_coverage']=f
(R/'QA_POP.json').write_text(json.dumps(qa,indent=2)+'\n')
for name,rr in [('POPULATION_LIMITS.csv',results),('ANALYTIC_LIMITS.csv',rows)]:
 with (R/name).open('w') as file:
  writer=csv.DictWriter(file,fieldnames=list(rr[0]));writer.writeheader();writer.writerows(rr)
print(json.dumps(qa,indent=2));print('all-family conservative tested cells:',[(r['sigma_deg'],r['lambda_full_sky']) for r in results if r['exclude_conservative_all_24_cells']]);
