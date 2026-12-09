from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SENSES_PATH = ROOT / "data" / "processed" / "senses.jsonl"
ALIASES_PATH = ROOT / "data" / "processed" / "aliases.json"
RAW_PATH = ROOT / "data" / "raw" / "kbbi.jsonl"
INDEX_DIR = ROOT / "data" / "index"
SLANG_PATH = ROOT / "resources" / "slang.json"
PROBLEM_ACTIONS_PATH = ROOT / "resources" / "problem_actions.json"
SEED_PATH = ROOT / "resources" / "seed_items.txt"

ALPHA = 0.4
BETA = 0.6
FUNCTION_BOOST = 0.05
TEK_BOOST = 0.03
SEED_BOOST = 0.05
LOW_CONF = 0.3
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
TOP_K = 5
