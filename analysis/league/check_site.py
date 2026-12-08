"""Compares freshly built out/*.json and scout/*.json with the published copies in ../../data/.
Numbers match if they agree to 3 decimals. Prints each file's mismatches (first few). Run after step 14."""
import json, os, math
SITE = os.path.join("..", "..", "data")
pairs = [(f"out/{f}", os.path.join(SITE, f)) for f in sorted(os.listdir("out")) if f.endswith(".json")]
pairs += [(f"scout/{f}", os.path.join(SITE, "report", f)) for f in ["ranks.json", "profile.json"]]
def same(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return (math.isnan(a) and math.isnan(b)) if (isinstance(a, float) and math.isnan(a)) else abs(a - b) < 0.0011
    return a == b
total = 0
for new, old in pairs:
    if not os.path.exists(old): print(f"{new}: no published copy"); continue
    A, B = json.load(open(new, encoding="utf-8")), json.load(open(old, encoding="utf-8"))
    A = A if isinstance(A, list) else [A]; B = B if isinstance(B, list) else [B]
    bad = []
    if len(A) != len(B): bad.append(f"row count {len(A)} vs published {len(B)}")
    for i, (a, b) in enumerate(zip(A, B)):
        if not isinstance(a, dict): bad += [] if same(a, b) else [f"row {i}"]; continue
        for k in sorted(set(a) | set(b)):
            if k not in a: bad.append(f"row {i} missing {k}")
            elif k not in b: bad.append(f"row {i} extra {k}")
            elif not same(a[k], b[k]): bad.append(f"row {i} {k}: {a[k]} vs published {b[k]}")
    total += len(bad)
    print(f"{new}: {'OK' if not bad else str(len(bad)) + ' differences'}")
    for x in bad[:8]: print("   ", x)
print("ALL MATCH" if total == 0 else f"{total} differences in all")
