"""Balls taken by count and contact on strikes, by batter (rebuilds snapshots/approach_extra.csv). Needs pitches.pkl (step 2).
Non-bunt pitches in complete-log league games. A ball taken is a pitch outside the zone the batter let go.
fp_ball_take = first pitches outside the zone taken; early_ball_take = at 0-1 strikes; two_k_ball_take = at 2 strikes;
two_k_adjust = two_k_ball_take - early_ball_take; zone_contact = contact per swing at pitches in the zone.
n_fp = first pitches outside the zone; n_2k = two-strike pitches outside the zone."""
import pandas as pd, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from counts import NAME
e = pd.read_pickle("pitches.pkl"); nb = e[~e.bunt]

def bat(d):
    o = d[~d.zone]; z = d[d.zone]; early = d.strikes < 2
    fpo = o[o.fp]; eo = o[o.strikes < 2]; to = o[o.strikes == 2]
    zc = lambda x: 100 * (x.swing & x.contact).sum() / x.swing.sum()
    r = dict(fp_ball_take=round(100 * fpo.tk.mean(), 1), two_k_ball_take=round(100 * to.tk.mean(), 1), zone_contact=round(zc(z), 1),
             n_fp=int(len(fpo)), n_2k=int(len(to)), early_ball_take=round(100 * eo.tk.mean(), 1))
    r["two_k_adjust"] = round(r["two_k_ball_take"] - r["early_ball_take"], 1)
    # league-only extras used in the recap text
    r.update(zone_contact_early=round(zc(z[z.strikes < 2]), 1), zone_contact_2k=round(zc(z[z.strikes == 2]), 1),
             whiff_early=round(100 * d[early].whiff.sum() / d[early].swing.sum(), 1),
             whiff_2k=round(100 * d[~early].whiff.sum() / d[~early].swing.sum(), 1))
    return pd.Series(r)

D = nb.groupby("batter").apply(bat); D.index = D.index.map(NAME); D.index.name = "name"
for c in ["n_fp", "n_2k"]: D[c] = D[c].astype(int)
D = D.sort_index()
cols = ["fp_ball_take", "two_k_ball_take", "zone_contact", "n_fp", "n_2k", "early_ball_take", "two_k_adjust"]
D[cols].to_csv("approach_extra.csv")
L = bat(nb).to_frame("League").T.rename_axis("name"); L.to_csv("approach_extra_league.csv")
print(D[cols]); print(L.T)
