import camb,numpy as np,sys
cases={'a':dict(),'b':dict(w0=-0.9,wa=0.1),'c':dict(omk=-0.01)}
for k,x in cases.items():
    p=camb.CAMBparams()
    p.set_cosmology(H0=67.36,ombh2=0.02237,omch2=0.12,tau=0.0544,mnu=0.06,YHe=0.245,nnu=3.046,omk=x.get('omk',0.0))
    if 'w0' in x: p.set_dark_energy(w=x['w0'],wa=x['wa'],dark_energy_model='ppf')
    p.InitPower.set_params(As=2.1e-9,ns=0.9649);p.set_for_lmax(2500,lens_potential_accuracy=1);p.NonLinear=camb.model.NonLinear_both
    r=camb.get_results(p);c=r.get_lensed_scalar_cls(CMB_unit='muK',raw_cl=True)[:,:4]
    np.savez(f'camb_{k}.npz',cl=c,rdrag=r.get_derived_params()['rdrag'],H0=r.hubble_parameter(0))
    print(k,r.get_derived_params()['rdrag'])
