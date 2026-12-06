"""Statistics of the Planck PR3 component-separation maps (full sky, l<=100)."""
import sys, json, numpy as np, healpy as hp
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import anomalias as A
def stats_for(path):
    m = hp.read_map(path, field=0, dtype=np.float64) * 1e6        # K_CMB -> uK, RING
    alm = hp.map2alm(m, lmax=A.LMAX, iter=3, use_pixel_weights=True)
    sig = np.radians(5 / 60) / (2 * np.sqrt(2 * np.log(2)))
    ell = A.ELL; alm = alm / np.exp(-0.5 * ell * (ell + 1) * sig ** 2)
    alm[ell < 2] = 0
    return A.all_stats(alm[None, :])[0]
if __name__ == '__main__':
    out = {}
    for name in sys.argv[2:]:
        out[name] = stats_for(f'{sys.argv[1]}/COM_CMB_IQU-{name}_2048_R3.00_full.fits').tolist(); print(name, dict(zip(A.NAMES, np.round(out[name], 5))), flush=True)
    json.dump({'names': A.NAMES, 'stats': out}, open(Path(__file__).parent / 'data_stats.json', 'w'), indent=1)
