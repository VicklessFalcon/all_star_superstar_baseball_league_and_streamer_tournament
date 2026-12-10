# linear weights (RE24) for the league, same method as the site's runs.py; prints weights to compare with data/league.json
import duckdb, pandas as pd, numpy as np, json
D='/mnt/project-files/rio_data/'; I='/tmp/asl/'
g=pd.read_parquet(I+'g.parquet'); game=g.set_index('game_id'); c=pd.read_parquet(I+'c.parquet')
ev=duckdb.sql(f"select e.game_id,e.event_num,e.inning,e.half_inning,e.outs,e.away_score,e.home_score,e.runner_on_1,e.runner_on_2,e.runner_on_3,e.result_of_ab from '{D}event.parquet' e where e.game_id in (select game_id from '{I}g.parquet')").df()
ev=ev.sort_values(['game_id','event_num']).reset_index(drop=True)
# complete logs only: last event score + runners scoring must match final; approximate with first event at 0-0 and final score >= last event score
ev['occ']=ev[['runner_on_1','runner_on_2','runner_on_3']].notna().astype(int).values@np.array([1,2,4])
ev['bat_score']=np.where(ev.half_inning==0,ev.away_score,ev.home_score)
ev['half_idx']=(ev.inning-1)*2+ev.half_inning
ev['nxt_game']=ev.game_id.shift(-1); ev['nxt_away']=ev.away_score.shift(-1); ev['nxt_home']=ev.home_score.shift(-1)
last=ev.game_id!=ev.nxt_game
ev.loc[last,'nxt_away']=ev.game_id.map(game.away_score)[last]; ev.loc[last,'nxt_home']=ev.game_id.map(game.home_score)[last]
ev['bat_next']=np.where(ev.half_inning==0,ev.nxt_away,ev.nxt_home)
end_bat=ev.groupby(['game_id','half_idx']).bat_next.transform('last'); ev['runs_rest']=end_bat-ev.bat_score
pa=ev[ev.result_of_ab!=0].copy(); RE=pa.groupby(['outs','occ']).runs_rest.mean(); nxt=ev.shift(-1)
pa['n_same']=((nxt.loc[pa.index,'game_id']==pa.game_id)&(nxt.loc[pa.index,'half_idx']==pa.half_idx)).values
pa['re_before']=[RE.get((o,b),0) for o,b in zip(pa.outs,pa.occ)]
pa['re_after']=[RE.get((o,b),0) if s else 0 for o,b,s in zip(nxt.loc[pa.index,'outs'],nxt.loc[pa.index,'occ'],pa.n_same)]
pa['re24']=pa.re_after-pa.re_before+(pa.bat_next-pa.bat_score)
G={1:'K',2:'BB',3:'HBP',7:'1B',8:'2B',9:'3B',10:'HR',11:'ROE',12:'ROE'}; pa['grp']=pa.result_of_ab.map(G).fillna('Out')
LW=pa.groupby('grp').re24.mean(); wt={k:LW[k]-LW['Out'] for k in ['BB','HBP','1B','2B','3B','HR']}
S=c.sum(numeric_only=True); den=S.at_bats+S.walks_bb+S.walks_hit+S.sac_flys; lgOBP=(S.hits+S.walks_bb+S.walks_hit)/den
raw=(wt['BB']*S.walks_bb+wt['HBP']*S.walks_hit+wt['1B']*S.singles+wt['2B']*S.doubles+wt['3B']*S.triples+wt['HR']*S.homeruns)/den
scale=lgOBP/raw; weights={k:round(v*scale,3) for k,v in wt.items()}
print(weights,'scale',scale); print('site',{k:v for k,v in json.load(open(''+__import__('os').path.join(__import__('os').path.dirname(__file__),'../../../data/league.json')+''))[0].items() if k.startswith('w_')})
json.dump(dict(weights=weights,scale=scale),open(I+'runs.json','w'))
