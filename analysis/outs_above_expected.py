"""Outs above expected (OAE) for the All-Star Superstar Baseball League.

Reads the Project Rio CSV exports (event, pitch_summary, contact_summary,
game, game_history, character_game_summary, roster_users) and credits each
fielding player with actual outs minus expected outs on fair balls in play.

Usage:  python outs_above_expected.py path/to/assb_export/
Output: outs_above_expected.csv (one row per fielding player)

How it works
1. Games: league games only. Tag sets 146 (S1), 188 (S2), 138 (GPB Spring
   Training) and 79 (Base Game + QoL), with both players on the league roster.
   Games whose event log is incomplete (doesn't start at 0-0 in the top of
   the 1st, or doesn't add up to the final score) are dropped.
2. Balls: fair contact (primary_result 0, 2 or 3) that wasn't a bunt
   (type_of_swing 0) or a home run (secondary_result 10).
3. Outcome: y = 1 if the play recorded at least one out
   (event.result_num_of_outs > 0), else 0.
4. Expected outs: a gradient-boosted classifier (scikit-learn
   HistGradientBoostingClassifier) predicts y from ball flight only:
   landing x/z, landing distance and angle, hang time, max height, ball
   power, horizontal and vertical launch angle, plus the number of outs.
   It never sees who was batting or fielding. Predictions are made
   out of fold (5-fold cross-fitting), so no ball is scored by a model that
   trained on it.
5. OAE per player = sum of (y - expected) over balls hit against them.
   The table also gives OAE per 100 balls in play.

The fielding player is the user whose team was in the field, so OAE is team
defense: positioning, fielder control and MFS, and the fielding ability
of the characters they rostered.
"""
import sys
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import KFold

X = sys.argv[1] if len(sys.argv) > 1 else "assb_export/"
X = X if X.endswith(("/", "\\")) else X + "/"
TAGS = {146, 188, 138, 79}
DISPLAY = {"GPB": "GrandPooBear", "cjfartya": "CJya", "DGR": "DGR_Dave", "Wavyy": "Wavy",
           "Andu": "Andy", "Domo": "Captain Domo", "Lig": "Lightorias"}
ALIAS = {7100: 4960}  # wavyoogy is Wavy's account
EXCLUDE = {"Sqump"}

# --- league roster and games -------------------------------------------------
r = pd.read_csv(X + "roster_users.csv")
r = r[~r.roster_name.isin(EXCLUDE)]
NAME = {int(i): DISPLAY.get(n, n) for i, n in zip(r.id, r.roster_name)}
NAME[7100] = "Wavy"
canon = lambda u: ALIAS.get(int(u), int(u))

g = pd.read_csv(X + "game.csv").merge(
    pd.read_csv(X + "game_history.csv")[["game_id", "tag_set_id"]], on="game_id")
g = g[g.tag_set_id.isin(TAGS) & g.away_player_id.isin(NAME) & g.home_player_id.isin(NAME)]
games = set(g.game_id)

# --- drop games with incomplete event logs ---------------------------------
ev = pd.read_csv(X + "event.csv")
ev = ev[ev.game_id.isin(games)].sort_values(["game_id", "event_num"])
run = pd.read_csv(X + "runner.csv", usecols=["id", "result_base"])
scored = set(run.loc[run.result_base == 4, "id"])
first = ev.groupby("game_id").head(1).set_index("game_id")
last = ev.groupby("game_id").tail(1).set_index("game_id")
runs = last[["runner_on_0", "runner_on_1", "runner_on_2", "runner_on_3"]].isin(scored).sum(axis=1)
away = last.away_score + runs.where(last.half_inning == 0, 0)
home = last.home_score + runs.where(last.half_inning == 1, 0)
fin = g.set_index("game_id").reindex(last.index)
complete = last.index[(first.inning == 1) & (first.half_inning == 0) & (first.away_score == 0)
                      & (first.home_score == 0) & (away == fin.away_score) & (home == fin.home_score)]
ev = ev[ev.game_id.isin(complete)]

# --- who was in the field -----------------------------------------------------
cg = pd.read_csv(X + "character_game_summary.csv", usecols=["id", "user_id", "game_id"])
cg = cg[cg.game_id.isin(complete)]
uid = dict(zip(cg.id, cg.user_id.map(canon)))
ev["fielder"] = ev.pitcher_id.map(uid).map(NAME)

# --- batted balls -------------------------------------------------------------
p = pd.read_csv(X + "pitch_summary.csv", usecols=["id", "type_of_swing", "contact_summary_id"])
c = pd.read_csv(X + "contact_summary.csv").rename(columns={"id": "cid"})
b = ev.merge(p, left_on="pitch_summary_id", right_on="id", suffixes=("", "_p"))
b = b[b.contact_summary_id.notna()].merge(c, left_on="contact_summary_id", right_on="cid")
b = b[b.primary_result.isin([0, 2, 3]) & (b.type_of_swing != 0) & (b.secondary_result != 10)].copy()

b["dist"] = np.hypot(b.ball_x_landing_pos, b.ball_z_landing_pos)
b["ang"] = np.degrees(np.arctan2(b.ball_x_landing_pos, b.ball_z_landing_pos))
F = ["ball_x_landing_pos", "ball_z_landing_pos", "dist", "ang", "ball_hang_time", "ball_max_height",
     "ball_power", "ball_horiz_angle", "ball_vert_angle", "outs"]
b["y"] = (b.result_num_of_outs > 0).astype(int)

# --- expected outs, out of fold ----------------------------------------------
b["xo"] = np.nan
for tr, te in KFold(5, shuffle=True, random_state=1).split(b):
    m = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.06, random_state=1)
    m.fit(b.iloc[tr][F], b.iloc[tr].y)
    b.iloc[te, b.columns.get_loc("xo")] = m.predict_proba(b.iloc[te][F])[:, 1]
print(f"{len(complete)} games, {len(b)} balls in play, out rate {b.y.mean():.3f}, "
      f"expected {b.xo.mean():.3f}, AUC {roc_auc_score(b.y, b.xo):.3f}")

# --- credit the fielding player ----------------------------------------------
out = b.groupby("fielder").agg(balls_in_play=("y", "size"), outs=("y", "sum"), expected=("xo", "sum"))
out["oae"] = out.outs - out.expected
out["oae_per_100"] = out.oae / out.balls_in_play * 100
out = out.sort_values("oae_per_100", ascending=False).round(2)
out.to_csv("outs_above_expected.csv")
print(out)
