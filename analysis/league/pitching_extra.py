"""Pitching measures by pitcher (rebuilds snapshots/pitching_extra.csv). Needs pitches.pkl (step 2).
Non-bunt pitches in complete-log league games, credited to the pitcher.
called = strikes taken without a swing per pitch; csw = called strikes + whiffs per pitch;
chase_ind = swings at pitches outside the zone; whiff_ind = misses per swing; zone = pitches in the zone;
jam = sour share of contact against (fouls included); hit_allowed = share of that contact that became a hit."""
from paths import EXPORT
import pandas as pd, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from counts import NAME
e = pd.read_pickle("pitches.pkl")
cs = pd.read_csv(EXPORT + "contact_summary.csv", usecols=["id", "type_of_contact", "secondary_result"]).rename(columns={"id": "cid"})
nb = e[~e.bunt].merge(cs, left_on="contact_summary_id", right_on="cid", how="left")
nb["called"] = nb.tk & nb.zone
nb["sour"] = nb.type_of_contact.isin([0, 4]); nb["hit"] = nb.secondary_result.isin([7, 8, 9, 10])

def pit(d):
    o = d[~d.zone]; k = d[d.contact]
    return pd.Series(dict(pitches=len(d), called=round(100 * d.called.mean(), 1), chase_ind=round(100 * o.swing.mean(), 1),
        whiff_ind=round(100 * d.whiff.sum() / d.swing.sum(), 1), csw=round(100 * (d.called | d.whiff).mean(), 1),
        zone=round(100 * d.zone.mean(), 1), jam=round(100 * k.sour.mean(), 1), hit_allowed=round(k.hit.mean(), 3)))

D = nb.groupby("pitcher").apply(pit); D.index = D.index.map(NAME); D.index.name = "pitcher"
D["pitches"] = D.pitches.astype(int)
D = D.sort_index()
D.to_csv("pitching_extra.csv")
pit(nb).to_frame("League").T.rename_axis("pitcher").to_csv("pitching_extra_league.csv")
print(D); print(pit(nb).to_dict())
