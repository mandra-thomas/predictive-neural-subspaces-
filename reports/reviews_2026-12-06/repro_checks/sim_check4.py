import pandas as pd, numpy as np, json, gzip, io, subprocess
R='/Users/gunnarmisha/Documents/school-ms/fall-2026/predictive-neural-subspaces/'
def gitcsv(path, **kw):
    b=subprocess.check_output(['git','-C',R,'show','HEAD:'+path])
    if path.endswith('.gz'): b=gzip.decompress(b)
    return pd.read_csv(io.BytesIO(b), **kw)
def gitjson(path): return json.loads(subprocess.check_output(['git','-C',R,'show','HEAD:'+path]))
f=gitcsv('results_sim/a37/fits.csv.gz')
b=f[(f.kind=='base')&(f.p==60)&(f.tau_z==20)&(f.lam_frac==0.001)&(f.ratio==0.01)&(f.k==2)&(f.centering=='pooled')]
print('c1 m=1 fits',len(b[b.m==1]),'recovered',b[b.m==1].recovered_z.sum(), '| m=64', len(b[b.m==64]), b[b.m==64].recovered_z.sum())
c4=f[(f.kind=='base')&(f.p==60)&(f.tau_z==20)&(f.lam_frac==0.001)&(f.ratio.round(3)==0.672)&(f.k==1)&(f.centering=='pooled')&(f.m==1)]
print('c4 chance q95', c4.chance_q95_z.median())
print('==A38')
bd=gitcsv('results_sim/a38/boundaries.csv')
print(bd.method.unique())
pop=gitcsv('results_sim/a38/population.csv.gz')
print(pop.columns.tolist()[:40]); print(len(pop))
print(gitjson('results_sim/a38/demo_and_normalisation.json').keys())
dj=gitjson('results_sim/a38/demo_and_normalisation.json')
print(json.dumps(dj)[:3000])
fs=gitcsv('results_sim/a38/finite_sample.csv.gz'); print(fs.columns.tolist()); print(len(fs))
