import numpy as np
rng=np.random.default_rng(0)
T=20000; v=[]
for _ in range(400):
    w=np.cumsum(rng.standard_normal(T)); v.append(w.var())
v=np.array(v); print("random-walk windowed variance: mean/(T/6)=%.3f  CV=%.3f (theory 0.894)"%(v.mean()/(T/6), v.std()/v.mean()))
