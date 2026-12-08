from paths import EXPORT, SITE
import pandas as pd, numpy as np, json
pd.set_option("display.width",250); pd.set_option("display.max_columns",40)
X=EXPORT
r=pd.read_csv(X+"roster_users.csv")
DISPLAY={"GPB":"GrandPooBear","cjfartya":"CJya","DGR":"DGR_Dave","Wavyy":"Wavy","Andu":"Andy","Domo":"Captain Domo","Lig":"Lightorias"}
NAME={int(i):DISPLAY.get(n,n) for i,n in zip(r.id,r.roster_name)}; NAME[7100]="Wavy"
canon=lambda u: {7100:4960}.get(int(u),int(u))
pg=pd.read_csv("player_games.csv"); lg_ids=set(pg.game_id)
complete=set(pd.read_csv("complete_games.csv").game_id)
game=pd.read_csv(X+"game.csv").set_index("game_id")
cg=pd.read_csv(X+"character_game_summary.csv"); cg=cg[cg.game_id.isin(lg_ids)].copy(); cg["player"]=cg.user_id.map(canon)
uid=dict(zip(cg.id,cg.player))
ev=pd.read_csv(X+"event.csv"); ev=ev[ev.game_id.isin(complete)].sort_values(["game_id","event_num"]).reset_index(drop=True)
ev["occ"]=ev[["runner_on_1","runner_on_2","runner_on_3"]].notna().astype(int).values@np.array([1,2,4])
ev["bat_score"]=np.where(ev.half_inning==0,ev.away_score,ev.home_score)
ev["fld_score"]=np.where(ev.half_inning==0,ev.home_score,ev.away_score)
ev["half_idx"]=(ev.inning-1)*2+ev.half_inning
# score for batting team at end of each half inning
ev["nxt_game"]=ev.game_id.shift(-1); ev["nxt_away"]=ev.away_score.shift(-1); ev["nxt_home"]=ev.home_score.shift(-1)
last=ev.game_id!=ev.nxt_game
fa=ev.game_id.map(game.away_score); fh=ev.game_id.map(game.home_score)
ev.loc[last,"nxt_away"]=fa[last]; ev.loc[last,"nxt_home"]=fh[last]
ev["bat_next"]=np.where(ev.half_inning==0,ev.nxt_away,ev.nxt_home)
ev["fld_next"]=np.where(ev.half_inning==0,ev.nxt_home,ev.nxt_away)
grp=ev.groupby(["game_id","half_idx"])
end_bat=grp.bat_next.transform("last")
ev["runs_rest"]=end_bat-ev.bat_score
pa=ev[ev.result_of_ab!=0].copy()
# run expectancy by outs x base state (league-only complete games, at the decisive pitch of each PA)
RE=pa.groupby(["outs","occ"]).runs_rest.mean()
print(RE.unstack().round(2))
# after-state: next event in same half-inning, else 0
pa["same_half"]=(pa.game_id==ev.loc[pa.index+1].game_id.values if False else None)
nxt=ev.shift(-1)
pa["n_same"]=((nxt.loc[pa.index,"game_id"]==pa.game_id)&(nxt.loc[pa.index,"half_idx"]==pa.half_idx)).values
pa["re_before"]=[RE.get((o,b),0) for o,b in zip(pa.outs,pa.occ)]
pa["re_after"]=[RE.get((o,b),0) if s else 0 for o,b,s in zip(nxt.loc[pa.index,"outs"],nxt.loc[pa.index,"occ"],pa.n_same)]
pa["runs_play"]=pa.bat_next-pa.bat_score
pa["re24"]=pa.re_after-pa.re_before+pa.runs_play
G={1:"K",2:"BB",3:"HBP",7:"1B",8:"2B",9:"3B",10:"HR",11:"ROE",12:"ROE"}
pa["grp"]=pa.result_of_ab.map(G).fillna("Out")
LW=pa.groupby("grp").re24.mean(); print(LW.round(3))
wt={k:LW[k]-LW["Out"] for k in ["BB","HBP","1B","2B","3B","HR"]}
# league counting stats (league-only games)
S=cg.sum(numeric_only=True)
PA_den=S.at_bats+S.walks_bb+S.walks_hit+S.sac_flys
lgOBP=(S.hits+S.walks_bb+S.walks_hit)/PA_den
raw=lambda s:(wt["BB"]*s.walks_bb+wt["HBP"]*s.walks_hit+wt["1B"]*s.singles+wt["2B"]*s.doubles+wt["3B"]*s.triples+wt["HR"]*s.homeruns)/(s.at_bats+s.walks_bb+s.walks_hit+s.sac_flys)
scale=lgOBP/raw(S); lgwOBA=lgOBP
lgRPA=game.loc[list(lg_ids),["away_score","home_score"]].sum().sum()/PA_den
weights={k:round(v*scale,3) for k,v in wt.items()}; print("wOBA weights",weights,"scale",round(scale,3),"lg R/PA",round(lgRPA,3))
# WIN EXPECTANCY model: logistic on lead adjusted by expected runs, scaled by remaining time
allev=pd.read_csv(X+"event.csv")
allc=set(allev.game_id)  # games with any roster player
# use league complete games only for consistency
w=ev.copy()
w["sel"]=w.game_id.map(game.innings_selected)
R0=RE.get((0,0),0)
def fut(inning,half,sel):
    a=np.maximum(sel-inning,0); h=np.maximum(sel-inning,0)+(half==0)
    return a,h
