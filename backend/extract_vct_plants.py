import csv
import json
from pathlib import Path

import zstandard

DATA = Path(__file__).parent.parent / "data" / "stl-hackathon-2026-grid-starter"
OUT = Path(__file__).parent.parent / "data" / "vct_plants.csv"
FIELDS = ["series_id", "event", "game_id", "map", "round", "team_id", "team",
          "opponent", "side", "player", "x", "y", "occurred_at"]


def lines_with_plant(path):
    with zstandard.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            if "player-completed-plantBomb" in line:
                yield json.loads(line)


def wanted(event_name):
    return event_name.startswith("VCT Americas") or event_name.startswith("VALORANT Masters")


with open(DATA / "val" / "series.csv", newline="", encoding="utf-8") as f:
    series = [r for r in csv.DictReader(f) if wanted(r["event"])]

done = set()
if OUT.exists():
    with open(OUT, newline="", encoding="utf-8") as f:
        done = {r["series_id"] for r in csv.DictReader(f)}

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
        print(f"[{i}/{len(series)}] {sid} file missing")
        continue
    n = 0
    try:
        for env in lines_with_plant(path):
            for e in env["events"]:
                if e["type"] != "player-completed-plantBomb" or not e.get("includesFullState"):
                    continue
                game = e["seriesState"]["games"][-1]
                names = {t["id"]: t.get("name") for t in game["teams"]}
                pid = e["actor"]["id"]
                pos = None
                for t in game["teams"]:
                    for p in t.get("players", []):
                        if p["id"] == pid:
                            pos = p.get("position")
                if not pos:
                    continue
                st = e["actor"]["state"]
                rounds = [sg for sg in game.get("segments", []) if sg.get("type") == "round"]
                opp = [nm for tid, nm in names.items() if tid != st["teamId"]]
                writer.writerow({
                    "series_id": sid, "event": s["event"], "game_id": game["id"],
                    "map": game["map"]["name"],
                    "round": rounds[-1]["sequenceNumber"] if rounds else None,
                    "team_id": st["teamId"], "team": names.get(st["teamId"]),
                    "opponent": opp[0] if opp else None, "side": st["side"],
                    "player": st.get("name"), "x": pos["x"], "y": pos["y"],
                    "occurred_at": env["occurredAt"],
                })
                n += 1
        out_f.flush()
        print(f"[{i}/{len(series)}] {sid} done ({n} plants)")
    except Exception as ex:
        print(f"[{i}/{len(series)}] {sid} ERROR: {ex}")

out_f.close()
print("Saved:", OUT)