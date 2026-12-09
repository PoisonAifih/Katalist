import { useMemo, useState } from 'react'
import type { SearchResult } from '../types'
import { highlightTerms } from '../highlight'
import { FeedbackButtons } from './FeedbackButtons'
import { MarketplaceButtons } from './MarketplaceButtons'
import { WordDetail } from './WordDetail'

interface ResultCardProps {
  result: SearchResult
  query: string
  highlightTermsList: string[]
  showScores?: boolean
}

export function ResultCard({
  result,
  query,
  highlightTermsList,
  showScores,
}: ResultCardProps) {
  const [variantIndex, setVariantIndex] = useState(0)
  const parts = useMemo(
    () => highlightTerms(result.matched_sense.definition, highlightTermsList),
    [result.matched_sense.definition, highlightTermsList],
  )

  const activeLinks =
    result.links[variantIndex] ??
    result.links[0] ?? {
      term: result.word,
      tokopedia: '#',
      shopee: '#',
      blibli: '#',
      lazada: '#',
    }

  return (
    <article className="rounded-2xl border border-[var(--border)] bg-[var(--surface)] p-5 shadow-sm">
      <div className="mb-3 flex flex-wrap items-baseline justify-between gap-2">
        <h2 className="font-display text-2xl font-bold tracking-tight text-[var(--ink)] sm:text-3xl">
          {result.word}
        </h2>
        <div className="flex items-center gap-2">
          {result.matched_sense.label && (
            <span className="rounded-md bg-[var(--accent-soft)] px-2 py-0.5 text-xs font-semibold text-[var(--accent)]">
              {result.matched_sense.label}
            </span>
          )}
          {showScores && (
            <span className="font-mono text-xs text-[var(--muted)]">
              score {result.score.toFixed(3)}
            </span>
          )}
        </div>
      </div>

      <p className="mb-4 text-[var(--ink-soft)] leading-relaxed">
        {parts.map((part, i) =>
          part.highlight ? (
            <mark
              key={i}
              className="rounded-sm bg-[var(--highlight)] px-0.5 text-[var(--ink)]"
            >
              {part.text}
            </mark>
          ) : (
            <span key={i}>{part.text}</span>
          ),
        )}
      </p>

      {result.variants.length > 0 && (
        <div className="mb-4 flex flex-wrap gap-2" aria-label="Varian produk">
          {result.variants.map((v, i) => (
            <button
              key={v}
              type="button"
              onClick={() => setVariantIndex(i)}
              aria-pressed={variantIndex === i}
              className={`rounded-full px-3 py-1 text-sm transition focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--accent)] ${
                variantIndex === i
                  ? 'bg-[var(--accent)] text-white'
                  : 'border border-[var(--border)] text-[var(--ink-soft)] hover:border-[var(--accent)]'
              }`}
            >
              {v}
            </button>
          ))}
        </div>
      )}

      <div className="mb-4">
        <p className="mb-2 text-xs text-[var(--muted)]">Cari: {activeLinks.term}</p>
        <MarketplaceButtons links={activeLinks} />
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3 border-t border-[var(--border)] pt-3">
        <WordDetail word={result.word} />
        <FeedbackButtons query={query} word={result.word} />
      </div>
    </article>
  )
}
