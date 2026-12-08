from paths import EXPORT, SITE
import pandas as pd, numpy as np
X=EXPORT
e=pd.read_pickle('pitches.pkl')
c=pd.read_csv(X+'contact_summary.csv',usecols=['id','frame_of_swing_upon_contact','type_of_contact','primary_result','secondary_result','ball_horiz_angle','ball_x_landing_pos','ball_z_landing_pos']).rename(columns={'id':'cid','primary_result':'pr'})
cg=pd.read_csv(X+'character_game_summary.csv',usecols=['id','char_id','batting_hand']).rename(columns={'id':'cgid'})
ch=pd.read_csv(X+'character.csv',usecols=['char_id','name','hit_trajectory_mpp'])
k=e[e.contact&~e.bunt&e.type_of_swing.isin([1,2])].merge(c,left_on='contact_summary_id',right_on='cid').merge(cg,left_on='batter_id',right_on='cgid').merge(ch,on='char_id')
k['traj']=k.hit_trajectory_mpp.map({0:'mid',1:'pull',2:'push'}); k['swing_t']=k.type_of_swing.map({1:'slap',2:'charge'})
k['frame']=k.frame_of_swing_upon_contact
k['foul']=k.pr==1; k['hit']=k.secondary_result.isin([7,8,9,10])
# field direction: x landing sign relative to batter hand. assume batting_hand 0=R? pull for R = left field (x<0?)
k['side']=np.sign(k.ball_x_landing_pos)*np.where(k.batting_hand==0,1,-1)
k.to_pickle('frames.pkl')
f=k[~k.foul]
print(pd.crosstab([k.swing_t],k.frame,values=k.foul,aggfunc='mean').round(2))
print('side by frame (fair) R/L:'); print(pd.crosstab([f.batting_hand,f.swing_t],f.frame,values=f.ball_x_landing_pos,aggfunc='median').round(0))
print(k.batting_hand.value_counts())
