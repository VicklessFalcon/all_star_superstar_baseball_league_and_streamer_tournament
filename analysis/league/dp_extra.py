# Double plays hit into per game, and doubled off on caught balls (batting team's view). Needs field.pkl (field_explore.py).
import pandas as pd, json, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from counts import NAME
k=pd.read_pickle('field.pkl'); k['bp']=k.batter.map(NAME)
dp=k[k.result_num_of_outs>=2]; caught=dp[dp.secondary_result==0]
G=pd.DataFrame(json.load(open('out/players.json'))).set_index('name').G
D=pd.DataFrame({'G':G,'dp':dp.groupby('bp').size(),'dp_air':caught.groupby('bp').size()}).fillna(0)
air=k[(k.secondary_result==0)&(k.outs<2)&k[['runner_on_1','runner_on_2','runner_on_3']].notna().any(axis=1)]
D['air_ch']=air.groupby('bp').size(); D['air_rate']=(D.dp_air/D.air_ch*100).round(1)
D['dp_pg']=(D.dp/D.G).round(3); D['dp_air_pg']=(D.dp_air/D.G).round(3)
D.index.name='name'; D.to_csv('dp_extra.csv'); print(D)
