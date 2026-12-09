import { useState } from 'react'
import { getWord } from '../api'
import type { WordDetailResponse } from '../types'

interface WordDetailProps {
  word: string
}

export function WordDetail({ word }: WordDetailProps) {
  const [open, setOpen] = useState(false)
  const [data, setData] = useState<WordDetailResponse | null>(null)
  const [error, setError] = useState(false)
  const [loading, setLoading] = useState(false)

  async function toggle() {
    const next = !open
    setOpen(next)
    if (!next || data || loading) return
    setLoading(true)
    setError(false)
    try {
      setData(await getWord(word))
    } catch {
      setError(true)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <button
        type="button"
        onClick={() => void toggle()}
        aria-expanded={open}
        className="text-sm font-medium text-[var(--denim)] underline-offset-2 hover:underline focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--ink)]"
      >
        {open ? 'sembunyikan detail' : 'lihat detail'}
      </button>
      {open && (
        <div
          className="mt-3 space-y-3 border-t border-[rgba(28,25,23,0.12)] pt-3"
          role="region"
          aria-label={`Detail ${word}`}
        >
          {loading && <p className="text-sm text-[var(--muted)]">Memuat…</p>}
          {error && <p className="text-sm text-[var(--terracotta)]">Gagal memuat detail.</p>}
          {data && data.senses.length === 0 && (
            <p className="text-sm text-[var(--muted)]">Tidak ada sense tersimpan.</p>
          )}
          {data?.senses.map((sense) => (
            <div key={sense.id} className="text-sm">
              <div className="mb-1 flex flex-wrap items-center gap-2">
                <span className="font-mono text-xs text-[var(--muted)]">{sense.id}</span>
                {sense.pos && (
                  <span className="paper-tag !px-1.5 !py-0.5 !text-xs" style={{ background: 'var(--paper-white)' }}>
                    {sense.pos}
                  </span>
                )}
              </div>
              <p className="text-[var(--ink-soft)]">{sense.definition}</p>
              {sense.examples.length > 0 && (
                <p className="mt-1 text-xs text-[var(--muted)]">
                  Contoh: {sense.examples.join(', ')}
                </p>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
