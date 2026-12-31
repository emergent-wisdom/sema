import { useClauseReview, usePatterns } from '@/hooks/useApi'

const fields: Record<string, string> = {
  mechanism: 'Mechanism',
  preconditions: 'Precondition',
  postconditions: 'Postcondition',
  invariants: 'Invariant',
  failure_modes: 'Failure mode',
  parameters: 'Parameter',
  data_schema: 'Data schema',
  signature: 'Signature',
}

function clauseName(path: string) {
  const [, field, index] = path.split('/')
  const name = fields[field] ?? field
  return index === undefined ? name : `${name} ${Number(index) + 1}`
}

export function DefinitionCoverage({ fullId, onRef }: {
  fullId: string
  onRef: (id: string) => void
}) {
  const { data: review, isLoading, isError } = useClauseReview(fullId)
  const { data: patterns } = usePatterns()
  if (isLoading) return <p className="text-xs text-zinc-400">Looking for a matching review…</p>
  if (isError || !review) {
    return (
      <p className="text-sm leading-6 text-zinc-400">
        No matching review available. Check the definition and its dependencies before acting.
      </p>
    )
  }

  const links = new Map(review.dependencies.map((edge) => [edge.ref, edge.handle]))
  return (
    <details className="rounded-lg border border-zinc-700/70 bg-zinc-950/40 px-4 py-3 text-sm [overflow-wrap:anywhere]">
      <summary className="cursor-pointer text-zinc-300">
        <span className="font-medium text-zinc-100">Optional formal checks</span>
        <span className="ml-2 text-xs text-amber-200">Coverage {review.definition_verification}</span>
        <span className="ml-2 text-xs">{review.clauses.length} clauses</span>
      </summary>
      <div className="mt-4 space-y-3 leading-6">
        <p className="text-zinc-200">{review.scope}</p>
        <p className="text-zinc-400">
          The card defines the word. You can use it without running the rule.
          This review describes what the rule checks on supplied inputs. No evidence has been evaluated here.
        </p>
        <code className="block rounded bg-zinc-950 p-3 text-xs leading-5 text-zinc-300">{review.predicate}</code>
        <ol className="divide-y divide-zinc-800">
          {review.clauses.map((clause) => (
            <li key={clause.path} className="py-3">
              <p className="mb-1 text-xs font-medium text-zinc-400">
                {clauseName(clause.path)} · {clause.status}
              </p>
              <p className="text-zinc-200">
                {typeof clause.value === 'string' ? clause.value : JSON.stringify(clause.value)}
              </p>
              <p className="mt-1 text-zinc-400">{clause.note}</p>
            </li>
          ))}
        </ol>
        {links.size > 0 && (
          <div className="border-t border-zinc-800 pt-3">
            <p className="text-zinc-300">Review dependencies separately</p>
            <div className="mt-2 flex flex-wrap gap-2">
              {[...links].map(([ref, handle]) => {
                const match = patterns?.find((p) => p.hash === ref)
                return match ? (
                  <button
                    key={ref}
                    type="button"
                    title={ref}
                    onClick={() => onRef(match.id)}
                    className="rounded-md bg-zinc-800 px-2 py-1 font-mono text-xs text-emerald-300 hover:bg-zinc-700"
                  >
                    {match.handle}
                  </button>
                ) : <span key={ref}>{handle} · unavailable</span>
              })}
            </div>
          </div>
        )}
      </div>
    </details>
  )
}
