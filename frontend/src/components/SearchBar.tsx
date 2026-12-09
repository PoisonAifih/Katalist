interface SearchBarProps {
  value: string
  onChange: (value: string) => void
  onSubmit: () => void
  loading?: boolean
}

export function SearchBar({ value, onChange, onSubmit, loading }: SearchBarProps) {
  return (
    <form
      className="w-full"
      onSubmit={(e) => {
        e.preventDefault()
        onSubmit()
      }}
    >
      <label htmlFor="cariin-query" className="sr-only">
        Ceritakan masalahmu
      </label>
      <div className="flex gap-2 rounded-2xl border border-[var(--border)] bg-[var(--surface)] p-2 shadow-sm focus-within:ring-2 focus-within:ring-[var(--accent)]">
        <input
          id="cariin-query"
          type="search"
          name="query"
          value={value}
          onChange={(e) => onChange(e.target.value)}
          placeholder="Misal: keran bocor, pagar kayu kusam…"
          autoComplete="off"
          className="min-w-0 flex-1 bg-transparent px-3 py-3 text-base text-[var(--ink)] outline-none placeholder:text-[var(--muted)] sm:text-lg"
        />
        <button
          type="submit"
          disabled={loading || !value.trim()}
          className="shrink-0 rounded-xl bg-[var(--accent)] px-5 py-3 text-sm font-semibold text-white transition hover:bg-[var(--accent-hover)] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--accent)] disabled:cursor-not-allowed disabled:opacity-50"
        >
          {loading ? 'Mencari…' : 'Cariin'}
        </button>
      </div>
    </form>
  )
}
