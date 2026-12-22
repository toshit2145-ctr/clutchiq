import json
from pathlib import Path

import zstandard

DATA = Path(__file__).parent.parent / "data" / "stl-hackathon-2026-grid-starter"
PATH = DATA / "val" / "events_2748743_grid.jsonl.zst"


def read_jsonl_zst(path):
    with zstandard.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)


def short(obj, n=1200):
    return json.dumps(obj, indent=1)[:n]


want = {"player-completed-plantBomb", "team-won-round", "player-used-ability"}
seen = set()

for env in read_jsonl_zst(PATH):
    for e in env["events"]:
        t = e["type"]
        if t in want and t not in seen:
            seen.add(t)
            print("=" * 60)
            print("EVENT TYPE:", t)
            print("occurredAt:", env["occurredAt"])
            print("actor keys:", list(e.get("actor", {}).keys()))
            print("actor.state keys:", list(e.get("actor", {}).get("state", {}).keys()))
            print("target:", short(e.get("target"), 400))
            print("seriesStateDelta:", short(e.get("seriesStateDelta"), 800))
    if seen == want:
        breaks