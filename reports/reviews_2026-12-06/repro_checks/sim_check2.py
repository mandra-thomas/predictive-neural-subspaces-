import pandas as pd, numpy as np, json, gzip, io, subprocess
R='/Users/gunnarmisha/Documents/school-ms/fall-2026/predictive-neural-subspaces/'
def gitcsv(path, **kw):
    b=subprocess.check_output(['git','-C',R,'show','HEAD:'+path])
    if path.endswith('.gz'): b=gzip.decompress(b)
    return pd.read_csv(io.BytesIO(b), **kw)
c=gitcsv('results_sim/a36/cells.csv.gz')
non=c[~c.design.isin(['nd1_c0','nd3_orth'])]
fr=non[(non.exact_cat=='finite')&(non.rule_cat=='finite')]
dis=fr[fr.diff_exact_minus_rule.abs()>0.1]
print('A36 discrepant exact rec at rule bdy', dis.groupby('method')[['exact_rec_at_rule_boundary_minus','exact_rec_at_rule_boundary_plus']].median())
print('A36 transition width discrepant', dis.groupby('method').transition_width_10_90.median().to_dict())
# A35-form off >0.1 in orth cells
orth=c[c.design.isin(['nd1_c0','nd3_orth'])]
o=orth[(orth.method=='rrr')]
print('A35-form off>0.1 orth rrr', (o.diff_exact_minus_rule_a35.abs()>0.1).sum())
print('==A37')
s=gitcsv('results_sim/a37/summary.csv')
print(s.columns.tolist()[:12]); print(s.kind.unique(), s.case.unique() if 'case' in s else '')
base=s[(s.kind=='base')]
for key,g in base.groupby(['case','k','ratio','centering','m']):
    g=g.sort_values('N')
    print(key, dict(zip(g.N.astype(int), g.pop_rec_z_median.round(3))))
t=gitcsv('results_sim/a37/table_a37_threshold.csv')
print(t.to_string())
print(json.loads(subprocess.check_output(['git','-C',R,'show','HEAD:results_sim/a37/logistic.json'])))
