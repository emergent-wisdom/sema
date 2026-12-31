import { Search, Filter, X, Link } from 'lucide-react'
import { useMemo, useRef, useState } from 'react'
import { useGraph, usePatterns, useSearchPatterns } from '@/hooks/useApi'
import { useWordMatches } from '@/hooks/useWordMatches'
import { useAppStore, SEMANTIC_EDGE_TYPES, STRUCTURAL_EDGE_TYPES, ALL_FILTERABLE_EDGE_TYPES } from '@/stores/appStore'
import type { NodeType, Pattern } from '@/types/taxonomy'
import { LAYER_COLORS, NODE_TYPE_COLORS, EDGE_TYPE_COLORS } from '@/types/taxonomy'
import { cn } from '@/lib/utils'
import { DbSwitcher } from './DbSwitcher'
import { useDbs } from '@/hooks/useApi'

const LAYERS = ['Physics', 'Mind', 'Society', 'Infrastructure']
const MAX_SEARCH_SUGGESTIONS = 8

// LAYER + CATEGORY scaffolding in 0.2.0; legacy types are intentionally
// not exposed in the filter chips (they'd be empty on current DBs).
const NODE_TYPES: NodeType[] = ['PATTERN', 'TAXONOMY_PATH']

// Human-readable display names for node types. `TAXONOMY_PATH` is the
// internal node-type identifier; users see it as "Taxonomy" in the UI.
const NODE_TYPE_LABEL: Record<NodeType, string> = {
  PATTERN: 'Pattern',
  TAXONOMY_PATH: 'Taxonomy',
  CATEGORY: 'Category',
  LAYER: 'Layer',
  INVARIANT: 'Invariant',
  PARAMETER: 'Parameter',
  PRECONDITION: 'Precondition',
  POSTCONDITION: 'Postcondition',
}

export function TopBar() {
  const { data: graphData } = useGraph()
  const { data: patterns } = usePatterns()

  const { data: dbs } = useDbs()
  const showDbSwitcher = (dbs?.databases?.length ?? 0) >= 2

  const nodeCount = graphData?.nodes.length || 0
  const edgeCount = graphData?.edges.length || 0
  const patternCount = patterns?.length || 0

  return (
    <div className="absolute top-4 left-16 right-4 sm:left-1/2 sm:right-auto sm:-translate-x-1/2 bg-zinc-900/90 backdrop-blur-md px-4 py-2 rounded-lg border border-zinc-800 shadow-lg z-[51] sm:z-50 flex items-center gap-3">
      {/* DB Switcher — hidden when there's nothing to switch between.
          Hide the trailing divider along with it so the top bar doesn't
          start with a dangling vertical line. */}
      {showDbSwitcher && (
        <div className="hidden lg:flex items-center gap-3">
          <DbSwitcher />
          <div className="w-px h-4 bg-zinc-700" />
        </div>
      )}

      {/* Stats */}
      <div className="hidden xl:flex items-center gap-3 text-xs whitespace-nowrap">
        <span className="text-zinc-500">
          <strong className="text-zinc-300">{patternCount}</strong> patterns
        </span>
        <span className="text-zinc-700">|</span>
        <span className="text-zinc-500">
          <strong className="text-zinc-300">{nodeCount}</strong> nodes
        </span>
        <span className="text-zinc-500">
          <strong className="text-zinc-300">{edgeCount}</strong> edges
        </span>
      </div>

      <div className="hidden xl:block w-px h-4 bg-zinc-700" />

      {/* Search */}
      <SearchInput patterns={patterns ?? []} />

      <div className="hidden md:flex items-center gap-3">
        <div className="w-px h-4 bg-zinc-700" />
        <LayerFilter />
        <NodeTypeFilter />
        <EdgeTypeFilter />
      </div>
    </div>
  )
}

