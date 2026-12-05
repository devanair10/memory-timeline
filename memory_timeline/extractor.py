"""Fact extraction.

- If GEMINI_API_KEY (or GOOGLE_API_KEY) is set: Gemini reads any sentence and returns facts as JSON.
- Otherwise: simple local patterns about the user ("me").
Each fact: {"subject": ..., "attribute": ..., "value": ..., "date": optional}
"""
import json
import os
import re

PATTERNS = {
    "name": r"\bmy name is ([A-Za-z ]+)",
    "city": r"\bi (?:live in|moved to|am based in|relocated to) ([A-Za-z ]+)",
    "company": r"\bi (?:work at|work for|joined) ([A-Za-z0-9 &]+)",
    "target_role": r"\bi (?:want|am looking for|am targeting) (?:a |an )?([A-Za-z ]+?) (?:role|job|position)",
    "skill": r"\bi (?:know|am learning|learned) ([A-Za-z+# ]+)",
}

PROMPT = """Extract durable facts from the text as a JSON list.
Each item: {"subject": person or company name ("me" if the speaker), "attribute": short snake_case
(e.g. ceo, role, company, founded, city, valuation, funding), "value": string, "date": "YYYY-MM-DD" or null}.
Only facts stated in the text. Return [] if none.
Text: """


def _regex(text):
    facts = []
    for attr, pat in PATTERNS.items():
        m = re.search(pat, text.strip().rstrip(".!"), re.IGNORECASE)
        if m:
            facts.append({"subject": "me", "attribute": attr, "value": m.group(1).strip().title(), "date": None})
    return facts


def _gemini(text, key):
    from google import genai  # pip install google-genai
    client = genai.Client(api_key=key)
    resp = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
        contents=PROMPT + text,
        config={"response_mime_type": "application/json"},
    )
    return json.loads(resp.text)


def extract_facts(text):
    key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if key:
        try:
            return _gemini(text, key)
        except Exception as e:  # fall back so the demo never breaks
            print(f"(gemini failed: {e}; using local patterns)")
    return _regex(text)
