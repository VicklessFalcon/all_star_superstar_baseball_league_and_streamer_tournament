"""Every character's appearances, team win %, captain games and superstar selections in league games
(out/char_usage.json, recap section 10). Colors of the same character are combined (chars.CHAR), so a roster
with two Nokis counts twice. Needs player_games.csv (step 1)."""
from paths import EXPORT
import pandas as pd, json, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from chars import CHAR
pg = pd.read_csv("player_games.csv")
cg = pd.read_csv(EXPORT + "character_game_summary.csv", usecols=["game_id", "char_id", "user_id", "captain", "superstar"])
cg = cg[cg.game_id.isin(pg.game_id)].copy()
cg["player"] = cg.user_id.map(lambda u: {7100: 4960}.get(int(u), int(u)))
cg = cg.merge(pg[["game_id", "player", "win"]], on=["game_id", "player"], how="left")
assert cg.win.notna().all(), "character rows without a game result"
cg["char"] = cg.char_id.map(CHAR); cg["captain"] = cg.captain.astype(bool); cg["superstar"] = cg.superstar.astype(bool)
g = cg.groupby("char")
D = pd.DataFrame(dict(appearances=g.size(), superstar=g.superstar.sum(), wins=g.win.sum(),
                      captain=g.captain.sum(), captain_wins=g.apply(lambda d: d[d.captain].win.sum())))
D["superstar_pct"] = (D.superstar / D.appearances).round(4); D["win_pct"] = (D.wins / D.appearances).round(4)
D = D.astype({c: int for c in ["appearances", "superstar", "wins", "captain", "captain_wins"]}).sort_values("appearances", ascending=False)
assert D.captain.sum() == len(pg), "expected one captain per team-game"
D = D.reset_index()[["char", "appearances", "superstar", "superstar_pct", "wins", "win_pct", "captain", "captain_wins"]]
json.dump(json.loads(D.to_json(orient="records")), open("out/char_usage.json", "w", encoding="utf-8"))
print(D.to_string(index=False)); print("league superstar rate", round(cg.superstar.mean(), 4))
