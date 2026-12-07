import camb,numpy as np
H0=67.36
def mk(omk=0.0,w=None,mnu=0.06,nnu=3.046,halofit='takahashi',boost=1.0):
    p=camb.CAMBparams();p.set_cosmology(H0=H0,ombh2=0.02237,omch2=0.12,tau=0.0544,mnu=mnu,YHe=0.245,nnu=nnu,omk=omk)
    if w: p.set_dark_energy(w=w[0],wa=w[1],dark_energy_model='ppf')
    p.InitPower.set_params(As=2.1e-9,ns=0.9649);p.set_for_lmax(2500,lens_potential_accuracy=1);p.NonLinear=camb.model.NonLinear_both
    p.NonLinearModel.set_params(halofit_version=halofit)
    p.set_accuracy(AccuracyBoost=boost,lAccuracyBoost=boost,lSampleBoost=boost)
    p.set_matter_power(redshifts=[2.0,0.5,0.0],kmax=6.0,nonlinear=True);return p
cases={'a':{},'b':dict(w=(-0.9,0.1)),'c':dict(omk=-0.01),'d':dict(mnu=0.30),'e':dict(nnu=3.5)}
for k,x in cases.items():
    p=mk(**x);r=camb.get_results(p);c=r.get_lensed_scalar_cls(CMB_unit='muK',raw_cl=True)[:,:4]
    kh,z,pk=r.get_matter_power_spectrum(minkh=1e-3,maxkh=5.0,npoints=400)
    pl=camb.get_matter_power_interpolator(p,nonlinear=False,hubble_units=True,k_hunit=True,kmax=5.0,zmax=2.1)
    lin=np.array([pl.P(zz,kh) for zz in z])
    np.savez(f'camb2_{k}.npz',cl=c,rdrag=r.get_derived_params()['rdrag'],kh=kh,z=z,pknl=pk,pklin=lin);print(k)
p=mk(boost=2.0);r=camb.get_results(p);np.savez('camb2_boost2.npz',cl=r.get_lensed_scalar_cls(CMB_unit='muK',raw_cl=True)[:,:4])
