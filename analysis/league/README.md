# League analysis scripts

These build every number on the recap (`index.html`) and player reports (`players.html`).

## Setup
- Python 3 with pandas, numpy and scikit-learn. On Windows the scripts write UTF-8 explicitly, so the en-dashes in labels survive.
- A CSV export of the league games from Project Rio (the `assb_export` folder: event, pitch_summary, contact_summary, fielding_summary, runner, game, game_history, character_game_summary, character, roster_users, players).
- By default the scripts look for `MyRioProjects/assb_export` next to this repo (`MyRioProjects/assb-site`). Otherwise set `RIO_EXPORT` to the folder.

Run every step from this folder (`analysis/league`). Each step writes files the next ones read.

## Stars-on games
`core.py` drops every game where a team had all nine characters set as superstars (some Base Game + QoL games were played with stars on). Everything downstream uses `player_games.csv`, so those games are out of every number.

## Run order
| Step | Script | Makes |
|---|---|---|
| 1 | `core.py` | league games, standings base (`player_games.csv`) |
| 2 | `approach.py` | pitch table (`pitches.pkl`), complete-log games |
| 3 | `runs.py` | run expectancy, RE24, win probability, WPA (`pa.pkl`) |
| 4 | `more.py`, `more2.py` | standings, head to head, clutch games, top plays, characters, contact |
| 5 | `pos.py`, `pos_data.py` | batter positioning |
| 6 | `chars.py` | league vs competitive character comparison |
| 7 | `build_page_data.py` | first pass of `out/*.json` |
| 8 | `counts.py`, `sour_split.py` | batting average by count, sour contact by count |
| 9 | `field_explore.py`, then `fielding.py` | play-level fielding table, outs above expected and fielding measures |
| 10 | `frames.py`, then `frame_extra.py` | swing-frame measures |
| 11 | `dp_extra.py`, `star_eff.py`, `record_extra.py`, `runs_pg.py` | double plays, runs per star swing, record extras, runs per game |
| 11b | `pitching_extra.py`, `approach_extra.py`, `star_extra.py` | pitching measures (CSW, called strikes, chases/whiffs/jams induced, hit rate allowed), balls taken by count and contact on strikes, star swing outcomes |
| 11c | `pitch_mix.py` | pitch mix by pitcher and pitch type (`pitch_mix.csv`, `pitch_type_league.csv`, `out/pitch_mix.json`) |
| 11d | `char_usage.py` | every character's appearances, captain games and superstar selections (`out/char_usage.json`) |
| 12 | `exciting.py` | most exciting games (`out/exciting.json`) |
| 13 | `publish_extras.py` | adds the later measures to `out/players.json`, `league.json`, `eras.json`; builds `out/fielding.json` |
| 14 | `scout.py` | player report ranks and lists (`scout/ranks.json`, `scout/profile.json`) |

After step 14, `python check_site.py` compares `out/` and `scout/` with the published `data/` files (expect `ALL MATCH` until new games are added). Then copy `out/*.json` to `../../data/` and `scout/ranks.json`, `scout/profile.json` to `../../data/report/`.

`multistar.py` is a one-off study (multiple star swings in one at-bat) and isn't used by the site.
The outs above expected model also exists as a standalone script: `../outs_above_expected.py`.

## Snapshots
`snapshots/` keeps the season 2 results of three calculations whose original scripts were lost: `pitching_extra.csv`, `approach_extra.csv` and `star_extra.csv`. Step 11b rebuilds them from the export, and the later steps now read the rebuilt files, so new games update these measures too. The snapshots stay only as a reference: after step 11b, `python check_snapshots.py` should print `ALL MATCH` on the season 2 data.

## Still missing (found in a from-scratch test, Dec 2026)
A full run on the season 2 export rebuilt everything above, but a few inputs have no script yet. To finish that run they were copied from the published `data/` files, so these fields aren't independently checked:
- Step 7 (`build_page_data.py`) reads `field_run.csv` (steals, caught, plays, errors, double plays), `sos.csv`, `pitch_mix.csv`, `experience.csv` and `pitch_type_league.csv`, and nothing writes them.
- Nothing writes `out/eras.json`, which `runs_pg.py`, `publish_extras.py` and `scout.py` read.
- The baserunning fields in `players.json` (`stolen`, `steals_pg`, `back_to_base`, `perfect_steals`, `scramble`, `steal_inning_ended`, the `lone_*` and `back_multi` fields, and `steal_pct` as stolen ÷ (stolen + caught)) come from a lost steals step.
Until those are rewritten, keep the published copies of those files when updating the site.

## Checked
On the season 2 data, these steps reproduce `data/report/ranks.json` byte for byte and the values in `data/players.json`, `league.json`, `eras.json` and `fielding.json`.
