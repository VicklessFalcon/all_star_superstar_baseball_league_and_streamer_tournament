import pandas as pd, json
P=pd.DataFrame(json.load(open("out/players.json",encoding="utf-8")))
pos=pd.DataFrame(json.load(open("out/positioning.json",encoding="utf-8")))[["name","lined_up","slap_lined","charge_lined","z","track"]]
P=P.merge(pos,on="name")
P.loc[P.steals<10,"steal_pct"]=None
P=P.drop(columns=[c for c in ["called_p","chase_ind","csw","jam","hit_allowed","star_swings","star_pg","star_miss","star_foul","star_fair","star_good","star_hit","star_burned","star_hr","fp_ball_take","early_ball_take","two_k_ball_take","two_k_adjust","zone_contact","star_rps","star_nohit","star_out","rpg","rapg","dp_pg","dp_air_pg"] if c in P.columns])
X=pd.read_csv("pitching_extra.csv").rename(columns={"pitcher":"name"})[["name","called","chase_ind","csw","jam","hit_allowed"]]
P=P.merge(X,on="name",how="left")
A=pd.read_csv("approach_extra.csv")[["name","fp_ball_take","early_ball_take","two_k_ball_take","two_k_adjust","zone_contact"]]
P=P.merge(A,on="name",how="left")
ST=pd.read_csv("star_extra.csv").rename(columns={"miss":"star_miss","foul":"star_foul","good_of_contact":"star_good","burned":"star_burned","per_game":"star_pg","hit":"star_hit"})
ST["star_out"]=(ST.fair-ST.star_hit).round(1)
ST["star_nohit"]=(ST.star_foul+ST.star_out).round(1)
ST=ST.merge(pd.read_csv("star_eff.csv")[["name","rps"]].rename(columns={"rps":"star_rps"}),on="name",how="left")
ST=ST[["name","star_pg","star_hit","star_miss","star_nohit","star_rps","star_good"]]
P=P.merge(ST,on="name",how="left")
P=P.drop(columns=[c for c in ["early_sour","two_k_sour"] if c in P]).merge(pd.read_csv("sour_extra.csv")[["name","early_sour"]],on="name",how="left")
P=P.merge(pd.DataFrame(json.load(open("out/fielding.json",encoding="utf-8")))[["name","oae100","bunt_hits_pg","fc_pg","dp_rate","wall_jump_outs","mfs","y_bunt","x_bunt","bunt_hit_rate"]],on="name",how="left")
P=P.merge(pd.read_csv("dp_extra.csv")[["name","dp_pg","dp_air_pg"]],on="name",how="left")
P=P.merge(pd.read_csv("runs_pg.csv")[["name","rpg","rapg"]],on="name",how="left")
P=P.merge(pd.read_csv("frame_extra.csv")[["name","slap45","pullch78"]],on="name",how="left")
P["ISO"]=(P.SLG-P.AVG).round(3); P["HR_pg"]=(P.HR/P.G).round(2)
E=pd.DataFrame(json.load(open("out/eras.json",encoding="utf-8")))
# (category, field, label, direction, fmt)
M=[("Record","Wpct","Win %",1,"avg"),("Record","rpg","Runs per game",1,"d2"),("Record","rapg","Runs allowed per game",-1,"d2"),("Record","G","Total games (experience)",1,"int"),
("Batting","wRCp","wRC+",1,"int"),("Batting","OPSp","OPS+",1,"int"),("Batting","AVG","Batting average",1,"avg"),("Batting","OBP","On-base %",1,"avg"),("Batting","SLG","Slugging",1,"avg"),("Batting","ISO","Isolated power (ISO)",1,"avg"),("Batting","HR_pg","Home runs per game",1,"d2"),("Batting","star_hit","Star hit rate",1,"pct"),("Batting","star_rps","Runs added per star swing",1,"d2"),("Batting","star_nohit","Stars fouled off or caught for outs",-1,"pct"),("Batting","star_miss","Stars burned (missed)",-1,"pct"),("Batting","star_good","Star contact nice/perfect",1,"pct"),("Batting","star_pg","Star swings per game",1,"d1"),
("Plate approach","Kpct","Strikeout rate",-1,"pct"),("Plate approach","chase","Chase rate",-1,"pct"),("Plate approach","watch","Strikes taken",1,"pct"),("Plate approach","whiff","Whiff rate",-1,"pct"),("Plate approach","zone_contact","Contact on strikes swung at",1,"pct"),("Plate approach","fp_ball_take","First-pitch balls taken",1,"pct"),("Plate approach","early_ball_take","Balls taken before two strikes",1,"pct"),("Plate approach","two_k_ball_take","Two-strike balls taken",1,"pct"),("Plate approach","two_k_adjust","Two-strike adjustment (pts more balls taken)",1,"s1"),("Plate approach","early_sour","Sour contact before two strikes",-1,"pct"),
("Contact & positioning","lined_up","Contact lined up",1,"pct"),("Contact & positioning","slap_lined","Slap swings lined up",1,"pct"),("Contact & positioning","charge_lined","Charge swings lined up",1,"pct"),("Contact & positioning","perfect","Perfect contact",1,"pct"),("Contact & positioning","sour","Sour contact",-1,"pct"),("Contact & positioning","power","Average ball power",1,"d1"),("Contact & positioning","hit_rate","Hit rate on contact",1,"avg"),("Contact & positioning","z","Depth in box (Z, higher = farther up)",1,"d2"),("Contact & positioning","slap45","Slaps at frames 4–5",1,"pct"),("Contact & positioning","pullch78","Pull-hitter charges at frames 7–8",1,"pct"),
("Pitching","RA9","Runs allowed per 9 (ERA)",-1,"d2"),("Pitching","WHIP","WHIP",-1,"d2"),("Pitching","pKpct","Strikeout rate",1,"pct"),("Pitching","whiff_ind","Misses induced",1,"pct"),("Pitching","csw","Called strikes + whiffs (CSW)",1,"pct"),("Pitching","called","Called strikes",1,"pct"),("Pitching","chase_ind","Chases induced",1,"pct"),("Pitching","jam","Jams induced (sour contact)",1,"pct"),("Pitching","hit_allowed","Hit rate allowed on contact",-1,"avg"),("Pitching","first_strike","First-pitch strikes",1,"pct"),
("Clutch & value","WPA","Win probability added",1,"s1"),("Clutch & value","RE24","Runs added batting",1,"signed"),("Clutch & value","RE24_pit","Runs saved pitching",1,"signed"),("Clutch & value","LC_OPS","Late & close OPS",1,"avg"),("Clutch & value","walkoffs","Walk-offs",1,"int"),("Clutch & value","comebacks","Comeback wins (down 3+)",1,"int"),
("Fielding","oae100","Outs above expected per 100 balls in play",1,"s1"),("Fielding","dp_rate","Double plays turned per chance",1,"pct"),("Fielding","bunt_hit_rate","Bunt hit rate allowed",-1,"pct"),("Fielding","fc_pg","Fielder's choices per game",-1,"d2"),("Fielding","wall_jump_outs","Wall jumps caught",1,"int"),("Fielding","mfs","Manual fielder select (MFS) per ball in play",2,"pct"),("Fielding","y_bunt","Pitcher select (Y) on bunts",1,"pct"),("Fielding","x_bunt","Catcher select (X) on bunts",2,"pct"),
("Baserunning","stolen","Stolen bases",1,"int"),("Baserunning","steal_pct","Steal success",1,"avg"),("Baserunning","steals_pg","Steal attempts per game",1,"d2"),("Baserunning","dp_pg","Double plays hit into per game",-1,"d2"),("Baserunning","dp_air_pg","Doubled off on caught balls per game",-1,"d2")]
P=P.merge(pd.read_csv("record_extra.csv")[["name","sos","top3_wpct","st_g","st_wpct","pro_g","pro_wins"]].rename(columns={"sos":"sos_x2"}),on="name",how="left")
P["sos"]=P["sos_x2"]
M+=[("Record","sos","Strength of schedule",1,"avg"),("Record","top3_wpct","Win % vs the top three",1,"avg"),("Record","st_g","Spring training games",1,"int"),("Record","pro_g","Games vs pro players",1,"int")]
for i,(c,f,l,d,fm) in enumerate(M):
    if f.startswith("star_"): M[i]=("Star swings",f,l,d,fm)
