import sys
from io import BytesIO
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import requests
from PIL import Image

map_name = sys.argv[1] if len(sys.argv) > 1 else "lotus"

DATA = Path(__file__).parent.parent / "data"
df = pd.read_csv(DATA / "vct_plants_sites.csv").dropna(subset=["site"])
d = df[df["map"] == map_name]
print("Plants on", map_name, ":", len(d))

maps = requests.get("https://valorant-api.com/v1/maps", timeout=30).json()["data"]
info = next((m for m in maps if m["displayName"].lower() == map_name), None)
if info is None:
    raise SystemExit("Map API mein nahi mila: " + map_name)

print("Transform:", info["xMultiplier"], info["yMultiplier"],
      info["xScalarToAdd"], info["yScalarToAdd"])

img = Image.open(BytesIO(requests.get(info["displayIcon"], timeout=30).content)).convert("RGBA")
W, H = img.size

# game (x, y) -> minimap pixel
px = (d["y"] * info["xMultiplier"] + info["xScalarToAdd"]) * W
py = (d["x"] * info["yMultiplier"] + info["yScalarToAdd"]) * H

colors = {"S1": "red", "S2": "cyan", "S3": "yellow"}
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(img)
for site, g in d.groupby("site"):
    idx = g.index
    ax.scatter(px[idx], py[idx], s=14, c=colors.get(site, "white"),
               edgecolors="black", linewidths=0.3, alpha=0.8, label=site)
ax.legend(title=map_name)
ax.axis("off")

out = DATA / "plots"
out.mkdir(exist_ok=True)
fig.savefig(out / f"{map_name}.png", dpi=110, bbox_inches="tight")
print("Saved:", out / f"{map_name}.png")