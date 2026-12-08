"""Adds the measures that were built after build_page_data.py to the site JSON in out/,
and builds out/fielding.json. Run after the step scripts (see README), before copying out/ to data/."""
import io, contextlib, json
import numpy as np
import pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
    from counts import NAME

def load(n): return json.load(open(f"out/{n}.json", encoding="utf-8"))
def save(n, d): json.dump(d, open(f"out/{n}.json", "w", encoding="utf-8"), ensure_ascii=False)

P, L, ER = load("players"), load("league"), load("eras")

# --- pitching, balls-taken and star swing measures (pitching_extra.py, approach_extra.py, star_extra.py)
pe = pd.read_csv("pitching_extra.csv").set_index("pitcher"); pel = pd.read_csv("pitching_extra_league.csv").iloc[0]
ae = pd.read_csv("approach_extra.csv").set_index("name"); ael = pd.read_csv("approach_extra_league.csv").iloc[0]
se = pd.read_csv("star_extra.csv").set_index("name"); sel = pd.read_csv("star_extra_league.csv").iloc[0]
def extras(x, p, a, s):
    x.update(called_p=float(p.called), chase_ind=float(p.chase_ind), csw=float(p.csw), jam=float(p.jam), hit_allowed=float(p.hit_allowed),
             star_swings=int(s.star_swings), star_pg=round(float(s.per_game), 1), star_miss=round(float(s.miss), 1), star_foul=round(float(s.foul), 1),
             star_fair=round(float(s.fair), 1), star_good=round(float(s.good_of_contact), 1), star_hit=round(float(s.hit), 1),
             star_burned=round(float(s.burned), 1), star_hr=int(s.hr), zone_contact=float(a.zone_contact), fp_ball_take=float(a.fp_ball_take),
             early_ball_take=float(a.early_ball_take), two_k_ball_take=float(a.two_k_ball_take), two_k_adjust=float(a.two_k_adjust))
for x in P:
    n = x["name"]; extras(x, pe.loc[n], ae.loc[n], se.loc[n])
extras(L[0], pel, ael, sel)
L[0].pop("star_pg"); L[0].pop("two_k_adjust")   # league two_k_adjust is set below; star_pg isn't a league field
for k in ["zone_contact_early", "zone_contact_2k", "whiff_early", "whiff_2k"]: L[0][k] = float(ael[k])

# --- plate approach extras (sour contact by count) and pitching/approach league values
sour = pd.read_csv("sour_extra.csv").set_index("name")
# --- baserunning, record, stars
dp = pd.read_csv("dp_extra.csv").set_index("name")
rpg = pd.read_csv("runs_pg.csv").set_index("name")
rpe = pd.read_csv("runs_pg_era.csv").set_index(["era", "name"])
eff = pd.read_csv("star_eff.csv").set_index("name")

for x in P:
    n = x["name"]
    x["early_sour"] = float(sour.early_sour[n]); x["two_k_sour"] = float(sour.two_k_sour[n])
    x["dp"] = int(dp.dp[n]); x["dp_pg"] = float(dp.dp_pg[n]); x["dp_air_pg"] = float(dp.dp_air_pg[n])
    x["rpg"] = float(rpg.rpg[n]); x["rapg"] = float(rpg.rapg[n])
    x["star_out"] = round(x["star_fair"] - x["star_hit"], 1)
    x["star_nohit"] = round(x["star_foul"] + x["star_out"], 1)
    x["star_rps"] = round(float(eff.rps[n]), 3)
for x in ER:
    x["rpg"] = float(rpe.rpg[(x["era"], x["name"])]); x["rapg"] = float(rpe.rapg[(x["era"], x["name"])])

