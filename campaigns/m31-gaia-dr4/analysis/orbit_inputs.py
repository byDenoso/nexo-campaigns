from pathlib import Path
import ast,json
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.stats import multivariate_normal,norm
H=Path(__file__).resolve().parent; root=H.parent/'m31_dr4_letter_repro'; orb=root/'expected/orbits'; test=json.loads((H/'tests.json').read_text()); src=ast.parse((root/'scripts/mw_m31_mc.py').read_text()); mod=ast.Module([s for s in src.body if isinstance(s,ast.FunctionDef) and s.name in ('c200','sample_inputs')],type_ignores=[]); env={'np':np,'h':.677};exec(compile(mod,'sample_inputs','exec'),env); sample=env['sample_inputs']; KMS=1.0227121650537077
rot=lambda a,t:Rotation.from_euler(a,t,degrees=True).as_matrix()
Htilt=rot('y',np.degrees(np.arcsin(.0208/8.122))); A=Htilt@rot('x',-58.5986320306)@rot('y',-28.936175)@rot('z',-266.4051)
def ic(cfg,S):
 n=len(S['m31_D']); X=np.zeros((n,4,3)); V=X.copy();dv=np.stack([S['dvsun_'+k] for k in 'xyz'],1); M=np.stack([S['M_'+k] for k in ('MW','M31','M33','LMC')],1); C=np.stack([S['c_'+k] for k in ('MW','M31','M33','LMC')],1)
 for j,g in enumerate(('m31','m33','lmc'),1):
  ra,dc=np.radians([cfg[g+'_ra'],cfg[g+'_dec']]); e=np.array([np.cos(dc)*np.cos(ra),np.cos(dc)*np.sin(ra),np.sin(dc)]); ea=np.array([-np.sin(ra),np.cos(ra),0]); ed=np.array([-np.sin(dc)*np.cos(ra),-np.sin(dc)*np.sin(ra),np.cos(dc)]); D=S[g+'_D'][:,None]; X[:,j]=(D*e)@A.T-Htilt@np.array([8.122,0,0]);vo=S[g+'_vlos'][:,None]*e+.004740470463533349*D*(S[g+'_pmra'][:,None]*ea+S[g+'_pmdec'][:,None]*ed);V[:,j]=(vo@A.T+dv+[12.9,245.6,7.78])*KMS
 return X,V,M,C

def parents(tag):
 info=json.loads((orb/f'res_{tag}.json').read_text());cfg=info['cfg'];S=sample(cfg,info['N'],np.random.default_rng(info['seed']));arc=np.load(orb/f'compact_{tag}.npz');X,V,M,C=ic(cfg,S); u=X[:,1]/np.linalg.norm(X[:,1],axis=1)[:,None]; vv=V[:,1]/KMS;vt=np.linalg.norm(np.cross(vv,u),axis=1);err=abs(arc['IC_vt']-vt).max();assert err<.002,(tag,err);return cfg,S,arc,err

def laws(tag):
 if 'full' in tag:return ['asym']
 if 'local' in tag:return ['local','local_JK8']
 if 'crf4' in tag:return ['CRF4']
 return []

lo=np.sqrt([53.,305.]);hi=np.sqrt([5.,29.]);
def pars(law):
 t=test['velocities'][law];return np.array(t['pm']),np.array(t['cov_helio'])

def run():
 o={}
 for fp in sorted(orb.glob('res_*.json')):
  tag=fp.stem[4:]; cfg,S,arc,err=parents(tag);y=np.column_stack([S['m31_pmra'],S['m31_pmdec']]);mu,sd=np.array(list(cfg['m31_pm'].values())).T; lp=norm.logpdf(y,mu,sd).sum(1); hit=arc['rmin']<20;o[tag]={'max_vt_error':err,'original':int(hit.sum())}
  for law in laws(tag):
   if law=='asym': lt=norm.logpdf(y,mu,np.where(y>mu,hi,lo)).sum(1)
   else: lt=multivariate_normal.logpdf(y,*pars(law))
   w=np.exp(lt-lp); frac=w@hit/w.sum();o[tag][law]=dict(f20=frac,mcse=np.sqrt(np.sum((w*(hit-frac))**2))/w.sum(),ESS=w.sum()**2/(w@w),event_ESS=w[hit].sum()**2/(w[hit]@w[hit]),mean_weight=w.mean())
 (H/'orbit_weights.json').write_text(json.dumps(o,indent=2));print(json.dumps(o,indent=2))
if __name__=='__main__':run()
