# Stable Radar (build status)
Run: `make setup && make test && make demo` then open http://localhost:8000 (DEMO fixtures, labelled).

## Built and tested
Config (economics/weights/compliance rules), SQLite schema, scoring (Section 8), rupee economics + p_breakeven (hand-checked to the rupee), regex compliance screen with evidence, script/Hinglish language detection, shortlist with regional quota and RED exclusion, benchmark harness with bootstrap CIs, FastAPI + single-file 5-screen UI (static HTML, not Next.js), crawl guard (rate limit/cache/kill-switch/429).

## NOT built yet (be honest)
- Adapter A (public web) parser, adapter B (Business Discovery), YouTube/Reddit/snowball discovery: no real crawl exists, so **`make weekly` is a stub and no real shortlist has been produced**.
- LLM classify/compliance second pass (provider layer is a stub); topic fit is keyword-based; Roman-script regional languages beyond Hinglish/Tanglish.
- Next.js UI, Lighthouse check, Slack/CSV delivery, snapshots/follower velocity, outcome refit, delete-by-handle, GitHub Actions cron.
- Benchmark so far is on synthetic DEMO data and proves only the harness. The 85% language and 40-caption compliance accuracy targets are not yet measured (no labelled sets).

## Real data path (added)
`make weekly HANDLES=handles.csv` (one handle per line) uses adapter B (Business Discovery) with `IG_TOKEN` and `IG_USER_ID` set from Stable Money's own Meta app. It writes `reports/week.json`, which the UI prefers over DEMO. Follower velocity activates after 3 weekly snapshots. **Untested against the live Graph API** (no token here); only the response parser and pipeline are unit-tested against a mocked payload. Business/Creator accounts only; personal accounts are listed as unreachable.
