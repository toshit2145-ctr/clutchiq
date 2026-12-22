import csv
import json
from collections import Counter
from pathlib import Path

import zstandard

DATA = Path(__file__).parent.parent / "data" / "stl-hackathon-2026-grid-starter"


def read_jsonl_zst(path):
    with zstandard.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)


# 1) Cloud9 ke kitne matches hain
with open(DATA / "val" / "series.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
c9 = [r for r in rows if "Cloud9" in r["teams"]]
print("Total VALORANT series:", len(rows))
print("Cloud9 series:", len(c9))
for r in c9[:5]:
    print(" ", r["series_id"], r["event"], "|", r["teams"])

# 2) Ek match ke event types ginna
path = DATA / "val" / "events_2748743_grid.jsonl.zst"
counts = Counter(
    e["type"] for env in read_jsonl_zst(path) for e in env["events"]
)
print("\nTop event types in match 2748743:")
for t, n in counts.most_common(20):
    print(f"  {t}: {n}")