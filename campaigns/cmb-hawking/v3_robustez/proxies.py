import os as _os
_ROOT=_os.path.abspath(_os.path.join(_os.path.dirname(__file__),'..'))+'/'
_HERE=_os.path.dirname(_os.path.abspath(__file__))+'/'
_PLANCK=_os.environ.get('PLANCK_DIR','planck')+'/'
_WORK=_os.environ.get('WORK_DIR','work')+'/'
import numpy as np, healpy as hp, sys, os
D=_PLANCK; L=300
def load(f):
    m=hp.read_map(D+f,field=0,dtype=np.float64); m[m==hp.UNSEEN]=0; m[~np.isfinite(m)]=0; return m
def to128(m):
    alm=hp.map2alm(m,lmax=L,iter=0)
    bl=hp.gauss_beam(np.radians(2.0),lmax=L)
    return hp.alm2map(hp.almxfl(alm,bl),128,lmax=L)*1e6, alm
out={}
for name,(a,b) in {'N1':('smica_2048_R3.00_hm1','smica_2048_R3.00_hm2'),'N2':('nilc_2048_R3.00_hm1','nilc_2048_R3.00_hm2')}.items():
    n=(load(f'COM_CMB_IQU-{a}.fits')-load(f'COM_CMB_IQU-{b}.fits'))/2
    out[name],_=to128(n); print(name,out[name].std(),flush=True)
if os.path.exists(D+'full.done'):
    r=load('COM_CMB_IQU-smica_2048_R3.00_full.fits')-load('COM_CMB_IQU-nilc_2048_R3.00_full.fits')
    out['R1'],_=to128(r); print('R1',out['R1'].std())
np.savez(_WORK+'proxies128.npz',**out)
