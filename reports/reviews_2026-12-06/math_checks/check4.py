import numpy as np
from scipy.signal import lfilter
rng=np.random.default_rng(1)
def psd_pow(M,a):
    w,V=np.linalg.eigh((M+M.T)/2); return (V*w**a)@V.T
def run(p,vz,tau,h,N,lamfrac,seed,vn=0.0,tn=500,k=1):
    r=np.random.default_rng(seed)
    rz=np.exp(-1/tau); z=lfilter([np.sqrt(vz*(1-rz**2))],[1,-rz],r.standard_normal(N+h+2000))[2000:]
    lz=np.zeros(p); lz[0]=1
    X=np.outer(z,lz)+r.standard_normal((N+h,p))
    if vn>0:
        rn=np.exp(-1/tn); d=lfilter([np.sqrt(vn*(1-rn**2))],[1,-rn],r.standard_normal(N+h+5000))[5000:]
        ld=np.zeros(p); ld[1]=1; X+=np.outer(d,ld)
    X-=X.mean(0)
    A,B=X[:-h],X[h:]; n=len(A)
    C0=A.T@A/n; Ch=A.T@B/n; lam=lamfrac*np.trace(C0)/p
    Cl=C0+lam*np.eye(p); Ri=psd_pow(Cl,-0.5); M=Ri@Ch
    U=np.linalg.svd(M)[0][:,:k]; W=Ri@U
    # population normalised recovery
    C0p=np.eye(p)+vz*np.outer(lz,lz)+(vn*np.outer(ld,ld) if vn>0 else 0)
    cxz=vz*lz
    q=W.T@cxz; R2=q@np.linalg.solve(W.T@C0p@W,q)/vz
    ceil=cxz@np.linalg.solve(C0p,cxz)/vz
    return R2/ceil
for (p,vz,tau,h,lamfrac,vn,k) in [(60,0.3,20,4,1e-3,0,1),(60,0.3,20,4,1.0,0,1),(20,0.1,20,4,1e-3,2.0,2),(60,0.1,20,4,1e-3,2.0,2)]:
    s=1+lamfrac*(1+(vz+vn)/p)
    mu=vz**2*np.exp(-2*h/tau)/(vz+s)
    Nstar_rule=2*p/mu
    Nstar_bgn=2*p/mu/(s)  # noise var per whitened entry 1/(s N)
    res=[]
    for f in (0.25,0.5,1,2,4):
        N=int(f*Nstar_rule)
        rec=np.median([run(p,vz,tau,h,N,lamfrac,sd,vn=vn,k=k) for sd in range(20)])
        th2=mu*N*s/p   # BGN normalised spike strength squared (c=1)
        pred=max(0,1-1/th2)
        res.append((N,round(rec,2),round(pred,2)))
    print(f"p{p} vz{vz} lamfrac{lamfrac} vn{vn} k{k}: mu={mu:.4f} 2p/mu={Nstar_rule:.0f} BGN-0.5 N={Nstar_bgn:.0f}; (N, median rec, BGN 1-1/theta^2):",res)
