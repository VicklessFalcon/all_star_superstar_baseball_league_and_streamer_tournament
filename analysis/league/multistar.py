from paths import EXPORT, SITE
import pandas as pd, numpy as np
X=EXPORT
e=pd.read_pickle('pitches.pkl')[['game_id','event_num','batter','type_of_swing','contact','primary_result','strikes','outs','contact_summary_id']]
c=pd.read_csv(X+'contact_summary.csv',usecols=['id','secondary_result']).rename(columns={'id':'cid'})
ev=pd.read_csv(X+'event.csv',usecols=['game_id','event_num','pitch_summary_id'])
ps=pd.read_csv(X+'pitch_summary.csv',usecols=['id','contact_summary_id']).rename(columns={'id':'psid'})
e=e.merge(c,left_on='contact_summary_id',right_on='cid',how='left')
a=pd.read_pickle('pa.pkl')[['game_id','event_num','re24','grp','occ','outs']].rename(columns={'event_num':'pa_ev','occ':'pa_occ','outs':'pa_outs'})
e=e[e.game_id.isin(set(a.game_id))].sort_values('event_num'); a=a.sort_values('pa_ev')
m=pd.merge_asof(e,a.assign(event_num=a.pa_ev),on='event_num',by='game_id',direction='forward').sort_values(['game_id','event_num'])
m['star']=m.type_of_swing==3; m['sw']=m.type_of_swing>0
m['miss']=m.sw&~m.contact; m['foul']=m.contact&(m.primary_result==1); m['hit']=m.secondary_result.isin([7,8,9,10])
m['key']=m.game_id.astype(str)+'_'+m.pa_ev.astype(str)
m['star_no']=m.groupby('key').star.cumsum()
m['prior_star_miss']=m.groupby('key').apply(lambda d:(d.star&d.miss).cumsum().shift(fill_value=0)).reset_index(level=0,drop=True)
m.to_pickle('ms.pkl')
P=m.groupby('key').agg(ns=('star','sum'),re24=('re24','first'),grp=('grp','first'),occ=('pa_occ','first'),outs=('pa_outs','first'),hit=('hit','max'))
P['ns_c']=P.ns.clip(upper=3)
print('PA outcome by number of star swings'); print(P.groupby('ns_c').agg(PAs=('re24','size'),runs=('re24','mean'),hit=('hit','mean'),K=('grp',lambda s:(s=='K').mean())).round(3))
s=m[m.star]
print('outcome of each star swing by attempt number in the PA'); print(s.groupby(s.star_no.clip(upper=3)).agg(n=('miss','size'),miss=('miss','mean'),foul=('foul','mean'),hit=('hit','mean')).round(3))
# after a missed star swing: next swing choice
aft=m[m.sw&(m.prior_star_miss>=1)].groupby('key').head(1)
aft=aft.assign(choice=np.where(aft.star,'star again','regular swing'))
print('first swing after a missed star swing'); print(aft.groupby('choice').agg(n=('hit','size'),miss=('miss','mean'),hit=('hit','mean'),pa_runs=('re24','mean')).round(3))
print(aft.groupby(['strikes','choice']).agg(n=('hit','size'),hit=('hit','mean'),pa_runs=('re24','mean')).round(3))
