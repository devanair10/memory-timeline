"""Time-based questions a normal 'latest fact only' memory gets wrong. Run: python -m pytest"""
import json
import pytest
from memory_timeline import TimelineMemory, Watchlist
from memory_timeline.timeline import make_key


@pytest.fixture(scope="module")
def mem(tmp_path_factory):
    m = TimelineMemory(tmp_path_factory.mktemp("d") / "m.json")
    for path in ["data/ai_companies.json", "data/ai_founders.json"]:
        for f in sorted(json.load(open(path))["facts"], key=lambda f: f["date"]):
            attr = f"event_{f['date']}" if f["attribute"] == "event" else f["attribute"]
            m.remember(make_key(f["subject"], attr), f["value"], at=f["date"])
    return m


QUESTIONS = [
    ("Who ran OpenAI on 2023-11-21?", "OpenAI/ceo", "2023-11-21", "Emmett Shear (interim)"),
    ("Who ran OpenAI on 2023-11-18?", "OpenAI/ceo", "2023-11-18", "Mira Murati (interim)"),
    ("OpenAI valuation in mid-2025?", "OpenAI/valuation", "2025-06-01", "$300B"),
    ("OpenAI valuation end of 2025?", "OpenAI/valuation", "2025-12-31", "$500B"),
    ("Anthropic valuation in March 2026?", "Anthropic/valuation", "2026-03-15", "$380B"),
    ("Anthropic valuation in late 2025?", "Anthropic/valuation", "2025-12-01", "$183B"),
    ("Was xAI independent in Jan 2026?", "xAI/owner", "2026-01-15", "Independent"),
    ("Perplexity valuation mid-2024?", "Perplexity/valuation", "2024-08-01", "$3B"),
    ("Mistral valuation before Series D?", "Mistral AI/valuation", "2026-06-01", "EUR 11.7B"),
    ("SSI valuation at end of 2024?", "Safe Superintelligence/valuation", "2024-12-31", "$5B"),
    ("Mustafa Suleyman's job in 2023?", "Mustafa Suleyman/role", "2023-06-01", "Co-founder & CEO, Inflection AI"),
    ("Who ran Scale AI in early 2025?", "Scale AI/ceo", "2025-03-01", "Alexandr Wang"),
    ("Who ran Inflection AI in 2023?", "Inflection AI/ceo", "2023-06-01", "Mustafa Suleyman"),
    ("Databricks valuation in early 2025?", "Databricks/valuation", "2025-03-01", "$62B"),
    ("Cursor valuation mid-2025?", "Anysphere (Cursor)/valuation", "2025-08-01", "$9.9B"),
    ("Figure AI valuation in 2024?", "Figure AI/valuation", "2024-06-01", "$2.6B"),
    ("ElevenLabs valuation in 2025?", "ElevenLabs/valuation", "2025-06-01", "$3.3B"),
    ("Alexandr Wang's job in 2024?", "Alexandr Wang/role", "2024-06-01", "Co-founder & CEO, Scale AI"),
    ("Mira Murati's job in 2023?", "Mira Murati/role", "2023-06-01", "CTO, OpenAI"),
]


@pytest.mark.parametrize("q,key,date,expected", QUESTIONS, ids=[q[0] for q in QUESTIONS])
def test_time_question(mem, q, key, date, expected):
    subject = key.split("/")[0]
    assert mem.as_of(date, subject).get(key) == expected


def test_latest_only_memory_would_fail(mem):
    """Baseline: a memory that only keeps the latest value answers these wrong."""
    wrong = sum(mem.current().get(k) != exp for _, k, _, exp in QUESTIONS)
    assert wrong >= 16


def test_watchlist_journey(tmp_path):
    w = Watchlist(tmp_path / "w.json")
    w.update("Cohere", "watching", at="2026-12-01")
    w.update("Cohere", "researching", "enterprise focus, Aleph Alpha merger", at="2026-12-10")
    assert w.board() == {"Cohere": "researching"}
    assert [s for s, _ in w.journey("Cohere")] == ["watching", "researching"]
