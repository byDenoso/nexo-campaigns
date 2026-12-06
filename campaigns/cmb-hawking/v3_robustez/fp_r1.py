import os as _os
_ROOT=_os.path.abspath(_os.path.join(_os.path.dirname(__file__),'..'))+'/'
_HERE=_os.path.dirname(_os.path.abspath(__file__))+'/'
_PLANCK=_os.environ.get('PLANCK_DIR','planck')+'/'
_WORK=_os.environ.get('WORK_DIR','work')+'/'
import sys, numpy as np, healpy as hp
from scipy import sparse
sys.path.insert(0, _ROOT); import synthesis as S
P = S.P; L = 300; D = _PLANCK
def load(f):
    m = hp.read_map(D + f, field=0, dtype=np.float64); m[m == hp.UNSEEN] = 0; return m
r = load('COM_CMB_IQU-smica_2048_R3.00_full.fits') - load('COM_CMB_IQU-nilc_2048_R3.00_full.fits')
R1 = hp.alm2map(hp.almxfl(hp.map2alm(r, lmax=L, iter=0), hp.gauss_beam(np.radians(2.0), lmax=L)), 128, lmax=L) * 1e6; del r
W = sparse.load_npz(P / 'kernel.npz'); sd = np.load(P / 'training.npz')['standard_deviation']
T = float(np.sort(np.load(P / 'calibration.npz')['maximum'])[-100])
supp = np.diff(W.tocsc().indptr) > 0
R1m = np.where(supp, R1, 0.0)
rng = np.random.default_rng(202612061900000)
reals = [R1m, -R1m]
for j in range(22):
    rot = hp.Rotator(rot=[rng.uniform(0, 360), rng.uniform(-90, 90), rng.uniform(0, 360)], inv=False)
    reals.append(rot.rotate_map_pixel(R1m))
zs = [-(W @ m) / sd for m in reals]
print('masked-then-rotated R1: z_max per realization', np.round([z.max() for z in zs], 3).tolist())
sky = S.Sky(); val = np.load(P / 'validation.npz'); seeds = val['seeds']
e0 = e1 = 0
for b in range(0, len(seeds), 50):
    z0 = -(W @ sky.batch(seeds[b:b + 50])) / sd[:, None]
    e0 += int((z0.max(0) > T).sum())
    e1 += sum(int((z0[:, i] + zs[(b + i) % 24]).max() > T) for i in range(z0.shape[1]))
print('validation exceedances: baseline', e0, ' with masked-then-rotated R1', e1)
