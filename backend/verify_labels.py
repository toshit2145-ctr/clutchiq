from itertools import permutations
from pathlib import Path

import pandas as pd
import requests

DATA = Path(__file__).parent.parent / "data"
df = pd.read_csv(DATA / "vct_plants_sites.csv").dropna(subset=["site"])
api = requests.get("https://valorant-api.com/v1/maps", timeout=30).json()["data"]
by_name = {m["displayName"].lower(): m for m in api}


def site_letter(c):
    for text in ((c.get("superRegionName") or ""), (c.get("regionName") or "")):
        t = text.strip().upper()
        for letter in ("A", "B", "C"):
            if t in (letter, f"{letter} SITE"):
                return letter
    return None


rows = []
for map_name, g in df.groupby("map"):
    info = by_name.get(map_name)
    centers = g.groupby("site")[["x", "y"]].median()
    sites = list(centers.index)

    # har letter ke liye callout points ka average (poori site ka center)
    pts = {}
    for c in info["callouts"]:
        L = site_letter(c)
        if L:
            pts.setdefault(L, []).append((c["location"]["x"], c["location"]["y"]))
    letters = sorted(pts)
    if len(letters) < len(sites):
        print(f"[{map_name}] letters kam hain, skip")
        continue

    def dist(site, letter):
        cx, cy = centers.loc[site, "x"], centers.loc[site, "y"]
        return min(((px - cx) ** 2 + (py - cy) ** 2) ** 0.5 for px, py in pts[letter])

    options = []
    for perm in permutations(letters, len(sites)):
        total = sum(dist(s, l) for s, l in zip(sites, perm))
        options.append((total, dict(zip(sites, perm))))
    options.sort(key=lambda o: o[0])
    best, second = options[0], options[1]
    ratio = second[0] / best[0] if best[0] else 99
    verdict = "OK" if ratio >= 1.5 else "UNSURE"
    print(f"[{map_name}] best={best[1]} total={best[0]:.0f} | next={second[1]} total={second[0]:.0f} | ratio={ratio:.2f} {verdict}")
    for s, l in best[1].items():
        rows.append({"map": map_name, "site": s, "label": l, "verified": verdict == "OK"})

pd.DataFrame(rows).to_csv(DATA / "site_labels.csv", index=False)
print("\nSaved: site_labels.csv")