function SearchInput({ patterns }: { patterns: Pattern[] }) {
  const { searchQuery, setSearchQuery, selectNodeAndFly } = useAppStore()
  const [isFocused, setIsFocused] = useState(false)
  const inputRef = useRef<HTMLInputElement>(null)
  const normalizedQuery = searchQuery.trim()
  const { matches, reasons, waiting, pinned, explanation } = useWordMatches(patterns, normalizedQuery)
  const supplement = !pinned && !waiting && matches.length < MAX_SEARCH_SUGGESTIONS
  const { data: semanticResults, isFetching } = useSearchPatterns(
    supplement ? normalizedQuery : '', MAX_SEARCH_SUGGESTIONS,
  )
  const suggestions = useMemo(() => {
    const found = matches.slice(0, MAX_SEARCH_SUGGESTIONS)
    if (supplement && semanticResults) {
      for (const result of semanticResults) {
        const match = patterns.find((p) => p.handle === result.sema_ref)
        if (match && !found.includes(match)) found.push(match)
        if (found.length === MAX_SEARCH_SUGGESTIONS) break
      }
    }
    return found
  }, [matches, patterns, supplement, semanticResults])
  const isWaitingForSemanticResults = waiting || (supplement && isFetching)

  const handleSelect = (id: string) => {
    selectNodeAndFly(id)
    setSearchQuery('')
    inputRef.current?.blur()
  }

  return (
    <div className="relative min-w-0 flex-1 sm:flex-none">
      <div className="flex items-center gap-2">
        <Search className="w-3.5 h-3.5 text-zinc-500" />
        <input
          ref={inputRef}
          type="text"
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          onFocus={() => setIsFocused(true)}
          onBlur={() => setTimeout(() => setIsFocused(false), 200)}
          placeholder="Word, situation or ID…"
          aria-label="Search the graph"
          className="min-w-0 w-full sm:w-40 bg-transparent text-sm text-zinc-300 placeholder:text-zinc-500 outline-none"
        />
        {searchQuery && (
          <button
            type="button"
            onClick={() => setSearchQuery('')}
            className="text-zinc-500 hover:text-zinc-300"
          >
            <X className="w-3 h-3" />
          </button>
        )}
      </div>

      {/* Suggestions Dropdown */}
      {isFocused && normalizedQuery.length >= 2 && (
        <div className="absolute top-full -right-4 sm:left-0 mt-2 w-[min(18rem,calc(100vw-2rem))] bg-zinc-900 border border-zinc-700 rounded-lg shadow-xl max-h-[70vh] overflow-y-auto">
          {suggestions.length === 0 && isWaitingForSemanticResults ? (
            <div className="px-3 py-2 text-xs text-zinc-500">Finding related patterns...</div>
          ) : suggestions.length === 0 ? (
            <div className="px-3 py-2 text-xs text-zinc-400 [overflow-wrap:anywhere]">
              {pinned ? explanation ?? 'No matching ID. Ask for the exact card.' : 'No results'}
            </div>
          ) : (
            <>
              {suggestions.map((pattern) => {
                const example = reasons.get(pattern.id)?.search_hint
                return (
                  <button
                    key={pattern.handle}
                    type="button"
                    onClick={() => handleSelect(pattern.id)}
                    className="w-full text-left px-3 py-2 hover:bg-zinc-800 transition-colors"
                  >
                    <div className="text-sm text-zinc-200">{pattern.handle}</div>
                    <div className="text-xs text-zinc-400 line-clamp-1">{pattern.gloss}</div>
                    {example && (
                      <div className="mt-1 text-xs text-emerald-300/80 line-clamp-2">
                        Example · {example}
                      </div>
                    )}
                  </button>
                )
              })}
              {isWaitingForSemanticResults && (
                <div className="border-t border-zinc-800 px-3 py-1.5 text-[10px] text-zinc-600">
                  Finding related patterns...
                </div>
              )}
            </>
          )}
        </div>
      )}
    </div>
  )
}

