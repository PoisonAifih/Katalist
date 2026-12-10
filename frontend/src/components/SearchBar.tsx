interface SearchBarProps {
  value: string
  onChange: (value: string) => void
  onSubmit: () => void
  loading?: boolean
}

export function SearchBar({ value, onChange, onSubmit, loading }: SearchBarProps) {
  return (
    <form
      className="relative w-full"
      onSubmit={(e) => {
        e.preventDefault()
        onSubmit()
      }}
    >
      <span className="tape tape-left" aria-hidden="true" />
      <label htmlFor="katalist-query" className="sr-only">
        Ceritakan masalahmu
      </label>
      <div className="torn paper-card flex items-center gap-2 px-3 py-2.5 sm:px-4 sm:py-3">
        <input
          id="katalist-query"
          type="search"
          name="query"
          value={value}
          onChange={(e) => onChange(e.target.value)}
          placeholder="Misal: keran bocor, pagar kayu kusam…"
          autoComplete="off"
          className="min-w-0 flex-1 bg-transparent px-2 py-2.5 text-base text-[var(--ink)] outline-none placeholder:text-[var(--muted)] sm:text-lg"
        />
        <button
          type="submit"
          disabled={loading || !value.trim()}
          aria-label={loading ? 'Mencari' : 'Cari'}
          className="flex size-11 shrink-0 items-center justify-center rounded-full bg-[var(--ink)] text-[var(--paper-white)] transition hover:bg-[#2a2420] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--ink)] disabled:cursor-not-allowed disabled:opacity-45 sm:size-12"
        >
          {loading ? (
            <span className="text-xs font-bold">…</span>
          ) : (
            <svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true" fill="none">
              <path
                d="M4 9h10M10 4l5 5-5 5"
                stroke="currentColor"
                strokeWidth="2.2"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>
          )}
        </button>
      </div>
    </form>
  )
}
