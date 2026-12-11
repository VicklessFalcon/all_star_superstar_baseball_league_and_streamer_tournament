# xRuns: context-neutral linear-weight runs above average, batting and pitching (every HR worth the same, whatever the bases/outs)
import duckdb, pandas as pd, json
D='/mnt/project-files/rio_data/'; I='/tmp/asl/'
REPO=__import__('os').path.join(__import__('os').path.dirname(__file__),'../../../')
NAME={6109:'Phillie',5735:'star0chris',3061:'GrandPooBear',5818:'Lightorias',5601:'Xwater',6934:'Andy',5903:'CJya',5999:'Fir',6000:'Moarf23',7100:'Wavy',4960:'Wavy',6910:'Vswed',5792:'DGR_Dave',7279:'Captain Domo',9154:'LilAggy'}
lg=json.load(open(REPO+'data/league.json'))[0]; scale=json.load(open(I+'runs.json'))['scale']
W={2:lg['w_BB'],3:lg['w_HBP'],7:lg['w_1B'],8:lg['w_2B'],9:lg['w_3B'],10:lg['w_HR']}   # wOBA-scale weights; /scale = runs above an out
e=duckdb.sql(f"""select e.game_id, e.half_inning, e.result_of_ab r, g.away_player_id a, g.home_player_id h
 from '{D}event.parquet' e join '{I}g.parquet' g using(game_id) where e.result_of_ab<>0 and e.game_id in (select game_id from '{I}comp.parquet')""").df()
e['bat']=(e.a.where(e.half_inning==0,e.h)).map(NAME); e['pit']=(e.h.where(e.half_inning==0,e.a)).map(NAME)
# PA denominator like wOBA: drop sac bunts (13) as non-PA; everything else counts
e=e[e.r!=13]
e['v']=e.r.map(W).fillna(0)
lgw=e.v.mean()
B=e.groupby('bat').agg(PA=('v','size'),w=('v','mean')); B['xr_bat']=(B.w-lgw)/scale*B.PA
P=e.groupby('pit').agg(BF=('v','size'),w=('v','mean')); P['xr_pit']=(lgw-P.w)/scale*P.BF
X=B[['PA','xr_bat']].join(P[['BF','xr_pit']]).round(1); X['xr']=X.xr_bat+X.xr_pit
pl={d['name']:d for d in json.load(open(REPO+'data/players.json'))}
X['RE24']=[pl[n]['RE24'] for n in X.index]; X['RE24_pit']=[pl[n]['RE24_pit'] for n in X.index]; X['wRAA_box']=[pl[n].get('wRAA') for n in X.index]
print('lg wOBA (events)',round(lgw,3),'games',e.game_id.nunique())
print(X.sort_values('xr',ascending=False).to_string())
X.reset_index(names='name').to_json(I+'xruns.json',orient='records')
