# All-Star league: base tables for greatest seasons (league-only games, both players on roster). Season = cycle (S2 from 2026-01-01).
import duckdb, pandas as pd
D='/mnt/project-files/rio_data/'; OUT='/tmp/asl/'
NAME={6109:'Phillie',5735:'star0chris',3061:'GrandPooBear',5818:'Lightorias',5601:'Xwater',6934:'Andy',5903:'CJya',5999:'Fir',6000:'Moarf23',
      7100:'Wavy',4960:'Wavy',6910:'Vswed',5792:'DGR_Dave',7279:'Captain Domo',9154:'LilAggy'}
con=duckdb.connect(); con.sql("SET memory_limit='6GB'")
con.register('nm',pd.DataFrame({'uid':list(NAME),'nm':list(NAME.values())}))
ids=','.join(map(str,NAME))
con.sql(f"""create table g as select g.*, gh.tag_set_id, case when g.date_time_start>=1767225600 then 'S2' else 'S1' end season
 from '{D}game.parquet' g join '{D}game_history.parquet' gh using(game_id)
 where gh.tag_set_id in (146,188,138,79) and g.away_player_id in ({ids}) and g.home_player_id in ({ids})""")
con.sql(f"create table c as select c.*, nm.nm player, ch.name char from '{D}character_game_summary.parquet' c join g using(game_id) join nm on nm.uid=c.user_id join '{D}character.parquet' ch on ch.char_id=c.char_id")
for t in ['g','c']: con.sql(f"copy {t} to '{OUT}{t}.parquet' (format parquet)")
print(con.sql("select season, count(*) games, min(innings_played) from g group by 1 order by 1").df(), con.sql("select count(*) from g").fetchall())
print(con.sql("select distinct version from g").df().T)
