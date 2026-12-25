import { useEffect, useState } from 'react'
import { Link, useLocation, useSearchParams } from 'react-router-dom'
import { ArrowLeft } from 'lucide-react'
import { GraphCanvas } from '@/components/GraphCanvas'
import { GraphBoundary, NoGraph, supportsWebGL } from '@/components/GraphFallback'
import { DetailsPanel } from '@/components/DetailsPanel'
import { LiveFeed } from '@/components/LiveFeed'
import { TopBar } from '@/components/TopBar'
import { useAppStore } from '@/stores/appStore'
import { useGraph, usePatterns } from '@/hooks/useApi'
import { useMissingReference } from '@/hooks/useWordMatches'
import { matchesReference } from '@/lib/patternSearch'

export function GraphPage() {
  const [searchParams] = useSearchParams()
  // A pasted ID can leave its digest in the URL fragment. Never drop it.
  const { hash } = useLocation()
  const requested = searchParams.get('node')
  const ref = requested ? requested + hash : ''
  const { selectNodeAndFly, selectNode } = useAppStore()
  const { data: graphData } = useGraph()
  const { data: patterns } = usePatterns()
  const ready = !!graphData && !!patterns
  const nodeId = ref.includes('#')
    ? patterns?.find((p) => p.id === ref.replace(/^sema:/i, '').split('#')[0] && matchesReference(p, ref))?.id
    : graphData?.nodes.find((n) => n.id === ref)?.id
  const missing = !!ref && ready && !nodeId
  const explanation = useMissingReference(missing ? ref : null)
  const [webgl] = useState(supportsWebGL)

  useEffect(() => {
    if (!ready || !ref) return
    selectNode(nodeId ?? null)
    if (!nodeId) return
    // Let the layout settle, but respect a selection made in the meantime.
    const timer = setTimeout(() => {
      if (useAppStore.getState().selectedNodeId === nodeId) selectNodeAndFly(nodeId)
    }, 1500)
    return () => clearTimeout(timer)
  }, [ref, nodeId, ready, selectNodeAndFly, selectNode])

  return (
    <div className="h-screen w-screen overflow-hidden bg-zinc-950">
      {webgl ? (
        <GraphBoundary fallback={<NoGraph />}>
          <GraphCanvas />
        </GraphBoundary>
      ) : (
        <NoGraph />
      )}
      <TopBar />
      <DetailsPanel />
      {missing && (
        <p role="alert" className="absolute inset-x-4 top-20 z-50 mx-auto max-w-md rounded-lg border border-amber-900/70 bg-zinc-900 p-3 text-center text-sm text-amber-200 [overflow-wrap:anywhere]">
          {explanation ?? 'No matching node. Ask for the exact card.'}{' '}
          <Link className="underline underline-offset-4" to="/graph" replace>Dismiss</Link>
        </p>
      )}
      <LiveFeed />

      <Link
        to="/"
        aria-label="Back to the vocabulary"
        className="absolute top-4 left-4 z-50 flex items-center gap-2 px-2 py-1.5 sm:px-3 sm:py-2 bg-zinc-900/90 backdrop-blur-md border border-zinc-800 rounded-lg text-xs sm:text-sm text-zinc-300 hover:text-zinc-100 hover:bg-zinc-800 transition-colors"
      >
        <ArrowLeft className="w-4 h-4" />
        <span className="hidden sm:inline">Vocabulary</span>
      </Link>
    </div>
  )
}

export default GraphPage;
