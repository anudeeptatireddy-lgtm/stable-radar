from __future__ import annotations
TOPIC_KW = ["fd", "bond", "sip", "tax", "salary", "hra", "80c", "tds", "emergency fund", "एफडी", "बॉन्ड", "fixed deposit", "पैसा", "பணம்", "fd vs"]
def topic_fit(captions):
    n = len(captions) or 1
    return sum(any(k in c.lower() for k in TOPIC_KW) for c in captions) / n

