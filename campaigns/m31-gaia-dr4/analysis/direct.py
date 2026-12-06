from orbit_inputs import *
from scipy.stats import beta
import tempfile,subprocess,os
out=H/'direct.json'; obj={}; data={}
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);exe=p/'orbit';subprocess.run(['g++','-std=c++17','-O3','-fopenmp',str(H/'orbit.cc'),'-o',str(exe)],check=True)
 for tag in ['GC26full_S25','DR4local_S25','DR4crf4_S25','DR4local_W26','DR4crf4_W26']:
  cfg,S,arc,ver=parents(tag);mu,sd=np.array(list(cfg['m31_pm'].values())).T;y=np.column_stack([S['m31_pmra'],S['m31_pmdec']]);z=(y-mu)/sd
  for law in ['original']+laws(tag):
   if law=='original': y1=y
   elif law=='asym':y1=mu+z*np.where(z>0,hi,lo)
   else:
    v,c=pars(law);y1=v+z@np.linalg.cholesky(c).T
   S['m31_pmra'],S['m31_pmdec']=y1.T; X,V,M,C=ic(cfg,S);arr=np.column_stack([X.reshape(-1,12),V.reshape(-1,12),M,C]);arr.tofile(p/'in'); lab=tag+'/'+law
   def integrate(n,dt):
    subprocess.run([str(exe),str(n),str(dt),str(p/'in'),str(p/'out')],check=True,env=dict(os.environ,OMP_NUM_THREADS=os.environ.get('OMP_NUM_THREADS','4')));return np.fromfile(p/'out')
   n=1024 if law=='original' else 10000; t=integrate(n,.001);hit=np.isfinite(t);k=int(hit.sum());ot=arc['tmerge_20'][:n];stat=dict(N=n,k=k,f20=k/n,mcse=np.sqrt((k/n)*(1-k/n)/n),ci95=[0. if k==0 else beta.ppf(.025,k,n-k+1),1. if k==n else beta.ppf(.975,k+1,n-k)],upper95_one=1 if k==n else beta.ppf(.95,k+1,n-k),median_time=float(np.median(t[hit])) if k else None)
   if law=='original':
    discrep=int(np.sum(hit!=np.isfinite(ot)));stat['n_disagree_archive']=discrep;stat['max_time_error_gyr']=float(np.max(abs(t[hit]-ot[hit]))) if k else 0;assert discrep==0 and stat['max_time_error_gyr']<=.002,(lab,stat)
   else:
    t2=integrate(512,.0005);stat['n_dt_check']=len(t2);stat['disagree_dt']=int(np.sum(np.isfinite(t2)!=hit[:len(t2)]));stat['hits_half_dt']=int(np.isfinite(t2).sum());stat['hits_base_dt']=int(hit[:len(t2)].sum())
   print(lab,stat,flush=True);obj[lab]=stat;data[lab.replace('/','__')]=t.astype('f4');out.write_text(json.dumps(obj,indent=2));np.savez_compressed(H/'crossings.npz',**data)
