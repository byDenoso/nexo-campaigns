"""E9: CAMB 1.6.6 side. Compute to lmax=3000, compare later on 30..2500. Usage: camb_side.py outdir case..."""
import camb,numpy as np,sys,os
out=sys.argv[1]; sel=sys.argv[2:]
def mk(omk=0.0,w=None,mnu=0.06,nnu=3.046,boost=1.0,default_nl=False):
    p=camb.CAMBparams();p.set_cosmology(H0=67.36,ombh2=0.02237,omch2=0.12,tau=0.0544,mnu=mnu,YHe=0.245,nnu=nnu,omk=omk)
    if w: p.set_dark_energy(w=w[0],wa=w[1],dark_energy_model='ppf')
    p.InitPower.set_params(As=2.1e-9,ns=0.9649);p.set_for_lmax(3000,lens_potential_accuracy=1);p.NonLinear=camb.model.NonLinear_both
    if not default_nl: p.NonLinearModel.set_params(halofit_version='takahashi')
    p.set_accuracy(AccuracyBoost=boost,lAccuracyBoost=boost,lSampleBoost=boost)
    p.set_matter_power(redshifts=[2.0,0.5,0.0],kmax=6.0,nonlinear=True);return p
cases={}
for b in (1.0,2.0):
    t=f'_b{int(b)}'
    cases['a'+t]=dict(boost=b);cases['b'+t]=dict(w=(-0.9,0.1),boost=b);cases['c'+t]=dict(omk=-0.01,boost=b)
    cases['d'+t]=dict(mnu=0.30,boost=b);cases['e'+t]=dict(nnu=3.5,boost=b)
cases['a_hm']=dict(default_nl=True)
for k in sel:
    p=mk(**cases[k]);r=camb.get_results(p);c=r.get_lensed_scalar_cls(CMB_unit='muK',raw_cl=True)[:,:4]
    kh,z,pk=r.get_matter_power_spectrum(minkh=1e-3,maxkh=5.0,npoints=400)
    pl=camb.get_matter_power_interpolator(p,nonlinear=False,hubble_units=True,k_hunit=True,kmax=5.0,zmax=2.1)
    lin=np.array([pl.P(zz,kh) for zz in z])
    np.savez(os.path.join(out,f'camb_{k}.npz'),cl=c,rdrag=r.get_derived_params()['rdrag'],kh=kh,z=z,pknl=pk,pklin=lin);print(k,flush=True)
