from __future__ import annotations
import json, os, statistics
import numpy as np
from radar import config, score, economics, compliance, lang
from radar.config import ROOT

TOPIC_KW = ["fd", "bond", "sip", "tax", "salary", "hra", "80c", "tds", "emergency fund", "एफडी", "बॉन्ड", "fixed deposit", "पैसा", "பணம்", "fd vs"]
def topic_fit(captions):
    n = len(captions) or 1
    return sum(any(k in c.lower() for k in TOPIC_KW) for c in captions) / n

def features(c, w):
    reels = sorted(c["reels"], key=lambda r: r["days_ago"])  # newest first
    views = [r["views"] for r in reels]; days = [-r["days_ago"] for r in reels]
    F = c["followers"]
    rr = statistics.median(views[:12]) / F
    g, m = score.momentum(views, days, w["momentum"])
    eq = statistics.median((r["likes"] + 3 * r["comments"]) / max(r["views"], 1) for r in reels)
    caps = [r["caption"] for r in reels]
    return dict(F=F, views=views, rr=rr, g=g, m=m, eq=eq, t=topic_fit(caps),
                c=score.consistency([r["days_ago"] for r in reels]),
                graph=min(1, c.get("established_taggers", 0) / 3), taggers=c.get("established_taggers", 0), reels=reels,
                fv=c.get("fv"), age=c.get("age_days", 0))

def authenticity(c):
    ratio = c["followers"] / max(c.get("following", 1), 1)
    return 1.0 if ratio >= 2 else 0.85 if ratio >= 0.7 else 0.6

def run(creators):
    w = config.weights(); econ = config.economics()
    rows = {}
    for h, c in creators.items():
        try: rows[h] = features(c, w)
        except Exception as e: rows[h] = None
    ok = {h: f for h, f in rows.items() if f}
    buckets = w["buckets"]
    by_b = {}
    for h, f in ok.items(): by_b.setdefault(score.bucket_of(f["F"], buckets), []).append(h)
    out = []
    for h, f in ok.items():
        peers = by_b[score.bucket_of(f["F"], buckets)]
        rr_pct = score.percentile_in([ok[p]["rr"] for p in peers], f["rr"])
        eq_pct = score.percentile_in([ok[p]["eq"] for p in peers], f["eq"])
        m = f["m"] if f["m"] is not None else 0.0
        fv = f["fv"]
        m_prime = 0.5 * m + 0.5 * fv if fv is not None else m
        screen = compliance.screen(f["reels"], creators[h].get("bio", ""))
        gate = score.gate_factor(screen["risk"], w["amber_cap"])
        a = authenticity(creators[h])
        k = w["breakout"]
        parts = dict(m=k["m"] * m_prime, rr=k["rr"] * rr_pct, eq=k["eq"] * eq_pct, t=k["t"] * f["t"], g=k["g"] * f["graph"], c=k["c"] * f["c"])
        sc = score.breakout(m_prime, rr_pct, eq_pct, f["t"], f["graph"], f["c"], a, 1.0, gate, w)
        lo, hi = buckets[score.bucket_of(f["F"], buckets)]
        bname = f"{lo//1000}-{hi//1000 if hi<25001 else 25}K"
        price = economics.price(f["views"], econ)
        language, script = lang.detect(" ".join(r["caption"] for r in f["reels"][:8]) + " " + creators[h].get("lang_hint_text", ""))
        out.append(dict(handle=h, followers=f["F"], score=round(sc, 2), label=score.label(f["m"], rr_pct, f["age"], f["views"]),
                        language=creators[h].get("lang_hint", language), script=script, bucket=bname, rr=f["rr"], rr_pct=rr_pct, m=m,
                        growth=f["g"], eq_pct=eq_pct, t=f["t"], graph=f["graph"], consistency=f["c"], auth=a,
                        risk=screen["risk"], evidence=screen["evidence"], categories=screen["categories"],
                        registered_number=screen["registered_number"], disclaimer=screen["disclaimer_present"],
                        why=score.why(f["g"], m, f["rr"], rr_pct, bname, len(f["views"]), f["taggers"], parts),
                        views=f["views"], days=[r["days_ago"] for r in f["reels"]], **price,
                        discovered_via=creators[h].get("discovered_via", [])))
    return out, len(creators) - len(ok)

REGIONAL = {"Hindi", "Tamil", "Telugu", "Kannada", "Malayalam", "Marathi", "Bengali", "Gujarati", "Hinglish", "Tanglish"}
def shortlist(rows, n=None, quota=None, prior=None):
    w = config.weights(); n = n or w["shortlist_size"]; quota = w["regional_quota"] if quota is None else quota
    elig = sorted([r for r in rows if r["risk"] != "RED"], key=lambda r: -r["score"])
    need = int(np.ceil(quota * n)); reg = [r for r in elig if r["language"] in REGIONAL]
    pick = reg[:need]; ids = {r["handle"] for r in pick}
    for r in elig:
        if len(pick) >= n: break
        if r["handle"] not in ids: pick.append(r); ids.add(r["handle"])
    pick.sort(key=lambda r: -r["score"])
    prior = prior or {}
    for i, r in enumerate(pick, 1):
        r["rank"] = i; r["delta"] = (prior[r["handle"]] - i) if r["handle"] in prior else None
        r["new"] = r["handle"] not in prior if prior else False
    return pick

def demo_run(out_path=None):
    from radar.fixtures_demo import make
    rows, bad = run(make())
    sl = shortlist(rows)
    data = dict(label="DEMO", week="2026-11-30", n_candidates=len(rows), unreachable=bad, shortlist=sl,
                do_not_partner=[r for r in rows if r["risk"] == "RED"], review_queue=[r for r in rows if r["risk"] == "AMBER"],
                regional_pct=round(100 * sum(r["language"] in REGIONAL for r in sl) / max(len(sl), 1)),
                economics=config.economics())
    p = out_path or os.path.join(ROOT, "reports", "DEMO_week.json")
    json.dump(data, open(p, "w"), default=float); return data
