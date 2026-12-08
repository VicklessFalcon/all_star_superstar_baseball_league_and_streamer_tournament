from paths import EXPORT, SITE
import pandas as pd, numpy as np, json
pd.set_option("display.width",250); pd.set_option("display.max_columns",40)
X=EXPORT
r=pd.read_csv(X+"roster_users.csv")
DISPLAY={"GPB":"GrandPooBear","cjfartya":"CJya","DGR":"DGR_Dave","Wavyy":"Wavy","Andu":"Andy","Domo":"Captain Domo","Lig":"Lightorias"}
NAME={int(i):DISPLAY.get(n,n) for i,n in zip(r.id,r.roster_name)}; NAME[7100]="Wavy"
canon=lambda u: {7100:4960}.get(int(u),int(u))
CHAR={0:"Mario",1:"Luigi",2:"DK",3:"Diddy",4:"Peach",5:"Daisy",6:"Yoshi",7:"Baby Mario",8:"Baby Luigi",9:"Bowser",10:"Wario",11:"Waluigi",12:"Koopa(G)",13:"Toad(R)",14:"Boo",15:"Toadette",16:"Shy Guy(R)",17:"Birdo",18:"Monty",19:"Bowser Jr",20:"Paratroopa(R)",21:"Pianta(B)",22:"Pianta(R)",23:"Pianta(Y)",24:"Noki(B)",25:"Noki(R)",26:"Noki(G)",27:"Bro(H)",28:"Toadsworth",29:"Toad(B)",30:"Toad(Y)",31:"Toad(G)",32:"Toad(P)",33:"Magikoopa(B)",34:"Magikoopa(R)",35:"Magikoopa(G)",36:"Magikoopa(Y)",37:"King Boo",38:"Petey",39:"Dixie",40:"Goomba",41:"Paragoomba",42:"Koopa(R)",43:"Paratroopa(G)",44:"Shy Guy(B)",45:"Shy Guy(Y)",46:"Shy Guy(G)",47:"Shy Guy(Bk)",48:"Dry Bones(Gy)",49:"Dry Bones(G)",50:"Dry Bones(R)",51:"Dry Bones(B)",52:"Bro(F)",53:"Bro(B)"}
STAD={0:"Mario Stadium",1:"Bowser Castle",2:"Wario Palace",3:"Yoshi Park",4:"Peach Garden",5:"DK Jungle",6:"Toy Field"}
SETS={146:"ASSBLAST",188:"ASSBLAST2",138:"GPB Spring Training",79:"Base Game + QoL"}
pg=pd.read_csv("player_games.csv"); pg["name"]=pg.player.map(NAME); pg["opp_name"]=pg.opp.map(NAME)
game=pd.read_csv(X+"game.csv").set_index("game_id")
pa=pd.read_pickle("pa.pkl")
R={}
# season standings
st=pg[pg.tag_set_id.isin([146,188])].groupby(["tag_set_id","name"]).agg(G=("win","size"),W=("win","sum"),RF=("rf","sum"),RA=("ra","sum")).reset_index()
st["L"]=st.G-st.W; st["Wpct"]=st.W/st.G; st["season"]=st.tag_set_id.map(SETS)
st=st.sort_values(["tag_set_id","Wpct"],ascending=[True,False]); print(st.to_string(index=False))
st.to_csv("standings.csv",index=False)
# head to head (all league-only)
h2h=pg.groupby(["name","opp_name"]).agg(G=("win","size"),W=("win","sum")).reset_index(); h2h["L"]=h2h.G-h2h.W
h2h.to_csv("h2h.csv",index=False)
# comebacks: winner's largest deficit, complete games
ev=pd.read_csv(X+"event.csv"); comp=set(pd.read_csv("complete_games.csv").game_id)
ev=ev[ev.game_id.isin(comp)]
gl=game.loc[list(comp & set(pg.game_id))]
rows=[]
for gid,d in ev.groupby("game_id"):
    g=game.loc[gid]; hw=g.home_score>g.away_score
    diff=(d.home_score-d.away_score) if hw else (d.away_score-d.home_score)
    deficit=-diff.min()
    winner=canon(g.home_player_id if hw else g.away_player_id); loser=canon(g.away_player_id if hw else g.home_player_id)
    lastev=d.sort_values("event_num").iloc[-1]
    walkoff= hw and lastev.half_inning==1 and (g.home_score-g.away_score)<=4
    rows.append(dict(game_id=gid,winner=NAME[winner],loser=NAME[loser],deficit=int(deficit),score=f"{max(g.home_score,g.away_score)}–{min(g.home_score,g.away_score)}",
        inning_max_def=int(d.loc[diff.idxmin(),"inning"]),date=pd.to_datetime(g.date_time_start,unit="s").strftime("%b %d, %Y").replace(" 0"," "),
        walkoff=walkoff,innings=int(g.innings_played),sel=int(g.innings_selected)))
cb=pd.DataFrame(rows); cb["tag_set"]=cb.game_id.map(pg.drop_duplicates("game_id").set_index("game_id").tag_set_id).map(SETS)
cb.to_csv("games_clutch.csv",index=False)
print(cb.sort_values("deficit",ascending=False).head(8).to_string(index=False))
wo=cb[cb.walkoff]; print("walkoffs",len(wo)); print(wo.winner.value_counts().to_dict())
cbp=cb.groupby("winner").agg(comeback_wins=("deficit",lambda s:(s>=3).sum()),biggest=("deficit","max"))
print(cbp)
# top WPA plays
pa["bname"]=pa.batter.map(NAME); pa["pname"]=pa.pitcher.map(NAME)
RES={1:"strikeout",2:"walk",3:"hit by pitch",7:"single",8:"double",9:"triple",10:"home run",11:"error",12:"error",14:"sac fly",4:"out",5:"flyout",6:"lineout",13:"bunt",15:"double play",16:"foul out"}
pa["res"]=pa.result_of_ab.map(RES)
top=pa.sort_values("wpa",ascending=False).head(10)
top=top.assign(date=top.game_id.map(lambda g:pd.to_datetime(game.loc[g,"date_time_start"],unit="s").strftime("%b %d, %Y").replace(" 0"," ")),score_before=top.bat_score.astype(int).astype(str)+"–"+top.fld_score.astype(int).astype(str))
print(top[["bname","pname","res","inning","half_inning","outs","score_before","wpa","date"]].to_string(index=False))
top[["game_id","bname","pname","res","inning","half_inning","outs","score_before","wpa","date"]].to_csv("top_plays.csv",index=False)