# league values: pooled over all league pitches/contact, not the average of players
X = pd.read_pickle("pitches.pkl"); nb = X[~X.bunt]; fp = nb[nb.fp]
f = pd.read_pickle("field.pkl")
lg = L[0]
lg["first_take"] = round(fp.tk.mean() * 100, 1)
lg["first_strike"] = round((1 - fp.ball.mean()) * 100, 1)
lg["whiff_ind"] = round(nb.whiff.sum() / nb.swing.sum() * 100, 1)
lg["two_k_adjust"] = round(lg["two_k_ball_take"] - lg["early_ball_take"], 1)
cs = pd.read_csv(__import__("paths").EXPORT + "contact_summary.csv", usecols=["id", "type_of_contact", "secondary_result"]).rename(columns={"id": "cid"})
c = X[~X.bunt & X.contact].merge(cs, left_on="contact_summary_id", right_on="cid")
c["sour"] = c.type_of_contact.isin([0, 4]); c["hit"] = c.secondary_result.isin([7, 8, 9, 10])
lg["jam"] = round(c.sour.mean() * 100, 1); lg["hit_allowed"] = round(c.hit.mean(), 3)
lg["early_sour"] = round(c[c.strikes < 2].sour.mean() * 100, 1); lg["two_k_sour"] = round(c[c.strikes == 2].sour.mean() * 100, 1)
dpall = f[f.result_num_of_outs >= 2]; caught = dpall[dpall.secondary_result == 0]
air = f[(f.secondary_result == 0) & (f.outs < 2) & f[["runner_on_1", "runner_on_2", "runner_on_3"]].notna().any(axis=1)]
G = sum(p["G"] for p in P)
lg["dp_pg"] = round(len(dpall) / G, 3); lg["dp_air_pg"] = round(len(caught) / G, 3)
lg["dp_air_rate"] = round(len(caught) / len(air) * 100, 1); lg["dp_air_share"] = round(len(caught) / len(dpall) * 100, 1)
lg["star_out"] = round(lg["star_fair"] - lg["star_hit"], 1); lg["star_nohit"] = round(lg["star_foul"] + lg["star_out"], 1)
lg["star_rps"] = round(float(eff.runs.sum() / eff.swings.sum()), 3)

# --- fielding.json (per player + league row)
fe = pd.read_csv("fielding_extra.csv").set_index("name")
f["fp"] = f.pitcher.map(NAME)
fair = f[f.primary_result.isin([0, 2, 3])]
fld = fair[fair.fid.notna()]; b = fld[fld.bunt]
mfs = (fld.groupby("fp").manual_select.apply(lambda s: (s == 3).mean()) * 100).round(1)
yb = (b.groupby("fp").manual_select.apply(lambda s: (s == 1).mean()) * 100).round(1)
xb = (b.groupby("fp").manual_select.apply(lambda s: (s == 2).mean()) * 100).round(1)
rows = []
for p in P:
    n = p["name"]; r = fe.loc[n]
    rows.append(dict(name=n, G=int(r.G), bip=int(r.bip), oae=float(round(r.oae)), oae100=float(r.oae100), dp_ch=int(r.dp_ch), dp_rate=float(r.dp_rate),
                     bunts_faced=int(r.bunts_faced), bunt_hits=int(r.bunt_hits), bunt_hits_pg=float(r.bunt_hits_pg), bunt_hit_rate=float(r.bunt_hit_rate),
                     fc=int(r.fc), fc_pg=float(r.fc_pg), wall_jumps=int(r.wall_jumps), wall_jump_outs=int(r.wall_jump_outs),
                     mfs=float(mfs[n]), y_bunt=float(yb[n]), x_bunt=float(xb[n])))
bb = fair[fair.bunt]
bh = (bb.bat_safe & (bb.others_out == 0) & ~bb.secondary_result.isin([11, 12])).sum()
fcn = (fair.bat_safe & (fair.others_out > 0) & ~fair.secondary_result.isin([7, 8, 9, 10])).sum()
ch = fair[fair.runner_on_1.notna() & (fair.outs < 2) & (fair.ball_max_height < 3) & (fair.secondary_result != 10)]
rows.append(dict(name="League", G=int(fe.G.sum() / 2), bip=int(fe.bip.sum()), oae=0, oae100=0.0, dp_ch=int(len(ch)),
                 dp_rate=round(float((ch.result_num_of_outs >= 2).mean() * 100), 1), bunts_faced=int(len(bb)), bunt_hits=int(bh),
                 bunt_hits_pg=round(float(bh / fe.G.sum()), 3), bunt_hit_rate=round(float(bh / len(bb) * 100), 1), fc=int(fcn), fc_pg=round(float(fcn / fe.G.sum()), 3),
                 wall_jumps=int(fe.wall_jumps.sum()), wall_jump_outs=int(fe.wall_jump_outs.sum()),
                 mfs=round(float((fld.manual_select == 3).mean() * 100), 1), y_bunt=round(float((b.manual_select == 1).mean() * 100), 1),
                 x_bunt=round(float((b.manual_select == 2).mean() * 100), 1)))

save("players", P); save("league", L); save("eras", ER); save("fielding", rows)
print("out/ updated: players, league, eras, fielding")
