from paths import EXPORT, SITE
import pandas as pd, json
X=EXPORT
r=pd.read_csv(X+'roster_users.csv')
DISPLAY={"GPB":"GrandPooBear","cjfartya":"CJya","DGR":"DGR_Dave","Wavyy":"Wavy","Andu":"Andy","Domo":"Captain Domo","Lig":"Lightorias"}
NAME={int(i):DISPLAY.get(n,n) for i,n in zip(r.id,r.roster_name)}; NAME[7100]='Wavy'
g=pd.read_csv(X+'game.csv').merge(pd.read_csv(X+'game_history.csv')[['game_id','tag_set_id']],on='game_id')
g=g[g.tag_set_id.isin([146,188,138,79])&g.away_player_id.isin(NAME)&g.home_player_id.isin(NAME)].copy()
g=g[g.game_id.isin(pd.read_csv('player_games.csv').game_id)]   # same games as core.py (stars-on games dropped)
s2=1767225600;  # 2026-01-01: season 2 cycle starts with the Feb 2026 games
g['era']=['Season 2' if d>=s2 else 'Season 1' for d in g.date_time_start]
rows=[]
for a,b,sf,sa in [('away_player_id','home_player_id','away_score','home_score'),('home_player_id','away_player_id','home_score','away_score')]:
    t=g[[a,sf,sa,'era']].copy(); t.columns=['p','rf','ra','era']; t['name']=t.p.map(NAME); rows.append(t)
t=pd.concat(rows)
A=t.groupby('name').agg(G=('rf','size'),RF=('rf','sum'),RA=('ra','sum')); A['RD']=A.RF-A.RA
E=t.groupby(['era','name']).agg(G=('rf','size'),RF=('rf','sum'),RA=('ra','sum')); E['RD']=E.RF-E.RA
P=pd.DataFrame(json.load(open('out/players.json'))).set_index('name')[['G','RD']]
print('overall match', (A[['G','RD']].sort_index()==P.sort_index()).all().to_dict())
ej=pd.DataFrame(json.load(open('out/eras.json'))).set_index(['era','name'])[['G','RD']]
print('era match', (E[['G','RD']].reindex(ej.index)==ej).all().to_dict())
A['rpg']=(A.RF/A.G).round(2); A['rapg']=(A.RA/A.G).round(2); E['rpg']=(E.RF/E.G).round(2); E['rapg']=(E.RA/E.G).round(2)
A.to_csv('runs_pg.csv'); E.to_csv('runs_pg_era.csv'); print(A.sort_values('rpg'))
