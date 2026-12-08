from paths import EXPORT, SITE
import pandas as pd, numpy as np, json
P=pd.read_pickle("pos.pkl")
D={"GPB":"GrandPooBear","cjfartya":"CJya","DGR":"DGR_Dave","Wavyy":"Wavy","Andu":"Andy","Domo":"Captain Domo","Lig":"Lightorias"}
r=pd.read_csv(EXPORT+"roster_users.csv"); N={int(i):D.get(n,n) for i,n in zip(r.id,r.roster_name)}; N[7100]="Wavy"
P["name"]=P.batter.map(N); nb=P[~P.bunt].copy()
c=nb[nb.contact&(nb.type_of_swing>0)].copy(); c["dx"]=c.ball_x_contact_pos-c.bx
nb["bps_s"]=np.where(nb.lefty,-nb.bps,nb.bps)
rv=pd.read_csv("runvalues.csv").set_index("player")
g=nb.groupby("name")
T=pd.DataFrame(dict(x=g.bx.mean(),x_sd=g.bx.std(),z=g.bz.mean(),z_sd=g.bz.std(),track=g.apply(lambda d:d.bx.corr(d.bps_s)),
    z_vs_charge=g.apply(lambda d:d[d.pitch_type!=0].bz.mean()-d[d.pitch_type==0].bz.mean())))
cg=c.groupby("name")
T["lined_up"]=cg.dx.apply(lambda s:(s>-0.3).mean()*100); T["off_line"]=100-T.lined_up
T["slap_lined"]=c[c.type_of_swing==1].groupby("name").dx.apply(lambda s:(s>-0.3).mean()*100)
T["charge_lined"]=c[c.type_of_swing==2].groupby("name").dx.apply(lambda s:(s>-0.3).mean()*100)
T["wRCp"]=rv.wRCp.round(0)
T=T.reset_index()
for k in ["x","x_sd","z","z_sd","track","z_vs_charge"]: T[k]=T[k].round(2)
for k in ["lined_up","off_line","slap_lined","charge_lined"]: T[k]=T[k].round(1)
T["wRCp"]=T.wRCp.astype(int); T=T.sort_values("lined_up",ascending=False)
print(T.to_string(index=False)); print(T.drop(columns="name").corr().round(2)["wRCp"])
json.dump(json.loads(T.to_json(orient="records")),open("out/positioning.json","w"))
# contact window, slap & charge, 0.1 bins
c["bin"]=(np.floor(c.dx/0.1)*0.1+0.05).round(2)
w=c[c.type_of_swing.isin([1,2])].groupby(["type_of_swing","bin"]).agg(n=("dx","size"),perfect=("type_of_contact",lambda s:(s==2).mean()),nice=("type_of_contact",lambda s:s.isin([1,3]).mean()),sour=("type_of_contact",lambda s:s.isin([0,4]).mean()),hit=("secondary_result",lambda s:s.isin([7,8,9,10]).mean())).reset_index()
w=w[w.n>=150]; w["swing"]=w.type_of_swing.map({1:"Slap",2:"Charge"})
for k in ["perfect","nice","sour","hit"]: w[k]=(100*w[k]).round(1)
w=w[["swing","bin","n","perfect","nice","sour","hit"]]; print(w.to_string(index=False))
json.dump(json.loads(w.to_json(orient="records")),open("out/contact_window.json","w"))
# depth relative to own usual
nb["zc"]=nb.bz-nb.groupby("name").bz.transform("mean")
L=["Z 0.4+ below usual","Z 0.1–0.4 below","Usual Z (±0.1)","Z 0.1–0.4 above","Z 0.4+ above usual"]
nb["depth"]=pd.cut(nb.zc,[-3,-0.4,-0.1,0.1,0.4,3],labels=L)
c=c.merge(nb[["id","depth"]],on="id")
a=nb.groupby("depth",observed=True).apply(lambda d:pd.Series(dict(pitches=len(d),zone=100*d.zone.mean(),chase=100*d[~d.zone].swing.mean(),whiff=100*d.whiff.sum()/d.swing.sum())))
b=c.groupby("depth",observed=True).apply(lambda d:pd.Series(dict(perfect=100*(d.type_of_contact==2).mean(),hit=100*d.secondary_result.isin([7,8,9,10]).mean(),foul=100*(d.primary_result==1).mean(),frame=d.frame_of_swing_upon_contact.mean())))
dp=a.join(b).round(1).reset_index(); dp["frame"]=dp.frame.round(2); dp["pitches"]=dp.pitches.astype(int); dp["depth"]=dp.depth.astype(str)
print(dp)
json.dump(json.loads(dp.to_json(orient="records")),open("out/depth.json","w"))
