from orbit_inputs import *
from scipy.stats import beta
import subprocess,os,tempfile
rows={}; archive={}
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);exe=p/'orbit';subprocess.run(['g++','-std=c++17','-O3','-fopenmp',str(H/'orbit.cc'),'-o',str(exe)],check=True)
 for name,dyn,src,rho,asy in [('EDR3_W26','DR4local_W26','EDR3_S25',0,False),('full_sym_W26','DR4local_W26','GC26full_S25',0,False),('full_asym_W26','DR4local_W26','GC26full_S25',0,True),('full_asym_rhom08_S25','DR4local_S25','GC26full_S25',-.8,True),('full_asym_rhop08_S25','DR4local_S25','GC26full_S25',.8,True)]:
  inf=json.loads((orb/f'res_{dyn}.json').read_text()); cfg=inf['cfg'];cfg['m31_pm']=json.loads((orb/f'res_{src}.json').read_text())['cfg']['m31_pm'];S=sample(cfg,10000,np.random.default_rng(inf['seed']));mu,sd=np.array(list(cfg['m31_pm'].values())).T;y=np.column_stack([S['m31_pmra'],S['m31_pmdec']]);z=(y-mu)/sd; z[:,1]=rho*z[:,0]+np.sqrt(1-rho*rho)*z[:,1];S['m31_pmra'],S['m31_pmdec']=(mu+z*(np.where(z>0,hi,lo) if asy else sd)).T
  X,V,M,C=ic(cfg,S);np.column_stack([X.reshape(-1,12),V.reshape(-1,12),M,C]).tofile(p/'in')
  def run(n,dt):
   subprocess.run([str(exe),str(n),str(dt),str(p/'in'),str(p/'out')],check=True,env=dict(os.environ,OMP_NUM_THREADS='4'));return np.fromfile(p/'out')
  t=run(10000,.001);t2=run(512,.0005);hit=np.isfinite(t);k=int(hit.sum());n=len(t);row=dict(k=k,N=n,f20=k/n,mcse=np.sqrt((k/n)*(1-k/n)/n),upper95_one=beta.ppf(.95,k+1,n-k),rho=rho,n_dt_check=512,disagree_dt=int(np.sum(hit[:512]!=np.isfinite(t2))));print(name,row,flush=True);rows[name]=row;archive[name]=t.astype('f4');(H/'complete_grid.json').write_text(json.dumps(rows,indent=2));np.savez_compressed(H/'grid_crossings.npz',**archive)
