import pandas as pd, numpy as np, json
a=pd.read_pickle('pa.pkl'); gc=pd.read_csv('games_clutch.csv'); gc=gc[gc.tag_set.isin(['ASSBLAST','ASSBLAST2'])]
a=a[a.game_id.isin(gc.game_id)].sort_values(['game_id','event_num']); a['swing']=(a.we_after-a.we_before).abs()
def margins(d): return np.r_[d.home_score.values-d.away_score.values, d.nxt_home.values[-1:]-d.nxt_away.values[-1:]]
def lc(d):
    s=np.sign(margins(d)); nz=s[s!=0]; return int((np.diff(nz)!=0).sum())
def ties(d):
    m=margins(d); return int(((m[1:]==0)&(m[:-1]!=0)).sum())
S=pd.DataFrame({'excite':a.groupby('game_id').swing.sum(),'lead_changes':a.groupby('game_id').apply(lc),'ties':a.groupby('game_id').apply(ties)})
g=gc.set_index('game_id').join(S,how='inner')
avg=round(g.excite.mean(),1); n=len(g)
g=g.sort_values('excite',ascending=False).head(10).reset_index()
rows=[dict(winner=r.winner,loser=r.loser,score=r.score,innings=int(r.innings),walkoff=bool(r.walkoff),mode={'ASSBLAST':'S1','ASSBLAST2':'S2'}[r.tag_set],date=r.date,lead_changes=int(r.lead_changes),ties=int(r.ties),excite=round(float(r.excite),1)) for r in g.itertuples()]
json.dump(dict(avg=avg,games=n,rows=rows),open('out/exciting.json','w',encoding='utf-8'),ensure_ascii=False); print(avg,n); [print(x) for x in rows]
