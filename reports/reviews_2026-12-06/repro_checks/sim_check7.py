import pandas as pd, numpy as np, json, gzip, io, subprocess
R='/Users/gunnarmisha/Documents/school-ms/fall-2026/predictive-neural-subspaces/'
def gitcsv(path, **kw):
    b=subprocess.check_output(['git','-C',R,'show','HEAD:'+path])
    if path.endswith('.gz'): b=gzip.decompress(b)
    return pd.read_csv(io.BytesIO(b), **kw)
def gitjson(path): return json.loads(subprocess.check_output(['git','-C',R,'show','HEAD:'+path]))
g=gitcsv('results_sim/a40/grid.csv')
x=g[(g.ratio.round(3)==10)&(g.method.isin(['resid','cond']))]
print(x.groupby(['contamination']).rec_z.agg(['min','max']).round(3))
print('==A41')
p=gitcsv('results_sim/a41/plant_summary.csv')
cols=['share','rrr_30s_share_units_majority','rrr_0.5s_share_units_majority','pca_share_units_majority','oracle_dir_share_units_majority','rrr_30s_median_angle','pca_median_angle','rrr_0.5s_median_angle','rrr_30s_share_all']
q=p[cols].copy()
for c in cols[1:5]: q[c]=(q[c]*16).round(1)
print(q.round(2).to_string())
print([c for c in p.columns if 'V' in c]); print(p[['share']+[c for c in p.columns if 'V' in c]].to_string())
s=gitjson('results_sim/a41/summary.json'); print(json.dumps(s)[:2500])
v=gitjson('results_sim/a41/verify_fast.json'); print(v)
pc=gitcsv('results_sim/a41/plant_cells.csv'); print(pc.columns.tolist()); 
if 'fast_fit' in pc: print('fast cells', pc.groupby('share').fast_fit.sum().to_dict(), pc.fast_fit.sum(), len(pc))
