import { MarketplaceButtons } from './MarketplaceButtons'

// Words that describe the problem, not the thing to search for.
const GENERIC = new Set([
  'rusak', 'mati', 'error', 'eror', 'bermasalah', 'masalah', 'jelek', 'tidak', 'bisa', 'nggak',
  'mau', 'ingin', 'lagi', 'sudah', 'udah', 'nih', 'dong', 'kok', 'yang', 'saya', 'aku', 'ku',
  'gimana', 'bagaimana', 'cara', 'perbaiki', 'benerin', 'tolong',
])

function directTerm(normalized: string, query: string): string {
  const words = normalized.split(/\s+/).filter((w) => w && !GENERIC.has(w))
  return words.join(' ') || query.trim()
}

function directLinks(term: string) {
  const q = encodeURIComponent(term)
  return {
    term,
    tokopedia: `https://www.tokopedia.com/search?st=product&q=${q}`,
    shopee: `https://shopee.co.id/search?keyword=${q}`,
    blibli: `https://www.blibli.com/cari/${q}`,
    lazada: `https://www.lazada.co.id/catalog/?q=${q}`,
  }
}

interface LowConfidenceBannerProps {
  query: string
  normalized: string
}

export function LowConfidenceBanner({ query, normalized }: LowConfidenceBannerProps) {
  const term = directTerm(normalized, query)
  return (
    <div
      role="status"
      className="relative mx-auto max-w-md px-4 py-3 text-sm text-[var(--ink)]"
      style={{
        background: 'var(--mustard-soft)',
        boxShadow: 'var(--shadow-paper)',
        transform: 'rotate(-1.2deg)',
      }}
    >
      <span className="tape" aria-hidden="true" />
      <p className="font-medium">Kami belum yakin barang apa yang kamu butuhkan.</p>
      <p className="mt-1 text-[var(--ink-soft)]">Coba jelaskan lebih detail, atau cari langsung:</p>
      <p className="mt-3 mb-2 font-mono text-[0.65rem] tracking-wide text-[var(--muted)] uppercase">
        cari: {term}
      </p>
      <MarketplaceButtons links={directLinks(term)} />
      <svg
        className="absolute -right-1 -bottom-1 text-[var(--ink)] opacity-40"
        width="18"
        height="18"
        viewBox="0 0 18 18"
        aria-hidden="true"
      >
        <path d="M3 14l5-11M11 14l4-9" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" />
      </svg>
    </div>
  )
}
