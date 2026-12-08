import pandas as pd, numpy as np
pd.set_option("display.width",250); pd.set_option("display.max_columns",40)
exec(open("more.py").read().split("pg=pd.read_csv")[0])   # names, maps
pg=pd.read_csv("player_games.csv"); lg=set(pg.game_id); comp=set(pd.read_csv("complete_games.csv").game_id)
cg=pd.read_csv(X+"character_game_summary.csv"); cg=cg[cg.game_id.isin(lg)].copy(); cg["player"]=cg.user_id.map(canon)
uid=dict(zip(cg.id,cg.player)); cid=dict(zip(cg.id,cg.char_id))
win=pg.set_index(["game_id","player"]).win
cg["win"]=[win.get((g,p),np.nan) for g,p in zip(cg.game_id,cg.player)]
# captains
cap=cg[cg.captain==True].groupby(["player","char_id"]).agg(G=("win","size"),W=("win","sum")).reset_index()
cap["name"]=cap.player.map(NAME); cap["char"]=cap.char_id.map(CHAR); cap["Wpct"]=cap.W/cap.G
cap=cap.sort_values(["name","G"],ascending=[True,False]); cap.to_csv("captains.csv",index=False)
print(cap.groupby("name").head(3).to_string(index=False))
# most-used characters
use=cg.groupby(["player","char_id"]).agg(G=("win","size"),W=("win","sum"),HR=("homeruns","sum"),H=("hits","sum"),AB=("at_bats","sum")).reset_index()
use["name"]=use.player.map(NAME); use["char"]=use.char_id.map(CHAR); use["Wpct"]=use.W/use.G
tot=pg.groupby("player").size(); use["share"]=use.G/use.player.map(tot)
use.sort_values(["name","G"],ascending=[True,False]).to_csv("char_usage.csv",index=False)
print(use.sort_values(["name","G"],ascending=[True,False]).groupby("name").head(4)[["name","char","G","share","Wpct","HR"]].to_string(index=False))
distinct=use.groupby("name").char_id.nunique(); print(distinct.to_dict())
# league-wide character usage
lu=cg.groupby("char_id").agg(G=("win","size"),W=("win","sum")).reset_index(); lu["char"]=lu.char_id.map(CHAR); lu["Wpct"]=lu.W/lu.G
lu.sort_values("G",ascending=False).to_csv("league_chars.csv",index=False); print(lu.sort_values("G",ascending=False).head(12).to_string(index=False))
# pitch-level: contact, timing, pitch mix
P=pd.read_pickle("pitches.pkl")
c=pd.read_csv(X+"contact_summary.csv",usecols=["id","type_of_contact","frame_of_swing_upon_contact","ball_power","primary_result","secondary_result","input_direction"])
P=P.merge(c.rename(columns={"id":"cid2"}),left_on="contact_summary_id",right_on="cid2",how="left",suffixes=("","_cs"))
con=P[P.contact&(P.type_of_swing>0)].copy()
con["q"]=con.type_of_contact.map({0:"Sour",4:"Sour",1:"Nice",3:"Nice",2:"Perfect"})
con["fair_hit"]=con.secondary_result.isin([7,8,9,10])
B=con.groupby("batter").agg(contacts=("q","size"),perfect=("q",lambda s:(s=="Perfect").mean()),nice=("q",lambda s:(s=="Nice").mean()),sour=("q",lambda s:(s=="Sour").mean()),
    power=("ball_power","mean"),frame=("frame_of_swing_upon_contact",lambda s:s.mode().iloc[0]),frame_mean=("frame_of_swing_upon_contact","mean"),hit_rate=("fair_hit","mean"))
B.index=B.index.map(NAME); print(B.round(3).sort_values("perfect",ascending=False).to_string())
B.to_csv("contact.csv")
# results by frame (league)
fr=con.groupby(["type_of_swing","frame_of_swing_upon_contact"]).agg(n=("q","size"),hit=("fair_hit","mean"),hr=("secondary_result",lambda s:(s==10).mean()),foul=("primary_result",lambda s:(s==1).mean())).reset_index()
fr.to_csv("frames.csv",index=False); print(fr[fr.n>200].round(3).to_string(index=False))
# pitch mix by pitcher
PT={0:"Curve",1:"Charge",2:"Changeup"}
P["pt"]=P.pitch_type.map(PT) if "pitch_type" in P else None
