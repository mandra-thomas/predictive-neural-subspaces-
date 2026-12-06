import pandas as pd, numpy as np, json, gzip, io, subprocess
R='/Users/gunnarmisha/Documents/school-ms/fall-2026/predictive-neural-subspaces/'
def gitcsv(path, **kw):
    b=subprocess.check_output(['git','-C',R,'show','HEAD:'+path])
    if path.endswith('.gz'): b=gzip.decompress(b)
    return pd.read_csv(io.BytesIO(b), **kw)
def gitjson(path): return json.loads(subprocess.check_output(['git','-C',R,'show','HEAD:'+path]))
b=gitcsv('results_sim/a40/boundaries.csv')
print(b[b.contamination==0].pivot_table(index='quality',columns='method',values='boundary_log10').round(3).to_string())
print(b[b.quality.isna()|(b.family.str.contains('unsup|label',na=False))][['method','quality','contamination','boundary_log10']].drop_duplicates().to_string())
print(b.family.unique())
a=gitcsv('results_sim/a40/at_ratios.csv'); print(a.columns.tolist())
x=a[(a.ratio==10)] if 'ratio' in a else None
if x is not None: print(x.groupby(['method','contamination']).rec_z.agg(['min','max']).round(2).to_string() if 'rec_z' in a else x.head())
sf=gitcsv('results_sim/a40/summary_finite.csv'); print(sf.to_string()[:3000])
