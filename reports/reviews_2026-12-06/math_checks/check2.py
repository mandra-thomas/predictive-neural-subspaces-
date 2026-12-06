import numpy as np
def eig(v, t, h, s_=1.0): return (v*np.exp(-h/t))**2/(v+s_)
def search(hs, tf=3, n=40):
    for vf in np.logspace(-1, 1.5, n):
        for vs in np.logspace(-2, 1, n):
            for vr_ in np.logspace(-2, 1.5, n):
                single=[eig(vr_,20,h)>max(eig(vf,tf,h),eig(vs,1000,h)) for h in hs]
                tot=[sum(eig(v,t,h) for h in hs) for v,t in ((vr_,20),(vf,tf),(vs,1000))]
                if not any(single) and tot[0]>max(tot[1:]): return (vf,vs,vr_)
f=search((1,2,4,8)); print("exact example", f)
vf,vs,vr=f
for h in (1,2,4,8): print(h, eig(vr,20,h), eig(vf,3,h), eig(vs,1000,h))
print("rounded (0.28,0.12,0.15):")
for h in (1,2,4,8): print(h, eig(.15,20,h), eig(.28,3,h), eig(.12,1000,h))
# with lambda_frac 1e-3, p=60 s ~1.001 also check margin
tot=[sum(eig(v,t,h) for h in (1,2,4,8)) for v,t in ((vr,20),(vf,3),(vs,1000))]; print("sums",tot, "margin", tot[0]/max(tot[1:])-1)
