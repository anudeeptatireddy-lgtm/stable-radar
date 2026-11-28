from __future__ import annotations
import re
SCRIPTS = {"Devanagari": (0x0900, 0x097F, "Hindi/Marathi"), "Bengali": (0x0980, 0x09FF, "Bengali"),
           "Gujarati": (0x0A80, 0x0AFF, "Gujarati"), "Tamil": (0x0B80, 0x0BFF, "Tamil"),
           "Telugu": (0x0C00, 0x0C7F, "Telugu"), "Kannada": (0x0C80, 0x0CFF, "Kannada"),
           "Malayalam": (0x0D00, 0x0D7F, "Malayalam")}
ROMAN_HINGLISH = set("hai hain kya kaise paisa paise bachao nahi aap apna kyun karo karna mein ke ki ka se ko liye sabse achha accha bahut tax bachat".split())
ROMAN_TANGLISH = set("illai enna epdi panam romba seri vanga".split())
def detect(text):
    """Return (language, script). Script by dominant Unicode block; Roman-script Hinglish by function words."""
    counts = {}
    for ch in text:
        o = ord(ch)
        for name, (lo, hi, _) in SCRIPTS.items():
            if lo <= o <= hi: counts[name] = counts.get(name, 0) + 1
    if counts:
        name = max(counts, key=counts.get)
        return SCRIPTS[name][2], name
    w = re.findall(r"[a-z]+", text.lower())
    if not w: return "Unknown", "Latin"
    h = sum(x in ROMAN_HINGLISH for x in w) / len(w)
    t = sum(x in ROMAN_TANGLISH for x in w) / len(w)
    if t > 0.08: return "Tanglish", "Latin"
    if h > 0.12: return "Hinglish", "Latin"
    return "English", "Latin"
