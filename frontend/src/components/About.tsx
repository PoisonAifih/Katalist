export function About() {
  return (
    <footer className="torn-footer relative mt-16 bg-[var(--kraft)] px-4 pb-8 pt-10 text-[var(--paper-white)] sm:px-6">
      <div className="mx-auto flex max-w-3xl flex-col items-center gap-5 text-center">
        <nav aria-label="Footer">
          <a
            href="#about"
            className="font-mono text-[0.7rem] font-medium tracking-[0.22em] text-[#f0e6d8] uppercase transition hover:text-[var(--paper-white)] focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--paper-white)]"
          >
            Tentang
          </a>
        </nav>

        <div id="about" className="space-y-1 font-mono text-[0.68rem] leading-relaxed tracking-wide text-[#eadfce]">
          <p>Sumber definisi: KBBI, Badan Bahasa. Proyek non-komersial.</p>
          <p>Tidak berafiliasi dengan marketplace.</p>
        </div>

        <div className="relative mt-1 inline-flex items-center justify-center px-5 py-2">
          <svg
            className="absolute inset-0 h-full w-full"
            viewBox="0 0 160 48"
            preserveAspectRatio="none"
            aria-hidden="true"
          >
            <ellipse
              cx="80"
              cy="24"
              rx="74"
              ry="18"
              fill="none"
              stroke="#eadfce"
              strokeWidth="1.6"
              strokeDasharray="3 2"
              transform="rotate(-2 80 24)"
            />
          </svg>
          <span className="font-display relative text-lg font-bold tracking-tight text-[var(--paper-white)]">
            Cariin
          </span>
        </div>
      </div>
    </footer>
  )
}
