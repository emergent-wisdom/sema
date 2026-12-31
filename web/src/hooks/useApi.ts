import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import type { GraphData, Pattern, PatternWithRelated } from '@/types/taxonomy';

async function fetchJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, init);
  if (!res.ok) {
    throw new Error(`Failed to fetch ${url}: ${res.statusText}`);
  }
  return res.json();
}

async function postJson<T>(url: string, body: unknown): Promise<T> {
  const res = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || res.statusText);
  }
  return res.json();
}

export interface DbInfo {
  name: string;
  path: string;
  active: boolean;
  bundled: boolean;
  exists: boolean;
  /** "bundled", "installed-library", or a project database. */
  kind?: string;
  read_only?: boolean;
  pattern_count?: number | null;
  /** Installed libraries: the verified release this copy came from. */
  version?: string;
  manifest_url?: string;
  requested_manifest_url?: string;
  update_url?: string;
  semantic_root?: string;
}

export interface DbList {
  current: string;
  databases: DbInfo[];
}

export function useDbs() {
  return useQuery({
    queryKey: ['dbs'],
    queryFn: async () => {
      const res = await fetch('/api/dbs');
      if (res.status === 404) return null;  // Production deploy — DB management disabled
      if (!res.ok) throw new Error(`Failed to fetch /api/dbs: ${res.statusText}`);
      return res.json() as Promise<DbList>;
    },
    staleTime: 5000,
    retry: false,
    refetchInterval: 5000,
  });
}

// True when the server has DB management enabled (local mode).
// Used to gate live-refresh polling.
export function useIsLocal(): boolean {
  const { data } = useDbs();
  return data !== null && data !== undefined;
}

// The local view is where people watch an agent build a vocabulary, so it
// checks for new patterns often, also from a background tab, which keeps the
// arrival times of new patterns right. Deployed read-only sites do not poll.
const LOCAL_POLL_MS = 3000;

function pollIfLocal(isLocal: boolean): number | false {
  return isLocal ? LOCAL_POLL_MS : false;
}

export function useSwitchDb() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (payload: { path?: string; default?: boolean }) =>
      postJson<{ success: boolean; db_path: string; total_patterns: number }>('/api/use', payload),
    onSuccess: () => {
      // Invalidate everything that depends on the active DB
      qc.invalidateQueries({ queryKey: ['dbs'] });
      qc.invalidateQueries({ queryKey: ['workspace'] });
      qc.invalidateQueries({ queryKey: ['graph'] });
      qc.invalidateQueries({ queryKey: ['patterns'] });
      qc.invalidateQueries({ queryKey: ['pattern'] });
    },
  });
}

/** The database the server has open, from the local-only database list. */
export function useActiveDb(): DbInfo | null {
  const { data } = useDbs();
  return data?.databases.find((db) => db.active) ?? null;
}

export interface WorkspaceSummary {
  workspace_id: string;
  label: string;
  db_path: string;
  pattern_count: number;
  vocabulary_root: string;
  vocabulary_root_stub: string;
  catalog_root: string;
  catalog_root_stub: string;
}

export function useWorkspace() {
  const isLocal = useIsLocal();
  return useQuery({
    queryKey: ['workspace'],
    queryFn: () => fetchJson<WorkspaceSummary>('/api/workspace'),
    staleTime: isLocal ? 1000 : 30000,
    refetchInterval: pollIfLocal(isLocal),
    refetchIntervalInBackground: isLocal,
  });
}

export const queryKeys = {
  graph: ['graph'] as const,
  patterns: ['patterns'] as const,
  pattern: (id: string) => ['pattern', id] as const,
  search: (query: string) => ['patterns', 'search', query] as const,
  patternsByCategory: (category: string) => ['patterns', 'category', category] as const,
  patternsByLayer: (layer: string) => ['patterns', 'layer', layer] as const,
};

export function useGraph() {
  const isLocal = useIsLocal();
  return useQuery({
    queryKey: queryKeys.graph,
    queryFn: () => fetchJson<GraphData>('/api/graph'),
    staleTime: isLocal ? 1000 : 30000,
    refetchInterval: pollIfLocal(isLocal),
    refetchIntervalInBackground: isLocal,
  });
}

export function usePatterns() {
  const isLocal = useIsLocal();
  return useQuery({
    queryKey: queryKeys.patterns,
    queryFn: () => fetchJson<Pattern[]>('/api/patterns'),
    staleTime: isLocal ? 1000 : 30000,
    refetchInterval: pollIfLocal(isLocal),
    refetchIntervalInBackground: isLocal,
  });
}

