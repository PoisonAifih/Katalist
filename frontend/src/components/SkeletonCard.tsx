export function SkeletonCard() {
  return (
    <div
      className="torn-soft animate-pulse-paper relative px-5 py-5"
      style={{ background: 'var(--paper-white)', boxShadow: 'var(--shadow-paper)' }}
      aria-hidden="true"
    >
      <span className="tape" />
      <div className="mb-4 h-8 w-28" style={{ background: 'var(--kraft-soft)', opacity: 0.45 }} />
      <div className="mb-2 h-4 w-full" style={{ background: 'var(--sage-soft)', opacity: 0.7 }} />
      <div className="mb-2 h-4 w-5/6" style={{ background: 'var(--sage-soft)', opacity: 0.55 }} />
      <div className="mb-4 h-4 w-2/3" style={{ background: 'var(--mustard-soft)', opacity: 0.7 }} />
      <div className="flex gap-2">
        <div className="h-8 w-24" style={{ background: 'var(--kraft-soft)', opacity: 0.5 }} />
        <div className="h-8 w-20" style={{ background: 'var(--kraft-soft)', opacity: 0.4 }} />
        <div className="h-8 w-16" style={{ background: 'var(--kraft-soft)', opacity: 0.35 }} />
      </div>
    </div>
  )
}
