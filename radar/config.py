from __future__ import annotations
import os, yaml
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(name):
    with open(os.path.join(ROOT, "config", name)) as f:
        return yaml.safe_load(f)
def economics(): return load("economics.yaml")
def weights(): return load("weights.yaml")
