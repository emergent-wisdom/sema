// Shared by the home and documentation pages.
export function LicenseLine() {
  return (
    <p className="text-xs text-zinc-600">
      Sema and Bootstrap{' '}
      <a
        href="https://github.com/emergent-wisdom/sema/blob/main/LICENSE"
        target="_blank"
        rel="noopener noreferrer"
        className="underline decoration-zinc-700 underline-offset-2 hover:decoration-emerald-500/60 hover:text-zinc-400 transition-colors"
      >
        MIT
      </a>{' '}
      ·{' '}
      <a
        href="https://github.com/emergent-wisdom/sema#citing"
        target="_blank"
        rel="noopener noreferrer"
        className="underline decoration-zinc-700 underline-offset-2 hover:decoration-emerald-500/60 hover:text-zinc-400 transition-colors"
      >
        Cite this work
      </a>
    </p>
  );
}
