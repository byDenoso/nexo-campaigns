"""E9: CLASS 3.4.5 side, l_max_scalars=3000. precision 'std' or 'hp'. Usage: class_side.py outdir case..."""
import numpy as np,sys,os
from classy import Class
out=sys.argv[1]; sel=sys.argv[2:]
base={'output':'tCl,pCl,lCl,mPk','lensing':'yes','l_max_scalars':3000,'h':0.6736,'omega_b':0.02237,'omega_cdm':0.12,'A_s':2.1e-9,'n_s':0.9649,'tau_reio':0.0544,'YHe':0.245,'non linear':'halofit','recombination':'recfast','P_k_max_h/Mpc':6.0,'z_pk':'0,0.5,2'}
nu=lambda m,N:{'N_ncdm':1,'m_ncdm':m,'N_ur':N-1.0132,'T_ncdm':0.71611}
hp={'ur_fluid_approximation':3,'radiation_streaming_approximation':3,'l_max_ur':150,'tol_perturbations_integration':1e-6}
cases={'a':nu(0.06,3.046),'b':{**nu(0.06,3.046),'Omega_Lambda':0,'w0_fld':-0.9,'wa_fld':0.1,'use_ppf':'yes','cs2_fld':1.0},'c':{**nu(0.06,3.046),'Omega_k':-0.01},'d':nu(0.30,3.046),'e':nu(0.06,3.5)}
for k in list(cases): cases[k+'_hp']={**cases[k],**hp}
T=2.7255e6
for k in sel:
    c=Class();c.set({**base,**cases[k]});c.compute();cl=c.lensed_cl(3000);kh=np.logspace(-3,np.log10(5.0),400);h=c.h()
    pkn=np.array([[c.pk(kk*h,zz)*h**3 for kk in kh] for zz in (2.0,0.5,0.0)]);pkl=np.array([[c.pk_lin(kk*h,zz)*h**3 for kk in kh] for zz in (2.0,0.5,0.0)])
    der=c.get_current_derived_parameters(['rs_d','Neff'])
    np.savez(os.path.join(out,f'class_{k}.npz'),tt=cl['tt']*T**2,ee=cl['ee']*T**2,te=cl['te']*T**2,rs=der['rs_d'],neff=der['Neff'],kh=kh,pknl=pkn,pklin=pkl);print(k,der,flush=True);c.struct_cleanup();c.empty()
