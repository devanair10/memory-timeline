"""Memory Timeline agent (Google ADK).

Two kinds of memory work together:
1. Memory Bank / ADK memory service  -> what the agent learns about YOU in chats
   (PreloadMemoryTool searches it automatically before every reply, like the slide).
2. Memory Timeline tools              -> dated company history + your watchlist
   (the agent calls these when the question is about the past or about change).
"""
import json
import os
from pathlib import Path

from google.adk.agents import LlmAgent
from google.adk.tools.preload_memory_tool import PreloadMemoryTool

from memory_timeline import Watchlist, TimelineMemory, make_key

ROOT = Path(__file__).resolve().parent.parent
_mem = TimelineMemory(ROOT / "memory.json")
_watch = Watchlist(ROOT / "my_watchlist.json")


def _load_data_if_empty():
    if _mem.data:
        return
    for path in ["data/ai_companies.json", "data/ai_founders.json"]:
        for f in sorted(json.load(open(ROOT / path))["facts"], key=lambda f: f["date"]):
            attr = f"event_{f['date']}" if f["attribute"] == "event" else f["attribute"]
            _mem.remember(make_key(f["subject"], attr), f["value"], at=f["date"], source=f["source"])


_load_data_if_empty()


def _match(name: str) -> str | None:
    name = name.lower().strip()
    for s in _mem.subjects():
        if name == s.lower() or name in s.lower():
            return s
    return None


# ---------- tools the agent can call (docstrings tell Gemini when to use them) ----------

def list_known_companies() -> list[str]:
    """List every company and person the timeline has data about."""
    return _mem.subjects()


def company_history(name: str) -> dict:
    """Full dated history of a company or person: every CEO/role, valuation and event,
    with start/end dates and source links. Use for 'what changed', 'is it growing', company briefings."""
    s = _match(name)
    if not s:
        return {"error": f"No data on {name}. Known: {_mem.subjects()}"}
    out = {}
    for key, versions in _mem.data.items():
        if key.split("/")[0] == s:
            out[key.split("/")[1]] = [
                {"value": v["value"], "from": v["valid_from"][:10],
                 "to": (v["valid_to"] or "now")[:10], "source": v.get("source")}
                for v in versions]
    return {"subject": s, "history": out}


def as_of_date(name: str, date: str) -> dict:
    """What was true about a company or person on a past date (YYYY-MM-DD).
    Use for questions like 'who ran OpenAI on 2023-11-21?'."""
    s = _match(name)
    if not s:
        return {"error": f"No data on {name}"}
    return {"subject": s, "date": date, "facts": _mem.as_of(date, s)}


def my_watchlist() -> dict:
    """The user's private company watchlist: current stage per company and how it progressed."""
    return {c: {"stage": stage, "journey": _watch.journey(c)} for c, stage in _watch.board().items()}


def update_watchlist(company: str, stage: str, note: str = "") -> str:
    """Add or update a company on the user's watchlist. stage is one of:
    watching, researching, contacted, meeting, archived. Only call when the user asks."""
    _watch.update(company, stage, note)
    return f"Saved: {company} -> {stage}"


root_agent = LlmAgent(
    name="memory_timeline_agent",
    model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
    description="AI industry research assistant that remembers how AI companies changed over time.",
    instruction="""You are an AI industry research assistant. You track AI companies: leadership, funding and key events.
- Facts about the user from past chats are preloaded into your context; use them naturally.
- For anything about a company's past, changes, growth or a specific date, call company_history or as_of_date.
  Never guess dates, CEOs or valuations: only state what the tools return, and mention the date of each fact.
- Data may be out of date: say "as of <date>" for the latest value.
- For the user's watchlist call my_watchlist; change it with update_watchlist only when the user asks.
- Be concise. For a company briefing give: leadership now and recent changes, funding trend,
  2-3 key takeaways, and the user's watchlist notes if any.""",
    tools=[PreloadMemoryTool(), list_known_companies, company_history, as_of_date,
           my_watchlist, update_watchlist],
    after_agent_callback=None,  # set below
)


async def save_session_to_memory(callback_context):
    """After each turn, send the conversation to the memory service so facts about the user
    are extracted (Memory Bank uses Gemini for this) and can be preloaded next session."""
    await callback_context.add_session_to_memory()


root_agent.after_agent_callback = save_session_to_memory