function LayerFilter() {
  const { filterByLayer, setFilterByLayer } = useAppStore()
  const [isOpen, setIsOpen] = useState(false)

  return (
    <div className="relative">
      <button
        type="button"
        onClick={() => setIsOpen(!isOpen)}
        className={cn(
          'flex items-center gap-1.5 px-2 py-1 rounded text-xs transition-colors',
          filterByLayer
            ? 'bg-zinc-800 text-zinc-200'
            : 'text-zinc-500 hover:text-zinc-300 hover:bg-zinc-800',
        )}
      >
        <Filter className="w-3 h-3" />
        {filterByLayer || 'Layer'}
        {filterByLayer && (
          <button
            type="button"
            onClick={(e) => {
              e.stopPropagation()
              setFilterByLayer(null)
            }}
            className="ml-1 hover:text-zinc-100"
          >
            <X className="w-3 h-3" />
          </button>
        )}
      </button>

      {isOpen && (
        <>
          <div
            className="fixed inset-0 z-40"
            onClick={() => setIsOpen(false)}
          />
          <div className="absolute top-full left-0 mt-1 bg-zinc-900 border border-zinc-700 rounded-lg shadow-xl z-50 py-1 min-w-[140px]">
            {LAYERS.map((layer) => (
              <button
                key={layer}
                type="button"
                onClick={() => {
                  setFilterByLayer(layer === filterByLayer ? null : layer)
                  setIsOpen(false)
                }}
                className={cn(
                  'w-full px-3 py-1.5 text-left text-xs flex items-center gap-2 transition-colors',
                  layer === filterByLayer
                    ? 'bg-zinc-800 text-zinc-200'
                    : 'text-zinc-400 hover:bg-zinc-800 hover:text-zinc-200',
                )}
              >
                <span
                  className="w-2 h-2 rounded-full"
                  style={{ backgroundColor: LAYER_COLORS[layer] }}
                />
                {layer}
              </button>
            ))}
          </div>
        </>
      )}
    </div>
  )
}

function NodeTypeFilter() {
  const { showNodeTypes, toggleNodeType } = useAppStore()
  const [isOpen, setIsOpen] = useState(false)

  const activeCount = showNodeTypes.size

  return (
    <div className="relative">
      <button
        type="button"
        onClick={() => setIsOpen(!isOpen)}
        className={cn(
          'flex items-center gap-1.5 px-2 py-1 rounded text-xs transition-colors',
          activeCount < NODE_TYPES.length
            ? 'bg-zinc-800 text-zinc-200'
            : 'text-zinc-500 hover:text-zinc-300 hover:bg-zinc-800',
        )}
      >
        Types
        {activeCount < NODE_TYPES.length && (
          <span className="bg-zinc-700 text-zinc-300 text-[10px] px-1 rounded">
            {activeCount}
          </span>
        )}
      </button>

      {isOpen && (
        <>
          <div
            className="fixed inset-0 z-40"
            onClick={() => setIsOpen(false)}
          />
          <div className="absolute top-full right-0 mt-1 bg-zinc-900 border border-zinc-700 rounded-lg shadow-xl z-50 py-1 min-w-[140px]">
            {NODE_TYPES.map((type) => {
              const isActive = showNodeTypes.has(type)
              return (
                <button
                  key={type}
                  type="button"
                  onClick={() => toggleNodeType(type)}
                  className="w-full px-3 py-1.5 text-left text-xs flex items-center gap-2 hover:bg-zinc-800 transition-colors"
                >
                  <span
                    className="w-2.5 h-2.5 rounded-full"
                    style={{
                      backgroundColor: isActive
                        ? NODE_TYPE_COLORS[type]
                        : 'transparent',
                      border: isActive
                        ? 'none'
                        : `1px solid ${NODE_TYPE_COLORS[type]}`,
                    }}
                  />
                  <span
                    className={cn(
                      isActive ? 'text-zinc-200' : 'text-zinc-500 line-through',
                    )}
                  >
                    {NODE_TYPE_LABEL[type] ?? type}
                  </span>
                </button>
              )
            })}
          </div>
        </>
      )}
    </div>
  )
}

