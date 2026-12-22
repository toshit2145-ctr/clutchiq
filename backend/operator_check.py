from pathlib import Path

import pandas as pd

DATA = Path(__file__).parent.parent / "data"
k = pd.read_csv(DATA / "vct_kills.csv")

league_op = (k["weapon"] == "operator").mean() * 100
print(f"League Operator kill share: {league_op:.2f}%  ({int((k['weapon'] == 'operator').sum())} of {len(k)})")

g = k.groupby(["team", "player"]).agg(
    kills=("weapon", "size"),
    op_kills=("weapon", lambda s: int((s == "operator").sum())),
    matches=("series_id", "nunique"),
)
g["op_share"] = (g["op_kills"] / g["kills"] * 100).round(1)
g = g[g["kills"] >= 150]

print("\n=== Top 15 Operator players (min 150 kills) ===")
print(g.sort_values("op_kills", ascending=False).head(15).to_string())

print("\n=== Operator kills per map (league) ===")
op = k[k["weapon"] == "operator"]
per_map = (op.groupby("map").size() / k.groupby("map").size() * 100).round(1)
print(per_map.sort_values(ascending=False).to_string())