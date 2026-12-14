from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=300)
    method: Literal["tfidf", "embedding", "hybrid"] = "hybrid"
    top_k: int = Field(default=5, ge=1, le=20)

    @field_validator("query")
    @classmethod
    def strip_query(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("query must not be blank")
        return cleaned


class MatchedSense(BaseModel):
    id: str
    label: str | None
    definition: str


class MarketplaceLinks(BaseModel):
    term: str
    tokopedia: str
    shopee: str
    blibli: str
    lazada: str


class SearchResult(BaseModel):
    word: str
    score: float
    solves: list[str] = []
    does: list[str] = []
    matched_sense: MatchedSense
    variants: list[str]
    links: list[MarketplaceLinks]


class SearchResponse(BaseModel):
    query: str
    normalized: str
    expanded_terms: list[str]
    low_confidence: bool
    results: list[SearchResult]


class HealthResponse(BaseModel):
    status: str
    senses: int


class FeedbackRequest(BaseModel):
    query: str
    word: str
    helpful: bool


class WordSense(BaseModel):
    id: str
    pos: str | None
    label: str | None
    definition: str
    examples: list[str]


class WordDetailResponse(BaseModel):
    word: str
    senses: list[WordSense]
