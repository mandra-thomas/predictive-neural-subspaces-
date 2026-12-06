import pandas as pd, numpy as np, json, gzip, io, subprocess
R='/Users/gunnarmisha/Documents/school-ms/fall-2026/predictive-neural-subspaces/'
def gitcsv(path, **kw):
    b=subprocess.check_output(['git','-C',R,'show','HEAD:'+path])
    if path.endswith('.gz'): b=gzip.decompress(b)
    return pd.read_csv(io.BytesIO(b), **kw)
print('==A35')
df=gitcsv('results/a35/cells.csv')
cell=df.groupby(["ratio","tau_z","h","c","T"]).mean(numeric_only=True).reset_index()
for m,lab in [('rrr','RRR'),('cca','CCA'),('pca','PCA'),('rrr_proxy','proxy')]:
    near=cell[cell[f'log_margin_{m}'].abs()<=1]
    out=[]
    for (c,T),g in near.groupby(['c','T']):
        out.append((c,T,len(g),round(((g[f'rec_{m}']>0.5)==(g[f'pred_{m}']>0.5)).mean(),2)))
    # pooled over c by T
    byT={T:round(((g[f'rec_{m}']>0.5)==(g[f'pred_{m}']>0.5)).mean(),2) for T,g in near.groupby('T')}
    print(lab,'n cells(unique c,ratio..) per T', near.groupby('T').size().to_dict(), byT, out)
# RRR never recovered below ratio 1
for m in ['rrr','cca']:
    g=cell[(cell.ratio<1)]
    print(m,'max rec below ratio1',g[f'rec_{m}'].max(), 'n rec>0.5 below 1', (g[f'rec_{m}']>0.5).sum())
g=cell[(cell.ratio>3) & (cell.ratio<3.3) & (cell.h==60)]
print(g[['ratio','tau_z','c','T','rec_rrr','rec_cca']])
print('==A36')
c=gitcsv('results_sim/a36/cells.csv.gz')
print(len(c), c.method.value_counts().to_dict())
orth=c[c.design.isin(['nd1_c0','nd3_orth'])]
print('designs',c.design.unique())
fin=orth[(orth.exact_cat=='finite')&(orth.rule_cat=='finite')]
print('orth max absdiff by method', fin.groupby('method').diff_exact_minus_rule.apply(lambda s: s.abs().max()).to_dict())
non=c[~c.design.isin(['nd1_c0','nd3_orth'])]
fr=non[(non.method=='rrr')&(non.exact_cat=='finite')&(non.rule_cat=='finite')]
d=fr.diff_exact_minus_rule
print('RRR nonorth n',len(fr),'median abs',d.abs().median(),'q95',d.abs().quantile(.95),'max',d.abs().max(),'frac below',(d<0).mean())
# reference slice
ref=c[(c.design=='nd1_c0')&(c.k==1)&(c.p==20)&(c.noise==1)&(c.lam_frac==0.01)&(c.tau_z==20)&(c.method=='rrr')]
print(ref[['h','exact_log10_boundary','exact_cat']].to_string())
# min boundary overall nontrivial
nt=c[(~c.trivial_k_ge_K)&(c.exact_cat=='finite')]
print('min exact boundary nontrivial', nt.exact_log10_boundary.min(), 10**nt.exact_log10_boundary.min())
nt2=c[(~c.trivial_k_ge_K)]
print('always among nontrivial', (nt2.exact_cat=='always').sum())
# chance 39%
for m in ['rrr','cca']:
    g=c[(c.method==m)&(~c.trivial_k_ge_K)&(c.exact_cat=='finite')]
    for p,gg in g.groupby('p'): print(m,p,'chance>=0.5 frac',round((gg.chance_q95_at_boundary>=0.5).mean(),3))
mm=c[(c.exact_cat=='finite')&(c.rule_cat=='never')]
print('category mismatches rule never exact finite', len(mm), mm.method.value_counts().to_dict())
print('exact rec at rule boundary', fr.exact_rec_at_rule_boundary_minus.median(), fr.exact_rec_at_rule_boundary_plus.median())
