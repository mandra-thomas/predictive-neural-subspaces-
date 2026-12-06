import numpy as np
from scipy.optimize import brentq
def mu(v,t,h,s=1.001): return v**2*np.exp(-2*h/t)/(v+s)
# A43: E-fold gain of z eigenvalue with nuisances fixed; z tau 20, h 4, nuisance var ~U[1,4], tau logU[100,3000]
for vn,tn in [(2.5,550),(1,100),(4,3000),(2,500)]:
    mun=mu(vn,tn,4)
    b1=brentq(lambda v: mu(v,20,4)-mun,1e-6,1e3)
    out=[]
    for E in (2,5,10):
        bE=brentq(lambda v: E*mu(v,20,4)-mun,1e-6,1e3)
        out.append(round(np.log10(bE/b1),3))
    print(f"nuisance var {vn} tau {tn}: base log10 ratio {np.log10(b1/vn):.3f} (Var z {b1:.2f}); shifts E=2,5,10: {out}; -0.5log10E={[round(-0.5*np.log10(E),3) for E in (2,5,10)]}")
# Corollary horizon: rank-2 counterexample to "lengthening never helps a latent less persistent than strongest competitor"
lat={'fast':(3.0,3),'slow':(2.0,1000),'rel':(0.5,20)}
for h in (1,2,4,8,16,32):
    vals={k:mu(v,t,h) for k,(v,t) in lat.items()}
    top2=sorted(vals,key=vals.get)[::-1][:2]
    print("h",h,{k:round(x,4) for k,x in vals.items()},"rank-2 encoder:",top2)
