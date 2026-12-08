from paths import EXPORT, SITE
import pandas as pd, numpy as np, json
X=EXPORT
DISPLAY={"GPB":"GrandPooBear","cjfartya":"CJya","DGR":"DGR_Dave","Wavyy":"Wavy","Andu":"Andy","Domo":"Captain Domo","Lig":"Lightorias"}
dn=lambda n: DISPLAY.get(n,n)
core=pd.read_csv("core.csv"); core["name"]=core.player.map(dn)
ap=pd.read_csv("approach.csv"); ap["name"]=ap.batter.map(dn)
rv=pd.read_csv("runvalues.csv").rename(columns={"player":"name"})
ct=pd.read_csv("contact.csv").rename(columns={"batter":"name"})
fr=pd.read_csv("field_run.csv").rename(columns={"player":"name"})
sos=pd.read_csv("sos.csv").rename(columns={"ow":"sos"})
cb=pd.read_csv("games_clutch.csv")
wo=cb[cb.walkoff].winner.value_counts().rename("walkoffs")
cbw=cb.groupby("winner").agg(comebacks=("deficit",lambda s:int((s>=3).sum())),biggest_comeback=("deficit","max"))
cap=pd.read_csv("captains.csv").sort_values("G",ascending=False).groupby("name").head(1).set_index("name")
mix=pd.read_csv("pitch_mix.csv").rename(columns={"pitcher":"name"}).set_index("name")
use=pd.read_csv("char_usage.csv"); nchars=use.groupby("name").char_id.nunique().rename("characters")
P=core.merge(ap.drop(columns="batter"),on="name").merge(rv,on="name").merge(ct,on="name").merge(sos,on="name").merge(fr,on="name",how="left")
P=P.set_index("name").join(wo).join(cbw.rename_axis("name")).join(nchars)
P["top_captain"]=cap.char; P["cap_G"]=cap.G; P["cap_W"]=cap.W.astype(int); P["cap_L"]=(cap.G-cap.W).astype(int)
P["charge_share"]=mix["Perfect charge"]+mix["Slider"]+mix["Changeup"]
P["steal_pct"]=1-P.caught/P.steals
P=P.fillna({"walkoffs":0,"comebacks":0}).reset_index()
cols=["name","G","W","L","Wpct","RD","ASSBLAST","ASSBLAST2","GPB Spring Training","Base Game + QoL","AVG","OBP","SLG","OPS","OPSp","wOBA","wRCp","HR","Kpct","BBpct","RA9","WHIP","pKpct",
 "RE24","RE24_pit","WPA_bat","WPA_pit","WPA","LC_PA","LC_OPS","chase","watch","whiff","first_take","zone_pct","strike_pct","ball_strike","whiff_ind","first_strike",
 "contacts","perfect","nice","sour","power","hit_rate","sos","steals","caught","steal_pct","plays","errors","dp","walkoffs","comebacks","biggest_comeback","characters","top_captain","cap_G","cap_W","cap_L","charge_share"]
P=P[cols].rename(columns={"GPB Spring Training":"g_spring","Base Game + QoL":"g_base","ASSBLAST":"g_s1","ASSBLAST2":"g_s2"})
for c in ["Wpct","AVG","OBP","SLG","OPS","wOBA","WHIP","LC_OPS","sos","hit_rate","steal_pct"]: P[c]=P[c].round(3)
for c in ["Kpct","BBpct","pKpct","chase","watch","whiff","first_take","zone_pct","strike_pct","whiff_ind","first_strike","perfect","nice","sour","charge_share"]: P[c]=(P[c]*100).round(1)
for c in ["OPSp","wRCp","RE24","RE24_pit"]: P[c]=P[c].round(0).astype(int)
for c in ["RA9","ball_strike","power"]: P[c]=P[c].round(2)
for c in ["WPA_bat","WPA_pit","WPA"]: P[c]=P[c].round(1)
for c in ["G","W","L","RD","HR","LC_PA","contacts","steals","caught","plays","errors","dp","walkoffs","comebacks","biggest_comeback","characters","cap_G","g_s1","g_s2","g_spring","g_base"]: P[c]=P[c].fillna(0).astype(int)
P=P.sort_values("Wpct",ascending=False)
D={}
D["players"]=P
st=pd.read_csv("standings.csv"); st["RD"]=st.RF-st.RA; st["Wpct"]=st.Wpct.round(3)
D["standings"]=st[["season","name","G","W","L","Wpct","RF","RA","RD"]]
# league averages (pitch-weighted from pitches.pkl, others from players)
pk=pd.read_pickle("pitches.pkl"); nb=pk[~pk.bunt]
lg=dict(chase=round(100*nb[~nb.zone].swing.mean(),1),watch=round(100*nb[nb.zone].tk.mean(),1),whiff=round(100*nb.whiff.sum()/nb.swing.sum(),1),
        zone_pct=round(100*nb.zone.mean(),1),strike_pct=round(100*(1-nb.ball.mean()),1))
