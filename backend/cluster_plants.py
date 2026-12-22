from pathlib import Path

import pandas as pd
from sklearn.cluster import KMeans

DATA = Path(__file__).parent.parent / "data"
df = pd.read_csv(DATA / "c9_plants.csv")

print("Total plants:", len(df))
print("Round range:", df["round"].min(), "to", df["round"].max())

THREE_SITE_MAPS = {"haven", "lotus"}
df["site"] = ""

for m, g in df.groupby("map"):
    k = 3 if str(m).lower() in THREE_SITE_MAPS else 2
    if len(g) < k:
        continue
    km = KMeans(n_clusters=k, n_init=10, random_state=42).fit(g[["x", "y"]])
    centers = km.cluster_centers_
    order = sorted(range(k), key=lambda i: centers[i][0])
    label_of = {c: f"S{rank + 1}" for rank, c in enumerate(order)}
    df.loc[g.index, "site"] = [label_of[c] for c in km.labels_]

df.to_csv(DATA / "c9_plants_sites.csv", index=False)
print("Saved: c9_plants_sites.csv")

c9 = df[df["team"].str.contains("Cloud9", na=False)]
print("\nCloud9 plants:", len(c9), "| Opponent plants:", len(df) - len(c9))
print("\nSample rows (Cloud9):")
print(c9[["map", "round", "opponent", "site"]].head(8).to_string(index=False))