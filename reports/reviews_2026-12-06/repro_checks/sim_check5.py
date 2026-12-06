import pandas as pd, numpy as np, json, gzip, io, subprocess
R='/Users/gunnarmisha/Documents/school-ms/fall-2026/predictive-neural-subspaces/'
def gitcsv(path, **kw):
    b=subprocess.check_output(['git','-C',R,'show','HEAD:'+path])
    if path.endswith('.gz'): b=gzip.decompress(b)
    return pd.read_csv(io.BytesIO(b), **kw)
pop=gitcsv('results_sim/a38/population.csv.gz')
keys=['nuis','loadings','tau_z','ratio','k']
piv=pop.pivot_table(index=keys,columns='method',values='recovered_z',aggfunc='first')
print(piv.columns.tolist(), len(piv))
single4=['single_h1','single_h4','single_h16','single_h64']
singlelog=[f'single_h{h}' for h in [1,2,4,8,16,32,64,128]]
sets={'multi_uniform_4':single4,'multi_invvar_4':single4,'multi_uniform_log':singlelog,'separate_k4':single4}
for m,ss in sets.items():
    sub=piv[piv[m].notna()]
    anys=sub[ss].astype(bool).any(axis=1); mm=sub[m].astype(bool)
    print(m,'n',len(sub),'multi yes single no',int((mm&~anys).sum()),'single yes multi no',int((~mm&anys).sum()))
    for L,g in sub.groupby(level='loadings'):
        a=g[ss].astype(bool).any(axis=1); b=g[m].astype(bool)
        print('   ',L,len(g),int((b&~a).sum()),int((~b&a).sum()))
bd=gitcsv('results_sim/a38/boundaries.csv')
t=bd[(bd.nuis=='three')&(bd.loadings=='orth')&(bd.k==1)]
pv=t.pivot_table(index='tau_z',columns='method',values='log10_boundary')
best=pv[['single_h1','single_h4','single_h16','single_h64']].min(axis=1)
print('uniform4 - best', (pv.multi_uniform_4-best).round(2).to_dict()); print('invvar - best',(pv.multi_invvar_4-best).round(2).to_dict())
t=bd[(bd.nuis=='two')&(bd.loadings=='orth')&(bd.k==2)]
print(t.pivot_table(index='tau_z',columns='method',values='log10_boundary').round(2).to_string())
h=gitcsv('results_sim/a38/demo_search_hits.csv'); print(len(h), h.columns.tolist()); print(h.describe().T.to_string()[:2500])
fs=gitcsv('results_sim/a38/finite_sample.csv.gz')
fs['match']=(fs.recovered_z.astype(bool)==(fs.opt_rec_z>=0.5))
print(fs.groupby('method').match.mean().round(3).to_dict())
