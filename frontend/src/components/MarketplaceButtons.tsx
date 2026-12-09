import type { MarketplaceLinks } from '../types'

const MARKETS: { key: keyof Omit<MarketplaceLinks, 'term'>; label: string }[] = [
  { key: 'tokopedia', label: 'Tokopedia' },
  { key: 'shopee', label: 'Shopee' },
  { key: 'blibli', label: 'Blibli' },
  { key: 'lazada', label: 'Lazada' },
]

interface MarketplaceButtonsProps {
  links: MarketplaceLinks
}

export function MarketplaceButtons({ links }: MarketplaceButtonsProps) {
  return (
    <div className="flex flex-wrap gap-2" aria-label={`Cari "${links.term}" di marketplace`}>
      {MARKETS.map(({ key, label }) => (
        <a
          key={key}
          href={links[key]}
          target="_blank"
          rel="noopener noreferrer"
          className="rounded-lg border border-[var(--border)] bg-[var(--surface-2)] px-3 py-1.5 text-sm font-medium text-[var(--ink-soft)] transition hover:border-[var(--accent)] hover:text-[var(--accent)] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--accent)]"
        >
          {label}
        </a>
      ))}
    </div>
  )
}