lg["ball_strike"]=round((1-nb.ball.mean())/nb.ball.mean(),2)
m=json.load(open("model.json")); lg.update({f"w_{k}":v for k,v in m["weights"].items()}); lg["runs_per_pa"]=round(m["lgRPA"],3)
lg["games"]=int(pd.read_csv("player_games.csv").game_id.nunique()); lg["complete"]=int(len(pd.read_csv("complete_games.csv")))
lg["walkoffs"]=int(cb.walkoff.sum()); lg["re_empty0"]=round(m["RE"]["0-0"],2); lg["re_loaded0"]=round(m["RE"]["0-7"],2)
lg["obp"]=.409; lg["slg"]=.548
D["league"]=pd.DataFrame([lg])
tp=pd.read_csv("top_plays.csv").head(8); tp["wpa_pct"]=(tp.wpa*100).round(0).astype(int)
tp["situation"]=tp.apply(lambda r:f"{'Top' if r.half_inning==0 else 'Bot'} {r.inning}, {r.outs} out, down {r.score_before}",axis=1)
tp=tp.rename(columns={"bname":"batter","pname":"pitcher","res":"play"})
D["top_plays"]=tp[["batter","pitcher","play","situation","wpa_pct","date"]]
cbt=cb.sort_values(["deficit","game_id"],ascending=[False,True]).head(8)
cbt=cbt.assign(tag_set=cbt.tag_set.replace({"ASSBLAST":"S1","ASSBLAST2":"S2"}))
D["comebacks"]=cbt[["winner","loser","deficit","score","date","tag_set","walkoff"]].assign(walkoff=lambda d:np.where(d.walkoff,"Walk-off",""))
ex=pd.read_csv("experience.csv").rename(columns={"mean":"Wpct","size":"G"}); ex["Wpct"]=ex.Wpct.round(3); D["experience"]=ex
h=pd.read_csv("h2h.csv"); D["h2h"]=h
lc=pd.read_csv("league_chars.csv").sort_values("G",ascending=False).head(12); lc["Wpct"]=lc.Wpct.round(3); D["characters"]=lc[["char","G","W","Wpct"]]
f=pd.read_csv("frames.csv"); f=f[(f.n>=300)&f.type_of_swing.isin([1,2])].copy()
f["swing"]=f.type_of_swing.map({1:"Slap",2:"Charge"}); f["frame"]=f.frame_of_swing_upon_contact.astype(int); f["hit"]=(100*f.hit).round(1); f["hr"]=(100*f.hr).round(1); f["foul"]=(100*f.foul).round(1)
D["timing"]=f[["swing","frame","n","hit","hr","foul"]]
pt=pd.read_csv("pitch_type_league.csv").rename(columns={"pt":"pitch"}); pt["share"]=(100*pt.n/pt.n.sum()).round(1)
for c in ["whiff","zone","chase"]: pt[c]=(100*pt[c]).round(1)
D["pitch_types"]=pt.sort_values("n",ascending=False)
for k,v in D.items():
    json.dump(json.loads(v.to_json(orient="records")),open(f"out/{k}.json","w",encoding="utf-8"))
    print(k,len(v))
print(P[["name","Wpct","OPSp","wRCp","WPA","sos","walkoffs","comebacks","top_captain"]].to_string(index=False))
print(lg)
