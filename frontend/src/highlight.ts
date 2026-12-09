export interface TextPart {
  text: string
  highlight: boolean
}

export function highlightTerms(text: string, terms: string[]): TextPart[] {
  const cleaned = terms
    .flatMap((t) => t.toLowerCase().split(/\s+/))
    .map((t) => t.replace(/[^\p{L}\p{N}-]/gu, ''))
    .filter((t) => t.length >= 3)

  const unique = [...new Set(cleaned)].sort((a, b) => b.length - a.length)
  if (unique.length === 0) return [{ text, highlight: false }]

  const parts: TextPart[] = []
  let i = 0
  const lower = text.toLowerCase()

  while (i < text.length) {
    let matchedLen = 0
    for (const term of unique) {
      const len = matchLen(lower.slice(i), term)
      if (len > matchedLen) matchedLen = len
    }
    if (matchedLen > 0) {
      parts.push({ text: text.slice(i, i + matchedLen), highlight: true })
      i += matchedLen
    } else {
      const start = i
      i += 1
      while (i < text.length) {
        let hit = false
        for (const term of unique) {
          if (matchLen(lower.slice(i), term) > 0) {
            hit = true
            break
          }
        }
        if (hit) break
        i += 1
      }
      parts.push({ text: text.slice(start, i), highlight: false })
    }
  }

  return parts
}

function matchLen(haystack: string, term: string): number {
  if (haystack.startsWith(term)) return term.length
  if (term.length < 4) return 0
  const prefix = term.slice(0, 4)
  if (!haystack.startsWith(prefix)) return 0
  let n = 4
  while (n < term.length && n < haystack.length && term[n] === haystack[n]) n += 1
  return n
}
