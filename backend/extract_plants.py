import csv
import json
from pathlib import Path

import zstandard

DATA = Path(__file__).parent.parent / "data" / "stl-hackathon-2026-grid-starter"
OUT = Path(__file__).parent.parent / "data" / "c9_plants.csv"


def read_jsonl_zst(path):
    with zstandard.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)


def round_number(state):
    r = state.get("round")
    if isinstance(r, dict):
        return r.get("sequenceNumber") or r.get("id")
    return r


with open(DATA / "val" / "series.csv", newline="", encoding="utf-8") as f:
    c9_series = [r for r in csv.DictReader(f) if "Cloud9" in r["teams"]]

rows = []
for i, s in enumerate(c9_series, 1):
    sid = s["series_id"]
    path = DATA / "val" / f"events_{sid}_grid.jsonl.zst"
    skipped = 0
    try:
        for env in read_jsonl_zst(path):
            for e in env["events"]:
                if e["type"] != "player-completed-plantBomb":
                    continue
                if not e.get("includesFullState"):
                    skipped += 1
                    continue
                ss = e["seriesState"]
                game = ss["games"][-1]
                team_names = {t["id"]: t.get("name") for t in game["teams"]}
                pid = e["actor"]["id"]
                pos = None
                for t in game["teams"]:
                    for p in t.get("players", []):
                        if p["id"] == pid:
                            pos = p.get("position")
                if not pos:
                    skipped += 1
                    continue
                st = e["actor"]["state"]
                rows.append({
                    "series_id": sid,
                    "event": s["event"],
                    "game_id": game["id"],
                    "map": game["map"]["name"],
                    "round": round_number(st),
                    "team_id": st["teamId"],
                    "team": team_names.get(st["teamId"]),
                    "side": st["side"],
                    "player": st.get("name"),
                    "x": pos["x"],
                    "y": pos["y"],
                })
        print(f"[{i}/{len(c9_series)}] {sid} done (skipped {skipped})")
    except Exception as ex:
        print(f"[{i}/{len(c9_series)}] {sid} ERROR: {ex}")

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

print("\nTotal plants:", len(rows))
print("Saved:", OUT)