fa_,fh_=fut(w.inning,w.half_inning,w.sel)
w["re"]=[RE.get((o,b),0) for o,b in zip(w.outs,w.occ)]
eh=np.where(w.half_inning==1,w.re,0)+fh_*R0; ea=np.where(w.half_inning==0,w.re,0)+fa_*R0
w["adj"]=(w.home_score-w.away_score)+eh-ea
rem=fa_+fh_+(3-w.outs)/3
w["x"]=w.adj/np.sqrt(rem+0.5)
w["y"]=(w.game_id.map(game.home_score)>w.game_id.map(game.away_score)).astype(float)
Xm=np.c_[np.ones(len(w)),w.x.values]; beta=np.zeros(2)
for _ in range(25):
    p=1/(1+np.exp(-Xm@beta)); W_=p*(1-p); beta+=np.linalg.solve(Xm.T@(Xm*W_[:,None]),Xm.T@(w.y.values-p))
print("WE beta",beta)
def we_home(home_lead,half,outs,occ,sel,half_idx,inning_over=False):
    inning=half_idx//2+1
    a=max(sel-inning,0); h=max(sel-inning,0)+(half==0)
    re=RE.get((outs,occ),0)
    adj=home_lead+(re if half==1 else 0)+h*R0-(re if half==0 else 0)-a*R0
    r=a+h+(3-outs)/3
    return 1/(1+np.exp(-(beta[0]+beta[1]*adj/np.sqrt(r+0.5))))
# WPA per PA
sel=pa.game_id.map(game.innings_selected)
before=[we_home(h-a,hf,o,oc,s,hi) for h,a,hf,o,oc,s,hi in zip(pa.home_score,pa.away_score,pa.half_inning,pa.outs,pa.occ,sel,pa.half_idx)]
after=[]
for i,(idx,row) in enumerate(pa.iterrows()):
    n=nxt.loc[idx]
    gid=row.game_id
    if n.game_id!=gid or pd.isna(n.game_id):
        after.append(1.0 if game.loc[gid,"home_score"]>game.loc[gid,"away_score"] else 0.0)
    else:
        after.append(we_home(n.home_score-n.away_score,n.half_inning,n.outs,n.occ,sel.iloc[i],n.half_idx))
pa["we_before"]=before; pa["we_after"]=after
pa["wpa"]=np.where(pa.half_inning==1,pa.we_after-pa.we_before,pa.we_before-pa.we_after)   # batting team perspective
pa["batter"]=pa.batter_id.map(uid); pa["pitcher"]=pa.pitcher_id.map(uid)
pa["late_close"]=(pa.inning>=sel-1)&((pa.bat_score-pa.fld_score).abs()<=1)
pa.to_pickle("pa.pkl")
# per player
out=[]
for p_,d in pa.groupby("batter"):
    s=cg[cg.player==p_].sum(numeric_only=True)
    den=s.at_bats+s.walks_bb+s.walks_hit+s.sac_flys
    woba=raw(s)*scale; wraa=(woba-lgwOBA)/scale*den
    wrcp=((wraa/den+lgRPA)/lgRPA)*100
    pd_=pa[pa.pitcher==p_]
    def line(x):
        ab=x.grp.isin(["K","1B","2B","3B","HR","ROE","Out"])&(x.result_of_ab!=14)&(x.result_of_ab!=13)
        h=x.grp.isin(["1B","2B","3B","HR"]); tb=x.grp.map({"1B":1,"2B":2,"3B":3,"HR":4}).fillna(0)
        on=h|x.grp.isin(["BB","HBP"]); den_=ab.sum()+x.grp.isin(["BB","HBP"]).sum()+(x.result_of_ab==14).sum()
        return on.sum()/den_ if den_ else np.nan, tb.sum()/ab.sum() if ab.sum() else np.nan, len(x)
    lc=line(d[d.late_close]); al=line(d)
    out.append(dict(player=NAME[p_],wOBA=woba,wRCp=wrcp,RE24=d.re24.sum(),RE24_pit=-pd_.re24.sum(),
        WPA_bat=d.wpa.sum(),WPA_pit=-pd_.wpa.sum(),LC_PA=lc[2],LC_OPS=lc[0]+lc[1],OPS_events=al[0]+al[1]))
T=pd.DataFrame(out); T["WPA"]=T.WPA_bat+T.WPA_pit
print("mean wpa per PA",pa.wpa.mean(),"total bat",T.WPA_bat.sum(),"pit",T.WPA_pit.sum())
T=T.sort_values("wRCp",ascending=False); T.to_csv("runvalues.csv",index=False)
print(T.round(3).to_string(index=False))
json.dump(dict(weights=weights,scale=scale,lgRPA=lgRPA,beta=beta.tolist(),RE={f"{o}-{b}":v for (o,b),v in RE.items()}),open("model.json","w"),indent=1)
