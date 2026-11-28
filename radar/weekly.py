from __future__ import annotations
import sys, json, os, datetime as dt
from radar import db, pipeline, config
from radar.config import ROOT
from radar.sources import manual
from radar.sources.base import CrawlStopped

def velocity(conn, handle, followers, week):
    rows = conn.execute("SELECT followers FROM snapshots WHERE handle=? AND week<? ORDER BY week DESC LIMIT 3", (handle, week)).fetchall()
    if len(rows) < 2: return None  # needs >=3 snapshots including this week's
    old = rows[-1][0]; g = followers / old - 1
    return max(0.0, min(1.0, g / config.weights()["fv_full_growth_4w"]))

def run(handles, source, week=None, dbpath=None, out=None):
    week = week or dt.date.today().isoformat(); conn = db.connect(dbpath)
    creators, unreachable, stopped = {}, {}, None
    for h in handles:
        try: c = source.enrich(h)
        except CrawlStopped as e: stopped = str(e); break
        if not c or len(c["reels"]) < 8: unreachable[h] = "not reachable or <8 reels"; continue
        c["fv"] = velocity(conn, h, c["followers"], week); creators[h] = c
        conn.execute("INSERT OR REPLACE INTO snapshots VALUES(?,?,?,?,?)", (h, week, c["followers"], c["following"], c.get("media_count")))
        for r in c["reels"]:
            conn.execute("INSERT OR REPLACE INTO posts VALUES(?,?,?,?,?,?,?,?,?,?,?)", (r["id"], h, r["url"], "reel", None, r["caption"], r["views"], r["likes"], r["comments"], None, week))
    rows, bad = pipeline.run(creators)
    prior = {r[0]: r[1] for r in conn.execute("SELECT handle,rank FROM shortlist WHERE week=(SELECT MAX(week) FROM shortlist WHERE week<?)", (week,))}
    sl = pipeline.shortlist(rows, prior=prior)
    for r in sl: conn.execute("INSERT OR REPLACE INTO shortlist VALUES(?,?,?,?,?)", (week, r["rank"], r["handle"], r["score"], r["why"]))
    conn.commit()
    data = dict(label="REAL", week=week, n_candidates=len(handles), unreachable=len(unreachable) + bad, unreachable_reasons=unreachable,
                crawl_stopped=stopped, shortlist=sl, do_not_partner=[r for r in rows if r["risk"] == "RED"],
                review_queue=[r for r in rows if r["risk"] == "AMBER"],
                regional_pct=round(100 * sum(r["language"] in pipeline.REGIONAL for r in sl) / max(len(sl), 1)), economics=config.economics())
    json.dump(data, open(out or os.path.join(ROOT, "reports", "week.json"), "w"), default=float)
    return data

if __name__ == "__main__":
    from radar.sources.bizdisc import BusinessDiscovery
    d = run(manual.handles_from_csv(sys.argv[1]), BusinessDiscovery())
    print(f"{len(d['shortlist'])} shortlisted, {d['unreachable']} unreachable, stopped={d['crawl_stopped']}")
