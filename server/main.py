from __future__ import annotations
import json, os
from fastapi import FastAPI, Body
from fastapi.responses import FileResponse, JSONResponse
from radar import economics, config
from radar.config import ROOT
app = FastAPI(title="Stable Radar")
def _rp():
    real = os.path.join(ROOT, "reports", "week.json")
    return os.environ.get("RADAR_REPORT") or (real if os.path.exists(real) else os.path.join(ROOT, "reports", "DEMO_week.json"))

@app.get("/")
def index(): return FileResponse(os.path.join(ROOT, "web", "index.html"))
@app.get("/api/week")
def week():
    REPORT = _rp()
    if not os.path.exists(REPORT): return JSONResponse({"error": "no report; run `make demo` or `make weekly`"}, 404)
    return json.load(open(REPORT))
@app.get("/api/benchmark")
def bench():
    p = os.path.join(ROOT, "reports", "benchmark.md")
    return {"md": open(p).read() if os.path.exists(p) else "Run `make benchmark`."}
@app.post("/api/price")
def price(body: dict = Body(...)):
    e = config.economics()
    for sec in ("fee_model", "funnel", "revenue"): e[sec].update(body.get(sec, {}))
    return economics.price(body["views"], e)
@app.post("/outcomes")
def outcomes(o: dict = Body(...)):
    from radar import db
    c = db.connect()
    c.execute("INSERT INTO outcomes VALUES(?,?,?,?,?,?)", (o["handle"], o.get("signed_on"), o.get("fee_paid"), o.get("funded_investors"), o.get("window_days"), o.get("notes")))
    c.commit(); return {"ok": True}

@app.post("/api/screen")
def screen(body: dict = Body(...)):
    from radar.screener import analyze
    try: return analyze(body.get("captions", []), body.get("views"), body.get("bio", ""), use_ai=False)
    except Exception as e: return JSONResponse({"error": str(e)[:200]}, 400)
