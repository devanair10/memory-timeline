"""Agent wiring and tools, tested without calling Gemini."""
from timeline_agent import agent as a


def test_agent_has_preload_memory_and_timeline_tools():
    names = [getattr(t, "name", getattr(t, "__name__", "")) for t in a.root_agent.tools]
    assert "preload_memory" in names
    assert {"company_history", "as_of_date", "my_watchlist"} <= set(names)


def test_company_history_tool():
    h = a.company_history("scale")["history"]
    assert [v["value"] for v in h["ceo"]] == ["Alexandr Wang", "Jason Droege (interim)"]


def test_as_of_tool():
    assert a.as_of_date("OpenAI", "2023-11-21")["facts"]["OpenAI/ceo"] == "Emmett Shear (interim)"
