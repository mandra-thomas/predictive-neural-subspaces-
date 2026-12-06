"""Numerical checks of every equation in Section 2 of the manuscript (framework).

Run:  /opt/miniconda3/envs/pns/bin/python manuscript/scripts/verify_equations.py
Uses the project's own ridge-RRR implementation (src/pns/rrr.py) for the sample-to-population check.
Light computation only (single-threaded BLAS).
"""
import os
import sys

for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[v] = "1"
import numpy as np

REPO = os.environ.get("PNS_REPO", "/Users/gunnarmisha/Documents/school-ms/fall-2026/predictive-neural-subspaces")
sys.path.insert(0, os.path.join(REPO, "src"))
from pns.rrr import RidgePath  # noqa: E402

rng = np.random.default_rng(1)
ok = True


def check(name, cond):
    global ok
    ok &= bool(cond)
    print(("PASS " if cond else "FAIL ") + name)


def msqrt_inv(C):
    w, V = np.linalg.eigh(C)
    return (V / np.sqrt(w)) @ V.T


# ---------------------------------------------------------------- model: independent AR(1), orthonormal loadings
p, K = 12, 3
L = np.linalg.qr(rng.standard_normal((p, K)))[0]
tau = np.array([5.0, 40.0, 300.0])
rho = np.exp(-1 / tau)
var = np.array([0.3, 1.0, 2.0])
se2 = 1.0
alpha = 0.1


def C(h):
    M = L @ np.diag(var * rho ** abs(h)) @ L.T
    return M + (se2 * np.eye(p) if h == 0 else 0)


C0 = C(0)
lam = alpha * np.trace(C0) / p                       # implementation convention lambda = alpha tr(C0)/p
Cl = C0 + lam * np.eye(p)
Clmh = msqrt_inv(Cl)

# Eq. (RRR eigenvalue), (CCA eigenvalue), (PCA eigenvalue)
for h in (1, 4, 16):
    Ch = C(h)
    G_out = Ch.T @ np.linalg.solve(Cl, Ch)           # output-space objective C_h^T C_l^{-1} C_h
    G_in = Clmh @ Ch @ Ch.T @ Clmh                   # input-space form, same nonzero eigenvalues
    ev_out = np.sort(np.linalg.eigvalsh(G_out))[::-1][:K]
    ev_in = np.sort(np.linalg.eigvalsh(G_in))[::-1][:K]
    pred = np.sort((var * rho ** h) ** 2 / (var + se2 + lam))[::-1]
    check(f"RRR eigenvalues h={h} (output form)", np.allclose(ev_out, pred, rtol=1e-10))
    check(f"RRR eigenvalues h={h} (input form)", np.allclose(ev_in, pred, rtol=1e-10))
    # reliability decomposition: mu = (var rho^{2h}) * var/(var+se2+lam)
    rel = np.sort(var * rho ** (2 * h) * var / (var + se2 + lam))[::-1]
    check(f"reliability decomposition h={h}", np.allclose(rel, pred))
    cc = np.sort(np.linalg.svd(Clmh @ Ch @ Clmh, compute_uv=False))[::-1][:K]
    check(f"CCA (ridge-whitened) singular values h={h}", np.allclose(cc, np.sort(var * rho ** h / (var + se2 + lam))[::-1]))
    # lambda = 0: sum of eigenvalues = total linearly predictable variance tr(C_h^T C0^{-1} C_h)
    G0 = Ch.T @ np.linalg.solve(C0, Ch)
    yhat_var = np.trace(Ch.T @ np.linalg.solve(C0, Ch))
    check(f"sum of eigenvalues = predictable variance h={h}", np.isclose(np.trace(G0), yhat_var))
pca = np.sort(np.linalg.eigvalsh(C0))[::-1][:K]
check("PCA eigenvalues", np.allclose(pca, np.sort(var + se2)[::-1]))

# ---------------------------------------------------------------- sample ridge RRR (project code) converges to the population readout
T = 300_000
s = np.zeros((T, K))
e = rng.standard_normal((T, K)) * np.sqrt(var * (1 - rho ** 2))
s[0] = rng.standard_normal(K) * np.sqrt(var)
for t in range(1, T):
    s[t] = rho * s[t - 1] + e[t]
