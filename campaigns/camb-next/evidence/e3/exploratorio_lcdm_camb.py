import camb,numpy as np,json,sys
P=dict(H0=67.36,ombh2=0.02237,omch2=0.12,As=2.1e-9,ns=0.9649,tau=0.0544)
pars=camb.CAMBparams()
pars.set_cosmology(H0=P['H0'],ombh2=P['ombh2'],omch2=P['omch2'],tau=P['tau'],mnu=0.06,YHe=0.245,nnu=3.046)
pars.InitPower.set_params(As=P['As'],ns=P['ns'])
pars.set_for_lmax(2500,lens_potential_accuracy=1)
pars.NonLinear=camb.model.NonLinear_both
pars.set_accuracy(AccuracyBoost=1.0,lSampleBoost=1.0,lAccuracyBoost=1.0)
r=camb.get_results(pars)
c=r.get_lensed_scalar_cls(CMB_unit='muK',raw_cl=True)[:,:4]
d=r.get_derived_params()
np.savez('camb.npz',cl=c,rdrag=d['rdrag'],camb=camb.__version__)
print(camb.__version__,d['rdrag'],c.shape)