export function usePattern(id: string | null) {
  return useQuery({
    queryKey: queryKeys.pattern(id || ''),
    queryFn: () => fetchJson<PatternWithRelated>(`/api/patterns/${encodeURIComponent(id!)}`),
    enabled: !!id,
    retry: false,
    staleTime: 30000,
  });
}

export function usePatternSource(fullId: string) {
  return useQuery({
    queryKey: [...queryKeys.pattern(fullId), 'source'],
    queryFn: async ({ signal }) => {
      const source = await fetchJson<Record<string, unknown>>(
        `/api/patterns/${encodeURIComponent(fullId)}/source`, { signal },
      );
      if (source.sema_id !== fullId) throw new Error('The active definition changed.');
      return source;
    },
    enabled: !!fullId,
    retry: false,
  });
}

interface ClauseReview {
  ref: string;
  definition_verification: string;
  scope: string;
  predicate: string;
  clauses: {
    path: string;
    value: string | Record<string, unknown>;
    status: 'checked' | 'partial' | 'unchecked';
    note: string;
  }[];
  dependencies: { handle: string; ref: string }[];
}

export function useClauseReview(fullId: string) {
  return useQuery({
    queryKey: [...queryKeys.pattern(fullId), 'coverage'],
    queryFn: async ({ signal }) => {
      const report = await fetchJson<{ root: string; records: Record<string, ClauseReview> }>(
        `/api/patterns/${encodeURIComponent(fullId)}/coverage`, { signal },
      );
      const row = report.records[report.root];
      if (row?.ref !== fullId) throw new Error('No matching review.');
      return row;
    },
    enabled: !!fullId,
    retry: false,
  });
}

export interface SearchResult {
  handle: string;
  gloss: string;
  mechanism: string;
  category: string;
  layer: string;
  sema_ref: string;
  source: 'keyword' | 'semantic';
  score: number;
  matched_terms?: string[];
  search_hint?: string;
  see_also?: { handle: string; question: string }[];
}

export function useSearchPatterns(query: string, limit = 48, layer?: string | null, semantic = true) {
  const normalizedQuery = query.trim();
  const params = new URLSearchParams({ q: normalizedQuery, limit: String(limit), semantic: String(semantic) });
  if (layer) params.set('layer', layer);

  return useQuery({
    queryKey: [...queryKeys.search(normalizedQuery), limit, layer, semantic],
    queryFn: ({ signal }) =>
      fetchJson<SearchResult[]>(`/api/search?${params}`, { signal }),
    enabled: normalizedQuery.length >= 3,
    retry: false,
    staleTime: 10000,
  });
}

export function usePatternsByCategory(category: string | null) {
  return useQuery({
    queryKey: queryKeys.patternsByCategory(category || ''),
    queryFn: () => fetchJson<Pattern[]>(`/api/patterns/by-category/${encodeURIComponent(category!)}`),
    enabled: !!category,
    staleTime: 30000,
  });
}

export function usePatternsByLayer(layer: string | null) {
  return useQuery({
    queryKey: queryKeys.patternsByLayer(layer || ''),
    queryFn: () => fetchJson<Pattern[]>(`/api/patterns/by-layer/${encodeURIComponent(layer!)}`),
    enabled: !!layer,
    staleTime: 30000,
  });
}

// Documentation
export interface DocSummary {
  slug: string;
  title: string;
  filename: string;
}

export interface DocContent {
  slug: string;
  title: string;
  content: string;
}

export function useDocs() {
  return useQuery({
    queryKey: ['docs'],
    queryFn: () => fetchJson<DocSummary[]>('/api/docs'),
    staleTime: 60000,
  });
}

export function useDoc(slug: string | null) {
  return useQuery({
    queryKey: ['docs', slug],
    queryFn: () => fetchJson<DocContent>(`/api/docs/${slug}`),
    enabled: !!slug,
    staleTime: 60000,
  });
}

export function useAllDocs() {
  const { data: docList } = useDocs();

  return useQuery({
    queryKey: ['docs', 'all'],
    queryFn: async () => {
      if (!docList) return [];
      const docs = await Promise.all(
        docList.map(d => fetchJson<DocContent>(`/api/docs/${d.slug}`))
      );
      return docs;
    },
    enabled: !!docList && docList.length > 0,
    staleTime: 60000,
  });
}
