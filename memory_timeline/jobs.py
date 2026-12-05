"""Your private company watchlist, stored in the same timeline (kept in a git-ignored file)."""
from .timeline import TimelineMemory, make_key

STAGES = ["watching", "researching", "contacted", "meeting", "archived"]


class Watchlist:
    def __init__(self, path="my_watchlist.json"):
        self.mem = TimelineMemory(path)

    def update(self, company, stage, note="", at=None):
        stage = stage.lower()
        if stage not in STAGES:
            raise ValueError(f"stage must be one of {STAGES}")
        self.mem.remember(make_key(company, "status"), stage, at=at)
        if note:
            self.mem.remember(make_key(company, "notes"), note, at=at)

    def board(self):
        return {k.split("/")[0]: v for k, v in self.mem.current().items() if k.endswith("/status")}

    def journey(self, company):
        return [(v["value"], v["valid_from"][:10]) for v in self.mem.history(make_key(company, "status"))]
