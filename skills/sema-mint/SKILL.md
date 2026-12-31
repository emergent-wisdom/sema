---
name: sema-mint
description: |
  How to mint new sema patterns — the full pipeline from concept to
  content-addressed vocabulary entry. Covers required fields, dependency
  wiring, validation rules, and the hashing model.
user-invocable: false
allowed-tools: |
  mcp__sema__sema_search
  mcp__sema__sema_resolve
  mcp__sema__sema_mint
  mcp__sema__sema_validate
  mcp__sema__sema_tree
---

# Minting Sema Patterns

Minting creates a new content-addressed pattern in the sema vocabulary. The definition IS the identity — hash the content, get the name. Change one invariant, get a different hash.

## Before you start a minting session

**1. Check that minting is enabled.** `sema_mint` is exposed by default. If it's missing from your available MCP tools, the server has been explicitly configured to hide it. Tell the user:

> "Minting isn't available on this server — it's disabled via `SEMA_DISABLE_MINT=true`. Unset that env var and restart to re-enable."

**2. Make sure the active DB is writable.** The bundled vocabulary is read-only — minting into it will be blocked with an error. If the user wants to mint, they need a project DB:

```bash
sema build my-project.db --preset full
sema use my-project.db
```

Or use `sema_use(db_path="...")` via MCP.

**3. Offer the UI.** Ask: *"Want to open the Sema UI to watch the patterns appear as they get minted?"* If yes, invoke the `sema-ui` skill. The UI refreshes every 3 seconds locally, so each new pattern appears within a few seconds of being minted.

## When to mint

**Minting is rare.** Before minting, search at least three different glosses. Only mint when:
- You've explained the same concept 3+ times across conversations
- The concept has stable, non-negotiable invariants
- Another agent needs the exact protocol to coordinate
- A graph concept has been refined 3+ times (stable enough to crystallize)

## The pipeline

`sema_mint(pattern_json)` runs a full validation + hash + store pipeline:

1. **Parse** — JSON syntax check
2. **Schema validate** — required fields, handle format, taxonomy path validity
3. **Dependency wiring** — every `{{placeholder}}` in text must be declared in dependencies; every declared dependency must be used and give the full ID of the word that is active here
4. **DAG check** — no cycles in the dependency graph; topological sort
5. **Layer direction** — a pattern cannot accept, or compose with, one from a higher layer (Infrastructure < Physics < Mind < Society)
6. **Merkle hash** — hash only the semantic fields to produce the content-addressed identity
7. **Store** — add to vocabulary database with computed `sema_id`, `sema_ref`, `sema_stub`

If any step fails, the pattern is rejected with an error message. No partial writes.

The Python server replaces a word when you mint another definition under its handle. Its answer names the ID that was replaced, and words that depend on it get new IDs. The Rust and Rattle agents refuse a second definition for a handle that they already hold.

## Required fields

```json
{
  "handle": "MyPattern",
  "mechanism": "How it works, referencing {{dependency_key}} placeholders",
  "gloss": "One-line summary",
  "_meta": {
    "path": ["Mind", "Reasoning"],
    "ring": 1,
    "tier": 2
  }
}
```

| Field | Rules |
|-------|-------|
| `handle` | PascalCase, alphanumeric, 2-50 chars. Choose one that the vocabulary doesn't have yet |
| `mechanism` | How the pattern works. Must reference all dependencies via `{{snake_case_key}}` |
| `gloss` | One-line summary of what the pattern IS |
| `_meta.path` | Taxonomy path from layer to category, e.g. `["Mind", "Reasoning"]` |
| `_meta.ring` | `0` (core), `1` (extended), `2` (experimental) |
| `_meta.tier` | `0` (primitive), `1` (ironclad), `2` (honesty-dependent), `3` (experimental) |
| `_meta.caution` | Optional. One-sentence warning about elevated risk. Add only if the risk isn't already obvious from the pattern's invariants or failure_modes, and adding it promotes safer use. |

### When to add a `caution` flag

Add `_meta.caution` if:
- The pattern enables irreversible action (data loss, financial commitment, governance changes)
- The pattern bypasses safety checks or oversight
- The pattern enables evasion, manipulation, covert coordination, or the targeting of individuals
- The risk isn't already explicit in the mechanism, invariants, or failure_modes

Skip the flag if:
- The pattern's existing fields make the risk self-evident
- The pattern is purely cognitive (a reasoning lens) with no external effect

A pattern that only describes a process still enables evasion, manipulation or targeting when its description doubles as a recipe for doing so; one that only describes a judgment error counts as purely cognitive.

The caution sits in `_meta` (unhashed), so it can be revised without changing the pattern's identity.

### Valid paths

| Layer | Valid second segment |
|-------|----------------------|
| Infrastructure | Data Structures, Dynamics, Primitives, Safety, Verification |
| Physics | Dynamics, Primitives, Time |
| Mind | Dynamics, Inference, Memory, Reasoning, Strategy |
| Society | Coordination, Dynamics, Economics, Governance, Protocols, Roles |

## Recommended fields

| Field | What | Format |
|-------|------|--------|
| `invariants` | Conditions that must always hold | List of strings |
| `preconditions` | What must be true before applying | List of strings |
| `postconditions` | What is guaranteed after applying | List of strings |
| `failure_modes` | Known ways the pattern can fail | List of strings |
| `signature` | Type signature | List in `Verb(Noun)` format |
| `parameters` | Configurable knobs | List of `{name, type, range, description}` |

**Never use empty lists `[]` or empty objects `{}`.** Omit the field instead.

## Dependencies

Dependencies are the structural wiring between patterns. Four categories:

