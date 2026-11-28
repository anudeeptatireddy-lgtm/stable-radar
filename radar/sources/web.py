from __future__ import annotations
from radar.sources.base import InstagramSource, Guard
class PublicWebSource(InstagramSource):
    """Adapter A (logged-out public pages). NOT IMPLEMENTED in this build: Instagram's public endpoints
    are fragile and must be verified live. The Guard (rate limit, cache, kill-switch, 429 stop) is in place;
    enrich() raises until a parser is added. Use manual CSV import (adapter C) or Business Discovery (B)."""
    name = "web"
    def __init__(self): self.guard = Guard()
    def enrich(self, handle): raise NotImplementedError("Adapter A parser not implemented; see README 'Not built yet'")
