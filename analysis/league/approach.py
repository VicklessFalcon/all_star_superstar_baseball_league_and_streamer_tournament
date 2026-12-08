from paths import EXPORT, SITE
import pandas as pd, numpy as np
pd.set_option("display.width",250); pd.set_option("display.max_columns",40)
X=EXPORT
r=pd.read_csv(X+"roster_users.csv"); NAME={int(i):n for i,n in zip(r.id,r.roster_name)}; NAME[7100]="Wavyy"
canon=lambda u: {7100:4960}.get(int(u),int(u))
pg=pd.read_csv("player_games.csv"); lg_ids=set(pg.game_id)
game=pd.read_csv(X+"game.csv",usecols=["game_id","away_score","home_score"]).set_index("game_id")
ev=pd.read_csv(X+"event.csv"); ev=ev[ev.game_id.isin(lg_ids)].sort_values(["game_id","event_num"])
run=pd.read_csv(X+"runner.csv",usecols=["id","result_base"])
first=ev.groupby("game_id").head(1).set_index("game_id"); last=ev.groupby("game_id").tail(1).set_index("game_id")
scored=set(run.loc[run.result_base==4,"id"])
runs=last[["runner_on_0","runner_on_1","runner_on_2","runner_on_3"]].isin(scored).sum(axis=1)
away=last.away_score+runs.where(last.half_inning==0,0); home=last.home_score+runs.where(last.half_inning==1,0)
fin=game.reindex(last.index)
complete=last.index[(first.inning==1)&(first.half_inning==0)&(first.away_score==0)&(first.home_score==0)&(away==fin.away_score)&(home==fin.home_score)]
print(f"complete logs: {len(complete)} of {len(lg_ids)} league games")
pd.Series(complete,name="game_id").to_csv("complete_games.csv",index=False)
cg=pd.read_csv(X+"character_game_summary.csv",usecols=["id","user_id","game_id"]); cg=cg[cg.game_id.isin(lg_ids)]
uid=dict(zip(cg.id,cg.user_id.map(canon)))
p=pd.read_csv(X+"pitch_summary.csv",usecols=["id","type_of_swing","contact_summary_id","in_strikezone"])
c=pd.read_csv(X+"contact_summary.csv",usecols=["id","primary_result"])
e=ev[ev.game_id.isin(complete)].merge(p,left_on="pitch_summary_id",right_on="id",suffixes=("","_p"))
e=e.merge(c,left_on="contact_summary_id",right_on="id",how="left",suffixes=("","_c"))
e["batter"]=e.batter_id.map(uid); e["pitcher"]=e.pitcher_id.map(uid)
e["contact"]=e.contact_summary_id.notna()
e["bunt"]=(e.type_of_swing==0)&e.contact
e["swing"]=e.type_of_swing>0
e["tk"]=(e.type_of_swing==0)&~e.contact
e["zone"]=e.in_strikezone.astype(bool)
e["whiff"]=e.swing&~e.contact
e["fp"]=(e.balls==0)&(e.strikes==0)
e["ball"]=e["tk"]&~e.zone           # a pitch the batter let go outside the zone
e.to_pickle("pitches.pkl")
nb=e[~e.bunt]
def bat(d):
    o=d[~d.zone]; z=d[d.zone]
    return pd.Series(dict(pitches=len(d),swing=d.swing.mean(),chase=o.swing.mean(),zswing=z.swing.mean(),
        watch=z["tk"].mean(),whiff=d.whiff.sum()/d.swing.sum(),ocontact=(o.swing&o.contact).sum()/o.swing.sum(),
        zcontact=(z.swing&z.contact).sum()/z.swing.sum(),first_take=d[d["fp"]]["tk"].mean()))
def pit(d):
    o=d[~d.zone]
    return pd.Series(dict(pitches_thrown=len(d),zone_pct=d.zone.mean(),strike_pct=1-d.ball.mean(),
        ball_strike=(1-d.ball.mean())/d.ball.mean(),chase_ind=o.swing.mean(),whiff_ind=d.whiff.sum()/d.swing.sum(),
        first_strike=1-d[d["fp"]].ball.mean()))
B=nb.groupby("batter").apply(bat); P=nb.groupby("pitcher").apply(pit)
A=B.join(P); A.index=A.index.map(lambda u:NAME.get(u,u)); A.to_csv("approach.csv")
L=pd.concat([bat(nb).rename("League"),pit(nb).rename("League")])
f=A.copy()
for col in f.columns:
    if col in ["pitches","pitches_thrown"]: f[col]=f[col].astype(int)
    elif col=="ball_strike": f[col]=f[col].map(lambda v:f"{v:.2f}")
    else: f[col]=f[col].map(lambda v:f"{100*v:.1f}%")
print(f.sort_values("chase").to_string()); print(L.round(3).to_dict())
