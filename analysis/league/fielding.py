import pandas as pd, numpy as np, json, io, contextlib
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import KFold
with contextlib.redirect_stdout(io.StringIO()): from counts import NAME
k=pd.read_pickle('field.pkl')
k['fp']=k.pitcher.map(NAME)  # fielding player
k['outs_play']=k.result_num_of_outs
fairk=k[k.primary_result.isin([0,2,3])].copy()
G=pd.DataFrame(json.load(open('out/players.json'))).set_index('name').G
# 1) outs above expected: fair, non-bunt, non-HR balls
m=fairk[~fairk.bunt & (fairk.secondary_result!=10)].copy()
m['ang']=np.degrees(np.arctan2(m.ball_x_landing_pos,m.ball_z_landing_pos)); m['dist']=np.hypot(m.ball_x_landing_pos,m.ball_z_landing_pos)
F=['ball_x_landing_pos','ball_z_landing_pos','dist','ang','ball_hang_time','ball_max_height','ball_power','ball_horiz_angle','ball_vert_angle','outs']
m['y']=(m.outs_play>0).astype(int); m['xo']=np.nan
for tr,te in KFold(5,shuffle=True,random_state=1).split(m):
    mdl=HistGradientBoostingClassifier(max_iter=300,learning_rate=0.06,random_state=1).fit(m.iloc[tr][F],m.iloc[tr].y)
    m.iloc[te,m.columns.get_loc('xo')]=mdl.predict_proba(m.iloc[te][F])[:,1]
from sklearn.metrics import roc_auc_score; print('AUC',round(roc_auc_score(m.y,m.xo),3),'out rate',m.y.mean().round(3),'xo',m.xo.mean().round(3))
m.to_pickle("oae.pkl")
oae=m.groupby('fp').apply(lambda d:(d.y-d.xo).sum()); bip=m.groupby('fp').size()
# 2) bunts
b=fairk[fairk.bunt]
bh=b[b.bat_safe & (b.others_out==0) & ~b.secondary_result.isin([11,12])].groupby('fp').size()
bf=b.groupby('fp').size()
# 3) fielder's choices (batter safe, a runner out, not a hit)
fc=fairk[fairk.bat_safe & (fairk.others_out>0) & ~fairk.secondary_result.isin([7,8,9,10])].groupby('fp').size()
# 4) double plays per chance: runner on 1st, <2 outs, ground ball
ch=fairk[fairk.runner_on_1.notna() & (fairk.outs<2) & (fairk.ball_max_height<3) & (fairk.secondary_result!=10)]
dp=ch.groupby('fp').apply(lambda d:(d.outs_play>=2).mean()); dpc=ch.groupby('fp').size()
# 5) wall jumps
wj=k[k.action==3]; wjn=wj.groupby('fp').size(); rob=wj[wj.outs_play>0].groupby('fp').size()
D=pd.DataFrame({'G':G}).join(pd.DataFrame({'oae':oae,'bip':bip,'bunt_hits':bh,'bunts_faced':bf,'fc':fc,'dp_rate':dp,'dp_ch':dpc,'wall_jumps':wjn,'wall_jump_outs':rob})).fillna({'bunt_hits':0,'fc':0,'wall_jumps':0,'wall_jump_outs':0})
D['oae_pg']=(D.oae/D.G).round(3); D['oae100']=(D.oae/D.bip*100).round(2)
D['bunt_hits_pg']=(D.bunt_hits/D.G).round(3); D['bunt_hit_rate']=(D.bunt_hits/D.bunts_faced*100).round(1)
D['fc_pg']=(D.fc/D.G).round(3); D['dp_rate']=(D.dp_rate*100).round(1); D['wall_jumps_pg']=(D.wall_jumps/D.G).round(3)
D.index.name='name'; D.to_csv('fielding_extra.csv')
pd.set_option('display.width',250); print(D.sort_values('oae_pg',ascending=False))
print('league', dict(oae100=0, bunt_hit_rate=round(len(b[b.bat_safe & (b.others_out==0) & ~b.secondary_result.isin([11,12])])/len(b)*100,1), dp=round((ch.outs_play>=2).mean()*100,1), wj=len(wj), wjo=int((wj.outs_play>0).sum()), fc=len(fairk[fairk.bat_safe & (fairk.others_out>0) & ~fairk.secondary_result.isin([7,8,9,10])])))
