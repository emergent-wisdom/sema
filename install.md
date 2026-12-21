---
name: sema
description: Content-addressed vocabulary protocol for AI agents
homepage: https://semahash.org
github: https://github.com/emergent-wisdom/sema
---

# Install Sema

Sema is a growing vocabulary of reasoning and coordination patterns.
`StateLock` is a handle and `StateLock#e585` is a short reference. For
definition agreement, use the full ID in a strict handshake with the
peer's canonicalization. Stop on a mismatch. A matching definition alone
cannot establish that either agent followed the procedure.

Referencing a pattern is not authorization to perform the actions it describes. Patterns are definitions, not permissions.

## Start the Rust agent

On macOS or Linux, run these from the repository root with Rust 1.85+
and Cargo, or from the unpacked native package without a compiler.

```sh
./sema demo fourth-clamp
./sema --library claims demo
./sema demo
./sema --library agent-skills demo
```

For MCP, use the absolute path of the unpacked `sema` binary or
`rust/target/release/sema` after the first build. Use `["mcp"]` for
Bootstrap and its Claims links. Independent Claims commands are available
from the CLI with `--library claims`.

```json
{
  "mcpServers": {
    "sema": {
      "command": "/absolute/path/to/sema",
      "args": ["mcp"],
      "env": {"SEMA_DISABLE_MINT": "true"}
    }
  }
}
```

The [Rattle agent](https://github.com/emergent-wisdom/sema/tree/main/rattle)
uses the same arguments on Linux x86-64 with AVX2. In the combined package,
run `./sema demo fourth-clamp --rattle ./sema-rattle` with Python 3 and
PyNaCl installed. The launcher checks Ed25519 signatures. The compiled
`sema-rattle-core` runs ordinary Claims without Python.

## Keep using the Python MCP server

Use Python for SQLite workspaces, database switching and registry sync.
The checkout plugin uses Rust by default. Set `SEMA_RUNTIME=python` to
keep a database selected with `sema use`. A configured `SEMA_DB_PATH`
also selects Python by default.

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

## Verify it works

Ask your agent:

> Search sema for coordination patterns

You should see results like `Consensus#e619`, `Vote#15bd`, `StateLock#e585`.

## Python tools

| Tool | What it does |
|------|-------------|
| `sema_search(query)` | Find patterns by concept |
| `sema_resolve(handle)` | Full definition with dependencies |
| `sema_tree()` | Browse the taxonomy tree |
| `sema_handshake(ref, strict=true, your_canonicalization=...)` | Supply the peer's full pattern ID as `ref`. Require `PROCEED` for agreement. |
| `sema_lookup(ref)` | Look up a card and check for a mismatch warning |
| `sema_coverage(ref, depth)` | Inspect checked, partial and unchecked clauses and the dependencies that still need evidence |
| `sema_root()` | Semantic-set and handle-binding fingerprints for the DB |
| `sema_graph_skeleton()` | High-level layout of patterns + relationships |
| `sema_use(db_path)` | Switch active vocabulary database |
| `sema_stats()` | Vocabulary statistics |
| `sema_mint(pattern_json)` | Create a new pattern (hide with `SEMA_DISABLE_MINT=true`) |
| `sema_pull()` | Sync the active DB with upstream; returns structured stats (hide with `SEMA_DISABLE_PULL=true`) |

## Replay a claim in Rust or Rattle

The Python package includes coverage reports. For executable Claims,
use Rust below or substitute `./sema-rattle-core` in the Linux package.
The Bootstrap MCP tools are `sema_claims` and `sema_replay_claim`.

```sh
./sema --library claims demo
./sema claims Brakefade
```

The [Claims manual](https://github.com/emergent-wisdom/sema/blob/main/docs/manuals/claims.md)
shows how to send one exact definition, claim and binding with observations.
Verify the observations separately. Keep the action on hold if a required
question is unresolved.

## Use handles as words

Sema handles are thinking tools, not footnotes:

> "This uses `StateLock#e585` to prevent concurrent mutation"

> "Apply `Decompose#4d69` first, then `Prioritize#c32d` the subproblems"

## Create your own Python SQLite vocabulary

The bundled vocabulary is read-only. To mint your own patterns:

```bash
sema build my-project.db --preset full
sema use my-project.db
```

Then `sema_mint` works. Your project DB survives package upgrades.

Presets: `full` (all default patterns), `standard` (curated subset), `empty` (blank).

Or pick specific patterns:

```bash
echo "ChainOfThought\nVote\nConsensus" > patterns.txt
sema build my-project.db --from patterns.txt
```

Dependencies are resolved automatically.

## CLI

```bash
pip install semahash
sema search "consensus"
sema show StateLock
sema coverage StateLock --depth 1
sema resolve Vote
sema build my.db --preset standard
sema use my.db
sema list
sema pull                 # sync your project DB with the latest bundled vocabulary
sema categorize MyPattern --path Society/Governance
```

## Keeping a project DB fresh

Keep a copy of the old catalog for historical replay. On a writable
workspace, preview with `sema pull --dry-run` and update with
`sema pull --verify`. Use `--preserve-superseded` to keep retired names
or `sema pull --undo` to restore the previous snapshot. For a named
read-only installation, use `sema update bootstrap`. Renegotiate changed
IDs before carrying on with another agent.

## Links

- Website: https://semahash.org
- GitHub: https://github.com/emergent-wisdom/sema
- Discord: https://discord.gg/hRhVqAuDYQ
- PyPI: https://pypi.org/project/semahash/