function EdgeTypeFilter() {
  const { showEdgeTypes, toggleEdgeType } = useAppStore()
  const [isOpen, setIsOpen] = useState(false)

  const activeCount = showEdgeTypes.size
  const totalCount = ALL_FILTERABLE_EDGE_TYPES.length

  const formatEdgeType = (type: string) => {
    return type.toLowerCase().replace(/_/g, ' ')
  }

  return (
    <div className="relative">
      <button
        type="button"
        onClick={() => setIsOpen(!isOpen)}
        className={cn(
          'flex items-center gap-1.5 px-2 py-1 rounded text-xs transition-colors',
          activeCount < totalCount
            ? 'bg-zinc-800 text-zinc-200'
            : 'text-zinc-500 hover:text-zinc-300 hover:bg-zinc-800',
        )}
      >
        <Link className="w-3 h-3" />
        Edges
        {activeCount < totalCount && (
          <span className="bg-zinc-700 text-zinc-300 text-[10px] px-1 rounded">
            {activeCount}
          </span>
        )}
      </button>

      {isOpen && (
        <>
          <div
            className="fixed inset-0 z-40"
            onClick={() => setIsOpen(false)}
          />
          <div className="absolute top-full right-0 mt-1 bg-zinc-900 border border-zinc-700 rounded-lg shadow-xl z-50 py-1 min-w-[180px] max-h-[300px] overflow-y-auto">
            {/* Semantic edge types */}
            <div className="px-3 py-1 text-[10px] text-zinc-500 uppercase tracking-wider">
              Semantic
            </div>
            {SEMANTIC_EDGE_TYPES.map((type) => {
              const isActive = showEdgeTypes.has(type)
              return (
                <button
                  key={type}
                  type="button"
                  onClick={() => toggleEdgeType(type)}
                  className="w-full px-3 py-1.5 text-left text-xs flex items-center gap-2 hover:bg-zinc-800 transition-colors"
                >
                  <span
                    className="w-2.5 h-2.5 rounded-full"
                    style={{
                      backgroundColor: isActive
                        ? EDGE_TYPE_COLORS[type]
                        : 'transparent',
                      border: isActive
                        ? 'none'
                        : `1px solid ${EDGE_TYPE_COLORS[type]}`,
                    }}
                  />
                  <span
                    className={cn(
                      'capitalize',
                      isActive ? 'text-zinc-200' : 'text-zinc-500 line-through',
                    )}
                  >
                    {formatEdgeType(type)}
                  </span>
                </button>
              )
            })}

            {/* Structural edge types */}
            <div className="px-3 py-1 mt-1 text-[10px] text-zinc-500 uppercase tracking-wider border-t border-zinc-800">
              Structural
            </div>
            {STRUCTURAL_EDGE_TYPES.map((type) => {
              const isActive = showEdgeTypes.has(type)
              return (
                <button
                  key={type}
                  type="button"
                  onClick={() => toggleEdgeType(type)}
                  className="w-full px-3 py-1.5 text-left text-xs flex items-center gap-2 hover:bg-zinc-800 transition-colors"
                >
                  <span
                    className="w-2.5 h-2.5 rounded-full"
                    style={{
                      backgroundColor: isActive
                        ? EDGE_TYPE_COLORS[type]
                        : 'transparent',
                      border: isActive
                        ? 'none'
                        : `1px solid ${EDGE_TYPE_COLORS[type]}`,
                    }}
                  />
                  <span
                    className={cn(
                      'capitalize',
                      isActive ? 'text-zinc-200' : 'text-zinc-500 line-through',
                    )}
                  >
                    {formatEdgeType(type)}
                  </span>
                </button>
              )
            })}
          </div>
        </>
      )}
    </div>
  )
}
