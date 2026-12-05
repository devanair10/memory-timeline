from memory_timeline import TimelineMemory, extract_facts


def test_versioning(tmp_path):
    m = TimelineMemory(tmp_path / "m.json")
    assert m.remember("me/city", "Jubail", at="2025-03-01") == "new"
    assert m.remember("me/city", "Dammam", at="2026-12-01") == "updated"
    assert m.current()["me/city"] == "Dammam"
    assert m.as_of("2025-06-01")["me/city"] == "Jubail"
    assert m.undo("me/city") == "Jubail"


def test_openai_ceo_timeline(tmp_path):
    m = TimelineMemory(tmp_path / "m.json")
    for d, v in [("2019-03-01", "Sam Altman"), ("2023-11-17", "Mira Murati (interim)"),
                 ("2023-11-20", "Emmett Shear (interim)"), ("2023-11-22", "Sam Altman")]:
        m.remember("OpenAI/ceo", v, at=d)
    assert m.as_of("2023-11-18", "OpenAI")["OpenAI/ceo"] == "Mira Murati (interim)"
    assert m.as_of("2023-11-21", "OpenAI")["OpenAI/ceo"] == "Emmett Shear (interim)"
    assert m.current("OpenAI")["OpenAI/ceo"] == "Sam Altman"
    assert len(m.history("OpenAI/ceo")) == 4


def test_extract_local(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    f = extract_facts("I moved to Dammam")[0]
    assert (f["subject"], f["attribute"], f["value"]) == ("me", "city", "Dammam")
