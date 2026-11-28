"""Build public/ : static DEMO site for Vercel (DEMO data only, never real creator data)."""
import json, os, shutil
from radar.config import ROOT
from radar.fixtures_demo import make
from radar import pipeline, benchmark
out = os.path.join(ROOT, "public"); shutil.rmtree(out, ignore_errors=True); os.makedirs(out + "/data")
d = pipeline.demo_run(os.path.join(out, "data", "week.json"))
json.dump({"md": benchmark.run(make(120))}, open(out + "/data/benchmark.json", "w"))
h = open(os.path.join(ROOT, "web", "index.html")).read().replace("/api/week", "data/week.json").replace("/api/benchmark", "data/benchmark.json")
open(out + "/index.html", "w").write(h)
