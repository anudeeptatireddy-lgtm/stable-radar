from __future__ import annotations
import math
import numpy as np
from scipy.stats import theilslopes
from radar import config

def bucket_of(f, buckets):
    for i, (lo, hi) in enumerate(buckets):
        if lo <= f < hi: return i
    return None

def momentum(views, days, w=None):
    """Theil-Sen slope of ln(v) vs days (winsorised p90) -> monthly growth factor g and M in [0,1]."""
    w = w or config.weights()["momentum"]
    if len(views) < w["min_reels"]: return None, None
    v = np.asarray(views, float)
    v = np.minimum(v, np.percentile(v, w["winsor_pct"]))
    order = np.argsort(days)
    x = np.asarray(days, float)[order]; y = np.log(np.maximum(v[order], 1))
    slope = theilslopes(y, x)[0]
    g = math.exp(slope * 30)
    return g, float(np.clip((g - w["g_lo"]) / (w["g_hi"] - w["g_lo"]), 0, 1))

def percentile_in(vals, x):
    a = np.asarray(vals, float)
    return float((a < x).sum() + 0.5 * (a == x).sum()) / len(a) if len(a) else 0.5

def consistency(post_days):
    d = sorted(post_days)
    if len(d) < 3: return 0.0
    gaps = np.diff(d); span = max(d[-1] - d[0], 1)
    ppw = len(d) / (span / 7)
    cv = float(np.std(gaps) / np.mean(gaps)) if np.mean(gaps) > 0 else 2
    return min(1, ppw / 2) * (1 - min(0.5, cv / 4))

def label(m, rr_pct, age_days, views):
    v = np.asarray(views, float)
    if v.sum() > 0 and v.max() / v.sum() > 0.5: return "One-hit"
    if m is not None and m >= 0.6 and rr_pct >= 0.5: return "Rising"
    if m is not None and m < 0.25 and age_days > 180 and rr_pct < 0.5: return "Plateau"
    return "Steady"

def breakout(m_prime, rr_pct, eq_pct, t, g, c, a, sat, gate, w=None):
    k = (w or config.weights())["breakout"]
    base = k["m"] * m_prime + k["rr"] * rr_pct + k["eq"] * eq_pct + k["t"] * t + k["g"] * g + k["c"] * c
    return 100 * base * a * sat * gate

def gate_factor(risk, amber_cap=0.8):
    return {"RED": 0.0, "AMBER": amber_cap, "GREEN": 1.0}[risk]

def why(g, m, rr, rr_pct, bucket_name, n_reels, graph_n, parts):
    """Template text from the top three contributing terms (parts: name -> weighted contribution)."""
    top = sorted(parts, key=parts.get, reverse=True)[:3]
    s = []
    for p in top:
        if p == "m" and g: s.append(f"Reels' views grew ~{(g-1)*100:.0f}% per month over the last {n_reels} posts (momentum {m:.2f})")
        elif p == "rr": s.append(f"median reel reaches {rr:.1f}x followers (top {max(1,round((1-rr_pct)*100))}% for {bucket_name} accounts)")
        elif p == "g": s.append(f"{graph_n} established creators tagged/collabed in 90 days")
        elif p == "eq": s.append("engagement quality above peers (comments weighted 3x likes)")
        elif p == "t": s.append("most recent posts are on priority finance topics")
        elif p == "c": s.append("posts on a steady schedule")
    return "; ".join(s).capitalize() + "."
