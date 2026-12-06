import os as _os
_ROOT=_os.path.abspath(_os.path.join(_os.path.dirname(__file__),'..'))+'/'
_HERE=_os.path.dirname(_os.path.abspath(__file__))+'/'
_PLANCK=_os.environ.get('PLANCK_DIR','planck')+'/'
_WORK=_os.environ.get('WORK_DIR','work')+'/'
import numpy as np, healpy as hp
from scipy import sparse
P = _ROOT+'cmb_work/hawking_power/'
W = sparse.load_npz(P + 'kernel.npz'); sd = np.load(P + 'training.npz')['standard_deviation']
g = np.load(P + 'kernel_geometry.npz'); cid = g['center_id']; aw = g['annulus_width']
T = np.sort(np.load(P + 'calibration.npz')['maximum'])[-100]
m = hp.read_map(_PLANCK+'COM_CMB_IQU-smica_2048_R3.00_full.fits', field=0, dtype=np.float64)
alm = hp.map2alm(m, lmax=300, iter=0)
m128 = hp.alm2map(hp.almxfl(alm, hp.gauss_beam(np.radians(2.0), lmax=300) / hp.gauss_beam(np.radians(5/60), lmax=300)), 128, lmax=300) * 1e6
z = -(W @ m128) / sd
print('T', T, 'zmax', z.max(), 'z quantiles (50,90,99,99.9%) over all rows:', np.round(np.quantile(z, [.5, .9, .99, .999]), 2))
for th, ph, eps in [(2.219, 0.012, 0.02), (0.204, 2.405, 0.03), (0.204, 2.405, 0.02)]:
    pix = hp.ang2pix(64, th, ph)
    rows = np.flatnonzero((cid == pix) & np.isclose(aw, eps))
    # also neighbours (nearest 9 centres) to allow for grid offset
    nb = np.r_[pix, hp.get_all_neighbours(64, pix)]
    rows_nb = np.flatnonzero(np.isin(cid, nb) & np.isclose(aw, eps))
    zr = z[rows] if len(rows) else np.array([np.nan])
    print(f'An et al. centre ({th},{ph}) eps={eps}: pix64={pix}, row in search={rows.tolist()}, z={np.round(zr,3).tolist()}, max z over 3x3 neighbours={np.round(z[rows_nb].max(),3) if len(rows_nb) else None}, rank among rows: top {100*(z>zr.max()).mean():.2f}%')
for r in (26297, 35852, 424):
    print('row', r, 'z', round(z[r], 3), 'rows with larger z:', int((z > z[r]).sum()), 'of', len(z), '; distinct centres with larger z:', len(np.unique(cid[z > z[r]])))
cal = np.load(P + 'calibration.npz')['maximum']
print('fraction of null T_max above 3.739:', (cal > 3.739).mean())
