"""Check archive integrity, all 120,000 new four-body classifications and control reproductions."""
from pathlib import Path
import numpy as np, json, hashlib
h=Path(__file__).resolve().parent; root=h.parent
for line in (root/'MANIFEST.sha256').read_text().splitlines():
 sha,p=line.split('  ',1);assert hashlib.sha256((root/p).read_bytes()).hexdigest()==sha,p
nnew=baseline=0
for fn,jfile in [('crossings.npz','direct.json'),('grid_crossings.npz','complete_grid.json')]:
 with np.load(h/fn) as arrays:
  for key,row in json.loads((h/jfile).read_text()).items():
   t=arrays[key.replace('/','__')];assert len(t)==row['N'] and np.isfinite(t).sum()==row['k'],key
   if row['N']==10000:nnew+=len(t);assert row['disagree_dt']<=2
   else:baseline+=len(t);assert row['n_disagree_archive']==0
assert (nnew,baseline)==(120000,5120)
print('PASS: package hashes; 120000 direct classifications, 5120 archival controls, all recorded half-step checks.')
