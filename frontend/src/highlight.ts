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
  const tokenRe = /(\p{L}[\p{L}\p{N}-]*|[^\p{L}]+)/gu
  let m: RegExpExecArray | null
  while ((m = tokenRe.exec(text)) !== null) {
    const token = m[0]
    const isWord = /^\p{L}/u.test(token)
    parts.push({
      text: token,
      highlight: isWord && tokenMatches(token.toLowerCase(), unique),
    })
  }

  return mergeAdjacent(parts)
}

function tokenMatches(token: string, terms: string[]): boolean {
  for (const term of terms) {
    if (term.length < 4) {
      if (token === term) return true
      continue
    }
    const stem = term.slice(0, 4)
    if (
      token === term ||
      token.startsWith(term) ||
      token.includes(term) ||
      token.startsWith(stem) ||
      token.includes(stem)
    ) {
      return true
    }
  }
  return false
}

function mergeAdjacent(parts: TextPart[]): TextPart[] {
  if (parts.length === 0) return [{ text: '', highlight: false }]
  const out: TextPart[] = [{ ...parts[0] }]
  for (let i = 1; i < parts.length; i += 1) {
    const cur = parts[i]
    const prev = out[out.length - 1]
    if (prev.highlight === cur.highlight) {
      prev.text += cur.text
    } else {
      out.push({ ...cur })
    }
  }
  return out
}
