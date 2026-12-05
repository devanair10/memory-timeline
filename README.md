# Memory Timeline

**An AI agent with versioned memory that tracks how the AI industry changes over time: leadership, funding, and key events, with sources.**

Normal agent memory (e.g. Vertex AI Memory Bank) overwrites a fact when it changes.
Memory Timeline keeps every version with dates and a source, so it can answer
*"what was true then?"* and *"what changed?"*

## What it does
- `/brief Anthropic` → CEO, valuation history and recent events, plus your private notes
- See whether a company is growing (valuation trend) or changed hands (xAI → SpaceX)
- Keep a private watchlist: watching → researching → contacted → meeting

```
/brief Anthropic
  ceo: Dario Amodei
  event 2026-05-28: Raised $65B and launched Claude Opus 4.8
  valuation: $183B (2025-09) -> $380B (2026-02) -> $965B (2026-05)
  your notes: watching (2026-12-05)
```

## Results
`tests/test_eval_questions.py` has 19 time-based questions ("Who ran OpenAI on 2023-11-21?",
"Anthropic's valuation in March 2026?").
- **Memory Timeline: 19 / 19 correct**
- A latest-value-only memory: at least 16 of the 19 wrong (also checked in the tests)

## The AI agent (v0.4, Google ADK)
`timeline_agent/agent.py` is an ADK `LlmAgent` on Gemini that combines two memories:

| Memory | What it holds | How it's used |
|---|---|---|
| ADK memory service / **Vertex AI Memory Bank** | Facts about *you* learned in chats | `PreloadMemoryTool()` searches it automatically before every reply |
| **Memory Timeline** tools | Dated company history + your watchlist | Agent calls `company_history`, `as_of_date`, `my_watchlist` |

After each turn, `after_agent_callback` sends the session to memory so new facts about you are extracted.

```bash
cp .env.example .env        # add your free Gemini key from https://aistudio.google.com
python run_agent.py         # terminal chat; type 'new' to start a fresh session
adk web                     # or ADK's browser UI, pick timeline_agent
```
Cloud mode: `pip install "google-cloud-aiplatform[agent_engines]"`, set `GOOGLE_CLOUD_PROJECT`,
run `python setup_memory_bank.py`, put the printed `AGENT_ENGINE_ID` in `.env`. The agent then uses
Vertex AI Memory Bank and remembers you across runs.

## Data
- `data/ai_companies.json`: 14 AI companies (OpenAI, Anthropic, Mistral AI, xAI, Perplexity, Cohere, Scale AI, Cursor, Databricks, ElevenLabs, Figure AI, Inflection AI,
  Safe Superintelligence, Thinking Machines Lab), CEO, valuation history, key events. Every fact has a source link.
  Only closed or announced rounds, no rumours. Researched Dec 2026.
- `data/ai_founders.json`: career moves of well-known AI founders.
- Your watchlist is stored in `my_watchlist.json`, which is git-ignored and never published.

## Run (local, no cloud needed)
```bash
pip install -r requirements.txt
python load_data.py      # load company + founder data
python cli.py            # chat: /brief, /history, /asof, /watch, /watchlist
python build_site.py     # build docs/index.html timeline page
python -m pytest         # 27 tests incl. the 19 eval questions
```
Optional: copy `.env.example` to `.env` and add a Gemini key from https://aistudio.google.com
so Gemini extracts facts from normal sentences.

## Roadmap
- [x] v0.1 versioned memory: history, as-of, undo
- [x] v0.2 Gemini extraction, subject/attribute facts with sources
- [x] v0.3 AI company data, watchlist, `/brief`, eval questions, timeline web page
- [x] v0.4 ADK agent with PreloadMemoryTool, timeline tools, local or Vertex AI Memory Bank mode
- [ ] v0.5 Vertex AI Memory Bank as the "current facts" store with the timeline layer on top
  (building on [google-memorybank-plugin](https://github.com/Shubhamsaboo/google-memorybank-plugin) by Shubham Saboo, MIT)
