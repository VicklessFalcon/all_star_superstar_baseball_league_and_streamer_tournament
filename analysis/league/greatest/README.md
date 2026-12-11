# Greatest seasons (recap section 16)

Runs in the cloud on the Project Rio Parquet copy (not the CSV export). Needs `pip install duckdb pyarrow pandas`.
Edit `D` in each script to point at the Parquet folder, then run in order:

1. `base.py` – league-only games (both players on the roster, tags 146/188/138/79) into /tmp/asl. Should report 929 games.
2. `lw.py` – season-agnostic wOBA scale (`runs.json`); the weights themselves come from the site's `data/league.json`.
3. `greatest.py` – official S1 (146) and S2 (188) games only; every player x character x season, duplicates numbered by batting order (-1, -2).
   Ranked per game the player played (S1 was much shorter): hitting by wRAA, pitching by runs saved vs league RA9, two-way by the sum.
   Qualify: 2.5 PA or 1 IP per player game, and 15+ player games. Writes /tmp/asl/charseasons.json; the site files
   (data/great_hit.json, great_pit.json, great_two.json, awards.json) were made from it. Awards are the official winners (Alex, Dec 10 2026).
4. `xruns.py` – recap section 04 xRuns: linear-weight runs above average, batting and pitching, from complete-log games (needs comp.parquet: complete-log game ids, same test as the NNL base.py). Writes xruns.json -> data/xruns.json.
5. `xcontact.py` – contact-based expected runs (out-of-fold gradient boosting on ball flight, 88% accurate) plus linear-weight runs; writes xcontact.json. Its xr_bat, xr_pit, xc_pit, def_pit were merged into data/players.json (sit_bat/sit_pit = RE24 minus xRuns), and xr_bat/xr_pit replace the RE24 values in data/report/ranks.json. Supersedes xruns.py.
