from pathlib import Path

import pandas as pd
import requests

DATA = Path(__file__).parent.parent / "data"
df = pd.read_csv(DATA / "vct_plants_sites.csv").dropna(subset=["site"])

api = requests.get("https://valorant-api.com/v1/maps", timeout=30).json()["data"]
by_name = {m["displayName"].lower(): m for m in api}


def site_letter(callout):
    sup = (callout.get("superRegionName") or "").strip().upper()
    reg = (callout.get("regionName") or "").strip().upper()
    for text in (sup, reg):
        for letter in ("A", "B", "C"):
            if text in (letter, f"{letter} SITE"):
                return letter
    return None


rows = []
for map_name, g in df.groupby("map"):
    info = by_name.get(map_name)
    if not info or not info.get("callouts"):
        print(f"[{map_name}] callouts nahi mile, skip")
        continue

    centers = g.groupby("site")[["x", "y"]].median()
    callouts = []
    for c in info["callouts"]:
        letter = site_letter(c)
        if letter:
            callouts.append((letter, c["location"]["x"], c["location"]["y"]))
    if not callouts:
        print(f"[{map_name}] site callouts nahi mile, skip")
        continue

    def match(swap):
        total, result = 0.0, {}
        for site, r in centers.iterrows():
            cx, cy = (r["y"], r["x"]) if swap else (r["x"], r["y"])
            best = min(callouts, key=lambda c: (c[1] - cx) ** 2 + (c[2] - cy) ** 2)
            dist = ((best[1] - cx) ** 2 + (best[2] - cy) ** 2) ** 0.5
            total += dist
            result[site] = (best[0], dist)
        return total, result

    t0, r0 = match(False)
    t1, r1 = match(True)
    total, result = (t0, r0) if t0 <= t1 else (t1, r1)
    print(f"[{map_name}] mode={'swapped' if t1 < t0 else 'direct'}  "
          + "  ".join(f"{s}->{l} (dist {d:.0f})" for s, (l, d) in sorted(result.items())))
    for s, (l, d) in result.items():
        rows.append({"map": map_name, "site": s, "label": l, "distance": round(d)})

out = pd.DataFrame(rows)
out.to_csv(DATA / "site_labels.csv", index=False)
print("\nSaved: site_labels.csv")
dups = out.groupby("map")["label"].apply(lambda s: s.duplicated().any())
print("Maps jahan do cluster ko same naam mila (galat):", list(dups[dups].index))