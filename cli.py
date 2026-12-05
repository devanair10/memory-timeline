"""Memory Timeline - an agent memory that remembers how things changed.

Commands:
  /who <subject>               current facts, e.g. /who OpenAI
  /history <subject/attribute> every version, e.g. /history OpenAI/ceo
  /asof <date> [subject]       what was true then, e.g. /asof 2023-11-21 OpenAI
  /subjects                    everyone the memory knows
  /undo <subject/attribute>    roll back the latest version
  /brief <company>             what changed at a company + your notes
  /watch <company> <stage> [note]   add to your watchlist (watching/researching/contacted/meeting/archived)
  /watchlist                   your watchlist
  /quit
Anything else is read for new facts (Gemini if GEMINI_API_KEY is set).
"""
import os
import shlex

from memory_timeline import TimelineMemory, Watchlist, extract_facts
from memory_timeline.timeline import make_key

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

mem = TimelineMemory()
watch = Watchlist()
print(__doc__)
print("mode:", "Gemini" if (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")) else "local patterns")

while True:
    msg = input("you> ").strip()
    if not msg:
        continue
    if msg.startswith("/"):
        parts = shlex.split(msg)
        cmd, args = parts[0], parts[1:]
        if cmd == "/quit":
            break
        elif cmd == "/who":
            print(mem.current(" ".join(args)) or "nothing known")
        elif cmd == "/subjects":
            print(", ".join(mem.subjects()))
        elif cmd == "/history":
            for v in mem.history(" ".join(args)):
                print(f"  {v['value']:<42} {v['valid_from'][:10]} -> {(v['valid_to'] or 'now')[:10]}")
        elif cmd == "/asof" and args:
            print(mem.as_of(args[0], " ".join(args[1:]) or None))
        elif cmd == "/brief" and args:
            c = " ".join(args)
            print(f"== {c} ==")
            for k, vals in sorted(mem.data.items()):
                if k.split("/")[0].lower() != c.lower():
                    continue
                attr = k.split("/")[1]
                if attr.startswith("event_"):
                    print(f"  event {attr[6:]}: {vals[-1]['value']}")
                elif len(vals) > 1:
                    print(f"  {attr}: " + " -> ".join(f"{v['value']} ({v['valid_from'][:7]})" for v in vals))
                else:
                    print(f"  {attr}: {vals[-1]['value']}")
            j = watch.journey(c)
            print("  your notes:", " -> ".join(f"{s} ({d})" for s, d in j) if j else "none yet")
        elif cmd == "/watch" and len(args) >= 2:
            watch.update(args[0], args[1], " ".join(args[2:]))
            print("agent> watchlist:", args[0], "->", args[1])
        elif cmd == "/watchlist":
            print(watch.board() or "watchlist is empty")
        elif cmd == "/undo":
            print("rolled back to:", mem.undo(" ".join(args)))
        else:
            print("unknown command")
        continue
    facts = extract_facts(msg)
    for f in facts:
        key = make_key(f["subject"], f["attribute"])
        old = mem.current().get(key)
        status = mem.remember(key, f["value"], at=f.get("date"))
        if status == "updated":
            print(f"agent> {key} changed: {old} -> {f['value']} (old version kept)")
        elif status == "new":
            print(f"agent> remembered {key} = {f['value']}")
    if not facts:
        print("agent> (nothing to remember in that)")
