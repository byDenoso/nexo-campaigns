import json,copy,sys,time
import numpy as np
from camb_next import Experiment, SolverCache
from camb_next.engine import Session
base=json.load(open(sys.argv[1]))
def mod(path,val):
    s=copy.deepcopy(base); d=s
    for p in path[:-1]: d=d.setdefault(p,{})
    d[path[-1]]=val; return s
tests={
 'H0':mod(['cosmology','H0'],68.0),'ombh2':mod(['cosmology','ombh2'],0.0224),'omch2':mod(['cosmology','omch2'],0.121),
 'mnu':mod(['cosmology','mnu'],0.1),'tau':mod(['cosmology','tau'],0.06),'w':mod(['dark_energy','w'],-0.95),'wa':mod(['dark_energy','wa'],0.05),
 'AccuracyBoost':mod(['accuracy','AccuracyBoost'],2.0),
 'redshifts':mod(['sampling','redshifts'],[0,0.3,1.5]),'As':mod(['primordial','As'],2.2e-9),'ns':mod(['primordial','ns'],0.97),
 'halofit':mod(['halofit','halofit_version'],'takahashi'),
 'YHe':mod(['cosmology','YHe'],0.25),'nnu':mod(['cosmology','nnu'],3.3),
 'thermal_redshifts':mod(['sampling','thermal_redshifts'],[0,10,1100]),
 'identical':copy.deepcopy(base),
}
sel=sys.argv[2:] or list(tests)
for name in sel:
    s=Session(cache=SolverCache())
    try:
        r0=s.run(Experiment(base)); r1=s.run(Experiment(tests[name]))
        d=r1.manifest['diagnostics']
        same=None
        if d['cache_hit']:
            # compare with fresh uncached run
            r2=Session(cache=None).run(Experiment(tests[name]))
            same=all(np.array_equal(r1.arrays[k],r2.arrays[k]) for k in r2.arrays)
        print(f"{name:18s} layer={d['cache_layer']} hit={d['cache_hit']} arrays_equal_to_fresh={same}",flush=True)
    except Exception as e:
        print(name,'ERROR',type(e).__name__,e,flush=True)
