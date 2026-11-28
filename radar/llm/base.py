from __future__ import annotations
import os
def provider(): return os.environ.get("LLM_PROVIDER", "none")
MAX_CALLS = 200
# LLM layer is a stub: classification and compliance run on deterministic rules/heuristics in this build.
# LLMs may never produce scores (PRD rule 4).
