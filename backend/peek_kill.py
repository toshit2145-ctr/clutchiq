import json
from pathlib import Path

import zstandard

DATA = Path(__file__).parent.parent / "data" / "stl-hackathon-2026-grid-starter"
PATH = DATA / "val" / "events_2748743_grid.jsonl.zst"


def read_jsonl_zst(path):
    with zstandard.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)


n = 0
for env in read_jsonl_zst(PATH):
    for e in env["events"]:
        if e["type"] == "player-killed-player":
            print("actor.stateDelta:", json.dumps(e["actor"].get("stateDelta"))[:500])
            print("target.stateDelta:", json.dumps(e["target"].get("stateDelta"))[:500])
            print("event keys:", list(e.keys()))
            print("actor.state keys:", list(e["actor"].get("state", {}).keys()))
            print("---")
            n += 1
            if n == 2:
                raise SystemExit