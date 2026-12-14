from functools import lru_cache

from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory


@lru_cache(maxsize=1)
def get_stemmer():
    return StemmerFactory().create_stemmer()


@lru_cache(maxsize=1)
def get_stopwords() -> set[str]:
    return set(StopWordRemoverFactory().get_stop_words())


# men-/mem-/meny- drop the root's first consonant (t/p/s) before a vowel. Sastrawi sometimes
# keeps a wrong tail instead (menerangi -> "rang", menajamkan -> "najam"; should be terang, tajam).
# meng- is left alone: before a vowel it usually keeps a vowel-initial root (mengasah -> asah).
_RESTORE = (("meny", "s"), ("men", "t"), ("mem", "p"))
_SUFFIXES = ("kan", "an", "i")


def stem_word(token: str) -> str:
    stemmer = get_stemmer()
    stem = stemmer.stem(token)
    lower = token.lower()
    for prefix, consonant in _RESTORE:
        if lower.startswith(prefix) and len(lower) > len(prefix) and lower[len(prefix)] in "aiueo":
            body = lower[len(prefix):]
            for suffix in ("",) + _SUFFIXES:
                if suffix and not body.endswith(suffix):
                    continue
                candidate = consonant + (body[: -len(suffix)] if suffix else body)
                dictionary = stemmer.delegatedStemmer.dictionary
                # only when Sastrawi's root is not a word, or is just the tail of the restored one
                wrong_tail = len(candidate) > len(stem) and candidate.endswith(stem)
                if candidate != stem and dictionary.contains(candidate) and (wrong_tail or not dictionary.contains(stem)):
                    return candidate
            break
    return stem


def stem_text(text: str) -> str:
    stemmer = get_stemmer()
    stopwords = get_stopwords()
    tokens = []
    for token in text.split():
        if token in stopwords:
            continue
        stemmed = stem_word(token)
        if stemmed and stemmed not in stopwords:
            tokens.append(stemmed)
    return " ".join(tokens)
