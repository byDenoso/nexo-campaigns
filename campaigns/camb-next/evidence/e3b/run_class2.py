import numpy as np
from classy import Class
base={'output':'tCl,pCl,lCl,mPk','lensing':'yes','l_max_scalars':2500,'h':0.6736,'omega_b':0.02237,'omega_cdm':0.12,'A_s':2.1e-9,'n_s':0.9649,'tau_reio':0.0544,'YHe':0.245,'non linear':'halofit','recombination':'recfast','P_k_max_h/Mpc':6.0,'z_pk':'0,0.5,2'}
nu=lambda m,N: {'N_ncdm':1,'m_ncdm':m,'N_ur':N-1.0132,'T_ncdm':0.71611}
cases={'a':nu(0.06,3.046),'b':{**nu(0.06,3.046),'Omega_Lambda':0,'w0_fld':-0.9,'wa_fld':0.1,'use_ppf':'yes','cs2_fld':1.0},'c':{**nu(0.06,3.046),'Omega_k':-0.01},'d':nu(0.30,3.046),'e':nu(0.06,3.5)}
T=2.7255e6
for k,x in cases.items():
    c=Class();c.set({**base,**x});c.compute();cl=c.lensed_cl(2500);kh=np.logspace(-3,np.log10(5.0),400)
    h=c.h();pkn=np.array([[c.pk(kk*h,zz)*h**3 for kk in kh] for zz in (2.0,0.5,0.0)]);pkl=np.array([[c.pk_lin(kk*h,zz)*h**3 for kk in kh] for zz in (2.0,0.5,0.0)])
    np.savez(f'class2_{k}.npz',tt=cl['tt']*T**2,ee=cl['ee']*T**2,te=cl['te']*T**2,rs=c.get_current_derived_parameters(['rs_d'])['rs_d'],kh=kh,pknl=pkn,pklin=pkl);print(k);c.struct_cleanup();c.empty()
