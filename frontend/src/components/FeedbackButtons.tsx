import { useState } from 'react'
import { sendFeedback } from '../api'

interface FeedbackButtonsProps {
  query: string
  word: string
}

export function FeedbackButtons({ query, word }: FeedbackButtonsProps) {
  const [voted, setVoted] = useState<'up' | 'down' | null>(null)
  const [pending, setPending] = useState(false)

  async function vote(helpful: boolean) {
    if (voted || pending) return
    setPending(true)
    try {
      await sendFeedback({ query, word, helpful })
      setVoted(helpful ? 'up' : 'down')
    } catch {
      // keep enabled so user can retry
    } finally {
      setPending(false)
    }
  }

  if (voted) {
    return (
      <p className="font-mono text-xs tracking-wide text-[var(--sage)]" role="status">
        Terima kasih
      </p>
    )
  }

  return (
    <div className="flex items-center gap-2" aria-label={`Umpan balik untuk ${word}`}>
      <button
        type="button"
        disabled={pending}
        onClick={() => vote(true)}
        aria-label="Hasil membantu"
        className="rounded-sm border border-[rgba(28,25,23,0.18)] bg-[var(--paper-white)] px-2.5 py-1 text-sm shadow-[1px_1px_0_rgba(28,25,23,0.08)] transition hover:-rotate-2 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--ink)] disabled:opacity-50"
      >
        👍
      </button>
      <button
        type="button"
        disabled={pending}
        onClick={() => vote(false)}
        aria-label="Hasil tidak membantu"
        className="rounded-sm border border-[rgba(28,25,23,0.18)] bg-[var(--paper-white)] px-2.5 py-1 text-sm shadow-[1px_1px_0_rgba(28,25,23,0.08)] transition hover:rotate-2 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--ink)] disabled:opacity-50"
      >
        👎
      </button>
    </div>
  )
}
