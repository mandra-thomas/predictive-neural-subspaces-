import pandas as pd, numpy as np, json, gzip, io, subprocess
R='/Users/gunnarmisha/Documents/school-ms/fall-2026/predictive-neural-subspaces/'
def gitcsv(path, **kw):
    b=subprocess.check_output(['git','-C',R,'show','HEAD:'+path])
    if path.endswith('.gz'): b=gzip.decompress(b)
    return pd.read_csv(io.BytesIO(b), **kw)
def gitjson(path): return json.loads(subprocess.check_output(['git','-C',R,'show','HEAD:'+path]))
pr=gitcsv('results_sim/a41/params.csv'); print(pr.columns.tolist())
for c in pr.columns:
    if pr[c].dtype.kind in 'fi': print(f'{c}: min {pr[c].min():.4g} med {pr[c].median():.4g} max {pr[c].max():.4g}')
s=gitjson('results_sim/a41/summary.json'); print({k:v for k,v in s.items() if k!='plant'}.keys())
for k in s:
    if 'synth' in k: print(k, json.dumps(s[k])[:600])
for f in ['synth_summary_ar1.csv','synth_summary_mix.csv']:
    print(gitcsv('results_sim/a41/'+f).iloc[:, :6].to_string())
t=-1140/np.log(pr.slow_acf_1200/pr.slow_acf_60)*0.5/60
print('tau min', t.min(), t.median(), t.max())