X = s @ L.T + rng.standard_normal((T, p)) * np.sqrt(se2)
h, k = 4, 2
path = RidgePath(X[:-h], X[h:])
fit = path.rrr(path.lam(alpha), k)
Ch = C(h)
w, U = np.linalg.eigh(Clmh @ Ch @ Ch.T @ Clmh)
Uk = U[:, np.argsort(w)[::-1][:k]]
Wpop = np.linalg.qr(Clmh @ Uk)[0]
cosines = np.linalg.svd(fit.Vin.T @ Wpop, compute_uv=False)
print("  principal cosines, sample readout vs population C_l^{-1/2} U_k:", np.round(cosines, 4))
check("sample ridge-RRR readout span -> population span", cosines.min() > 0.99)
# the readout of an orthogonally loaded latent is its loading
check("population readout spans the top-2 loadings", np.linalg.svd(Wpop.T @ L[:, [2, 1]], compute_uv=False).min() > 1 - 1e-8)


# ---------------------------------------------------------------- two-latent boundary (closed form)
def mu(v, r, h, s_):
    return (v * r ** h) ** 2 / (v + s_)


rr, rn, vn, s_, h = np.exp(-1 / 20), np.exp(-1 / 500), 2.0, 1.01, 4
mun = mu(vn, rn, h, s_)
a = rr ** (2 * h)
vb = (mun + np.sqrt(mun ** 2 + 4 * a * mun * s_)) / (2 * a)
check("closed-form boundary variance solves mu_r = mu_n", abs(mu(vb, rr, h, s_) - mun) < 1e-12)
print(f"  boundary relevant variance {vb:.4f} (nuisance variance {vn}, ratio {vb / vn:.3f})")

# ---------------------------------------------------------------- critical horizon
v_r = 1.0
Kc = (v_r / vn) ** 2 * (vn + s_) / (v_r + s_)        # eigenvalue ratio at h = 0
# with rho_r < rho_n the ratio decays; the relevant latent wins only for h < h*
hstar = np.log(Kc) / (2 * np.log(rn / rr)) if Kc > 1 else -np.inf
print(f"  K0={Kc:.3f}, h*={hstar}")
v_r = 4.0
Kc = (v_r / vn) ** 2 * (vn + s_) / (v_r + s_)
hstar = np.log(Kc) / (2 * np.log(rn / rr))
wins = [mu(v_r, rr, hh, s_) > mu(vn, rn, hh, s_) for hh in (np.floor(hstar), np.ceil(hstar))]
check(f"critical horizon h*={hstar:.2f}: relevant wins just below, loses just above", wins == [True, False])


# ---------------------------------------------------------------- multi-horizon: weighted-mean bound and multi-nuisance counterexample
def eig(v, t, h, s_=1.0):
    return (v * np.exp(-h / t)) ** 2 / (v + s_)


hs = (1, 4, 16, 64)
# single nuisance: ratio of sums is a weighted mean of single-horizon ratios
for vr_ in (0.1, 1.0, 3.0):
    r = sum(eig(vr_, 20, h) for h in hs) / sum(eig(2.0, 500, h) for h in hs)
    singles = [eig(vr_, 20, h) / eig(2.0, 500, h) for h in hs]
    check(f"multi-horizon ratio within [min,max] of single ratios (v_r={vr_})", min(singles) <= r <= max(singles))
def search(hs, tf=3, n=40):
    for vf in np.logspace(-1, 1.5, n):
        for vs in np.logspace(-2, 1, n):
            for vr_ in np.logspace(-2, 1.5, n):
                single = [eig(vr_, 20, h) > max(eig(vf, tf, h), eig(vs, 1000, h)) for h in hs]
                tot = [sum(eig(v, t, h) for h in hs) for v, t in ((vr_, 20), (vf, tf), (vs, 1000))]
                if not any(single) and tot[0] > max(tot[1:]):
                    return (vf, vs, vr_)
    return None


# The phenomenon depends on the horizon set: none in this grid for {1,4,16,64} or {1,...,128}; found for {1,2,4,8}.
for hs_ in ((1, 4, 16, 64), (1, 2, 4, 8, 16, 32, 64, 128)):
    print(f"  horizon set {hs_}: example found = {search(hs_) is not None}")
hs = (1, 2, 4, 8)
found = search(hs)
check("a multi-nuisance case exists where the sum ranks the relevant latent first but no single horizon does", found is not None)
if found:
    vf, vs, vr_ = found
    print(f"  example: fast nuisance var {vf:.3f} (tau 3), slow nuisance var {vs:.3f} (tau 1000), relevant var {vr_:.3f} (tau 20)")
    for h in hs:
        print(f"   h={h:3d}: relevant {eig(vr_, 20, h):.4f}  fast {eig(vf, 3, h):.4f}  slow {eig(vs, 1000, h):.4f}")

