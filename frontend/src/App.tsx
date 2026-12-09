import { useCallback, useMemo, useState } from 'react'
import { isMockMode, search } from './api'
import { About } from './components/About'
import { BangDoodle, PaperMascot, SparkleDoodle } from './components/PaperMascot'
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
    return [...response.normalized.split(/\s+/), ...response.expanded_terms]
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
    <div className="flex min-h-dvh flex-col">
      <div className="relative mx-auto w-full max-w-5xl flex-1 px-4 pb-8 pt-8 sm:px-6 sm:pt-12">
        {/* collage scraps */}
        <div
          className="scrap scrap-mustard torn absolute -top-2 right-[8%] hidden h-16 w-28 sm:block"
          style={{ transform: 'rotate(12deg)' }}
          aria-hidden="true"
        />
        <div
          className="scrap scrap-sage torn absolute top-24 -left-3 hidden h-14 w-20 md:block"
          style={{ transform: 'rotate(-14deg)' }}
          aria-hidden="true"
        />
        <div
          className="scrap scrap-terracotta torn absolute top-[18rem] right-0 hidden h-12 w-16 lg:block"
          style={{ transform: 'rotate(8deg)', opacity: 0.85 }}
          aria-hidden="true"
        />

        <header className="relative mb-8 grid items-center gap-6 lg:mb-10 lg:grid-cols-[1.15fr_0.85fr]">
          <div className="relative z-10">
            <div className="mb-3 flex items-center gap-2">
              <p className="font-display text-3xl font-extrabold tracking-tight text-[var(--ink)] sm:text-4xl">
                Cariin
              </p>
              <BangDoodle className="text-[var(--ink)] opacity-70" />
            </div>
            <h1 className="font-display text-3xl leading-[1.05] font-extrabold tracking-tight text-[var(--ink)] sm:text-4xl lg:text-5xl">
              Ceritain masalahnya,
              <br />
              kami cariin barangnya.
            </h1>
            <p className="mt-3 max-w-md text-base text-[var(--ink-soft)] sm:text-lg">
              Jelaskan kerusakan atau kebutuhan rumah tangga — kami sarankan barang yang pas.
            </p>
            {isMockMode() && (
              <p className="mt-2 font-mono text-[0.65rem] tracking-wide text-[var(--muted)] uppercase">
                mode mock aktif
              </p>
            )}

            <div className="relative mt-6 max-w-xl">
              <SparkleDoodle className="absolute -top-4 -right-1 text-[var(--ink)] opacity-50 sm:right-6" />
              <SearchBar
                value={query}
                onChange={setQuery}
                onSubmit={() => runSearch(query)}
                loading={ui === 'loading'}
              />
            </div>
          </div>

          <div className="relative mx-auto hidden w-full max-w-[17rem] sm:block sm:max-w-[19rem] lg:max-w-none">
            <div
              className="scrap scrap-mustard torn absolute -top-3 -left-4 h-20 w-24 sm:h-24 sm:w-28"
              style={{ transform: 'rotate(-18deg)' }}
              aria-hidden="true"
            />
            <div
              className="scrap scrap-denim torn absolute -right-2 bottom-4 h-16 w-20 sm:h-20 sm:w-24"
              style={{ transform: 'rotate(14deg)' }}
              aria-hidden="true"
            />
            <PaperMascot className="relative z-10 mx-auto h-auto w-full drop-shadow-[0_10px_18px_rgba(28,25,23,0.12)]" />
          </div>
        </header>

        <main className="relative z-10 mx-auto flex max-w-3xl flex-col gap-6">
          <ExampleChips
            disabled={ui === 'loading'}
            onSelect={(ex) => {
              setQuery(ex)
              void runSearch(ex)
            }}
          />

          {(ui === 'empty' || ui === 'loading') && (
            <div className="mx-auto w-28 sm:hidden" aria-hidden={ui !== 'empty'}>
              <PaperMascot className="h-auto w-full drop-shadow-[0_8px_14px_rgba(28,25,23,0.1)]" />
            </div>
          )}

          <div className="flex flex-wrap items-center justify-between gap-3">
            <label className="flex cursor-pointer items-center gap-2 text-sm text-[var(--ink-soft)]">
              <input
                type="checkbox"
                checked={devMode}
                onChange={(e) => toggleDev(e.target.checked)}
                className="size-4 accent-[var(--denim)] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--ink)]"
              />
              mode dev
            </label>
            {devMode && (
              <fieldset
                className="torn flex items-center gap-1 p-1"
                style={{ background: 'var(--paper-white)', boxShadow: 'var(--shadow-paper)' }}
              >
                <legend className="sr-only">Metode pencarian</legend>
                {(['tfidf', 'embedding', 'hybrid'] as const).map((m) => (
                  <button
                    key={m}
                    type="button"
                    onClick={() => changeMethod(m)}
                    aria-pressed={method === m}
                    className={`px-3 py-1.5 font-mono text-[0.65rem] font-semibold tracking-wide uppercase transition focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--ink)] ${
                      method === m
                        ? 'bg-[var(--ink)] text-[var(--paper-white)]'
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
              className="torn relative px-4 py-4 text-sm text-[var(--ink)]"
              style={{
                background: '#f3d5cb',
                boxShadow: 'var(--shadow-paper)',
                transform: 'rotate(-0.6deg)',
              }}
            >
              <span className="tape tape-right" aria-hidden="true" />
              <p className="mb-2 font-medium">API tidak bisa dihubungi.</p>
              <p className="mb-3 text-[var(--ink-soft)]">{errorMsg}</p>
              <button
                type="button"
                onClick={() => runSearch(query)}
                className="kraft-btn"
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
            <div className="space-y-5">
              {response.low_confidence && <LowConfidenceBanner />}

              {devMode && (
                <div
                  className="torn px-4 py-3 font-mono text-xs text-[var(--ink-soft)]"
                  style={{ background: 'var(--paper-white)', boxShadow: 'var(--shadow-paper)' }}
                >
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

              {response.results.map((r, i) => (
                <ResultCard
                  key={r.word}
                  result={r}
                  query={response.query}
                  highlightTermsList={highlightList}
                  showScores={devMode}
                  index={i}
                />
              ))}
            </div>
          )}
        </main>
      </div>

      <About />
    </div>
  )
}
