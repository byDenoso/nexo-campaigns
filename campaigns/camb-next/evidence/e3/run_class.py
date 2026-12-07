import numpy as np
from classy import Class
base={'output':'tCl,pCl,lCl','lensing':'yes','l_max_scalars':2500,'h':0.6736,'omega_b':0.02237,'omega_cdm':0.12,'A_s':2.1e-9,'n_s':0.9649,'tau_reio':0.0544,'N_ur':2.0308,'N_ncdm':1,'m_ncdm':0.06,'T_ncdm':0.71611,'YHe':0.245,'non linear':'halofit','recombination':'recfast'}
cases={'a':{},'b':{'Omega_Lambda':0,'w0_fld':-0.9,'wa_fld':0.1,'use_ppf':'yes','cs2_fld':1.0},'c':{'Omega_k':-0.01}}
T=2.7255e6
for k,x in cases.items():
    c=Class();c.set({**base,**x});c.compute();cl=c.lensed_cl(2500)
    np.savez(f'class_{k}.npz',tt=cl['tt']*T**2,ee=cl['ee']*T**2,te=cl['te']*T**2,rs=c.get_current_derived_parameters(['rs_d'])['rs_d']);print(k);c.struct_cleanup();c.empty()
