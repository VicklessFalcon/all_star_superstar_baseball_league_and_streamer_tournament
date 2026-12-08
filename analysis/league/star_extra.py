"""Star swing outcomes by batter (rebuilds snapshots/star_extra.csv). Needs pitches.pkl (step 2).
Star swings (type_of_swing 3) in complete-log league games. miss = burned (no contact); foul; fair = fair contact;
good/sour_of_contact = nice-or-perfect vs sour share of star contact (fouls included); hit = share of star swings that
became hits; hr = star home runs; burned = 100 - hit (old definition, kept for the file); per_game = star swings per
complete-log game batted in. Percentages are of all star swings unless noted."""
from paths import EXPORT
import pandas as pd, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from counts import NAME
e = pd.read_pickle("pitches.pkl")
cs = pd.read_csv(EXPORT + "contact_summary.csv", usecols=["id", "type_of_contact", "secondary_result"]).rename(columns={"id": "cid"})
e = e.merge(cs, left_on="contact_summary_id", right_on="cid", how="left")
games = e.groupby("batter").game_id.nunique()
s = e[e.type_of_swing == 3].copy()
s["miss"] = ~s.contact; s["foul"] = s.contact & (s.primary_result == 1); s["fair"] = s.contact & (s.primary_result != 1)
s["sour"] = s.contact & s.type_of_contact.isin([0, 4]); s["hit"] = s.secondary_result.isin([7, 8, 9, 10]); s["hr"] = s.secondary_result == 10

def star(d, g):
    n = len(d); k = d.contact.sum(); r = lambda v: round(100 * v, 2)
    return pd.Series(dict(star_swings=n, miss=r(d.miss.mean()), foul=r(d.foul.mean()), fair=r(d.fair.mean()),
        good_of_contact=r(1 - d.sour.sum() / k), sour_of_contact=r(d.sour.sum() / k), hit=r(d.hit.mean()), hr=int(d.hr.sum()),
        burned=r(1 - d.hit.mean()), per_game=round(n / g, 2)))

D = pd.DataFrame({b: star(d, games[b]) for b, d in s.groupby("batter")}).T
D.index = D.index.map(NAME); D.index.name = "name"
for c in ["star_swings", "hr"]: D[c] = D[c].astype(int)
D = D.sort_index()
D.to_csv("star_extra.csv")
star(s, games.sum()).to_frame("League").T.rename_axis("name").to_csv("star_extra_league.csv")
print(D)
