# Benchmark (DEMO)

Held-out creators: 60. Target Y = median(next 3 reels views)/followers. Features use reels 4..N only.
Weights are config defaults (not tuned) in this build; report is on a random half of creators.

| Method | Spearman rho [95% CI] | precision@25 [95% CI] |
|---|---|---|
| B0 follower count (desc) | 0.01 [-0.26, 0.26] | 0.20 [0.08, 0.36] |
| B1 engagement rate (desc) | -0.00 [-0.26, 0.22] | 0.20 [0.08, 0.36] |
| B2 Stable Radar score | 0.42 [0.17, 0.65] | 0.40 [0.28, 0.56] |
| B3 ablation: no momentum | 0.39 [0.16, 0.61] | 0.44 [0.24, 0.56] |
| B4 ablation: no compliance gate | 0.69 [0.52, 0.80] | 0.44 [0.32, 0.60] |

**Verdict:** Stable Radar beat both baselines on Spearman rho in this sample.

> DEMO: synthetic fixtures. Reach-ratio is built into both the target and the score, so this proves the harness works, NOT that Radar beats baselines. Re-run on real data (`make weekly` then `make benchmark`).