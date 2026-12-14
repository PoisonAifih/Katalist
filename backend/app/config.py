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
SOLVES_PATH = ROOT / "data" / "processed" / "solves.json"
SEED_PATH = ROOT / "resources" / "seed_items.txt"
CONTEXT_WORDS_PATH = ROOT / "resources" / "context_words.txt"
CORS_ORIGINS = [
    o.strip()
    for o in os.environ.get(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if o.strip()
]

ALPHA = 0.7
BETA = 0.3
GAMMA = 0.3
SOLVES_QUERY_REPEAT = 6
FUNCTION_BOOST = 0.05
TEK_BOOST = 0.03
LOW_CONF = 0.5
# Hand-picked items per problem, used ONLY when the KBBI/thesaurus answer is not confident.
USE_HAND_FALLBACK = os.environ.get("HAND_FALLBACK", "1") != "0"
HAND_FALLBACK_BONUS = 0.25
HAND_FALLBACK_PATH = ROOT / "resources" / "hand_fallback.json"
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
