export function LowConfidenceBanner() {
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
      <p className="font-medium">Hasil kurang yakin, coba jelaskan lebih detail</p>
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
