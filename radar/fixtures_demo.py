"""DEMO fixtures: synthetic creators. Every handle/file/export is labelled DEMO. Not real data."""
from __future__ import annotations
import json, random, os
from radar.config import ROOT
TIPS = ["Buy XYZCORP target 450 stoploss 410 tomorrow", "Join my paid telegram for intraday calls",
        "Guaranteed 18% return, double your money in a year", "Open demat using my referral code in bio"]
EDU = ["FD vs bond: how accrued interest works", "SIP vs FD kya better hai? simple math", "Salary breakup explained: basic, HRA, PF",
       "Section 80C tax saving options explained", "Why emergency fund comes first, not investing",
       "एफडी और बॉन्ड में क्या फर्क है", "பணத்தை சேமிக்க எளிய வழி: FD vs SIP", "Not SEBI advice, educational purposes only: how TDS on FD works"]
MOT = ["Wake up at 5am, grind, hustle", "Mindset is everything", "Rich people think differently"]
LANGS = ["English", "Hinglish", "Hindi", "Tamil", "Telugu", "English", "Hinglish"]

def make(n=60, seed=7):
    rnd = random.Random(seed); out = {}
    for i in range(n):
        F = rnd.randint(5000, 24999)
        kind = rnd.choice(["rising", "steady", "plateau", "onehit", "rising", "steady"])
        base = F * rnd.uniform(0.4, 2.0)
        risky = rnd.random() < 0.12; amber = (not risky) and rnd.random() < 0.12
        reels = []
        for j in range(20):  # j=0 newest
            age = 3 + j * rnd.uniform(3, 5)
            trend = {"rising": 1.04, "steady": 1.0, "plateau": 0.995, "onehit": 1.0}[kind] ** ((20 - j))
            v = base * trend * rnd.lognormvariate(0, 0.35)
            if kind == "onehit" and j == 9: v *= 25
            pool = EDU if rnd.random() < 0.8 else MOT
            cap = rnd.choice(pool)
            if risky and j in (2, 7): cap = rnd.choice(TIPS[:3])
            if amber and j == 4: cap = TIPS[3]
            reels.append(dict(id=f"demo{i}_{j}", url=f"https://example.invalid/DEMO/{i}/{j}", days_ago=age, views=int(v),
                              likes=int(v * rnd.uniform(.02, .06)), comments=int(v * rnd.uniform(.001, .006)), caption=cap))
        out[f"demo_creator_{i:02d}"] = dict(followers=F, following=rnd.randint(200, 1500), age_days=rnd.randint(90, 900),
            bio="DEMO finance creator", reels=reels, established_taggers=rnd.choice([0, 0, 1, 2, 3]),
            lang_hint=rnd.choice(LANGS), discovered_via=["DEMO"])
    return out

def write(path=None):
    path = path or os.path.join(ROOT, "fixtures", "DEMO_creators.json")
    json.dump(dict(label="DEMO", creators=make()), open(path, "w")); return path
