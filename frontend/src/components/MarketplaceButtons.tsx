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
        <a key={key} href={links[key]} target="_blank" rel="noopener noreferrer" className="kraft-btn">
          {label}
        </a>
      ))}
    </div>
  )
}
