import json
from pathlib import Path

import zstandard

DATA = Path(__file__).parent.parent / "data" / "stl-hackathon-2026-grid-starter"
PATH = DATA / "val" / "events_2748743_grid.jsonl.zst"


def read_jsonl_zst(path):
    with zstandard.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)


count = 0
for env in read_jsonl_zst(PATH):
    for e in env["events"]:
        if e["type"] == "player-completed-plantBomb" and e.get("includesFullState"):
            ss = e["seriesState"]
            game = ss["games"][-1]
            for t in game["teams"]:
                for p in t.get("players", []):
                    if p["id"] == e["actor"]["id"]:
                        print("PLANTER KEYS:", list(p.keys()))
                        print("position:", p.get("position"))
                        print("alive:", p.get("alive"))
            print("segments:", len(game.get("segments", [])))
            seg = game["segments"][-1]
            print("segment keys:", list(seg.keys()))
            print("---")
            count += 1
            if count == 3:
                raise SystemExit