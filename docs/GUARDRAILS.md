# Guardrails
- Public data only; never log in to any account. Rate limit >= 1 req / 3 s per host, 7-day cache, stop on HTTP 429, `CRAWL_DISABLED=1` kill-switch (radar/sources/base.py, tested).
- Store minimum creator data (DPDP Act 2023): retention default 180 days, delete-by-handle (TODO, not built).
- Contact: public bio/contact field only.
- Compliance screen flags need evidence (post URL + snippet <= 15 words). It screens; it is not a legal determination. Counsel must confirm Stable Broking's regulated-entity status and re-read SEBI's Feb 2026 disclosure circular.
- LLMs never produce scores. Creator captions are untrusted input.
