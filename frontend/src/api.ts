import { findMockSearch, MOCK_WORDS } from './fixtures/mockSearch'
import type {
  FeedbackRequest,
  HealthResponse,
  SearchMethod,
  SearchResponse,
  WordDetailResponse,
} from './types'

const API_BASE = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'
const MOCK = import.meta.env.VITE_MOCK === '1'

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      'Content-Type': 'application/json',
      ...(init?.headers ?? {}),
    },
  })
  if (!res.ok) {
    throw new Error(`API ${res.status}: ${res.statusText}`)
  }
  return res.json() as Promise<T>
}

export async function search(
  query: string,
  method: SearchMethod = 'hybrid',
  top_k = 5,
): Promise<SearchResponse> {
  if (MOCK) {
    await delay(350)
    return findMockSearch(query)
  }
  return request<SearchResponse>('/api/search', {
    method: 'POST',
    body: JSON.stringify({ query, method, top_k }),
  })
}

export async function health(): Promise<HealthResponse> {
  if (MOCK) {
    return { status: 'ok', senses: 3 }
  }
  return request<HealthResponse>('/api/health')
}

export async function sendFeedback(body: FeedbackRequest): Promise<void> {
  if (MOCK) {
    await delay(150)
    return
  }
  await request('/api/feedback', {
    method: 'POST',
    body: JSON.stringify(body),
  })
}

export async function getWord(word: string): Promise<WordDetailResponse> {
  if (MOCK) {
    await delay(200)
    const detail = MOCK_WORDS[word.toLowerCase()]
    if (detail) return detail
    return { word, senses: [] }
  }
  return request<WordDetailResponse>(`/api/word/${encodeURIComponent(word)}`)
}

export function isMockMode(): boolean {
  return MOCK
}

function delay(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms))
}
