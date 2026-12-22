from pathlib import Path

import pandas as pd
from sklearn.cluster import KMeans

DATA = Path(__file__).parent.parent / "data"
df = pd.read_csv(DATA / "vct_plants.csv")

print("Total plants:", len(df))
print("Matches:", df["series_id"].nunique(), "| Teams:", df["team"].nunique())
print("Round range:", df["round"].min(), "to", df["round"].max())

THREE_SITE_MAPS = {"haven", "lotus"}
df["site"] = ""

print("\n=== MAP CLUSTERS ===")
for m, g in df.groupby("map"):
    k = 3 if str(m).lower() in THREE_SITE_MAPS else 2
    if len(g) < k * 5:
        print(f"[{m}] bahut kam plants ({len(g)}), skip")
        continue
    km = KMeans(n_clusters=k, n_init=10, random_state=42).fit(g[["x", "y"]])
    centers = km.cluster_centers_
    order = sorted(range(k), key=lambda i: centers[i][0])
    label_of = {c: f"S{rank + 1}" for rank, c in enumerate(order)}
    df.loc[g.index, "site"] = [label_of[c] for c in km.labels_]

    # har plant apne center se kitna door hai (kam = clusters saaf)
    dist = km.transform(g[["x", "y"]]).min(axis=1)
    parts = []
    for c in order:
        n = int((km.labels_ == c).sum())
        parts.append(f"{label_of[c]}={n}")
    print(f"[{m}] plants={len(g)} | {' '.join(parts)} | avg dist from center={dist.mean():.0f}")

df.to_csv(DATA / "vct_plants_sites.csv", index=False)
print("\nSaved: vct_plants_sites.csv")

print("\n=== Top 12 teams (plants) ===")
print(df["team"].value_counts().head(12).to_string())

print("\n=== Plants per map ===")
print(df["map"].value_counts().to_string())