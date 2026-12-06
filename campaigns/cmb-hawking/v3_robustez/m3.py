import os as _os
_ROOT=_os.path.abspath(_os.path.join(_os.path.dirname(__file__),'..'))+'/'
_HERE=_os.path.dirname(_os.path.abspath(__file__))+'/'
_PLANCK=_os.environ.get('PLANCK_DIR','planck')+'/'
_WORK=_os.environ.get('WORK_DIR','work')+'/'
import sys, numpy as np, healpy as hp, json
from scipy import sparse
PK=_ROOT; sys.path.insert(0,PK)
import synthesis as S
P=S.P; L=300
W=sparse.load_npz(P/'kernel.npz'); sd=np.load(P/'training.npz')['standard_deviation']
loc=np.load(P/'injection_positions.npy'); fv128=S.vectors(128)
bl=hp.gauss_beam(np.radians(2.0),lmax=L); pw=hp.pixwin(128,lmax=L)
out={}
for w in (1.0,2.0):
    t=np.load(P/f'template_sigma_{w:.1f}.npz'); th_t,y_t=t['theta'],t['temperature_per_intrinsic_uK']
    ra=[];rt=[]
    for i in range(100):
        v=loc[i]; vec=np.array(hp.pix2vec(512,np.arange(hp.nside2npix(512)))).T
        th=np.arccos(np.clip(vec@v,-1,1)); spot=400*np.exp(-th**2/(2*np.radians(w)**2))
        alm=hp.map2alm(spot,lmax=L,iter=1)
        ma=hp.alm2map(hp.almxfl(alm,bl),128,lmax=L); mb=hp.alm2map(hp.almxfl(alm,bl*pw),128,lmax=L)
        za=-(W@ma)/sd; zb=-(W@mb)/sd
        zt=-(W@(400*np.interp(np.arccos(np.clip(fv128@v,-1,1)),th_t,y_t)))/sd
        ra.append(zb.max()/za.max()); rt.append(za.max()/zt.max())
    out[f'sigma{w}']=dict(ratio_pixwin_median=float(np.median(ra)),ratio_pixwin_min=float(np.min(ra)),ratio_analytic_to_template_median=float(np.median(rt)),ratio_analytic_to_template_min=float(np.min(rt)),ratio_analytic_to_template_max=float(np.max(rt)))
    print(w,out[f'sigma{w}'],flush=True)
json.dump(out,open(_HERE+'resultado_M3.json','w'),indent=1)
