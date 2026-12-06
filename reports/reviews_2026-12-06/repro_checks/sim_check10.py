import pandas as pd, numpy as np, json, gzip, io, subprocess
R='/Users/gunnarmisha/Documents/school-ms/fall-2026/predictive-neural-subspaces/'
def gitcsv(path, **kw):
    b=subprocess.check_output(['git','-C',R,'show','HEAD:'+path])
    if path.endswith('.gz'): b=gzip.decompress(b)
    return pd.read_csv(io.BytesIO(b), **kw)
b=gitcsv('results_sim/a43/boundaries.csv'); print(b.columns.tolist()); print(b.method.unique())
print(len(b.groupby(['E','rot','drift','seed']).size()) if 'seed' in b else '')
# paired gains vs within, no drift, rot 0, training
tr=b[(b.drift==False)&(b.rot==0)]
col='train_boundary' if 'train_boundary' in b else [c for c in b.columns if 'train' in c][0]
print('col',col)
piv=tr.pivot_table(index=['E','seed'],columns='method',values=col)
for m in piv.columns:
    if m!='within': print(m, (piv[m]-piv['within']).groupby(level='E').median().round(2).to_dict())
s=gitcsv('results_sim/a43/summary_boundaries.csv')
x=s[(s.rot==60)]
print(x[['E','drift','method','train_median','heldout_median']].round(2).to_string())
y=s[(s.rot==0)&(s.drift==False)].pivot_table(index='E',columns='method',values='train_median')
print((y.sub(y['within'],axis=0)).round(2).to_string())
y=s[(s.rot==30)&(s.drift==False)].pivot_table(index='E',columns='method',values='train_median'); print('rot30',(y.sub(y['within'],axis=0)).round(2).to_string())
y=s[(s.rot==0)].pivot_table(index=['E','drift'],columns='method',values='train_median'); print((y.sub(y['within'],axis=0)).round(2).to_string())
print('---paired by rot,drift')
piv=b.pivot_table(index=['E','rot','drift','seed'],columns='method',values='boundary_train')
g=piv.sub(piv['within'],axis=0).groupby(level=['E','rot','drift']).median().round(2)
print(g.to_string())