ORDER={"Batting":["wRCp","OPSp","AVG","OBP","SLG","ISO","HR_pg"],"Star swings":["star_hit","star_rps","star_miss","star_nohit","star_good","star_pg"],
"Plate approach":["Kpct","chase","whiff","zone_contact","watch","fp_ball_take","early_ball_take","early_sour","two_k_ball_take","two_k_adjust"],
"Pitching":["RA9","WHIP","pKpct","csw","whiff_ind","called","chase_ind","jam","hit_allowed","first_strike"],
"Contact & positioning":["lined_up","slap_lined","charge_lined","slap45","pullch78","perfect","sour","power","hit_rate","z"],
"Fielding":["oae100","wall_jump_outs","dp_rate","fc_pg","bunt_hit_rate","y_bunt","x_bunt","mfs"],
"Record":["Wpct","top3_wpct","rpg","rapg","sos","G","st_g","pro_g"]}
pos={(c,f):i for c,fs in ORDER.items() for i,f in enumerate(fs)}
M=sorted(M,key=lambda m:pos.get((m[0],m[1]),999))

# direction 2 = inside a good range is best (shared top rank), then by distance outside it.
# Ranges come from the top-10 Superstars Off S11-S15 regulars by win % (Alex approved Dec 9 2026); y_bunt is still ranked higher = better.
RANGE={"y_bunt":(30,None),"x_bunt":(3,8),"mfs":(10,20)}
def _out(s,f): lo,hi=RANGE[f]; return (lo-s).clip(lower=0)+((s-hi).clip(lower=0) if hi is not None else 0)
rows=[]
for cat,f,lab,d,fmt in M:
    s=P.set_index("name")[f]; avg=s.mean()
    rk=_out(s,f).round(6).rank(method="min") if d==2 else s.rank(ascending=(d==-1),method="min") if d!=0 else pd.Series(None,index=s.index)
    for n,v in s.items():
        rows.append(dict(player=n,category=cat,metric=f,label=lab,value=None if pd.isna(v) else round(float(v),3),league_avg=round(float(avg),3),
                         rank=None if d==0 or pd.isna(v) else int(rk[n]),of=int(s.notna().sum()),better=("higher" if d==1 else "lower" if d==-1 else "range" if d==2 else "info"),fmt=fmt,**({"range":list(RANGE[f])} if f in RANGE else {})))
R=pd.DataFrame(rows)
# tiebreak weight for best/worst lists: how closely each measure tracks win % (|Spearman rho| across players)
_w=R.pivot(index="player",columns="metric",values="value").astype(float)
_imp=_w.corrwith(_w.Wpct,method="spearman").abs().round(3)
R["weight"]=R.metric.map(_imp).fillna(0)
R.to_json("scout/ranks.json",orient="records")
prof=[]
for _,p in P.iterrows():
    e=E[E.name==p["name"]].set_index("era")
    prof.append(dict(player=p["name"],G=int(p.G),W=int(p.W),L=int(p.L),Wpct=p.Wpct,RD=int(p.RD),
      s1=(f"{int(e.loc['Season 1','W'])}–{int(e.loc['Season 1','L'])}" if "Season 1" in e.index else "—"),
      s2=(f"{int(e.loc['Season 2','W'])}–{int(e.loc['Season 2','L'])}" if "Season 2" in e.index else "—"),
      champ={"star0chris":"Season 1 champion","GrandPooBear":"Season 2 champion"}.get(p["name"],"")))
json.dump(prof,open("scout/profile.json","w"),default=float)
print(len(R)); print(R[R.player=="LilAggy"][["label","value","rank"]].to_string())
