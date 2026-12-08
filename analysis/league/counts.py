from paths import EXPORT, SITE
import pandas as pd, json
X=EXPORT
r=pd.read_csv(X+"roster_users.csv")
DISPLAY={"GPB":"GrandPooBear","cjfartya":"CJya","DGR":"DGR_Dave","Wavyy":"Wavy","Andu":"Andy","Domo":"Captain Domo","Lig":"Lightorias"}
NAME={int(i):DISPLAY.get(n,n) for i,n in zip(r.id,r.roster_name)}; NAME[7100]="Wavy"
pa=pd.read_pickle("pa.pkl")
pa=pa[pa.grp.isin(["K","1B","2B","3B","HR","ROE","Out"])&~pa.result_of_ab.isin([13,14])].copy()
pa["hit"]=pa.grp.isin(["1B","2B","3B","HR"])
C=[(b,s) for s in range(3) for b in range(4)]
def row(name,d):
    o={"name":name}
    for b,s in C:
        x=d[(d.balls==b)&(d.strikes==s)]; k=f"c{b}{s}"
        o[k]=round(x.hit.mean(),3) if len(x) else None; o["n"+k]=int(len(x))
    o["all"]=round(d.hit.mean(),3); return o
order=[p["name"] for p in json.load(open(SITE+"data/players.json"))]
rows={NAME[b]:row(NAME[b],d) for b,d in pa.groupby("batter")}
out=[rows[n] for n in order]+[row("League",pa)]
json.dump(out,open("out/counts.json","w"))
df=pd.DataFrame(out).set_index("name"); print(df[[f"c{b}{s}" for b,s in C]+["all"]]); print(df[[f"nc{b}{s}" for b,s in C]].min())
