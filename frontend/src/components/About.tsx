export function About() {
  return (
    <section
      id="about"
      className="border-t border-[var(--border)] pt-10 text-sm leading-relaxed text-[var(--muted)]"
      aria-labelledby="about-heading"
    >
      <h2 id="about-heading" className="mb-3 font-display text-lg font-semibold text-[var(--ink)]">
        Tentang Cariin
      </h2>
      <p className="mb-2">
        Definisi kamus bersumber dari KBBI © Badan Pengembangan dan Pembinaan Bahasa,
        Kemendikdasmen.
      </p>
      <p className="mb-2">
        Cariin adalah proyek NLP non-komersial untuk mata kuliah. Tidak berafiliasi dengan
        marketplace mana pun.
      </p>
      <p>
        Tombol Tokopedia, Shopee, Blibli, dan Lazada adalah tautan pencarian biasa — bukan iklan
        atau endorsemen.
      </p>
    </section>
  )
}
