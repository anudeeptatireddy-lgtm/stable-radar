from __future__ import annotations
import csv
def handles_from_csv(path):
    with open(path) as f:
        return sorted({r[0].strip().lstrip("@").lower() for r in csv.reader(f) if r and r[0].strip() and not r[0].startswith("#")})
