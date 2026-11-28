from __future__ import annotations
import os, time, hashlib, json
from radar.config import ROOT

class CrawlStopped(Exception): pass

class Guard:
    """Rate limit >=3s/host, 7-day cache, kill-switch CRAWL_DISABLED=1, stop on HTTP 429."""
    def __init__(self, min_gap=3.0, cache_dir=None, ttl_days=7):
        self.min_gap, self.ttl = min_gap, ttl_days * 86400
        self.dir = cache_dir or os.path.join(ROOT, ".cache"); os.makedirs(self.dir, exist_ok=True)
        self.last = {}; self.stopped = False; self.blocked = 0; self.total = 0
    def get(self, url, fetch):
        """fetch(url)->(status, body). Returns body or None."""
        if os.environ.get("CRAWL_DISABLED") == "1": raise CrawlStopped("CRAWL_DISABLED=1")
        if self.stopped: raise CrawlStopped("stopped after HTTP 429")
        p = os.path.join(self.dir, hashlib.sha1(url.encode()).hexdigest())
        if os.path.exists(p) and time.time() - os.path.getmtime(p) < self.ttl:
            return open(p).read()
        host = url.split("/")[2]
        wait = self.min_gap - (time.time() - self.last.get(host, 0))
        if wait > 0: time.sleep(wait)
        self.last[host] = time.time(); self.total += 1
        status, body = fetch(url)
        if status == 429:
            self.stopped = True; self.blocked += 1
            raise CrawlStopped("HTTP 429")
        if status != 200: self.blocked += 1; return None
        open(p, "w").write(body); return body

class InstagramSource:
    name = "base"
    def enrich(self, handle): raise NotImplementedError
