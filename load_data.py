"""Load company data (and the founders demo) into Memory Timeline.

States like ceo/valuation/owner keep a version history.
Events are a log: each one is stored under its own key so none is "replaced".
"""
import json
from memory_timeline import TimelineMemory
from memory_timeline.timeline import make_key

mem = TimelineMemory("memory.json")
n = 0
for path in ["data/ai_companies.json", "data/ai_founders.json"]:
    for f in sorted(json.load(open(path))["facts"], key=lambda f: f["date"]):
        attr = f"event_{f['date']}" if f["attribute"] == "event" else f["attribute"]
        mem.remember(make_key(f["subject"], attr), f["value"], at=f["date"], source=f["source"])
        n += 1
print(f"Loaded {n} facts about {len(mem.subjects())} companies and people.")
