import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SENSES_PATH = ROOT / "data" / "processed" / "senses.jsonl"
ALIASES_PATH = ROOT / "data" / "processed" / "aliases.json"
COMPOUNDS_PATH = ROOT / "data" / "processed" / "compounds.json"
RAW_PATH = ROOT / "data" / "raw" / "kbbi.jsonl"
INDEX_DIR = ROOT / "data" / "index"
DB_PATH = ROOT / "data" / "katalist.db"
SLANG_PATH = ROOT / "resources" / "slang.json"
PROBLEM_ACTIONS_PATH = ROOT / "resources" / "problem_actions.json"
AUTO_LINKS_PATH = ROOT / "data" / "processed" / "auto_links.json"
SEED_PATH = ROOT / "resources" / "seed_items.txt"
CONTEXT_WORDS_PATH = ROOT / "resources" / "context_words.txt"
# hand | auto | both | hand+antonym. Default hand+antonym: hand map first, KBBI antonym
# links only when it is silent (same dev/test/test2 as hand, better test3, no false hits
# from pattern links).
EXPANSION_SOURCE = os.environ.get("EXPANSION_SOURCE", "hand+antonym")
AUTO_LINK_CAP = 6
CORS_ORIGINS = [
    o.strip()
    for o in os.environ.get(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if o.strip()
]

ALPHA = 0.6
BETA = 0.4
FUNCTION_BOOST = 0.05
TEK_BOOST = 0.03
SEED_BOOST = 0.08
LOW_CONF = 0.55
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
TOP_K = 5

# M3 ablations (kept after DEV measurement)
USE_HEADWORD_MATCH = True
HEADWORD_MATCH_BONUS = 0.25
COMPOUND_BONUS_FACTOR = 0.0  # ablation: 1.0 / 0.5 / 0.0 -> 0.0 best on dev (MRR 0.825/0.829/0.841)
USE_GENERIC_PENALTY = True
GENERIC_PENALTY = 0.05
GENERIC_DEF_MAX_TOKENS = 6
USE_CAUSE_NOT_CURE = True
CAUSE_NOT_CURE_PENALTY = 0.35
USE_QUERY_WEIGHTING = False
W_EXP = 0.65
TFIDF_EXPAND_REPEAT = 2
