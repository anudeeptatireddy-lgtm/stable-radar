from __future__ import annotations
import re, yaml
from radar import config

_R = None
def rules():
    global _R
    if _R is None: _R = config.load("compliance_rules.yaml")
    return _R

def snippet(text, m, n=15):
    words = text.split()
    pre = len(text[:m.start()].split())
    return " ".join(words[max(0, pre - 2): max(0, pre - 2) + n])

def screen(posts, bio="", link_domains=()):
    """posts: list of dict(post_id,url,caption). Deterministic regex pass. No evidence -> GREEN."""
    R = rules(); evidence, cats, level = [], set(), "GREEN"
    rank = {"GREEN": 0, "AMBER": 1, "RED": 2}
    for rule in R["rules"]:
        rx = re.compile(rule["pattern"], re.I)
        for p in posts:
            m = rx.search(p.get("caption") or "")
            if m:
                evidence.append(dict(post_url=p["url"], snippet=snippet(p["caption"], m), rule_id=rule["id"]))
                cats.add(rule["category"])
                if rank[rule["level"]] > rank[level]: level = rule["level"]
    for d in link_domains:
        if d in R["risky_domains"]:
            evidence.append(dict(post_url="bio-link", snippet=d, rule_id="L_DOMAIN"))
            cats.add("risky_link")
            if level == "GREEN": level = "AMBER"
    reg = re.search(R["registration_pattern"], bio or "")
    disc = any(re.search(R["disclaimer_pattern"], (p.get("caption") or ""), re.I) for p in posts)
    return dict(risk=level if evidence else "GREEN", categories=sorted(cats), evidence=evidence,
                registered_number=reg.group(0) if reg else None, disclaimer_present=disc)
