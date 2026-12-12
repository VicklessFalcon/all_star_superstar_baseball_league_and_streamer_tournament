# Contact-based expected runs: each ball in play valued by the odds of out/1B/2B/3B/HR given how it was hit (out-of-fold model),
# times the league's linear weights. Walks, HBP and strikeouts keep their actual value. Same games/PAs as xruns.py.
import duckdb, pandas as pd, numpy as np, json
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import GroupKFold
D='/mnt/project-files/rio_data/'; I='/tmp/asl/'; REPO='/home/user/all_star_superstar_baseball_league_and_streamer_tournament/'
NAME={6109:'Phillie',5735:'star0chris',3061:'GrandPooBear',5818:'Lightorias',5601:'Xwater',6934:'Andy',5903:'CJya',5999:'Fir',6000:'Moarf23',7100:'Wavy',4960:'Wavy',6910:'Vswed',5792:'DGR_Dave',7279:'Captain Domo',9154:'LilAggy'}
lg=json.load(open(REPO+'data/league.json'))[0]; scale=json.load(open(I+'runs.json'))['scale']
W={2:lg['w_BB'],3:lg['w_HBP'],7:lg['w_1B'],8:lg['w_2B'],9:lg['w_3B'],10:lg['w_HR']}
e=duckdb.sql(f"""select e.game_id, e.half_inning, e.outs, e.result_of_ab r, g.away_player_id a, g.home_player_id h, g.stadium_id st, p.type_of_swing sw,
 cs.type_of_contact toc, cs.ball_power pw, cs.ball_horiz_angle ha, cs.ball_vert_angle va, cs.ball_x_velocity vx, cs.ball_y_velocity vy, cs.ball_z_velocity vz,
 cs.ball_x_landing_pos lx, cs.ball_z_landing_pos lz, cs.ball_max_height mh, cs.ball_hang_time ht, cs.charge_power_up cu, cs.frame_of_swing_upon_contact fr, cs.contact_quality cq, cs.contact_absolute cab, cs.charge_power_down cd, cs.star_swing_five_star ss, cs.input_direction_stick ids, cs.ball_y_landing_pos ly, p.pitch_type pt, e.chem_links_ob chem, ch.speed spd, p.charge_pitch_type cpt, p.star_pitch sp
 from '{D}event.parquet' e join '{I}g.parquet' g using(game_id) left join '{D}pitch_summary.parquet' p on p.id=e.pitch_summary_id left join '{D}contact_summary.parquet' cs on cs.id=p.contact_summary_id left join '{D}character_game_summary.parquet' cg on cg.id=e.batter_id left join '{D}character.parquet' ch on ch.char_id=cg.char_id
 where e.result_of_ab<>0 and e.result_of_ab<>13 and e.game_id in (select game_id from '{I}comp.parquet')""").df()
e['bat']=(e.a.where(e.half_inning==0,e.h)).map(NAME); e['pit']=(e.h.where(e.half_inning==0,e.a)).map(NAME)
e['v']=e.r.map(W).fillna(0)
bip=e.r.isin([4,5,6,7,8,9,10,11,12,14,15,16])&e.pw.notna()
X=e.loc[bip,['outs','st','sw','toc','pw','ha','va','vx','vy','vz','lx','lz','mh','ht','cu','fr','cq','cab','cd','ss','ids','ly','pt','cpt','sp','chem','spd']].astype(float)
y=e.loc[bip,'r'].map({7:1,8:2,9:3,10:4}).fillna(0).astype(int)
P=np.zeros((len(X),5))
for tr,te in GroupKFold(5).split(X,y,e.loc[bip,'game_id']):
    m=HistGradientBoostingClassifier(max_iter=300,learning_rate=0.06,max_leaf_nodes=31,random_state=0).fit(X.iloc[tr],y.iloc[tr]); P[te]=m.predict_proba(X.iloc[te])
wv=np.array([0,W[7],W[8],W[9],W[10]])
e['xv']=e.v; e.loc[bip,'xv']=P@wv
print('BIP',bip.sum(),'accuracy',round((P.argmax(1)==y.values).mean(),3),'actual mix',np.bincount(y,minlength=5)/len(y),'pred mix',P.mean(0).round(4))
lgw=e.v.mean(); lgx=e.xv.mean(); print('lg actual',round(lgw,4),'lg expected',round(lgx,4))
B=e.groupby('bat').agg(PA=('v','size'),a=('v','mean'),x=('xv','mean')); P_=e.groupby('pit').agg(BF=('v','size'),a=('v','mean'),x=('xv','mean'))
out=pd.DataFrame({'xr_bat':(B.a-lgw)/scale*B.PA,'xc_bat':(B.x-lgx)/scale*B.PA,'xr_pit':(lgw-P_.a)/scale*P_.BF,'xc_pit':(lgx-P_.x)/scale*P_.BF}).round(1)
out['def_pit']=(out.xr_pit-out.xc_pit).round(1); out['beyond_bat']=(out.xr_bat-out.xc_bat).round(1)
print(out.sort_values('xc_pit',ascending=False).to_string())
print('missing spd',e.loc[bip,'spd'].isna().mean()); out.reset_index(names='name').to_json(I+'xcontact.json',orient='records')
