from paths import EXPORT, SITE
import pandas as pd, numpy as np
pd.set_option("display.width",250); pd.set_option("display.max_columns",30)
X=EXPORT
P=pd.read_pickle("pitches.pkl").drop(columns=["primary_result","id_p","id_c"])
ps=pd.read_csv(X+"pitch_summary.csv",usecols=["id","bat_x_contact_pos","bat_z_contact_pos","ball_position_strikezone","pitch_type","charge_pitch_type"]).rename(columns={"id":"psid","bat_x_contact_pos":"bx","bat_z_contact_pos":"bz","ball_position_strikezone":"bps"})
cg=pd.read_csv(X+"character_game_summary.csv",usecols=["id","batting_hand","char_id"]).rename(columns={"id":"bid"})
cs=pd.read_csv(X+"contact_summary.csv",usecols=["id","type_of_contact","frame_of_swing_upon_contact","ball_x_contact_pos","ball_z_contact_pos","secondary_result","primary_result","ball_power"]).rename(columns={"id":"csid"})
P=P.drop(columns=[c for c in ["pitch_type","charge_pitch_type","ball_position_strikezone"] if c in P]).merge(ps,left_on="pitch_summary_id",right_on="psid").merge(cg,left_on="batter_id",right_on="bid").merge(cs,left_on="contact_summary_id",right_on="csid",how="left")
P["lefty"]=P.batting_hand.astype(str).isin(["1","True"])
P.to_pickle("pos.pkl")
c=P[P.contact&(P.type_of_swing>0)]
print("corr bat_x vs ball_x contact by hand:"); print(c.groupby("lefty")[["bx","ball_x_contact_pos"]].corr().round(2))
print(c.groupby("lefty")[["bx","ball_x_contact_pos","bz","ball_z_contact_pos"]].mean().round(2))
print("bps range", P.bps.describe().round(2).to_dict())
print(P.groupby("lefty")[["bps"]].corrwith(P.bx).round(2) if False else P.groupby("lefty").apply(lambda d:d.bx.corr(d.bps)).round(2))
# z vs frame and contact
c=c.assign(zb=pd.cut(c.bz,[-1,0.4,0.8,1.2,1.6,2.0]))
print(c.groupby(["type_of_swing","zb"],observed=True).agg(n=("bz","size"),frame=("frame_of_swing_upon_contact","mean"),perfect=("type_of_contact",lambda s:(s==2).mean()),sour=("type_of_contact",lambda s:s.isin([0,4]).mean()),hit=("secondary_result",lambda s:s.isin([7,8,9,10]).mean()),hr=("secondary_result",lambda s:(s==10).mean()),foul=("primary_result",lambda s:(s==1).mean()),power=("ball_power","mean")).round(3))
nb=P[~P.bunt].assign(zb=pd.cut(P.bz,[-1,0.4,0.8,1.2,1.6,2.0]))
print(nb.groupby("zb",observed=True).apply(lambda d:pd.Series(dict(n=len(d),chase=d[~d.zone].swing.mean(),whiff=d.whiff.sum()/d.swing.sum(),zone=d.zone.mean()))).round(3))
# does z vary within a PA / by count?
print(nb.groupby("strikes").bz.mean().round(3), nb.groupby("balls").bz.mean().round(3))
print(nb.groupby("pitch_type").bz.mean().round(3))
