import { useMemo } from 'react'
import { useQuery } from '@tanstack/react-query'
import { queryKeys, useSearchPatterns, type SearchResult } from '@/hooks/useApi'
import { useDebouncedValue } from '@/hooks/useDebouncedValue'
import { explainReference, holdsReference, matchingExample, rankPatterns } from '@/lib/patternSearch'
import type { Pattern } from '@/types/taxonomy'

/** What the service says about an ID that no loaded card has. */
export function useMissingReference(ref: string | null): string | null {
  const settled = useDebouncedValue(ref, 200)
  const { data } = useQuery({
    queryKey: [...queryKeys.patterns, 'missing', settled],
    queryFn: ({ signal }) => explainReference(settled!, signal),
    enabled: !!settled && ref === settled,
    retry: false,
  })
  return (ref === settled && data) || null
}

/** Search in the same order as the agent's keyword tool. Short name filters
 * and exact references stay local, including when a server is unavailable. */
export function useWordMatches(patterns: Pattern[], text: string, layer?: string | null) {
  const query = text.trim()
  const pinned = useMemo(() => holdsReference(patterns, query), [patterns, query])
  // The service refuses a layer that has no words, and there is nothing to find in it.
  const search = !pinned && query.length >= 3 && patterns.length ? query : ''
  const debounced = useDebouncedValue(search, 200)
  const ready = search === debounced
  const { data, isFetching, isError } = useSearchPatterns(ready ? search : '', 100, layer, false)
  const waiting = !!search && (!ready || isFetching)

  const found = useMemo(() => {
    const reasons = new Map<string, SearchResult>()
    if (query.length < 2) return { matches: patterns, reasons }
    const matches: Pattern[] = []
    if (search && ready && data) {
      const current = new Map(patterns.map((p) => [p.handle, p]))
      for (const result of data) {
        const match = current.get(result.sema_ref)
        if (match && !reasons.has(match.id)) {
          matches.push(match)
          reasons.set(match.id, {
            ...result, search_hint: matchingExample(result.search_hint, result.matched_terms),
          })
        }
      }
    }
    // Keep fast substring filtering for names, domains and categories. A
    // question needs the whole phrase scored, not a match for any one token.
    if (!search || !ready || !data || !/\s/.test(query)) {
      for (const { pattern } of rankPatterns(patterns, query)) {
        if (!reasons.has(pattern.id)) matches.push(pattern)
      }
    }
    return { matches, reasons }
  }, [patterns, query, data, ready, search])
  const amidText = /\s/.test(query)
  const answer = useMissingReference(pinned && !amidText && !found.matches.length ? query : null)
  const explanation = pinned && amidText ? 'Search one card ID by itself.' : answer
  return { ...found, waiting, pinned, isError, explanation }
}
