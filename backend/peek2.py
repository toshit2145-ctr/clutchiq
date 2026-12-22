import json
from pathlib import Path

import zstandard

DATA = Path(__file__).parent.parent / "data" / "stl-hackathon-2026-grid-starter"
PATH = DATA / "val" / "events_2748743_grid.jsonl.zst"


def read_jsonl_zst(path):
    with zstandard.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)


def short(obj, n=1500):
    return json.dumps(obj, indent=1)[:n]


for env in read_jsonl_zst(PATH):
    for e in env["events"]:
        if e["type"] == "player-completed-plantBomb":
            print("includesFullState:", e.get("includesFullState"))
            print("actor.state:", short(e["actor"]["state"]))
            ss = e.get("seriesState") or {}
            print("seriesState keys:", list(ss.keys()))
            for g in ss.get("games", []):
                print("game keys:", list(g.keys()))
                print("map:", short(g.get("map"), 600))
                for t in g.get("teams", []):
                    for p in t.get("players", []):
                        if p["id"] == e["actor"]["id"]:
                            print("PLANTER:", short(p, 2000))
                segs = g.get("segments", [])
                if segs:
                    print("last segment:", short(segs[-1], 1000))
            raise SystemExit