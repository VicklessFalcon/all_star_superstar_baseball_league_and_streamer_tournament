from paths import EXPORT, SITE
import pandas as pd, numpy as np
pd.set_option("display.width",250); pd.set_option("display.max_columns",40)
X=EXPORT
SETS={146:"ASSBLAST",188:"ASSBLAST2",138:"GPB Spring Training",79:"Base Game + QoL"}
r=pd.read_csv(X+"roster_users.csv")
NAME={int(i):n for i,n in zip(r.id,r.roster_name)}
NAME[7100]="Wavyy"; ALIAS={7100:4960}          # wavyoogy is Wavy's account
canon=lambda u: ALIAS.get(int(u),int(u))
ids=set(NAME)
g=pd.read_csv(X+"game.csv").merge(pd.read_csv(X+"game_history.csv")[["game_id","tag_set_id"]],on="game_id")
g=g[g.tag_set_id.isin(SETS)].copy()
c=pd.read_csv(X+"character_game_summary.csv"); c=c[c.game_id.isin(g.game_id)]
# drop stars-on games: a team with all nine characters set as superstars (some Base Game + QoL games)
_ss=c.groupby(["game_id","team_id"]).superstar.sum()
STARS_ON=set(_ss[_ss>=9].index.get_level_values(0))
print("stars-on games excluded:",len(STARS_ON))
pd.Series(sorted(STARS_ON),name="game_id",dtype="int64").to_csv("stars_on_games.csv",index=False)   # record_extra.py also skips these
g=g[~g.game_id.isin(STARS_ON)].copy(); c=c[~c.game_id.isin(STARS_ON)]
# league baseline: league-only games (roster vs roster), all league players combined
_lg=g[g.away_player_id.isin(ids)&g.home_player_id.isin(ids)]
B=c[c.game_id.isin(_lg.game_id)].sum(numeric_only=True)
lgOBP=(B.hits+B.walks_bb+B.walks_hit)/(B.at_bats+B.walks_bb+B.walks_hit+B.sac_flys)
lgSLG=(B.singles+2*B.doubles+3*B.triples+4*B.homeruns)/B.at_bats
print("baseline OBP %.3f SLG %.3f, earned_runs total %d runs_allowed %d"%(lgOBP,lgSLG,B.earned_runs,B.runs_allowed))
lg=g[g.away_player_id.isin(ids)&g.home_player_id.isin(ids)].copy()
lg["away"]=lg.away_player_id.map(canon); lg["home"]=lg.home_player_id.map(canon)
print("league-only games",len(lg))
rows=[]
for side,opp,rf,ra in [("away","home","away_score","home_score"),("home","away","home_score","away_score")]:
    t=lg[["game_id","tag_set_id",side,opp,rf,ra,"innings_played"]].copy(); t.columns=["game_id","tag_set_id","player","opp","rf","ra","inn"]; rows.append(t)
pg=pd.concat(rows); pg["win"]=(pg.rf>pg.ra).astype(int)
pg.to_csv("player_games.csv",index=False)
lc=c[c.game_id.isin(lg.game_id)].copy(); lc["player"]=lc.user_id.map(canon)
out=[]
for p,d in pg.groupby("player"):
    s=lc[lc.player==p].sum(numeric_only=True)
    pa=s.at_bats+s.walks_bb+s.walks_hit+s.sac_flys
    obp=(s.hits+s.walks_bb+s.walks_hit)/pa; slg=(s.singles+2*s.doubles+3*s.triples+4*s.homeruns)/s.at_bats
    ip=s.outs_pitched/3
    row=dict(player=NAME.get(p,p),G=len(d),**{SETS[k]:int((d.tag_set_id==k).sum()) for k in SETS},
        W=int(d.win.sum()),L=int(len(d)-d.win.sum()),Wpct=d.win.mean(),RD=int(d.rf.sum()-d.ra.sum()),
        AVG=s.hits/s.at_bats,OBP=obp,SLG=slg,OPS=obp+slg,OPSp=100*(obp/lgOBP+slg/lgSLG-1),
        HR=int(s.homeruns),Kpct=s.strikeouts/pa,BBpct=(s.walks_bb+s.walks_hit)/pa,
        ERA=27*s.earned_runs/s.outs_pitched,RA9=27*s.runs_allowed/s.outs_pitched,
        WHIP=(s.hits_allowed+s.batters_walked+s.batters_hit)/ip,pKpct=s.strikeouts_pitched/s.batters_faced)
    out.append(row)
T=pd.DataFrame(out).sort_values("Wpct",ascending=False)
T.to_csv("core.csv",index=False)
fmt=T.copy()
for col in ["Wpct","AVG","OBP","SLG","OPS"]: fmt[col]=fmt[col].map(lambda v:f"{v:.3f}")
for col in ["Kpct","BBpct","pKpct"]: fmt[col]=fmt[col].map(lambda v:f"{100*v:.1f}%")
for col in ["OPSp"]: fmt[col]=fmt[col].round(0).astype(int)
for col in ["ERA","RA9","WHIP"]: fmt[col]=fmt[col].map(lambda v:f"{v:.2f}")
print(fmt.to_string(index=False))
# experience context: all games in 4 modes
allg=pd.concat([g.away_player_id,g.home_player_id]).map(canon).value_counts()
print({NAME[k]:int(allg.get(k,0)) for k in NAME if k!=7100})
