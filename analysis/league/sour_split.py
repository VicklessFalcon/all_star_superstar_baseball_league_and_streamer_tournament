from paths import EXPORT, SITE
import pandas as pd, json, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from counts import NAME
X=EXPORT
e=pd.read_pickle('pitches.pkl'); c=pd.read_csv(X+'contact_summary.csv',usecols=['id','type_of_contact']).rename(columns={'id':'cid'})
k=e[~e.bunt & e.contact].merge(c,left_on='contact_summary_id',right_on='cid',how='left')
k['sour']=k.type_of_contact.isin([0,4])
er=k[k.strikes<2].groupby('batter').sour.mean(); tw=k[k.strikes==2].groupby('batter').sour.mean()
d=pd.DataFrame({'early_sour':(er*100).round(1),'two_k_sour':(tw*100).round(1)}); d.index=[NAME[i] for i in d.index]; d.index.name='name'
d.to_csv('sour_extra.csv'); print(d)
print('league', round(k[k.strikes<2].sour.mean()*100,1), round(k[k.strikes==2].sour.mean()*100,1))
