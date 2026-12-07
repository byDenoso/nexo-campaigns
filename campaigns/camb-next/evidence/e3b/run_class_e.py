import numpy as np
from classy import Class
base={'output':'tCl,pCl,lCl','lensing':'yes','l_max_scalars':2500,'h':0.6736,'omega_b':0.02237,'omega_cdm':0.12,'A_s':2.1e-9,'n_s':0.9649,'tau_reio':0.0544,'YHe':0.245,'non linear':'halofit','recombination':'recfast',
'N_ncdm':1,'m_ncdm':0.06,'T_ncdm':0.71611,'N_ur':2*3.5/3,'deg_ncdm':3.5/3}
c=Class();c.set(base);c.compute();cl=c.lensed_cl(2500);T=2.7255e6
a=np.load('camb2_e.npz')['cl'];s=slice(30,2501)
print('Neff=3.5, CLASS deg_ncdm=N/3 N_ur=2N/3: TT %.3f%% EE %.3f%%'%(100*np.abs(cl['tt'][s]*T**2/a[s,0]-1).max(),100*np.abs(cl['ee'][s]*T**2/a[s,1]-1).max()), 'rdrag',c.get_current_derived_parameters(['rs_d'])['rs_d'],np.load('camb2_e.npz')['rdrag'])
