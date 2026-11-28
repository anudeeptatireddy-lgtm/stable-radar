from __future__ import annotations
import os, random, statistics
import numpy as np
from scipy.stats import spearmanr
from radar import config, pipeline, score
from radar.config import ROOT

def split(c):
    """features on reels 4..N (skip 3 newest); target Y = median(3 newest)/F."""
    reels = sorted(c["reels"], key=lambda r: r["days_ago"])
    y = statistics.median(r["views"] for r in reels[:3]) / c["followers"]
    hist = dict(c); hist["reels"] = reels[3:]
    return hist, y

def run(creators, label="DEMO", seed=1, boots=300):
    hist, Y = {}, {}
    for h, c in creators.items():
        if len(c["reels"]) >= 15: hist[h], Y[h] = split(c)
    rows, _ = pipeline.run(hist)
    # B3 ablation w/o momentum, B4 ablation w/o gate computed from components
    rnd = random.Random(seed); hs = sorted(r["handle"] for r in rows); rnd.shuffle(hs)
    held = set(hs[len(hs) // 2:])  # weights fixed from config here; held-out half reported
    R = {r["handle"]: r for r in rows if r["handle"] in held}
    k = config.weights()["breakout"]
    def b3(r): return 100 * ((k["rr"] * r["rr_pct"] + k["eq"] * r["eq_pct"] + k["t"] * r["t"] + k["g"] * r["graph"] + k["c"] * r["consistency"])) * r["auth"] * (0 if r["risk"] == "RED" else 0.8 if r["risk"] == "AMBER" else 1)
    def b4(r):
        mm = r["m"]; return 100 * (k["m"] * mm + k["rr"] * r["rr_pct"] + k["eq"] * r["eq_pct"] + k["t"] * r["t"] + k["g"] * r["graph"] + k["c"] * r["consistency"]) * r["auth"]
    methods = {"B0 follower count (desc)": lambda r: r["followers"],
               "B1 engagement rate (desc)": lambda r: r["eq_pct"],
               "B2 Stable Radar score": lambda r: r["score"],
               "B3 ablation: no momentum": b3, "B4 ablation: no compliance gate": b4}
    hl = sorted(R); ys = np.array([Y[h] for h in hl]); q75 = np.percentile(ys, 75)
    def metrics(idx, f):
        sc = np.array([f(R[hl[i]]) for i in idx]); y = ys[idx]
        rho = spearmanr(sc, y)[0]; top = np.argsort(-sc)[:25]
        return rho, float((y[top] >= np.percentile(y, 75)).mean())
    lines = [f"# Benchmark ({label})", "",
             f"Held-out creators: {len(hl)}. Target Y = median(next 3 reels views)/followers. Features use reels 4..N only.",
             "Weights are config defaults (not tuned) in this build; report is on a random half of creators.", "",
             "| Method | Spearman rho [95% CI] | precision@25 [95% CI] |", "|---|---|---|"]
    brnd = np.random.default_rng(seed); n = len(hl); res = {}
    for name, f in methods.items():
        rho, p = metrics(np.arange(n), f)
        bs = [metrics(brnd.integers(0, n, n), f) for _ in range(boots)]
        r_ci = np.nanpercentile([b[0] for b in bs], [2.5, 97.5]); p_ci = np.percentile([b[1] for b in bs], [2.5, 97.5])
        res[name] = (rho, p)
        lines.append(f"| {name} | {rho:.2f} [{r_ci[0]:.2f}, {r_ci[1]:.2f}] | {p:.2f} [{p_ci[0]:.2f}, {p_ci[1]:.2f}] |")
    b0, b1, b2 = (res[m][0] for m in list(methods)[:3])
    verdict = ("Stable Radar beat both baselines on Spearman rho in this sample." if b2 > max(b0, b1)
               else "Stable Radar did NOT beat both baselines on Spearman rho in this sample. Next: tune weights on the other half, revisit reach-ratio weight.")
    lines += ["", f"**Verdict:** {verdict}"]
    if label == "DEMO":
        lines += ["", "> DEMO: synthetic fixtures. Reach-ratio is built into both the target and the score, so this proves the harness works, NOT that Radar beats baselines. Re-run on real data (`make weekly` then `make benchmark`)."]
    return "\n".join(lines)

if __name__ == "__main__":
    from radar.fixtures_demo import make
    txt = run(make(120))
    open(os.path.join(ROOT, "reports", "benchmark.md"), "w").write(txt); print(txt)
