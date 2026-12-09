const EXAMPLES = [
  'keran bocor',
  'wastafel mampet',
  'pagar kayu kusam',
  'baut kendor',
  'dinding berjamur',
  'kamar gelap',
]

interface ExampleChipsProps {
  onSelect: (query: string) => void
  disabled?: boolean
}

export function ExampleChips({ onSelect, disabled }: ExampleChipsProps) {
  return (
    <ul className="flex flex-wrap justify-center gap-2" aria-label="Contoh pencarian">
      {EXAMPLES.map((ex, i) => (
        <li key={ex}>
          <button
            type="button"
            disabled={disabled}
            onClick={() => onSelect(ex)}
            className="paper-tag focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--ink)] disabled:opacity-50"
            style={{
              background:
                i % 3 === 0
                  ? 'var(--mustard-soft)'
                  : i % 3 === 1
                    ? 'var(--sage-soft)'
                    : 'var(--denim-soft)',
              transform: `rotate(${i % 2 === 0 ? -1.2 : 1}deg)`,
            }}
          >
            {ex}
          </button>
        </li>
      ))}
    </ul>
  )
}
