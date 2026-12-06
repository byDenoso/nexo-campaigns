"""Retrieve the candidate join. Never overwrite an existing catalogue or save a partial response."""
import argparse, io, subprocess, sys
from pathlib import Path
import requests, pandas as pd
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--endpoint',default='https://gea.esac.esa.int/tap-server/tap/sync');p.add_argument('--timeout',default=120,type=float);a=p.parse_args();here=Path(__file__).parent
if a.output.exists():sys.exit('Output already exists.')
try:
 r=requests.post(a.endpoint,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',MAXREC=100000,QUERY=(here/'full_sample.adql').read_text()),timeout=a.timeout);r.raise_for_status(); x=pd.read_csv(io.BytesIO(r.content),dtype={'source_id':'int64'});required={'source_id','ra','dec','pmra','pmdec','pmra_error','pmdec_error','pmra_pmdec_corr','probability_m31'}
 if not required.issubset(x.columns) or len(x)!=52190 or x.source_id.nunique()!=len(x):raise ValueError(f'Unexpected schema or sample: {len(x)} rows; {list(x.columns)}; do not identify with the published sample.')
 with a.output.open('xb') as f:f.write(r.content)
 subprocess.run([sys.executable,str(here/'check_full.py'),str(a.output)],check=True)
except (requests.RequestException,ValueError) as e:sys.exit(str(e))
