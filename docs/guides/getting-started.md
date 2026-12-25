# Getting Started

Sema is a growing vocabulary of reasoning and coordination patterns.
`StateLock` is a name. `StateLock#fbdc` adds a short hint for detecting
drift. To agree on the definition, compare full IDs under the same
canonicalization. The agents can still disagree about what happened.

## Install

### Claude Code plugin (easiest)

```bash
claude plugin marketplace add emergent-wisdom/marketplace
claude plugin install sema@emergent-wisdom
```

This installs the MCP server plus the `sema-usage` skill that teaches the agent the search/resolve/mint/handshake workflow.

### MCP Server (any client)

Add to your MCP client config (Claude Code, Cursor, VS Code, Claude Desktop):

```json
{
  "mcpServers": {
    "sema": {
      "command": "uvx",
      "args": ["--from", "semahash[mcp]", "sema", "mcp"]
    }
  }
}
```

Or via Claude Code CLI:

```bash
claude mcp add sema -- uvx --from "semahash[mcp]" sema mcp
```

### Via pip

```bash
pip install "semahash[mcp]"
```

### Disabling minting (optional)

`sema_mint` is exposed by default. Deployments that want a read-only server (no pattern creation from MCP clients) can hide the tool with:

```bash
SEMA_DISABLE_MINT=true claude
```

A matching `SEMA_DISABLE_PULL=true` hides `sema_pull` for pinned-vocabulary deployments.

## Verify it works

Ask your agent:

> Search sema for "reach consensus"

You should see `Consensus#05a6` first, then `ConsensusFinder#3826` and
`LazyConsensus#8acb`.

## Check what the other agent means

For a single word, send the full ID returned by the peer and its
canonicalization to `sema_handshake` with `strict=true`. Only `PROCEED`
settles that comparison. A request for a full hash needs another exchange.
If the lookup fails, [recover the agreed card](../../rust/README.md#recover-a-missing-definition)
and repeat the handshake before relying on it. Send the actual case
facts alongside the definition and confirm the receiver has them.

Run `sema coverage Rollout --depth 1` to see which conditions a check
addresses and which dependencies need their own evidence. The
[Claims manual](../manuals/claims.md) shows how to check an individual
question with the [Rust runtime](../../rust/README.md). From a source
checkout with Cargo, run `./sema --library claims demo`. The Python
installation provides the `sema` command. It omits the native executable.

## Use handles as words

Sema handles are thinking tools, not footnotes:

> "This uses `StateLock#fbdc` to prevent concurrent mutation"

> "Apply `Decompose#a2d7` first, then `Prioritize#c0fa` the subproblems"

## Create your own vocabulary

The bundled vocabulary is read-only. To mint your own patterns:

```bash
sema build my-project.db --preset full
sema use my-project.db
```

Then `sema_mint` works. Your project DB survives package upgrades.

Presets: `full` (all default patterns), `standard` (curated subset), `empty` (blank).

Or pick specific patterns:

```bash
printf "ChainOfThought\nVote\nConsensus\n" > patterns.txt
sema build my-selection.db --from patterns.txt
```

Dependencies are resolved automatically.

## Install a published vocabulary

Published libraries use a manifest-driven flow for installing a named,
read-only vocabulary snapshot:

```bash
sema install https://github.com/emergent-wisdom/sema/releases/latest/download/library.json
sema use bootstrap
sema list
sema root
```

Installing a library does not merge it with the bundled vocabulary or another
library. The bundled vocabulary remains the default, and `sema use --default`
returns to it. The [remote vocabulary library guide](libraries.md) specifies
how to author and package a library, publish both files as GitHub Release
assets, and install it. The install target is the Release asset URL for
`library.json`, not the repository URL or a branch.

## CLI

```bash
sema search "consensus"
sema show StateLock
sema resolve Vote
sema build my.db --preset standard
sema use my.db
sema list
sema root
```

## Keep the selected vocabulary updated

There are two deliberately different update operations.

For a **writable project database**, `pull` reconciles patterns from another
database—by default, the bundled database installed with the package—while
preserving user-only patterns:

```bash
pip install -U semahash
sema pull             # bundled DB -> active writable project DB
sema pull --dry-run   # preview without writing
```

`pull` keeps local cautions and additional related links. If a link has
become a dependency, it appears only as a dependency. Review the preview
for superseded local words before applying. A failed pull rolls back. See
[CLI reference](../tools/cli.md#pull---sync-vocabulary-from-upstream) for
the exclusion list and version-pinning options.

For an **installed read-only library**, use its recorded remote update pointer:

```bash
sema update bootstrap
```

`update` downloads and verifies a complete replacement release. It does not
merge that release with the bundled vocabulary or another library. See the
[library publishing and installation guide](libraries.md) for the full
distinction.

## Tools available via MCP

| Tool | What it does |
|------|-------------|
| `sema_search(query)` | Find patterns by concept |
| `sema_resolve(handle)` | Full definition with dependencies |
| `sema_tree()` | Browse the taxonomy tree |
| `sema_handshake(ref, your_hash, strict, your_scheme, your_canonicalization)` | Detect drift by prefix; aggregate roots also require their scheme, and `strict=true` requires full-hash identity and the same canonicalization (none declared is read as 2) |
| `sema_lookup(ref)` | Retrieve the original card by full ID. A mismatched reference returns an error. |
| `sema_validate(pattern_json)` | Check a received card without installing it. Compare the returned ID with the agreed ID. |
| `sema_coverage(ref, depth)` | Read the clause review for the active definition and its dependencies |
| `sema_root()` | Semantic-set and handle-binding fingerprints for the DB, with its canonicalization |
| `sema_graph_skeleton()` | High-level layout of patterns + relationships |
| `sema_use(db_path)` | Switch active vocabulary database |
| `sema_stats()` | Vocabulary statistics |
| `sema_mint(pattern_json)` | Create a new pattern (hide with `SEMA_DISABLE_MINT=true`) |
| `sema_pull()` | Sync the active DB with upstream; returns structured stats (hide with `SEMA_DISABLE_PULL=true`) |
| `sema_library_search(query)` | Find libraries published on semahash.org |
| `sema_library_install(library)` | Verify and install a library by name or `library.json` URL |
| `sema_library_login(key)` | Store a semahash.org key that the user gives the agent |
| `sema_library_publish(manifest_url)` | Publish a GitHub release on semahash.org, after the user agrees |

## Next

- [Bootstrap review and migration](bootstrap-review.md)
- [What a passing check can miss](verification-gaps.md)
- [Core Philosophy](../core/philosophy.md) — why Sema exists
- [The Pattern Card](../specification/schema.md) — how patterns are structured
- [CLI Reference](../tools/cli.md) — full command reference
