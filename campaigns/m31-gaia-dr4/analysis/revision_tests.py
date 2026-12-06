"""Run from any directory with original m31_dr4_letter_repro adjacent to this directory."""
from pathlib import Path
import sys,json
import numpy as np, pandas as pd
from scipy.special import logsumexp,ndtri
from scipy.optimize import minimize
from scipy.spatial.distance import cdist
from scipy.stats import qmc,chi2,beta
from scipy.optimize._numdiff import approx_derivative
HERE=Path(__file__).resolve().parent; ROOT=HERE.parent/'m31_dr4_letter_repro'; sys.path.insert(0,str(ROOT/'scripts'))
import m31pm as m
from qso_zero_point_crf4 import zero_point_from_means
O={}; D=ROOT/'data'; expected=lambda f:json.loads((ROOT/'expected'/f).read_text()); bias=np.array(expected('pm_dr4.json')['bias']['mean']);
def jdump(v):return np.asarray(v).tolist()
def load(color):
 d=pd.read_csv(D/f'dr4_{color}_sample.csv'); assert d.source_id.is_unique
 return d

def fit(d,free=False,field='both',factor=1.,ret_weights=False):
 s=d[d.field=='in']; b=d[d.field!='in'] if field=='both' else d[d.field==field]; xy=np.column_stack(m.tangent_plane(s.ra,s.dec)); R=np.column_stack(m.model_disk(*xy.T)); y=s[['pmra','pmdec']].to_numpy()*1000; sig=s[['pmra_error','pmdec_error']].to_numpy()*1000; rho=s.pmra_pmdec_corr.to_numpy(); assert np.all(sig>0) and np.all(abs(rho)<1)
 eta,cm,cs=m.contaminants(*(1000*b[['pmra','pmdec']].to_numpy().T),len(s)); eta=min(.95,factor*eta*(2 if field!='both' else 1)); bgv=sig**2+np.array(cs)**2; gb=-.5*(np.sum((y-cm)**2/bgv,axis=1)+np.log(bgv.prod(1)))+np.log(eta)
 c=np.zeros((len(s),2,2)); c[:,0,0]=sig[:,0]**2; c[:,1,1]=sig[:,1]**2; c[:,0,1]=c[:,1,0]=rho*sig.prod(1); P=np.linalg.inv(c); lp=-.5*np.linalg.slogdet(c)[1]+np.log1p(-eta)
 A=np.broadcast_to(np.eye(2),(len(s),2,2)); A=np.concatenate([A,(R/250)[:,:,None]],axis=2) if free else A; y0=y if free else y-R
 def parts(x):
  res=y0-np.einsum('nij,j->ni',A,x); Pr=np.einsum('nij,nj->ni',P,res); lf=lp-.5*np.sum(res*Pr,1); l=np.logaddexp(lf,gb); u=np.exp(lf-l); return -l.sum(),-np.einsum('n,nji,nj->i',u,A,Pr),u
 opt=minimize(lambda t:parts(t)[:2],np.r_[30.,-26.,250.][:A.shape[2]],jac=True,method='BFGS',tol=1e-7); th=opt.x; h=approx_derivative(lambda x:parts(x)[1],th,method='3-point'); cov=np.linalg.inv((h+h.T)/2); assert np.linalg.eigvalsh(cov).min()>0 and abs(parts(th)[1]).max()<1e-5
 out=dict(N=len(s),Noff=len(b),eta=eta,theta=th,cov=cov,SE=np.sqrt(cov.diagonal()),nll=parts(th)[0],cm=cm)
 if ret_weights:
  P0=P*parts(th)[2][:,None,None]; W=np.linalg.inv(P0.sum(0))@P0;return out,xy,W
 return out

def pair(a,b):
 delta=b['theta'][:2]-a['theta'][:2]; cov=b['cov'][:2,:2]+a['cov'][:2,:2]; q=delta@np.linalg.solve(cov,delta);return dict(delta=delta,se=np.sqrt(np.diag(cov)),Q=q,p=chi2.sf(q,2))
blue,red=map(load,('blue','red')); assert set(blue.source_id).isdisjoint(red.source_id); tb,xy,W=fit(blue,ret_weights=True);tr=fit(red); fits={};
for mode,kwargs in [('fixed',{}),('free',{'free':True}),('nw',{'field':'out_nw'}),('se',{'field':'out_se'}),('half',{'factor':.5}),('double',{'factor':2.})]:
 a,b=fit(blue,**kwargs),fit(red,**kwargs); fits[mode]=dict(blue=a,red=b,contrast=pair(a,b));
