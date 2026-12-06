"""100,000 Gaussian null skies -> 7 statistics. Blocks of 1000, seeds 20261204500000+block."""
import sys, numpy as np
from pathlib import Path
from multiprocessing import Pool
sys.path.insert(0, str(Path(__file__).parent))
import anomalias as A
ROOT = Path(__file__).parent; OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'nulls'
OUT.mkdir(exist_ok=True)
NB, BS = 100, 1000
def work(b):
    f = OUT / f'block_{b:03d}.npy'
    if f.exists(): return b
    rng = np.random.default_rng(20261204500000 + b)
    S = np.vstack([A.all_stats(A.null_alm(rng, 250)) for _ in range(BS // 250)])
    np.save(f, S); return b
if __name__ == '__main__':
    with Pool(4) as p:
        for b in p.imap_unordered(work, range(NB)):
            print('block', b, flush=True)
    S = np.vstack([np.load(OUT / f'block_{b:03d}.npy') for b in range(NB)])
    np.save(OUT / 'null_stats_100000.npy', S); print('DONE', S.shape, flush=True)
