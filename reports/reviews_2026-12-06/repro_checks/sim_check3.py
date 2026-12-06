import pandas as pd, numpy as np, json, gzip, io, subprocess
R='/Users/gunnarmisha/Documents/school-ms/fall-2026/predictive-neural-subspaces/'
def gitcsv(path, **kw):
    b=subprocess.check_output(['git','-C',R,'show','HEAD:'+path])
    if path.endswith('.gz'): b=gzip.decompress(b)
    return pd.read_csv(io.BytesIO(b), **kw)
s=gitcsv('results_sim/a37/summary.csv')
print(s.kind.value_counts())
sel=s[(s.m==1)&(s.centering=='pooled')&(s.p==60)&(s.tau_z==20)&(s.lam_frac==0.001)]
for key,g in sel.groupby(['kind','case','k','ratio']):
    g=g.sort_values('N'); print(key, dict(zip(g.N.astype(int), g.pop_rec_z_median.round(3))), 'nseeds',g.n_seeds.unique())
f=gitcsv('results_sim/a37/fits.csv.gz')
print(f.columns.tolist())
