import pandas as pd, numpy as np, json, gzip, io, subprocess
R='/Users/gunnarmisha/Documents/school-ms/fall-2026/predictive-neural-subspaces/'
def gitcsv(path, **kw):
    b=subprocess.check_output(['git','-C',R,'show','HEAD:'+path])
    if path.endswith('.gz'): b=gzip.decompress(b)
    return pd.read_csv(io.BytesIO(b), **kw)
r=gitcsv('results_sim/a42/runs.csv')
pd.set_option('display.width',250)
print(r[['data','k','model','init_seed','train_mse','rrr_train_mse_same_k','opt_failure','test_pred_r2','rec_lin_z','rec_mlp_z','recovered_z','chance_p95_z']].round(4).to_string())
print('any network recovered', r[~r.model.isin(['rrr','hist_rrr'])].recovered_z.any())
