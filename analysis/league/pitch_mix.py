"""Pitch mix by pitcher and pitch type (rebuilds the lost pitch_mix.csv and pitch_type_league.csv, and writes
out/pitch_mix.json for the recap's section 09). Needs pitches.pkl (step 2). Bunts excluded, like the approach tables.
Pitch types: curve (pitch_type 0), charge pitches (pitch_type 1) split by charge_pitch_type into slider and
perfect charge, changeup (pitch_type 2), star pitch (star_pitch flag). Check the printed league counts against
data/pitch_types.json: if they differ, fix LABEL below."""
from paths import EXPORT, SITE
import pandas as pd, json, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from counts import NAME
e = pd.read_pickle("pitches.pkl"); nb = e[~e.bunt]
cols = pd.read_csv(EXPORT + "pitch_summary.csv", nrows=0).columns
use = ["id", "pitch_type", "charge_pitch_type"] + [c for c in ["star_pitch"] if c in cols]
ps = pd.read_csv(EXPORT + "pitch_summary.csv", usecols=use).rename(columns={"id": "psid"})
nb = nb.drop(columns=[c for c in use[1:] if c in nb]).merge(ps, left_on="pitch_summary_id", right_on="psid")
print("pitch_type x charge_pitch_type x star:"); print(nb.groupby([c for c in use[1:]]).size())

def LABEL(r):
    if "star_pitch" in r and r["star_pitch"] == 1: return "Star pitch"
    if r["pitch_type"] == 0: return "Curve"
    if r["pitch_type"] == 2: return "Changeup"
    return "Slider" if r["charge_pitch_type"] == 2 else "Perfect charge"
nb["pt"] = nb.apply(LABEL, axis=1)

def stats(d, tot):
    o = d[~d.zone]
    return pd.Series(dict(n=len(d), share=round(100 * len(d) / tot, 1), zone=round(100 * d.zone.mean(), 1),
                          chase=round(100 * o.swing.mean(), 1) if len(o) else None,
                          whiff=round(100 * d.whiff.sum() / d.swing.sum(), 1) if d.swing.sum() else None))
lgp = nb.groupby("pt").apply(lambda d: stats(d, len(nb))).reset_index()
print("league (compare with data/pitch_types.json):"); print(lgp)
pub = {r["pitch"]: r["n"] for r in json.load(open(SITE + "data/pitch_types.json", encoding="utf-8"))}
print("matches published counts:", all(abs(pub.get(p, -1) - n) < 0.5 for p, n in zip(lgp.pt, lgp.n)))
lgp.to_csv("pitch_type_league.csv", index=False)
tot = nb.groupby("pitcher").size()
pp = nb.groupby(["pitcher", "pt"]).apply(lambda d: stats(d, tot[d.name[0]])).reset_index()
pp["name"] = pp.pitcher.map(NAME)
pp.pivot(index="name", columns="pt", values="share").fillna(0).to_csv("pitch_mix.csv")
out = pp[["name", "pt", "n", "share", "zone", "chase", "whiff"]].rename(columns={"pt": "pitch"})
out = pd.concat([out, lgp.rename(columns={"pt": "pitch"}).assign(name="League")])
json.dump(json.loads(out.to_json(orient="records")), open("out/pitch_mix.json", "w", encoding="utf-8"))
print(out.to_string(index=False))
