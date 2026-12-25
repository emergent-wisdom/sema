# Contributing to Sema

There are two registries you might be contributing to, and they have very
different processes.

## Local vs canonical

**Your own private vocabulary.** Anyone can build a registry from scratch
without touching this repo:

```bash
sema build mylib.db --preset full   # or --preset empty, --preset standard
sema use mylib.db
sema apply --add path/to/MyPattern.json
```

`sema build` creates a writable copy of the vocabulary (or an empty DB).
`sema use` switches all subsequent `sema` commands — `search`, `resolve`,
`mcp`, etc. — to read from your project database. No PR required, no
review, no maintainer in the loop.

**The canonical vocabulary.** The bundled patterns that ship with
`pip install semahash` live in `data/taxonomy.db`. The JSON files under
`data/vocabulary/` are reviewable exports, not authoring sources.
Contributions to the canonical vocabulary go through GitHub PRs. The rest of
this document is about that path.

## 1. Author a pattern

Create a JSON file in `data/staging/<NewPattern>.json`. To refine an existing
pattern, copy its current export from `data/vocabulary/` into `data/staging/`
and edit the staging copy. Required fields include `handle`, `mechanism`,
`gloss`, and `_meta` with `path`, `ring`, and `tier`. See the
[Pattern Authoring Guide](docs/guides/authoring.md) and
[Pattern Card schema](docs/specification/schema.md) for the full rules. A
minimal pattern:

```json
{
  "handle": "MyPattern",
  "mechanism": "Description of what this pattern does and how it works.",
  "gloss": "One-line summary used by semantic search.",
  "_meta": {
    "path": ["Mind", "Reasoning"],
    "ring": 2,
    "tier": 1
  }
}
```

Use `{{snake_case}}` placeholders to reference other patterns; declare each one
in exactly one dependency category. Look up dependency hashes with
`sema show <Handle>`. Add or update the matching entry in
`data/design_critique.json`, then preview the staging-aware design manual with
`python scripts/generate_design_manual.py`.

## 2. Validate locally

Validate, apply, and export through the authoritative database:

```bash
# Schema, dependency wiring, layer direction, and dependency-key usage
python scripts/apply_vocabulary_change.py --check

# Write data/taxonomy.db, recompute the IDs and export the reviewable JSON
python scripts/apply_vocabulary_change.py
```

The script takes every card in `data/staging/` and always works on this
checkout's own database. A plain `sema apply` writes the vocabulary that you
chose with `sema use`, which can be your private one. When every step has
passed, the script deletes the staged cards. An unexpected staging file means
work is still in flight.

Then run the vocabulary workflow, as CI does:

```bash
python scripts/verify_vocabulary_change.py --refresh
python scripts/verify_vocabulary_change.py
pytest
```

The refresh command keeps generated manuals, audit reports, root information,
and current documentation refs. The check command is non-destructive and also
proves database/export parity, exported hash validity, and deterministic
reconstruction.

