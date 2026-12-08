# Runs added per star swing: RE24 of plate appearances containing a star swing / star swings. Needs pitches.pkl, pa.pkl.
import pandas as pd, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from counts import NAME
e=pd.read_pickle('pitches.pkl')[['game_id','event_num','batter','type_of_swing']]
a=pd.read_pickle('pa.pkl')[['game_id','event_num','batter','re24']]
e=e[e.game_id.isin(set(a.game_id))].sort_values('event_num'); a=a.sort_values('event_num').rename(columns={'event_num':'pa_ev','batter':'pa_bat'})
m=pd.merge_asof(e,a.assign(event_num=a.pa_ev),on='event_num',by='game_id',direction='forward')
m['star']=m.type_of_swing==3
ps=m.groupby(['game_id','pa_ev']).agg(ns=('star','sum'),re24=('re24','first'),bat=('pa_bat','first'))
s=ps[ps.ns>0]
D=s.groupby('bat').apply(lambda d: pd.Series({'swings':d.ns.sum(),'runs':d.re24.sum(),'rps':d.re24.sum()/d.ns.sum()}))
D.index=D.index.map(NAME); D.index.name='name'; D.to_csv('star_eff.csv'); print(D.round(3))
print('league runs per star swing', round(s.re24.sum()/s.ns.sum(),3))
