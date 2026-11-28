from __future__ import annotations
import os, time, datetime as dt
import httpx
from radar.sources.base import InstagramSource, CrawlStopped

FIELDS = ("business_discovery.username({u}){{username,name,biography,followers_count,follows_count,media_count,"
          "media.limit(30){{id,caption,like_count,comments_count,media_product_type,permalink,timestamp,view_count}}}}")

def parse(bd, now=None):
    """Convert a business_discovery payload into the pipeline's creator dict. Reels only."""
    now = now or dt.datetime.now(dt.timezone.utc)
    reels = []
    for m in (bd.get("media") or {}).get("data", []):
        if m.get("media_product_type") != "REELS" or m.get("view_count") is None: continue
        ts = dt.datetime.fromisoformat(m["timestamp"].replace("Z", "+00:00").replace("+0000", "+00:00"))
        reels.append(dict(id=m["id"], url=m["permalink"], days_ago=max((now - ts).total_seconds() / 86400, 0.1),
                          views=int(m["view_count"]), likes=int(m.get("like_count") or 0),
                          comments=int(m.get("comments_count") or 0), caption=m.get("caption") or ""))
    return dict(followers=bd["followers_count"], following=bd.get("follows_count", 0), media_count=bd.get("media_count"),
                bio=bd.get("biography") or "", name=bd.get("name"), reels=reels, age_days=0,
                established_taggers=0, discovered_via=["manual_csv"])

class BusinessDiscovery(InstagramSource):
    """Adapter B: official Graph API, Stable Money's own token (IG_TOKEN, IG_USER_ID). Business/Creator accounts only.
    Confirm with Stable Money that using its own token satisfies 'no logging in'."""
    name = "bizdisc"
    def __init__(self, token=None, user_id=None, client=None, version="v21.0", gap=4.0):
        self.token = token or os.environ.get("IG_TOKEN"); self.uid = user_id or os.environ.get("IG_USER_ID")
        if not (self.token and self.uid): raise RuntimeError("Set IG_TOKEN and IG_USER_ID (Stable Money's own Business account + Meta app).")
        self.client = client or httpx.Client(timeout=20); self.v = version; self.gap = gap; self.last = 0
    def enrich(self, handle):
        if os.environ.get("CRAWL_DISABLED") == "1": raise CrawlStopped("CRAWL_DISABLED=1")
        time.sleep(max(0, self.gap - (time.time() - self.last))); self.last = time.time()
        r = self.client.get(f"https://graph.facebook.com/{self.v}/{self.uid}",
                            params={"fields": FIELDS.format(u=handle), "access_token": self.token})
        if r.status_code == 429: raise CrawlStopped("HTTP 429")
        if r.status_code != 200: return None  # personal account, not found, or age-gated: caller marks unreachable
        return parse(r.json()["business_discovery"])
