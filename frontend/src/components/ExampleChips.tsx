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
    <div className="flex flex-wrap justify-center gap-2" role="list" aria-label="Contoh pencarian">
      {EXAMPLES.map((ex) => (
        <button
          key={ex}
          type="button"
          role="listitem"
          disabled={disabled}
          onClick={() => onSelect(ex)}
          className="rounded-full border border-[var(--border)] bg-[var(--surface)] px-3 py-1.5 text-sm text-[var(--ink-soft)] transition hover:border-[var(--accent)] hover:text-[var(--accent)] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--accent)] disabled:opacity-50"
        >
          {ex}
        </button>
      ))}
    </div>
  )
}
