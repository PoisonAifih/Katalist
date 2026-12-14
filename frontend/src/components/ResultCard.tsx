import { useMemo, useState } from 'react'
import type { SearchResult } from '../types'
import { highlightTerms } from '../highlight'
import { FeedbackButtons } from './FeedbackButtons'
import { MarketplaceButtons } from './MarketplaceButtons'
import { WordDetail } from './WordDetail'

const CARD_TONES = [
  { bg: 'var(--paper-white)', tape: 'tape' },
  { bg: 'var(--mustard-soft)', tape: 'tape tape-right' },
  { bg: 'var(--sage-soft)', tape: 'tape tape-left' },
  { bg: 'var(--denim-soft)', tape: 'tape' },
  { bg: 'var(--kraft-soft)', tape: 'tape tape-right' },
]

interface ResultCardProps {
  result: SearchResult
  query: string
  highlightTermsList: string[]
  showScores?: boolean
  index?: number
}

export function ResultCard({
  result,
  query,
  highlightTermsList,
  showScores,
  index = 0,
}: ResultCardProps) {
  const [variantIndex, setVariantIndex] = useState(0)
  const parts = useMemo(
    () => highlightTerms(result.matched_sense.definition, highlightTermsList),
    [result.matched_sense.definition, highlightTermsList],
  )

  const tone = CARD_TONES[index % CARD_TONES.length]
  const tilt = index % 2 === 0 ? -0.4 : 0.5

  const selectedTerm = result.variants[variantIndex] ?? result.word
  const activeLinks =
    result.links.find((row) => row.term === selectedTerm) ??
    result.links.find((row) => row.term === result.word) ??
    result.links[0] ?? {
      term: result.word,
      tokopedia: '#',
      shopee: '#',
      blibli: '#',
      lazada: '#',
    }

  return (
    <article
      className="torn-soft relative px-5 py-5 shadow-[var(--shadow-paper)] sm:px-6"
      style={{ background: tone.bg, transform: `rotate(${tilt}deg)` }}
    >
      <span className={tone.tape} aria-hidden="true" />

      <div className="mb-2 flex flex-wrap items-baseline justify-between gap-2">
        <h2 className="font-display text-2xl font-extrabold tracking-tight text-[var(--ink)] sm:text-3xl">
          {result.word}
        </h2>
        {showScores && (
          <span className="font-mono text-xs text-[var(--muted)]">
            score {result.score.toFixed(3)}
          </span>
        )}
      </div>

      <p className="mb-1 font-mono text-[0.65rem] tracking-wide text-[var(--muted)] uppercase">
        kenapa barang ini?
      </p>
      <p className="mb-4 text-[var(--ink-soft)] leading-relaxed">
        {parts.map((part, i) =>
          part.highlight ? (
            <mark key={i} className="marker-hl">
              {part.text}
            </mark>
          ) : (
            <span key={i}>{part.text}</span>
          ),
        )}
      </p>
      {(result.solves?.length > 0 || result.does?.length > 0) && (
        <p className="mb-4">
          <span
            className="paper-tag !px-1.5 !py-0.5 !text-xs"
            style={{ background: 'var(--paper-white)' }}
          >
            mengatasi:{' '}
            {[...(result.solves ?? []), ...(result.does ?? [])].join(' · ')}
          </span>
        </p>
      )}

      {result.variants.length > 0 && (
        <div className="mb-4 flex flex-wrap gap-2" aria-label="Varian produk">
          {result.variants.map((v, i) => (
            <button
              key={v}
              type="button"
              onClick={() => setVariantIndex(i)}
              aria-pressed={variantIndex === i}
              className={`paper-tag focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--ink)] ${
                variantIndex === i ? 'is-active' : ''
              }`}
              style={{
                background:
                  variantIndex === i
                    ? 'var(--denim)'
                    : i % 2 === 0
                      ? 'var(--paper-white)'
                      : 'var(--mustard-soft)',
                color: variantIndex === i ? '#fff' : 'var(--ink)',
              }}
            >
              {v}
            </button>
          ))}
        </div>
      )}

      <div className="mb-4">
        <p className="mb-2 font-mono text-[0.65rem] tracking-wide text-[var(--muted)] uppercase">
          Cari: {activeLinks.term}
        </p>
        <MarketplaceButtons links={activeLinks} />
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3 border-t border-[rgba(28,25,23,0.12)] pt-3">
        <WordDetail word={result.word} />
        <FeedbackButtons query={query} word={result.word} />
      </div>
    </article>
  )
}
