export function SkeletonCard() {
  return (
    <div
      className="animate-pulse rounded-2xl border border-[var(--border)] bg-[var(--surface)] p-5"
      aria-hidden="true"
    >
      <div className="mb-4 h-8 w-28 rounded bg-[var(--surface-2)]" />
      <div className="mb-2 h-4 w-full rounded bg-[var(--surface-2)]" />
      <div className="mb-2 h-4 w-5/6 rounded bg-[var(--surface-2)]" />
      <div className="mb-4 h-4 w-2/3 rounded bg-[var(--surface-2)]" />
      <div className="flex gap-2">
        <div className="h-8 w-24 rounded-lg bg-[var(--surface-2)]" />
        <div className="h-8 w-20 rounded-lg bg-[var(--surface-2)]" />
        <div className="h-8 w-16 rounded-lg bg-[var(--surface-2)]" />
      </div>
    </div>
  )
}
