import numpy as np
np.set_printoptions(precision=5, suppress=True)
rng=np.random.default_rng(0)
def psd_pow(M,a):
    w,V=np.linalg.eigh((M+M.T)/2); return (V*w**a)@V.T
# ---------- Prop 1: ridge RRR population solution vs brute force
p=6; A=rng.standard_normal((p,p)); C0=A@A.T+np.eye(p); Ch=rng.standard_normal((p,p))*0.5
lam=0.3; Cl=C0+lam*np.eye(p); G=Ch.T@np.linalg.solve(Cl,Ch)
w,V=np.linalg.eigh(G); idx=np.argsort(w)[::-1]; w=w[idx]; V=V[:,idx]
k=2; Bk=np.linalg.solve(Cl,Ch)@V[:,:k]@V[:,:k].T
J=lambda B: np.trace(C0)-2*np.trace(B.T@Ch)+np.trace(B.T@Cl@B)
print("Prop1 J(Bk)", J(Bk), "pred", np.trace(C0)-w[:k].sum())
# random rank-2 perturbations never better
best=min(J(Bk+0.01*rng.standard_normal((p,2))@rng.standard_normal((2,p))) for _ in range(2000))
print("min J over random rank-2 perturbations (not rank-k though):", best)
# ---------- Prop 2 orth model
p=20;K=3; L=np.linalg.qr(rng.standard_normal((p,K)))[0]
sig2=np.array([2.,0.3,0.05]); tau=np.array([500,20,5.]); rho=np.exp(-1/tau); se2=1.0; lam=0.1; h=4
C0=L@np.diag(sig2)@L.T+se2*np.eye(p); Ch=L@np.diag(sig2*rho**h)@L.T; Cl=C0+lam*np.eye(p)
G=Ch.T@np.linalg.solve(Cl,Ch)
ev=np.sort(np.linalg.eigvalsh(G))[::-1][:K]
print("Prop2 RRR numeric",ev," rule",np.sort(sig2**2*rho**(2*h)/(sig2+se2+lam))[::-1])
Ci=psd_pow(Cl,-0.5); ev=np.sort(np.linalg.eigvalsh(Ci@Ch@Ci))[::-1][:K]
print("Prop2 CCA numeric",ev," rule",np.sort(sig2*rho**h/(sig2+se2+lam))[::-1])
# ---------- Cor boundary: A37/A40 base boundary ratio
def boundary(p=60, vn=2., tn=500., tz=20., h=4, se2=1., lamfrac=1e-3):
    # lambda depends on var_z through trC0; solve by fixed point
    rz=np.exp(-1/tz); rn=np.exp(-1/tn)
    vz=1.
    for _ in range(200):
        lam=lamfrac*(vn+vz+p*se2)/p; s=se2+lam
        mun=vn**2*rn**(2*h)/(vn+s)
        vz=(mun+np.sqrt(mun**2+4*rz**(2*h)*mun*s))/(2*rz**(2*h))
    return vz/vn
b=boundary(); print("A37/A40 boundary ratio", b, "log10", np.log10(b))
# ---------- multi-horizon example (appendix B)
def mu(v,t,h,s=1.): return v**2*np.exp(-2*h/t)/(v+s)
lat={'fast':(0.28,3),'slow':(0.12,1000),'rel':(0.15,20)}
for H in ([1],[2],[4],[8],[1,2,4,8]):
    vals={k:sum(mu(v,t,h) for h in H) for k,(v,t) in lat.items()}
    print(H, {k:round(x,5) for k,x in vals.items()}, "winner", max(vals,key=vals.get))
