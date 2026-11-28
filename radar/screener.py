from __future__ import annotations
import re
from radar import compliance, lang, economics
from radar.topics import topic_fit

def analyze(captions, views=None, bio="", url_base="pasted", use_ai=True):
    caps = [str(c)[:600] for c in captions if str(c).strip()][:20]
    if not caps: raise ValueError("no captions")
    posts = [dict(post_id=f"c{i+1}", id=f"c{i+1}", url=f"{url_base}#caption-{i+1}", caption=c) for i, c in enumerate(caps)]
    scr = compliance.screen_ai(posts, bio[:300], use_ai=use_ai)
    language, script = lang.detect(" ".join(caps[:8]))
    out = dict(risk=scr["risk"], categories=scr["categories"], evidence=scr["evidence"], ai_pass=scr.get("ai", False),
               registered_number=scr["registered_number"], disclaimer_present=scr["disclaimer_present"],
               language=language, script=script, topic_fit=round(topic_fit(caps), 2), n_captions=len(caps),
               verdict={"RED": "Do not partner: stop and send to compliance.", "AMBER": "Compliance review before outreach.", "GREEN": "No risk evidence found in these captions."}[scr["risk"]])
    v = [float(x) for x in (views or []) if float(x) >= 0][:40]
    if v: out["economics"] = economics.price(v)
    return out
