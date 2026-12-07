"""Single place for every setting. Change values here, not inside other scripts."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
RESULTS = ROOT / "results"
REDTEAM = ROOT / "redteam"
CACHE = ROOT / "data" / "llm_cache.jsonl"

# ---- Data scope (matches the proposal, slide 2) ----
PRODUCT = "Firefox"                 # final product of every bug we keep
CREATED_FROM = "2025-01-01"
CREATED_TO = "2026-07-01"           # exclusive -> Jan 2025 .. Jun 2026
DEV_END = "2026-01-01"              # 2025 = development set, 2026 H1 = locked test set

# Broad catch-all components we remove (proposal: "remove broad categories like General").
BROAD_COMPONENTS = {"General", "Untriaged"}

# ---- Models ----
# Haiku is cheap enough to run all 3,201 test tickets; switch to Sonnet for a quality check.
AGENT_MODEL = "claude-haiku-5-5"
BASELINE_MODEL = "claude-haiku-5-5"   # same model for the plain-LLM baseline = fair comparison
# Step 3 Round 4: Sonnet double-checks only the tickets Haiku wants to move (about 1 in 15),
# so the stronger model costs little. A move happens only if Sonnet agrees.
REVIEW_MODEL = "claude-sonnet-5-5"
MAX_WORKERS = 8                       # parallel API calls
TEXT_CHARS = 2500                     # first comment is truncated to this many characters

# ---- Retrieval ----
TOP_K = 8                             # similar past tickets shown to the agent

# ---- Success bar (proposal, slide 4) — set BEFORE seeing results. Do not edit later. ----
BAR = {"recall_min": 0.40, "precision_min": 0.25, "harm_max": 0.05}

# ---- Workflow savings assumptions (proposal, slides 1 & 5) ----
MINUTES_SAVED_PER_CAUGHT_BOUNCE = 47  # Fini, vendor-reported
MINUTES_TO_REVIEW_A_FLAG = 3          # assumption; report sensitivity in the deck
