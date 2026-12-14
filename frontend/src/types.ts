export type SearchMethod = 'tfidf' | 'embedding' | 'hybrid'

export interface SearchRequest {
  query: string
  method: SearchMethod
  top_k: number
}

export interface MatchedSense {
  id: string
  label: string | null
  definition: string
}

export interface MarketplaceLinks {
  term: string
  tokopedia: string
  shopee: string
  blibli: string
  lazada: string
}

export interface SearchResult {
  word: string
  score: number
  solves: string[]
  does: string[]
  matched_sense: MatchedSense
  variants: string[]
  links: MarketplaceLinks[]
}

export interface SearchResponse {
  query: string
  normalized: string
  expanded_terms: string[]
  low_confidence: boolean
  results: SearchResult[]
}

export interface HealthResponse {
  status: string
  senses: number
}

export interface FeedbackRequest {
  query: string
  word: string
  helpful: boolean
}

export interface WordSense {
  id: string
  pos: string | null
  label: string | null
  definition: string
  examples: string[]
}

export interface WordDetailResponse {
  word: string
  senses: WordSense[]
}
