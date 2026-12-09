export function PaperMascot({ className = '' }: { className?: string }) {
  return (
    <svg
      className={className}
      viewBox="0 0 220 220"
      xmlns="http://www.w3.org/2000/svg"
      role="img"
      aria-label="Maskot Cariin: kaca pembesar kertas"
    >
      <defs>
        <filter id="paperGrain" x="0" y="0" width="100%" height="100%">
          <feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2" result="noise" />
          <feColorMatrix
            in="noise"
            type="matrix"
            values="0 0 0 0 0.35  0 0 0 0 0.28  0 0 0 0 0.2  0 0 0 0.12 0"
            result="tint"
          />
          <feBlend in="SourceGraphic" in2="tint" mode="multiply" />
        </filter>
      </defs>

      {/* backdrop scraps */}
      <path
        d="M18 48 L92 28 L108 96 L24 112 Z"
        fill="#d9b84a"
        filter="url(#paperGrain)"
        transform="rotate(-8 60 70)"
      />
      <path
        d="M128 150 L198 138 L210 198 L136 204 Z"
        fill="#7f9a78"
        filter="url(#paperGrain)"
        transform="rotate(6 170 170)"
      />

      {/* lens body */}
      <circle cx="98" cy="92" r="58" fill="#5a7a96" filter="url(#paperGrain)" />
      <circle cx="98" cy="92" r="42" fill="#fffcf7" />
      <circle cx="98" cy="92" r="42" fill="none" stroke="#1c1917" strokeWidth="3.5" />

      {/* eyes */}
      <circle cx="82" cy="86" r="11" fill="#fffcf7" stroke="#1c1917" strokeWidth="2.5" />
      <circle cx="114" cy="86" r="11" fill="#fffcf7" stroke="#1c1917" strokeWidth="2.5" />
      <circle cx="84" cy="88" r="5" fill="#1c1917" />
      <circle cx="116" cy="88" r="5" fill="#1c1917" />
      <circle cx="85.5" cy="86.5" r="1.4" fill="#fffcf7" />
      <circle cx="117.5" cy="86.5" r="1.4" fill="#fffcf7" />

      {/* smile */}
      <path
        d="M84 108 Q98 120 112 108"
        fill="none"
        stroke="#1c1917"
        strokeWidth="3"
        strokeLinecap="round"
      />

      {/* handle */}
      <rect
        x="138"
        y="138"
        width="22"
        height="62"
        rx="6"
        fill="#6b4f3a"
        filter="url(#paperGrain)"
        transform="rotate(38 149 169)"
      />
      <rect
        x="141"
        y="142"
        width="16"
        height="20"
        rx="3"
        fill="#c4a882"
        transform="rotate(38 149 152)"
      />

      {/* doodle sparks */}
      <g stroke="#1c1917" strokeWidth="2.2" strokeLinecap="round" fill="none">
        <path d="M168 42 l6 10" />
        <path d="M178 38 l2 12" />
        <path d="M186 44 l-4 10" />
        <path d="M42 150 l8 -2 M44 158 l10 2" />
      </g>
      <text
        x="176"
        y="68"
        fontFamily="IBM Plex Mono, monospace"
        fontSize="18"
        fontWeight="700"
        fill="#1c1917"
      >
        !!
      </text>
    </svg>
  )
}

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