| Category | Meaning |
|----------|---------|
| `references` | Pattern mentions or builds on another |
| `composes_with` | Pattern combines with another at runtime |
| `accepts` | Input types the pattern consumes |
| `yields` | Output types the pattern produces |

Each key must be `snake_case` and used as a `{{placeholder}}` in mechanism, invariants, preconditions, postconditions, or failure_modes.

```json
"dependencies": {
  "references": {
    "think": "sema:Think#mh:SHA-256:2c93..."
  },
  "composes_with": {
    "reflexion": "sema:Reflexion#mh:SHA-256:e73a..."
  },
  "accepts": {
    "context": "sema:Context#mh:SHA-256:bc50..."
  },
  "yields": {
    "datum": "sema:Datum#mh:SHA-256:f3cf..."
  }
}
```

### Wiring rules

- **Forward rule**: every `{{key}}` used in text fields MUST be declared in dependencies
- **Inverse rule**: every key declared in dependencies MUST be used at least once in text fields
- **Uniqueness**: each key appears in exactly one category
- **Layer direction**: `accepts` and `composes_with` cannot name a pattern from a higher layer; `references` and `yields` can

### Getting dependency hashes

Before minting, resolve the full `sema_id` of each dependency:

```
sema_resolve("Think")  →  sema_id: "sema:Think#mh:SHA-256:2c93..."
```

Use the full `sema_id` as the dependency value. The examples here shorten it. `sema_validate` and `sema_mint` both enforce the full-hash dependency format.

## The content hash

Only **semantic fields** are hashed — metadata and computed fields are excluded:

**Hashed:** `mechanism`, `gloss`, `invariants`, `preconditions`, `postconditions`, `failure_modes`, `dependencies`, `signature`, `parameters`, `data_schema`, `extends`

**NOT hashed:** `handle`, `_meta`, `sema_id`, `sema_ref`, `sema_stub`

This means: rename a pattern (change `handle`) and the hash stays the same. Change one invariant and you get a different hash. Same semantic content = same identity, guaranteed.

`extends` pins one exact parent Sema ID. Do not replace it merely because a
newer card has the same parent handle; retargeting is a reviewed semantic edit.
The current workspace keeps one active version per handle and therefore rejects
a parent edit that would strand a child. Stage reviewed children and use
`sema apply --retarget-extends`; the option changes staged cards only.
Pre-0.4 cards using `derived_from` remain readable and hash-verifiable, but the
legacy field is not reinterpreted as `IS_A`. Migrating it to `extends` is an
explicit semantic edit; new specialization claims must use `extends`.

The hash uses a Merkle tree: strings are NFC-normalized, dicts are sorted by key, lists preserve order. The result is a SHA-256 digest truncated to a 4-char stub for human readability.

## Before you mint: the checklist

1. **Search three glosses** — `sema_search` with different phrasings. If >80% similar exists, don't mint.
2. **Resolve dependencies** — `sema_resolve` each pattern you'll reference. Get full `sema_id` values.
3. **Validate first** — `sema_validate` with your draft JSON. Fix all errors before minting.
4. **Check layer direction** — your pattern's layer must be >= the layer of everything it accepts or composes with.
5. **Wire all placeholders** — every `{{key}}` in text has a dependency; every dependency appears in text.
6. **No empty fields** — omit rather than `[]` or `{}`.

## Example: minting a pattern

```javascript
// 1. Search first
sema_search({ query: "rehearse an outage before a rollout" })
// Deploy and RolloutWatch are related, but neither is this idea — proceed

// 2. Resolve dependencies
sema_resolve({ handle: "Rollout" })    // → sema_id: "sema:Rollout#mh:SHA-256:e290..."
sema_resolve({ handle: "Risk" })       // → sema_id: "sema:Risk#mh:SHA-256:985d..."

// 3. Validate draft
sema_validate({ pattern_json: JSON.stringify({
  "handle": "OutageRehearsal",
  "mechanism": "Before a {{rollout}}, play through one outage with the people who would handle it. Record where they got stuck. Each recorded {{risk}} gets an owner before the rollout starts.",
  "gloss": "Play through an outage before the rollout",
  "invariants": [
    "The rehearsal ends before the {{rollout}} starts",
    "Every recorded {{risk}} has an owner"
  ],
  "failure_modes": [
    "Comfortable script: the group rehearses an outage that it already handles well"
  ],
  "_meta": {
    "path": ["Society", "Protocols"],
    "ring": 1,
    "tier": 2
  },
  "dependencies": {
    "references": {
      "rollout": "sema:Rollout#mh:SHA-256:e290...",
      "risk": "sema:Risk#mh:SHA-256:985d..."
    }
  }
}) })

// 4. Mint
sema_mint({ pattern_json: "..." })
// → { success: true, handle: "OutageRehearsal", sema_ref: "OutageRehearsal#74b6", sema_id: "sema:OutageRehearsal#mh:SHA-256:74b6..." }
```

## Common errors and fixes

| Error | Cause | Fix |
|-------|-------|-----|
| Missing required field | `handle` or `mechanism` absent | Add both |
| Unknown placeholder `{{key}}` | Used in text but not in dependencies | Add to dependencies |
| Unused dependency `key` | In dependencies but not used in text | Remove from dependencies or use it |
| Cycle detected | A→B→C→A | Restructure to break cycle |
| Invalid handle | Not PascalCase or has special chars | Rename to `PascalCase` |
| Empty list `[]` | Field present but empty | Omit the field entirely |
| Layer violation | Physics depends on Society | Reverse direction or reclassify |
| Dangling reference | Dependency target not in vocabulary | Mint the target first |