# ---------------------------------------------------------------- pooled environments: E copies of a shared direction
E = 5
p2 = 40
Lr = np.linalg.qr(rng.standard_normal((p2, E + 1)))[0]
G = np.zeros((p2, p2))
mur, mun_ = 0.2, 0.5
for e_ in range(E):
    G += mur * np.outer(Lr[:, 0], Lr[:, 0]) + mun_ * np.outer(Lr[:, e_ + 1], Lr[:, e_ + 1])
top = np.linalg.eigh(G)[1][:, -1]
check("pooled objective: shared direction eigenvalue E*mu_r beats per-environment nuisance mu_n", abs(top @ Lr[:, 0]) > 0.999)

# ---------------------------------------------------------------- isolated rank-one signal with non-isotropic white noise
# (Remark 1): eigenvalue rho^{2h} ||a||^2 (a^T C_lambda^{-1} a)
p3 = 15
a = rng.standard_normal(p3) * 0.2
Rn = np.diag(rng.uniform(0.3, 2.0, p3))
rho1, h, lam3 = 0.9, 3, 0.05
C0n = np.outer(a, a) + Rn
Chn = rho1 ** h * np.outer(a, a)
Gn = Chn.T @ np.linalg.solve(C0n + lam3 * np.eye(p3), Chn)
top = np.linalg.eigvalsh(Gn)[-1]
pred = rho1 ** (2 * h) * (a @ a) * (a @ np.linalg.solve(C0n + lam3 * np.eye(p3), a))
check("isolated-signal eigenvalue rho^2h ||a||^2 a^T C_l^-1 a (non-isotropic noise)", np.isclose(top, pred, rtol=1e-10))

# ---------------------------------------------------------------- rank-k horizon statement (Section 2.4): rank-2 counterexample
def topk(lat, h, k):
    e = {n: eig(v, t, h) for n, (v, t) in lat.items()}
    return set(sorted(e, key=e.get)[::-1][:k])


lat = {"fast": (3.0, 3), "slow": (2.0, 1000), "rel": (0.5, 20)}
check("rank-2: relevant excluded at h<=4", all("rel" not in topk(lat, h, 2) for h in (1, 2, 4)))
check("rank-2: relevant included at h>=8 although slow nuisance is more persistent",
      all("rel" in topk(lat, h, 2) for h in (8, 16, 32, 64)))

# ---------------------------------------------------------------- Appendix B multi-horizon example with a margin
lat = {"fast": (2.0, 1), "slow": (0.25, 500), "rel": (0.71, 4)}
hs = (1, 4, 16, 64)
second_everywhere = all(sorted({n: eig(v, t, h) for n, (v, t) in lat.items()}.items(),
                               key=lambda kv: -kv[1])[1][0] == "rel" for h in hs)
sums = {n: sum(eig(v, t, h) for h in hs) for n, (v, t) in lat.items()}
check("App. B example: relevant second at each of {1,4,16,64}", second_everywhere)
check("App. B example: relevant first in the uniform sum by >15%", sums["rel"] > 1.15 * max(sums["slow"], sums["fast"]))
print("  sums:", {k: round(v, 3) for k, v in sums.items()})
check("App. B example: h=2 alone recovers the relevant latent", "rel" in topk(lat, 2, 1))

# ---------------------------------------------------------------- pooled-environment elasticity (Section 2.5)
sr, s_ = 3.0, 1.0
eps = 2 - sr / (sr + s_)
mu0 = (sr) ** 2 / (sr + s_)
target = 5 * mu0           # an E=5-fold gain must be matched by a smaller variance: solve mu(v) = mu0 / 5
v = sr
for _ in range(200):
    v = v * (mu0 / 5 / ((v ** 2) / (v + s_))) ** (1 / eps)
shift = np.log10(v / sr)
print(f"  elasticity {eps:.3f}; exact shift for E=5 at variance 3: {shift:.3f} (weak-latent yardstick {-0.5*np.log10(5):.3f})")
check("pooled shift with correct elasticity is larger in magnitude than the weak-latent yardstick", shift < -0.5 * np.log10(5))

print("\nALL PASS" if ok else "\nSOME CHECKS FAILED")
