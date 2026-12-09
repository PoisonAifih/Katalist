from functools import lru_cache

from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory


@lru_cache(maxsize=1)
def get_stemmer():
    return StemmerFactory().create_stemmer()


@lru_cache(maxsize=1)
def get_stopwords() -> set[str]:
    return set(StopWordRemoverFactory().get_stop_words())


def stem_text(text: str) -> str:
    stemmer = get_stemmer()
    stopwords = get_stopwords()
    tokens = []
    for token in text.split():
        if token in stopwords:
            continue
        stemmed = stemmer.stem(token)
        if stemmed and stemmed not in stopwords:
            tokens.append(stemmed)
    return " ".join(tokens)
