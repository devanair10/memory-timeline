"""Build docs/index.html: a static company-timeline page (works on GitHub Pages).
Your private watchlist (my_watchlist.json) is never included."""
import html
import json
from collections import defaultdict

facts = json.load(open("data/ai_companies.json"))["facts"]
by_co = defaultdict(list)
for f in facts:
    by_co[f["subject"]].append(f)


def card(name, items):
    items = sorted(items, key=lambda f: f["date"])
    ceo = [f for f in items if f["attribute"] == "ceo"][-1]["value"]
    rows = "".join(
        f'<li><time>{f["date"]}</time><span class="tag {f["attribute"]}">{f["attribute"]}</span>'
        f'{html.escape(f["value"])} <a href="{html.escape(f["source"])}" target="_blank" rel="noopener">source</a></li>'
        for f in items if f["attribute"] != "ceo")
    latest_val = [f for f in items if f["attribute"] == "valuation"]
    return (f'<section class="card" data-name="{html.escape(name.lower())}"><h2>{html.escape(name)}</h2>'
            f'<p class="meta">CEO: <b>{html.escape(ceo)}</b> · Latest valuation: '
            f'<b>{html.escape(latest_val[-1]["value"]) if latest_val else "n/a"}</b></p><ol>{rows}</ol></section>')


cards = "".join(card(n, it) for n, it in sorted(by_co.items()))
page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>AI Company Timeline</title>
<style>
body{{font:15px/1.5 system-ui,sans-serif;margin:0;background:#f6f5f2;color:#1f1f1f}}
header{{padding:32px 24px 8px;max-width:960px;margin:auto}}h1{{margin:0 0 4px;font-size:28px}}
.sub{{color:#555;margin:0 0 16px}}input{{width:100%;max-width:360px;padding:10px 12px;font-size:15px;border:1px solid #ccc;border-radius:8px}}
main{{max-width:960px;margin:auto;padding:8px 24px 40px;display:grid;gap:16px;grid-template-columns:repeat(auto-fill,minmax(420px,1fr))}}
.card{{background:#fff;border:1px solid #e3e1dc;border-radius:12px;padding:16px 18px}}h2{{margin:0 0 4px;font-size:19px}}
.meta{{margin:0 0 10px;color:#444}}ol{{list-style:none;padding:0;margin:0;border-left:2px solid #ddd}}
li{{padding:4px 0 4px 12px;position:relative}}li:before{{content:"";position:absolute;left:-6px;top:11px;width:10px;height:10px;border-radius:50%;background:#2f6fb3}}
time{{font-variant-numeric:tabular-nums;color:#666;margin-right:8px}}a{{color:#2f6fb3;font-size:12px;margin-left:4px}}
.tag{{font-size:11px;text-transform:uppercase;letter-spacing:.04em;padding:1px 6px;border-radius:4px;margin-right:6px;background:#eee}}
.tag.valuation{{background:#e4efe4}}.tag.event{{background:#f3e8d6}}.tag.owner{{background:#ece4f3}}
footer{{max-width:960px;margin:auto;padding:0 24px 40px;color:#666;font-size:13px}}
@media(max-width:520px){{main{{grid-template-columns:1fr}}}}
</style></head><body>
<header><h1>AI Company Timeline</h1>
<p class="sub">How the AI industry changed over time: leadership, funding and key events, with sources. Built on Memory Timeline, a versioned memory for AI agents.</p>
<input id="q" placeholder="Filter companies…" aria-label="Filter companies"></header>
<main>{cards}</main>
<footer>{html.escape(json.load(open("data/ai_companies.json"))["_about"])}</footer>
<script>document.getElementById('q').oninput=e=>{{const t=e.target.value.toLowerCase();
document.querySelectorAll('.card').forEach(c=>c.style.display=c.dataset.name.includes(t)?'':'none')}}</script>
</body></html>"""
open("docs/index.html", "w").write(page)
print("wrote docs/index.html with", len(by_co), "companies")