O['fits']=fits; O['anchor_maxerr']=max(abs(tb['theta']-np.array([27.31662370664563,-27.87937470260981])));assert O['anchor_maxerr']<.1
q=pd.read_csv(D/'dr4_liao_quasars.csv'); assert q.source_id.is_unique;q=q[(abs(q.pmra/q.pmra_error)<5)&(abs(q.pmdec/q.pmdec_error)<5)]; pos=np.column_stack(m.tangent_plane(q.ra,q.dec)); u=1000*q[['pmra','pmdec']].to_numpy(); err=1000*q[['pmra_error','pmdec_error']].to_numpy(); w=err**-2; wq=w/w.sum(0); z=(u*wq).sum(0); base=np.diag(1/w.sum(0));sector={};
for n in [4,8,12]:
 ix=(np.arctan2(pos[:,1],pos[:,0])%(2*np.pi)*n/(2*np.pi)).astype(int);loo=np.stack([np.average(u[ix!=j],axis=0,weights=w[ix!=j]) for j in range(n)]); C=(n-1)/n*(loo-loo.mean(0)).T@(loo-loo.mean(0)); sector[n]=dict(count=np.bincount(ix),cov=C,se=np.sqrt(C.diagonal()),loo=loo)
O['quasars']=dict(N=len(q),zp=z,neff=1/(wq*wq).sum(0),formal=np.sqrt(np.diag(base)),sectors=sector); QW=np.array([np.diag(row) for row in wq]);Wfull=np.concatenate([W,-QW]); assert abs(Wfull.sum(0)).max()<1e-10
posall=np.vstack([xy,pos]);dist=cdist(posall,posall);syst={};
for ell in [.25,1,4]:
 K=np.exp(-dist/ell); cs=np.einsum('iab,ij,jcb->ac',Wfull,K,Wfull,optimize=True); cq=np.einsum('iab,ij,jcb->ac',QW,K[len(W):,len(W):],QW,optimize=True); syst[str(ell)]={str(A):{'differential':np.sqrt(np.diag(tb['cov']+base+A*A*cs)), 'qso_only':np.sqrt(np.diag(tb['cov']+base+A*A*cq))} for A in [0,5,10,20]}
O['field_sensitivity']=syst; apert=json.loads((D/'crf4_aperture_means.json').read_text()); zc,cr,cj=zero_point_from_means(apert['means'],apert['leave_one_sector_out']); paths={'EDR3':(np.array([48.9,-36.9]),np.diag(np.array([10.5,8.1])**2)),'local':(tb['theta']-z-bias,tb['cov']+base),'CRF4':(tb['theta']-zc-bias,tb['cov']+cr+cj),'local_JK8':(tb['theta']-z-bias,tb['cov']+sector[8]['cov'])}; Z=ndtri(qmc.Sobol(2,scramble=True,seed=4025).random_base2(18));vout={}
for k,(v,c) in paths.items():
 c=c+np.diag(np.array(m.SUN_ERR)**2); vel=m.K*np.linalg.norm(v-m.SUN+Z@np.linalg.cholesky(c).T,axis=1);n=np.linalg.norm(v-m.SUN)*m.K; qtest=(v-m.SUN)@np.linalg.solve(c,v-m.SUN);vout[k]=dict(pm=v,cov_helio=c-np.diag(np.array(m.SUN_ERR)**2),norm=n,std=vel.std(),mean=vel.mean(),q=np.percentile(vel,[16,50,84]),q_half=np.percentile(vel[:2**17],[16,50,84]),radial_p=chi2.sf(qtest,2));
O['velocities']=vout; O['orbits']={}
for f in sorted((ROOT/'expected/orbits').glob('compact*.npz')):
 a=np.load(f);rs=a['rmin'];t=a['tmerge_20'];assert len(rs)==10000 and np.array_equal(rs<20,np.isfinite(t)); k=(rs<20).sum(); O['orbits'][f.stem[8:]]=dict(count={str(r):int((rs<r).sum()) for r in [10,20,50]},f20=k/len(rs),CI95=beta.ppf([.025,.975],[k,k+1],[len(rs)-k+1,len(rs)-k]),conditional_t=np.median(t[np.isfinite(t)]));
(HERE/'tests.json').write_text(json.dumps(O,default=jdump,indent=2));
for k,v in fits.items():print(k,'B',v['blue']['theta'],'R',v['red']['theta'],'SE',v['red']['SE'],'contrast',v['contrast']);
print('qso',[(n,sector[n]['se']) for n in sector],'field',syst['1']['10']);print('vel',[(k,v['q']) for k,v in vout.items()]);print('orbits',O['orbits'])
