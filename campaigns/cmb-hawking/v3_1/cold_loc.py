import os as _os
_ROOT=_os.path.abspath(_os.path.join(_os.path.dirname(__file__),'..'))+'/'
_HERE=_os.path.dirname(_os.path.abspath(__file__))+'/'
_PLANCK=_os.environ.get('PLANCK_DIR','planck')+'/'
_WORK=_os.environ.get('WORK_DIR','work')+'/'
import sys, numpy as np, healpy as hp
sys.path.insert(0, _ROOT+'anomalies'); import anomalias as A
sig = np.radians(5 / 60) / (2 * np.sqrt(2 * np.log(2))); bl = np.exp(-0.5 * A.ELL * (A.ELL + 1) * sig ** 2)
for name in ['smica', 'commander', 'nilc', 'sevem']:
    for field, lab in [(0, 'I_STOKES'), (5, 'I_STOKES_INP')]:
        m = hp.read_map(_PLANCK+f'COM_CMB_IQU-{name}_2048_R3.00_full.fits', field=field, dtype=np.float64) * 1e6
        alm = hp.map2alm(m, lmax=A.LMAX, iter=3, use_pixel_weights=True) / bl; alm[A.ELL < 2] = 0
        c = hp.alm2map(alm * A._WSM, 64, lmax=A.LMAX)
        i = int(c.argmin()); th, ph = hp.pix2ang(64, i)
        # also the variance-asymmetry axis
        print(f'{name:9s} {lab:12s} COLD min {c.min():8.2f} at (l,b)=({np.degrees(ph):6.1f},{90-np.degrees(th):6.1f})')
        del m