Every bundled word also has a checked rule, a review of each clause and at
least one Claim, and all of them name the full ID of the card. After a new or
changed card they no longer fit. Two tests in `pytest` and the `native` job in
CI then fail, although the workflow above passes. New rules need the Rattle
compiler, so you can open the pull request without them. Say that they are
missing, and a maintainer adds them before the merge. The
[Rust guide](rust/README.md#development-checks) lists the steps.

## 3. PR checklist

A pattern PR is ready to review when:

- [ ] **The definition is tight.** Every `{{placeholder}}` resolves to
      a declared dependency (`sema apply --check` enforces this). Failure
      modes are concrete, not hand-wavy. Parameters, where used, have
      `name`, `type`, `range`, `description`.
- [ ] **A general handle stays general.** Short parent handles contain only the
      broad-use intersection. Strategy belongs in descendants, deployment
      policy in callers, and contextual diagnostics in the design sidecar.
- [ ] **It is not a duplicate.** Run `sema search "<your gloss>"` and
      `sema search "<your handle>"` first. If a near-match exists, the
      PR description should explain how this pattern is distinct (or
      why the existing one should be refined instead).
- [ ] **It has a use case.** The PR description names at least one
      concrete situation in which an agent would reach for this pattern.
- [ ] **Layer and category are honest.** A pattern about coordination
      between agents belongs in `Society`, not `Mind`. A primitive
      data shape belongs in `Infrastructure`, not `Society`.

## 4. What reviewers look for

Three things, in order:

1. **Novelty.** Does it name something that doesn't already have a
   canonical entry? If a near-duplicate exists, can we refine the
   existing one instead? (Refinement produces a new hash; see
   [Pattern Lifecycle](docs/guides/lifecycle.md).)
2. **Identity and specificity.** Is the mechanism testable without importing
   unstated domain policy? Is a general parent broad enough for every listed
   context while concrete descendants remain precise?
3. **Coverage fit.** Does it fill a gap in the layer and category it
   claims, or is it cross-cutting in a way that suggests a different
   placement?

## 5. After merge

CI reruns the canonical non-destructive vocabulary workflow. Releases are not
cut per PR; the merged pattern becomes available through the living GitHub
source immediately and through PyPI at the next versioned release. If the
change affects paper content or paper-cited hashes, the maintainer compiles the
paper with its existing style in the same PR.

## Refining or removing existing patterns

Pattern definitions are content-addressed: editing a pattern's mechanism
produces a new hash, not an in-place identity update. See
[Pattern Lifecycle](docs/guides/lifecycle.md) for refinement, supersession, and
consumer migration. The short version is: edit a staging copy, include the
last public `sema_id` in `_meta.supersedes`, apply through `sema apply`, export,
and run the canonical verification workflow.

To remove a pattern from the vocabulary database:

```bash
sema apply --remove HandleName
```

This fails if other patterns depend on the one being removed. The error message
will list the dependents; remove or update them atomically, then export and
verify the resulting vocabulary.

## Local development

```bash
git clone https://github.com/emergent-wisdom/sema.git
cd sema
python -m venv .venv && source .venv/bin/activate
pip install -e ".[full]" pytest
pytest

# Run the complete non-destructive vocabulary workflow
python scripts/verify_vocabulary_change.py
```

Audits remain importable modules, so an individual diagnostic can also be run
directly, for example `python -m sema.audit.rigor`. The full workflow includes
the consolidated audit and all blocking vocabulary checks.

To browse the vocabulary in the web UI while you work:

```bash
# Terminal 1: API
sema serve --port 3001

# Terminal 2: dev frontend with hot reload
cd web && npm install && npm run dev
# http://localhost:5173
```

## Cutting a release

We don't release per PR — PRs add entries to the `[Unreleased]` section of
`CHANGELOG.md`. A release is a separate act: rename that section to
`[X.Y.Z] - YYYY-MM-DD`, bump `pyproject.toml`, merge, then run the
release script.

1. **Prep commit (on a branch):**
   - Rename `## [Unreleased]` → `## [X.Y.Z] - YYYY-MM-DD` in `CHANGELOG.md`
     (add a fresh empty `## [Unreleased]` above it).
   - Edit `pyproject.toml` → `version = "X.Y.Z"`.
   - Commit. The `sync-release-metadata` pre-commit hook auto-updates
     `.claude-plugin/plugin.json` and `server.json` to match.
   - Open PR, merge to main.

2. **Ship (from main, after merge):**
   ```
   scripts/release.sh
   ```
   Pre-flights (clean tree, on main, tests green, metadata synced), then
   prompts through: create tag → push → `gh release create`. Use
   `--dry-run` for a preview, `--yes` to skip prompts.

Do both steps in one go. The Claude Code plugin on `main` starts the
`semahash` version that its own files name. Between the merge and the upload
to PyPI that version doesn't exist yet, and the plugin's server can't start.
Merge changed words together with their release for the same reason. The
plugin's hook reads the words from `main`, while its server has those of the
last release, and the two contradict each other on every changed word.

The GitHub release starts `.github/workflows/publish.yml`. It uploads the
package to PyPI and `server.json` to the MCP Registry with the identity of the
workflow, so neither needs a login of yours.

## Licensing

By contributing to Sema, you license your contribution under the
[MIT License](LICENSE) and retain your copyright. This includes code,
definitions, examples, verification rules, documentation, paper text and
website copy. Identify third-party material, its source and its terms when
submitting it. Preserve all applicable notices.

### Earlier contributions

The MIT grant for this edition includes Sema’s own paper and website text
in this repository. Earlier releases retain their original terms. Existing
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) grants continue
to apply to copies received under those terms.

Robin Oppenstam's earlier code contributions were already under MIT.
Three earlier texts by the same author retain their original
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) terms: the prose in the
[hook guide](hooks/README.md), the [changelog](CHANGELOG.md) entries for the
ref gate and `sema check`, and the documentation changes in the
[audit refactor](https://github.com/emergent-wisdom/sema/commit/9851993d1009d125b36a065cb7b0ab91283c6e1c).
These repository notes are separate from the Bootstrap library.
Git records the [original guide](https://github.com/emergent-wisdom/sema/commit/7cec8b927d55b0c1fa6d93adab6db78b2ee36df1),
[ref-gate entry](https://github.com/emergent-wisdom/sema/commit/fb8e0bea854b00352431f13c7a13783f5f621dc2)
and [subsequent updates](https://github.com/emergent-wisdom/sema/commit/11323d82b92681c35923626f296028e218efd5ea).

## Documentation

- [docs/guides/lifecycle.md](docs/guides/lifecycle.md) — hash identity,
  refinement, supersession, handshake semantics
- [docs/guides/authoring.md](docs/guides/authoring.md) —
  full schema and authoring rules
- [docs/specification/validation.md](docs/specification/validation.md) —
  Forward/Inverse rules, Gravity, Empty Fields
- [docs/specification/naming.md](docs/specification/naming.md) — handle
  conventions, layer/category placement
- [docs/core/philosophy.md](docs/core/philosophy.md) — why
  content-addressing works
