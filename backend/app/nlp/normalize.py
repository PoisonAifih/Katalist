import json
import re
from functools import lru_cache
from pathlib import Path

from app import config

URL_RE = re.compile(r"https?://\S+|www\.\S+", re.I)
EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001FAFF"
    "\U00002700-\U000027BF"
    "\U0001F1E0-\U0001F1FF"
    "\U00002600-\U000026FF"
    "]+",
    flags=re.UNICODE,
)
PUNCT_RE = re.compile(r"[^\w\s]+", re.UNICODE)
REPEAT_RE = re.compile(r"(.)\1{2,}", re.UNICODE)


@lru_cache(maxsize=1)
def load_slang() -> dict[str, str]:
    return json.loads(config.SLANG_PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def load_aliases() -> dict[str, str]:
    path = config.ALIASES_PATH
    if not path.is_file():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def collapse_repeats(text: str) -> str:
    return REPEAT_RE.sub(r"\1", text)


def normalize(text: str, aliases: dict[str, str] | None = None) -> str:
    cleaned = text.lower()
    cleaned = URL_RE.sub(" ", cleaned)
    cleaned = EMOJI_RE.sub(" ", cleaned)
    cleaned = PUNCT_RE.sub(" ", cleaned)
    cleaned = collapse_repeats(cleaned)
    slang = load_slang()
    alias_map = aliases if aliases is not None else load_aliases()
    tokens = []
    for token in cleaned.split():
        token = slang.get(token, token)
        for piece in token.split():
            tokens.append(alias_map.get(piece, piece))
    return " ".join(tokens)
