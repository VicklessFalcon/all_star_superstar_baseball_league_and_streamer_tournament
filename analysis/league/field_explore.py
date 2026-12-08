from paths import EXPORT, SITE
import pandas as pd, numpy as np, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from counts import NAME
X=EXPORT
e=pd.read_pickle('pitches.pkl').drop(columns=['primary_result','id_c'])
c=pd.read_csv(X+'contact_summary.csv').rename(columns={'id':'cid'})
f=pd.read_csv(X+'fielding_summary.csv').rename(columns={'id':'fid'})
r=pd.read_csv(X+'runner.csv',usecols=['id','result_base','out_type']).set_index('id')
k=e[e.contact].merge(c,left_on='contact_summary_id',right_on='cid').merge(f,left_on='fielding_summary_id',right_on='fid',how='left',suffixes=('','_f'))
for i in range(4):
    k[f'rb{i}']=k[f'runner_on_{i}'].map(r.result_base)
k['bat_safe']=k.rb0.between(1,4)
k['others_out']=sum((k[f'rb{i}']==255).astype(int) for i in (1,2,3))
k['fair']=k.primary_result.isin([0,2,3])
k.to_pickle('field.pkl')
gb=k[k.secondary_result.isin([2,4])]
print('ground outs: bat_safe x others_out'); print(pd.crosstab(gb.bat_safe,gb.others_out))
b=k[k.bunt]; print('bunts sr',b.secondary_result.value_counts().to_dict()); print('bunt bat_safe by sr'); print(pd.crosstab(b.secondary_result,b.bat_safe))
print('rb0 values',k.rb0.value_counts(dropna=False).head(8).to_dict())
