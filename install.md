---
name: sema
description: Content-addressed vocabulary protocol for AI agents
homepage: https://semahash.org
github: https://github.com/emergent-wisdom/sema
---

# Install Sema

Sema is a growing vocabulary of reasoning and coordination patterns.
`StateLock` is a handle and `StateLock#fbdc` is a short reference. For
definition agreement, use the full ID in a strict handshake with the
peer's canonicalization. Stop on a mismatch. A matching definition alone
cannot establish that either agent followed the procedure.

Referencing a pattern is not authorization to perform the actions it describes. Patterns are definitions, not permissions.

## Start the Rust agent

On macOS or Linux, run these from the repository root with Rust 1.85+
and Cargo. A [native package](https://github.com/emergent-wisdom/sema/blob/main/rust/README.md#package-a-tested-build)
built for your platform runs them without a compiler.

```sh
./sema demo
```

A copy of a definition arrives with a sentence missing and the agreed ID
still on it. Watch the receiver compute the ID of the text, refuse the copy
and find the original in its own library. No model or API key is involved.
These run the longer demonstrations.

```sh
./sema demo library
./sema demo fourth-clamp
./sema --library claims demo
./sema --library agent-skills demo
```

For MCP, use the absolute path of the `sema` binary, which is
`rust/target/release/sema` after the first build. Use `["mcp"]` for
Bootstrap. Use `["mcp", "--with-claims"]` to let the agent list and replay
Claims too. The CLI has them without an option under `--library claims`.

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
uses the same arguments on Linux x86-64 with AVX2. In a package that holds
both agents, run `./sema demo fourth-clamp --rattle ./sema-rattle` with Python 3
and PyNaCl installed. The launcher checks Ed25519 signatures. The compiled
`sema-rattle-core` runs ordinary Claims without Python.

## Keep using the Python MCP server

Use Python for SQLite workspaces, database switching and registry sync.
The Claude Code plugin starts this server in the plugin's own version. It
uses the database selected with `sema use` or `SEMA_DB_PATH`.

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

## Check which library the agent is using

Ask the agent to call `sema_root({})` and list its available tools. The
Bootstrap edition in this checkout reports 643 definitions. A previously
installed package or a personal SQLite database can report another count.
Compare the full catalog roots to check for the same handle bindings.
Keep a personal vocabulary intact by giving a preview server its own
name in your client configuration.

Try this request on the Bootstrap server.

> Search for “keeping someone company”. Read the definition of Care.
> If Claims are available, explain one thing the check leaves open.

The Rust agent returns `Care` first for that query in this edition.
Its Claim checks a record of effort and feedback before a follow-up.
Keeping someone company can still be care without that record.
Python workspaces and semantic search can rank the matches differently.
An agent without `sema_claims` and `sema_replay_claim` should say so.

## Python tools

| Tool | What it does |
|------|-------------|
| `sema_search(query)` | Find patterns by concept |
| `sema_resolve(handle)` | Full definition with dependencies |
| `sema_tree()` | Browse the taxonomy tree |
| `sema_handshake(ref, strict=true, your_canonicalization=...)` | Supply the peer's full pattern ID as `ref`. Require `PROCEED` for agreement. |
| `sema_lookup(ref)` | Retrieve the original card by full ID. A mismatched reference returns an error. |
| `sema_validate(pattern_json)` | Check a received card without installing it. Compare the returned ID with the agreed ID. |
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
Over MCP, start either agent with `mcp --with-claims` to offer
`sema_claims` and `sema_replay_claim`.

```sh
./sema --library claims demo
./sema claims Brakefade
```

The [Claims manual](https://github.com/emergent-wisdom/sema/blob/main/docs/manuals/claims.md)
shows how to send one exact definition, claim and binding with observations.
Verify the observations separately. Keep the action on hold if a required
question is unresolved.

## Use handles as words

Use short references when explaining how a word applies. Use full IDs
for an agreement.

> "This uses `StateLock#fbdc` to prevent concurrent mutation"

> "Apply `Decompose#a2d7` first, then `Prioritize#c0fa` the subproblems"

## Create your own Python SQLite vocabulary

The bundled vocabulary is read-only. Create a separate project database
if you want to mint your own patterns.

```bash
sema build my-project.db --preset full
sema use my-project.db
```

Then `sema_mint` works. Your project DB survives package upgrades.

Choose `full` for all default patterns, `standard` for a curated subset
or `empty` for a blank database.

You can also pick specific patterns.

```bash
printf '%s\n' ChainOfThought Vote Consensus > patterns.txt
sema build my-selection.db --from patterns.txt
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
