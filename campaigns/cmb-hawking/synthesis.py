import numpy as np
from scipy import sparse
from pathlib import Path
P=Path(__file__).parent/'cmb_work/hawking_power'
L=300

def rings(n):
 i=np.arange(1,4*n); q=np.minimum(i,4*n-i)
 north=i<n; south=i>3*n; polar=north|south
 nphi=np.where(polar,4*q,4*n)
 z=np.where(north,1-q*q/(3*n*n),np.where(south,-1+q*q/(3*n*n),(2*n-i)*2/(3*n)))
 phi0=np.where(polar,np.pi/nphi,np.where((i+n)%2==0,np.pi/nphi,0))
 return z,nphi,phi0

def vectors(n):
 z,nphi,p0=rings(n)
 zz=np.repeat(z,nphi); phi=np.concatenate([p+np.arange(k)*2*np.pi/k for p,k in zip(p0,nphi)])
 st=np.sqrt(1-zz*zz);return np.column_stack([st*np.cos(phi),st*np.sin(phi),zz])
class Sky:
 def __init__(self):
  self.z,self.nphi,self.phi0=rings(128); self.n=len(self.z)
  st=np.sqrt(1-self.z**2); diag=np.full(self.n,1/np.sqrt(4*np.pi)); self.bases=[]
  for m in range(L+1):
   if m: diag= -np.sqrt((2*m+1)/(2*m))*st*diag
   a=np.empty((self.n,L-m+1)); a[:,0]=diag
   if m<L: a[:,1]=np.sqrt(2*m+3)*self.z*diag
   for l in range(m+2,L+1):
    A=np.sqrt((4*l*l-1)/(l*l-m*m)); B=np.sqrt(((l-1)**2-m*m)/(4*(l-1)**2-1)); a[:,l-m]=A*(self.z*a[:,l-m-1]-B*a[:,l-m-2])
   self.bases.append(a)
  self.ls=np.concatenate([np.arange(m,L+1) for m in range(L+1)])
  raw=np.loadtxt(next((P.parent/'legacy/multi_zip').glob('COM_PowerSpect*'))); ell=np.arange(L+1); cl=np.zeros(L+1); ls=raw[:,0].astype(int); sel=(ls<=L)&(ls>=2);cl[ls[sel]]=2*np.pi*raw[sel,1]/(ls[sel]*(ls[sel]+1)); self.amp=np.sqrt(cl*np.exp(-ell*(ell+1)*(np.radians(2)/np.sqrt(8*np.log(2)))**2))[self.ls]
  self.phase=np.exp(1j*self.phi0[:,None]*np.arange(L+1))
  self.groups=[]; start=np.r_[0,np.cumsum(self.nphi)];
  for k in np.unique(self.nphi):
   r=np.flatnonzero(self.nphi==k); self.groups.append((k,r,(start[r,None]+np.arange(k)).ravel()))
 def batch(self,seeds):
  B=len(seeds); a=np.empty((len(self.amp),B),complex)
  for j,seed in enumerate(seeds):
   rng=np.random.default_rng(seed);re=rng.standard_normal(len(self.amp));im=rng.standard_normal(len(self.amp));a[:,j]=self.amp*(re+1j*im)/np.sqrt(2);a[:L+1,j]=self.amp[:L+1]*re[:L+1]
  f=np.empty((self.n,L+1,B),complex); pos=0
  for m,mat in enumerate(self.bases):
   d=L-m+1; v=a[pos:pos+d]; f[:,m,:]=mat@v.real+1j*(mat@v.imag);pos+=d
  f*=self.phase[:,:,None];out=np.empty((sum(self.nphi),B))
  for k,r,idx in self.groups:
   spec=np.zeros((len(r),k,B),complex); spec[:,0,:]=f[r,0,:]
   # fold positive and negative frequencies modulo ring size
   for start in range(1,L+1,k):
    end=min(start+k,L+1); val=f[r,start:end,:]; inds=np.arange(start,end)%k
    spec[:,inds,:]+=val; spec[:,(-inds)%k,:]+=val.conj()
   out[idx]=np.fft.ifft(spec,axis=1).real.reshape(-1,B)*k
  return out
if __name__=='__main__':
 import time
 t=time.time(); s=Sky();print('setup',time.time()-t,flush=True)
 W=sparse.load_npz(P/'kernel.npz');sd=np.load(P/'training.npz')['standard_deviation'];
 seeds=np.load(P/'calibration.npz')['seeds'][:8]; target=np.load(P/'calibration.npz')['maximum'][:8];t=time.time();maps=s.batch(seeds); got=(-W@maps/sd[:,None]).max(axis=0); print('seconds',time.time()-t,'target',target,'got',got,'err',abs(got-target).max(),flush=True)
