import csv
import json
from pathlib import Path

import pandas as pd
import zstandard

BASE = Path(__file__).parent.parent / "data"
DATA = BASE / "stl-hackathon-2026-grid-starter"
OUT = BASE / "vct_kills.csv"
FIELDS = ["series_id", "game_id", "map", "team", "player", "weapon"]

plants = pd.read_csv(BASE / "vct_plants.csv")
game_map = dict(zip(plants["game_id"], plants["map"]))
team_name = {
    (str(s), str(t)): n
    for s, t, n in zip(plants["series_id"], plants["team_id"], plants["team"])
}


def kill_lines(path):
    with zstandard.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            if "player-killed-player" in line:
                yield json.loads(line)


with open(DATA / "val" / "series.csv", newline="", encoding="utf-8") as f:
    series = [
        r for r in csv.DictReader(f)
        if r["event"].startswith("VCT Americas") or r["event"].startswith("VALORANT Masters")
    ]

done = set()
if OUT.exists():
    done = {str(s) for s in pd.read_csv(OUT, usecols=["series_id"])["series_id"].unique()}

new_file = not OUT.exists()
out_f = open(OUT, "a", newline="", encoding="utf-8")
writer = csv.DictWriter(out_f, fieldnames=FIELDS)
if new_file:
    writer.writeheader()

print(f"VCT series: {len(series)} | already done: {len(done)}")

for i, s in enumerate(series, 1):
    sid = s["series_id"]
    if sid in done:
        continue
    path = DATA / "val" / f"events_{sid}_grid.jsonl.zst"
    if not path.exists():
        continue
    n = 0
    try:
        for env in kill_lines(path):
            for e in env["events"]:
                if e["type"] != "player-killed-player":
                    continue
                wk = ((e["actor"].get("stateDelta") or {}).get("game") or {}).get("weaponKills") or {}
                if not wk:
                    continue
                weapon = next(iter(wk))
                games = (e.get("seriesState") or {}).get("games") or []
                gid = games[-1].get("id") if games else ""
                st = e["actor"].get("state") or {}
                writer.writerow({
                    "series_id": sid,
                    "game_id": gid,
                    "map": game_map.get(gid, ""),
                    "team": team_name.get((str(sid), str(st.get("teamId"))), ""),
                    "player": st.get("name", ""),
                    "weapon": weapon,
                })
                n += 1
        out_f.flush()
        print(f"[{i}/{len(series)}] {sid} done ({n} kills)")
    except Exception as ex:
        print(f"[{i}/{len(series)}] {sid} ERROR: {ex}")

out_f.close()

k = pd.read_csv(OUT)
print("\nTotal kills:", len(k))
print("Kills with no map:", int((k["map"].isna()).sum()), "| no team:", int((k["team"].isna()).sum()))
print("\nTop weapons:")
print(k["weapon"].value_counts().head(15).to_string())