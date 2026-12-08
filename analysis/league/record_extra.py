from paths import EXPORT, SITE
import pandas as pd, json
X=EXPORT
r=pd.read_csv(X+'roster_users.csv'); SQ=set(r.loc[r.roster_name=='Sqump','id']); r=r[r.roster_name!='Sqump']; SQ=set()
DISPLAY={"GPB":"GrandPooBear","cjfartya":"CJya","DGR":"DGR_Dave","Wavyy":"Wavy","Andu":"Andy","Domo":"Captain Domo","Lig":"Lightorias"}
NAME={int(i):DISPLAY.get(n,n) for i,n in zip(r.id,r.roster_name)}; NAME[7100]='Wavy'
g=pd.read_csv(X+'game.csv').merge(pd.read_csv(X+'game_history.csv')[['game_id','tag_set_id']],on='game_id')
g=g[~g.game_id.isin(pd.read_csv('stars_on_games.csv').game_id)]   # written by core.py
g=g[g.tag_set_id.isin([79,138])&~g.away_player_id.isin(SQ)&~g.home_player_id.isin(SQ)]
rows=[]
for side,opp,sf,sa in [('away_player_id','home_player_id','away_score','home_score'),('home_player_id','away_player_id','home_score','away_score')]:
    t=g[g[side].isin(NAME)].copy(); t['name']=t[side].map(NAME); t['opp_in']=t[opp].isin(NAME); t['w']=(t[sf]>t[sa]).astype(int); rows.append(t[['tag_set_id','name','opp_in','w']])
a=pd.concat(rows)
st=a.groupby('name').agg(st_g=('w','size'),st_wins=('w','sum'))
pro=a[(a.tag_set_id==138)&~a.opp_in].groupby('name').agg(pro_g=('w','size'),pro_wins=('w','sum'))
h=pd.DataFrame(json.load(open('out/h2h.json'))); TOP=['Phillie','GrandPooBear','star0chris']
t3=h[h.opp_name.isin(TOP)].groupby('name')[['G','W']].sum()
P=pd.DataFrame(json.load(open('out/players.json')))[['name','sos']].set_index('name')
D=P.join(st).join(pro).join(t3.rename(columns={'G':'top3_g','W':'top3_w'})).fillna(0)
D['st_wpct']=(D.st_wins/D.st_g).where(D.st_g>=10).round(3)
D['top3_wpct']=(D.top3_w/D.top3_g).round(3)
for c in ['st_g','st_wins','pro_g','pro_wins','top3_g','top3_w']: D[c]=D[c].astype(int)
D.index.name='name'; D.to_csv('record_extra.csv'); print(D)
