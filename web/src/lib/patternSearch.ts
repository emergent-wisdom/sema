import type { Pattern } from '@/types/taxonomy'

const STOP_WORDS = new Set([
  'a',
  'an',
  'and',
  'between',
  'by',
  'for',
  'from',
  'in',
  'of',
  'on',
  'or',
  'the',
  'to',
  'with',
])

export interface RankedPattern {
  pattern: Pattern
  score: number
}

// A card can rank highly through its definition while its nearest example
// shares only one weak stem. Leave the gloss in view in that case.
export function matchingExample(hint?: string, terms: string[] = []): string | undefined {
  if (!hint || !terms.length) return undefined
  const words = new Set(hint.toLowerCase().match(/[\p{L}\p{N}]+/gu))
  const distinct = [...new Set(terms.map((t) => t.toLowerCase()))]
  return distinct.filter((t) => words.has(t)).length >= Math.min(2, distinct.length) ? hint : undefined
}

// A pasted reference is a lookup. Never fall back to a similar name after
// a mismatch, even if a different full ID has the same four-digit prefix.
export function matchesReference(pattern: Pattern, ref: string): boolean {
  if (/^#[0-9a-f]{4}$/i.test(ref.trim())) return pattern.stub === ref.trim().slice(1).toLowerCase()
  const [name, digest, ...extra] = ref.trim().replace(/^sema:/i, '').split('#')
  if (!digest || extra.length || name !== pattern.id) return false
  const hex = digest.replace(/^mh:SHA-256:/i, '').toLowerCase()
  if (/^[0-9a-f]{4}$/.test(hex)) return pattern.stub === hex
  return /^[0-9a-f]{64}$/.test(hex) && pattern.hash === `sema:${pattern.id}#mh:SHA-256:${hex}`
}

// Tell a card ID from C#, issue#42 or a web address by the agents' rule. An ID
// says sema: or mh:, or puts four or more characters after a card's name.
export function holdsReference(patterns: Pattern[], query: string): boolean {
  if (/^#[0-9a-f]{4}$/i.test(query)) return true
  return query.split(/[^A-Za-z0-9_#:-]/).some((run) => {
    const [name, digest] = run.split('#')
    if (digest === undefined) return false
    if (/^sema:/i.test(name) || /^mh:/i.test(digest)) return true
    // A complete ID can also name a card that isn't here.
    const complete = run === query && /^[A-Z][A-Za-z0-9]{1,49}#[0-9A-Fa-f]{4,64}$/.test(run)
    return digest.length >= 4 && (complete || patterns.some((p) => p.id === name))
  })
}

// The loaded list holds current cards only. The service also knows the IDs of
// earlier versions. Its answer then names the version that is here.
export async function explainReference(ref: string, signal?: AbortSignal): Promise<string | null> {
  const res = await fetch(`/api/patterns/${encodeURIComponent(ref)}`, { signal })
  return res.status === 409 ? ((await res.json()).detail ?? null) : null
}

function searchableHandle(pattern: Pattern): string {
  return `${pattern.id} ${pattern.handle.split('#')[0]}`
    .replace(/([a-z0-9])([A-Z])/g, '$1 $2')
    .toLowerCase()
}

export function rankPatterns(patterns: Pattern[], rawQuery: string): RankedPattern[] {
  const query = rawQuery.trim().toLowerCase().replace(/\s+/g, ' ')
  if (query.length < 2) return []
  if (holdsReference(patterns, rawQuery.trim())) {
    return patterns.filter((p) => matchesReference(p, rawQuery)).map((pattern) => ({ pattern, score: 1 }))
  }

  const rawTerms = query.split(' ').filter((term) => term.length >= 2)
  const meaningfulTerms = rawTerms.filter((term) => !STOP_WORDS.has(term))
  const terms = meaningfulTerms.length > 0 ? meaningfulTerms : rawTerms

  return patterns
    .map((pattern) => {
      const handle = searchableHandle(pattern)
      const compactQuery = query.replace(/\s+/g, '')
      const compactHandles = [pattern.id, pattern.handle.split('#')[0]].map((value) =>
        value.toLowerCase().replace(/\s+/g, ''),
      )
      const signature = (pattern.signature ?? []).join(' ').toLowerCase()
      const gloss = (pattern.gloss ?? '').toLowerCase()
      const category = (pattern.category ?? '').toLowerCase()
      const mechanism = (pattern.mechanism ?? '').toLowerCase()
      const layer = (pattern.layer ?? '').toLowerCase()

      let score = 0
      let matchedTerms = 0

      for (const term of terms) {
        const compactTerm = term.replace(/\s+/g, '')
        const termScore = Math.max(
          handle.includes(term) || compactHandles.some((value) => value.includes(compactTerm))
            ? 120
            : 0,
          signature.includes(term) ? 80 : 0,
          gloss.includes(term) ? 70 : 0,
          category.includes(term) ? 50 : 0,
          mechanism.includes(term) ? 40 : 0,
          layer.includes(term) ? 30 : 0,
        )
        if (termScore > 0) {
          score += termScore
          matchedTerms += 1
        }
      }

      if (matchedTerms === 0) return null

      const exactHandle = compactHandles.some((value) => value === compactQuery)
      const handlePrefix = compactHandles.some((value) => value.startsWith(compactQuery))
      const phraseMatch = [handle, signature, gloss, mechanism].some((field) =>
        field.includes(query),
      )
      const coverage = matchedTerms / Math.max(terms.length, 1)

      score += coverage * 200
      if (phraseMatch) score += 250
      if (handlePrefix) score += 500
      if (exactHandle) score += 500

      return { pattern, score }
    })
    .filter((result): result is RankedPattern => result !== null)
    .sort(
      (a, b) =>
        b.score - a.score || a.pattern.handle.localeCompare(b.pattern.handle),
    )
}
