import { useCallback, useMemo, useState } from 'react'
import { isMockMode, search } from './api'
import { About } from './components/About'
import { ExampleChips } from './components/ExampleChips'
import { LowConfidenceBanner } from './components/LowConfidenceBanner'
import { ResultCard } from './components/ResultCard'
import { SearchBar } from './components/SearchBar'
import { SkeletonCard } from './components/SkeletonCard'
import type { SearchMethod, SearchResponse } from './types'

const DEV_KEY = 'cariin-dev-mode'
const METHOD_KEY = 'cariin-search-method'

type UiState = 'empty' | 'loading' | 'ready' | 'error' | 'no_results'

function readLocal(key: string, fallback: string): string {
  try {
    return localStorage.getItem(key) ?? fallback
  } catch {
    return fallback
  }
}

function writeLocal(key: string, value: string): void {
  try {
    localStorage.setItem(key, value)
  } catch {
    // ignore quota / private mode
  }
}

export default function App() {
  const [query, setQuery] = useState('')
  const [devMode, setDevMode] = useState(() => readLocal(DEV_KEY, '0') === '1')
  const [method, setMethod] = useState<SearchMethod>(() => {
    const m = readLocal(METHOD_KEY, 'hybrid')
    return m === 'tfidf' || m === 'embedding' || m === 'hybrid' ? m : 'hybrid'
  })
  const [ui, setUi] = useState<UiState>('empty')
  const [response, setResponse] = useState<SearchResponse | null>(null)
  const [errorMsg, setErrorMsg] = useState('')

  const runSearch = useCallback(
    async (q: string) => {
      const trimmed = q.trim()
      if (!trimmed) return
      setQuery(trimmed)
      setUi('loading')
      setErrorMsg('')
      try {
        const res = await search(trimmed, method, 5)
        setResponse(res)
        setUi(res.results.length === 0 ? 'no_results' : 'ready')
      } catch (err) {
        setResponse(null)
        setErrorMsg(err instanceof Error ? err.message : 'Gagal menghubungi API')
        setUi('error')
      }
    },
    [method],
  )

  const highlightList = useMemo(() => {
    if (!response) return []
    return [
      ...response.normalized.split(/\s+/),
      ...response.expanded_terms,
    ]
  }, [response])

  function toggleDev(next: boolean) {
    setDevMode(next)
    writeLocal(DEV_KEY, next ? '1' : '0')
  }

  function changeMethod(next: SearchMethod) {
    setMethod(next)
    writeLocal(METHOD_KEY, next)
  }

  return (
    <div className="mx-auto flex min-h-dvh max-w-3xl flex-col px-4 pb-16 pt-10 sm:px-6 sm:pt-14">
      <header className="mb-8 text-center sm:mb-10">
        <p className="font-display text-4xl font-bold tracking-tight text-[var(--accent)] sm:text-5xl">
          Cariin
        </p>
        <p className="mt-2 text-base text-[var(--ink-soft)] sm:text-lg">
          Ceritain masalahnya, kami cariin barangnya.
        </p>
        {isMockMode() && (
          <p className="mt-2 text-xs font-medium text-[var(--muted)]">mode mock aktif</p>
        )}
      </header>

      <main className="flex flex-1 flex-col gap-6">
        <SearchBar
          value={query}
          onChange={setQuery}
          onSubmit={() => runSearch(query)}
          loading={ui === 'loading'}
        />

        <ExampleChips
          disabled={ui === 'loading'}
          onSelect={(ex) => {
            setQuery(ex)
            void runSearch(ex)
          }}
        />

        <div className="flex flex-wrap items-center justify-between gap-3">
          <label className="flex cursor-pointer items-center gap-2 text-sm text-[var(--ink-soft)]">
            <input
              type="checkbox"
              checked={devMode}
              onChange={(e) => toggleDev(e.target.checked)}
              className="size-4 rounded border-[var(--border)] accent-[var(--accent)] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--accent)]"
            />
            mode dev
          </label>
          {devMode && (
            <fieldset className="flex items-center gap-1 rounded-xl border border-[var(--border)] bg-[var(--surface)] p-1">
              <legend className="sr-only">Metode pencarian</legend>
              {(['tfidf', 'embedding', 'hybrid'] as const).map((m) => (
                <button
                  key={m}
                  type="button"
                  onClick={() => changeMethod(m)}
                  aria-pressed={method === m}
                  className={`rounded-lg px-3 py-1.5 text-xs font-semibold uppercase tracking-wide transition focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--accent)] ${
                    method === m
                      ? 'bg-[var(--accent)] text-white'
                      : 'text-[var(--muted)] hover:text-[var(--ink)]'
                  }`}
                >
                  {m === 'tfidf' ? 'TF-IDF' : m === 'embedding' ? 'Embedding' : 'Hybrid'}
                </button>
              ))}
            </fieldset>
          )}
        </div>

        {ui === 'empty' && (
          <p className="text-center text-sm text-[var(--muted)]">
            Tulis masalah rumah tangga atau pilih salah satu contoh di atas.
          </p>
        )}

        {ui === 'loading' && (
          <div className="space-y-4" aria-busy="true" aria-label="Memuat hasil">
            <SkeletonCard />
            <SkeletonCard />
          </div>
        )}

        {ui === 'error' && (
          <div
            role="alert"
            className="rounded-xl border border-red-300/70 bg-red-50 px-4 py-4 text-sm text-red-900 dark:border-red-500/40 dark:bg-red-950/40 dark:text-red-100"
          >
            <p className="mb-3 font-medium">API tidak bisa dihubungi.</p>
            <p className="mb-3 text-[var(--muted)] dark:text-red-200/80">{errorMsg}</p>
            <button
              type="button"
              onClick={() => runSearch(query)}
              className="rounded-lg bg-red-700 px-4 py-2 text-sm font-semibold text-white focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-red-700"
            >
              Coba lagi
            </button>
          </div>
        )}

        {ui === 'no_results' && response && (
          <div className="space-y-4">
            {response.low_confidence && <LowConfidenceBanner />}
            <p className="text-center text-sm text-[var(--muted)]">
              Tidak ada hasil. Coba jelaskan masalahnya lebih detail.
            </p>
          </div>
        )}

        {ui === 'ready' && response && (
          <div className="space-y-4">
            {response.low_confidence && <LowConfidenceBanner />}

            {devMode && (
              <div className="rounded-xl border border-dashed border-[var(--border)] bg-[var(--surface)] p-4 font-mono text-xs text-[var(--ink-soft)]">
                <p>
                  <span className="text-[var(--muted)]">normalized:</span> {response.normalized}
                </p>
                <p className="mt-1">
                  <span className="text-[var(--muted)]">expanded_terms:</span>{' '}
                  {response.expanded_terms.join(', ') || '—'}
                </p>
                <p className="mt-1">
                  <span className="text-[var(--muted)]">method:</span> {method}
                </p>
              </div>
            )}

            {response.results.map((r) => (
              <ResultCard
                key={r.word}
                result={r}
                query={response.query}
                highlightTermsList={highlightList}
                showScores={devMode}
              />
            ))}
          </div>
        )}
      </main>

      <footer className="mt-14">
        <About />
      </footer>
    </div>
  )
}
