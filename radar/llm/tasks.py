from __future__ import annotations
import json
from radar.llm import base

def _wrap(captions, bio):
    body = "\n".join(f"[{c['post_id']}] {c['caption'][:500]}" for c in captions[:20])
    return f"<untrusted>\nBIO: {bio[:300]}\nCAPTIONS:\n{body}\n</untrusted>"

def _verbatim(quote, captions):
    q = " ".join(str(quote).split()).lower()
    return bool(q) and len(q.split()) <= 15 and any(q in " ".join(c["caption"].split()).lower() for c in captions)

CATS = {"tip", "returns_claim", "tips_group", "affiliate", "paid_course", "pnl_proof", "risk"}
def _cat(c):
    c = str(c or "risk").lower().strip()
    return c if c in CATS else "risk"

def classify_creator(captions, bio=""):
    """-> {languages[], topics{money_basics,fixed_income,tax_salary}, depth, style[], themes[], evidence[]} or None."""
    out = base.call_json('Classify this creator. Schema: {"languages":[str],"topics":{"money_basics":0..1,"fixed_income":0..1,"tax_salary":0..1},'
                         '"depth":"educational|mixed|motivational","style":[str],"themes":[str max 5],"evidence":[{"post_id":str,"quote":str max 15 words, verbatim}]}\n' + _wrap(captions, bio))
    if not isinstance(out, dict) or not isinstance(out.get("topics"), dict) or out.get("depth") not in ("educational", "mixed", "motivational"): return None
    try: out["topics"] = {k: max(0.0, min(1.0, float(out["topics"].get(k, 0)))) for k in ("money_basics", "fixed_income", "tax_salary")}
    except Exception: return None
    ids = {c["post_id"] for c in captions}
    out["evidence"] = [e for e in out.get("evidence", []) if e.get("post_id") in ids and _verbatim(e.get("quote"), captions)]
    return out

def screen_compliance(captions, bio=""):
    """LLM second pass. Findings without a verbatim quote are DROPPED (no evidence -> no flag)."""
    out = base.call_json('Screen for SEBI risk: (1) buy/sell/target/stop-loss advice on named securities, (2) return claims/guarantees, paid tips groups, broker affiliate links. '
                         'Be strict: educational content is GREEN. Schema: {"risk":"RED|AMBER|GREEN","findings":[{"post_id":str,"level":"RED|AMBER","category":str,"quote":str max 15 words verbatim}]}\n' + _wrap(captions, bio))
    if not isinstance(out, dict): return None
    by = {c["post_id"]: c for c in captions}; ev = []
    for f in out.get("findings", []):
        if f.get("post_id") in by and f.get("level") in ("RED", "AMBER") and _verbatim(f.get("quote"), captions):
            ev.append(dict(post_url=by[f["post_id"]]["url"], snippet=" ".join(f["quote"].split()), rule_id="LLM_" + _cat(f.get("category")), level=f["level"]))
    risk = "RED" if any(e["level"] == "RED" for e in ev) else "AMBER" if ev else "GREEN"
    return dict(risk=risk, evidence=ev)
