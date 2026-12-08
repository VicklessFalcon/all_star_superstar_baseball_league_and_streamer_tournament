"""Compares the rebuilt pitching_extra.csv, approach_extra.csv and star_extra.csv with the saved copies in snapshots/.
Prints every value that differs. Run after pitching_extra.py, approach_extra.py and star_extra.py."""
import pandas as pd
bad = 0
for f, key in [("pitching_extra.csv", "pitcher"), ("approach_extra.csv", "name"), ("star_extra.csv", "name")]:
    old = pd.read_csv("snapshots/" + f).set_index(key); new = pd.read_csv(f).set_index(key)
    new = new.reindex(index=old.index, columns=old.columns)
    diff = (old - new).abs()
    tol = 0.0011 if f != "star_extra.csv" else 0.011
    m = diff > tol
    n = int(m.sum().sum()); bad += n
    print(f"{f}: {n} of {old.size} values differ")
    if n:
        for c in old.columns[m.any()]:
            rows = m.index[m[c]]
            print(f"  {c}:", ", ".join(f"{r} {old.at[r, c]} vs {new.at[r, c]}" for r in rows[:6]), "..." if len(rows) > 6 else "")
print("ALL MATCH" if bad == 0 else f"{bad} differences")
