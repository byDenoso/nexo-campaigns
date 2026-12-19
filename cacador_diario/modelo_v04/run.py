import sys, hashlib, json; sys.path.insert(0, '.')
import pandas as pd, numpy as np, requests
from concurrent.futures import ThreadPoolExecutor
from feat import feats_from_detections, NOMES
b = pd.read_csv('/tmp/bts.csv')
P = b[b.type.str.contains('SLSN|TDE|IIn|Ibn|Icn|CSM|FBOT', na=False)]; N = b[b.type.isin(['SN Ia','SN Ia-91T','SN II','SN IIP','SN IIb','SN Ib','SN Ic'])]
L = pd.concat([P.sample(min(300, len(P)), random_state=11).assign(pos=1), N.sample(600, random_state=11).assign(pos=0)])[['ZTFID','type','pos']]
def get(oid):
    for _ in range(3):
        try: return oid, pd.DataFrame(requests.get(f"https://api.alerce.online/ztf/v1/objects/{oid}/detections", timeout=60).json())
        except Exception: pass
    return oid, None
with ThreadPoolExecutor(6) as ex: R = list(ex.map(get, L.ZTFID))
rows, falha = [], 0
for oid, d in R:
    if d is None or d.empty: falha += 1; continue
    f = feats_from_detections(d)
    if f: rows.append(dict(ZTFID=oid, **f))
F = pd.DataFrame(rows).merge(L, on='ZTFID'); F['grupo'] = F.ZTFID.apply(lambda s: 'A' if int(hashlib.sha1(s.encode()).hexdigest()[-1], 16) % 2 == 0 else 'B')
F.to_csv('features.csv', index=False)
print("baixa falhou", falha, "| com features", len(F), F.groupby(['grupo','pos']).size().to_dict())
