"""Versioned memory: every fact keeps its full history instead of being overwritten.

A fact = (subject, attribute) -> value, with valid_from / valid_to dates and a source.
Keys are stored as "subject/attribute", e.g. "OpenAI/ceo" or "me/city".
"""
import json
from datetime import datetime
from pathlib import Path


def now():
    return datetime.now().isoformat(timespec="seconds")


def make_key(subject, attribute):
    return f"{subject.strip()}/{attribute.strip().lower().replace(' ', '_')}"


class TimelineMemory:
    def __init__(self, path="memory.json"):
        self.path = Path(path)
        self.data = json.loads(self.path.read_text()) if self.path.exists() else {}

    def _save(self):
        self.path.write_text(json.dumps(self.data, indent=2))

    def remember(self, key, value, at=None, source=None):
        """Store a fact. If it changed, close the old version and open a new one."""
        at = at or now()
        versions = self.data.setdefault(key, [])
        if versions and versions[-1]["value"].lower() == value.lower():
            return "unchanged"
        if versions:
            versions[-1]["valid_to"] = at
        versions.append({"value": value, "valid_from": at, "valid_to": None, "source": source})
        self._save()
        return "updated" if len(versions) > 1 else "new"

    def current(self, subject=None):
        return {k: v[-1]["value"] for k, v in self.data.items()
                if v and (subject is None or k.split("/")[0].lower() == subject.lower())}

    def history(self, key):
        return self.data.get(key, [])

    def as_of(self, date, subject=None):
        """What was true on this date (YYYY, YYYY-MM or YYYY-MM-DD)?"""
        out = {}
        for k, versions in self.data.items():
            if subject and k.split("/")[0].lower() != subject.lower():
                continue
            for v in versions:
                start, end = v["valid_from"][:len(date)], (v["valid_to"] or "9999")[:len(date)]
                if start <= date < end or (start <= date and v["valid_to"] is None):
                    out[k] = v["value"]
        return out

    def subjects(self):
        return sorted({k.split("/")[0] for k in self.data})

    def undo(self, key):
        """Roll a fact back to its previous version."""
        versions = self.data.get(key, [])
        if not versions:
            return None
        versions.pop()
        if versions:
            versions[-1]["valid_to"] = None
        else:
            del self.data[key]
        self._save()
        return versions[-1]["value"] if versions else None
