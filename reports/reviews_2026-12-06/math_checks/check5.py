import numpy as np
from scipy.optimize import brentq
p=20; vn=2.; tn=500.; tz=20.; lf=0.01
def lam(vz): return lf*(vn+vz+p*1.0)/p
def f_rrr(r,h):
    vz=r*vn; s=1+lam(vz)
    return vz**2*np.exp(-2*h/tz)/(vz+s) - vn**2*np.exp(-2*h/tn)/(vn+s)
def f_cca(r,h):
    vz=r*vn; s=1+lam(vz)
    return vz*np.exp(-h/tz)/(vz+s) - vn*np.exp(-h/tn)/(vn+s)
for h in (1,8,16,64,128):
    out=[]
    for f in (f_rrr,f_cca):
        try: out.append(round(np.log10(brentq(lambda r: f(r,h),1e-6,1e4)),3))
        except ValueError: out.append('never')
    print("h",h,"RRR, CCA log10 boundary:",out)
