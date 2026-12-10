export function SparkleDoodle({ className = '' }: { className?: string }) {
  return (
    <svg
      className={className}
      width="28"
      height="28"
      viewBox="0 0 28 28"
      aria-hidden="true"
      fill="none"
    >
      <path
        d="M14 3v8M14 17v8M3 14h8M17 14h8M7 7l5 5M16 16l5 5M21 7l-5 5M12 16l-5 5"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinecap="round"
      />
    </svg>
  )
}

export function BangDoodle({ className = '' }: { className?: string }) {
  return (
    <svg
      className={className}
      width="22"
      height="26"
      viewBox="0 0 22 26"
      aria-hidden="true"
      fill="none"
    >
      <path d="M6 2v14M16 4v14" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" />
      <circle cx="6" cy="22" r="2.2" fill="currentColor" />
      <circle cx="16" cy="22" r="2.2" fill="currentColor" />
    </svg>
  )
}
