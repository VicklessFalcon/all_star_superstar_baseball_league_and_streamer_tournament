# All-Star Superstar Baseball League and Streamer Tournament

Stats from the first two seasons of the All-Star Superstar Baseball League and Streamer Tournament, a Mario Superstar Baseball league played on Project Rio.

## The site

- **Two-season recap:** https://vicklessfalcon.github.io/all_star_superstar_baseball_league_and_streamer_tournament/
- **Player reports:** https://vicklessfalcon.github.io/all_star_superstar_baseball_league_and_streamer_tournament/players.html

Link straight to one player's report by adding their name, for example `players.html?player=Vswed`.

## Where the numbers come from

Every number comes from the Project Rio database and covers league-only games (both players on the league roster) in S1, S2, GPB Spring Training and Base Game + QoL, through the end of season 2. The recap's "How these numbers were made" section explains each measure.

The fielding measure outs above expected is in [`analysis/outs_above_expected.py`](analysis/outs_above_expected.py). It runs on the Rio CSV exports (`python analysis/outs_above_expected.py path/to/export/`, needs pandas and scikit-learn) and reproduces the numbers on the site.

The scripts that build every number on the recap and player reports are in [`analysis/league/`](analysis/league/), with the run order in its README.

## Updating the site

All the numbers live in the `data/` folder as JSON files (`data/report/` for the player reports). To update the site, replace those files and commit. GitHub Pages republishes within a couple of minutes; refresh with Ctrl+F5 if you still see the old version.

The pages themselves are `index.html` and `players.html`, with shared styles and scripts in `assets/`.
