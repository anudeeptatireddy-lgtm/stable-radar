from __future__ import annotations
import os, sqlite3
from radar.config import ROOT
SCHEMA = """
CREATE TABLE IF NOT EXISTS creators(handle TEXT PRIMARY KEY, name TEXT, bio TEXT, first_seen DATE, language_primary TEXT, languages JSON, contact_public TEXT, discovered_via JSON, status TEXT);
CREATE TABLE IF NOT EXISTS snapshots(handle TEXT, week DATE, followers INT, following INT, media_count INT, PRIMARY KEY(handle,week));
CREATE TABLE IF NOT EXISTS posts(post_id TEXT PRIMARY KEY, handle TEXT, url TEXT, kind TEXT, taken_at TIMESTAMP, caption TEXT, views INT, likes INT, comments INT, duration_s INT, fetched_at TIMESTAMP);
CREATE TABLE IF NOT EXISTS edges(src TEXT, dst TEXT, kind TEXT, seen_at DATE);
CREATE TABLE IF NOT EXISTS features(handle TEXT, week DATE, rr REAL, rr_pct REAL, m REAL, fv REAL, eq_pct REAL, t REAL, g REAL, c REAL, a REAL, sat REAL, label TEXT, PRIMARY KEY(handle,week));
CREATE TABLE IF NOT EXISTS compliance(handle TEXT, week DATE, risk TEXT, categories JSON, evidence JSON, registered_number TEXT, reviewed_by TEXT, PRIMARY KEY(handle,week));
CREATE TABLE IF NOT EXISTS economics(handle TEXT, week DATE, fee_est REAL, v_breakeven REAL, expected_funded REAL, cpfi_expected REAL, p_breakeven REAL, PRIMARY KEY(handle,week));
CREATE TABLE IF NOT EXISTS shortlist(week DATE, rank INT, handle TEXT, score REAL, why TEXT, PRIMARY KEY(week,handle));
CREATE TABLE IF NOT EXISTS outcomes(handle TEXT, signed_on DATE, fee_paid REAL, funded_investors INT, window_days INT, notes TEXT);
"""
def connect(path=None):
    path = path or os.environ.get("RADAR_DB", os.path.join(ROOT, "radar.db"))
    c = sqlite3.connect(path); c.row_factory = sqlite3.Row
    c.executescript(SCHEMA); return c
