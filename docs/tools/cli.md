# Sema CLI

The **Sema CLI** (`sema`) is the primary tool for managing the vocabulary. It ensures database integrity, strict validation, and atomic operations.

## Installation

```bash
pip install semahash
```

For development against this repo:

```bash
pip install -e ".[full]"
```

## Features

*   **Strict Validation:** Enforces "Truth in Advertising" (dependencies must be used in text), Schema rules, and Taxonomy constraints.
*   **Atomic Operations:** Validates everything before making any changes, then makes all of them or none.
*   **Dependency Checking:** Prevents removing patterns that are still in use.

## Commands

### init - Create an Empty Registry

Creates a fresh, empty taxonomy database at `<path>` so you can build your
own vocabulary from scratch without touching the bundled canonical one.

```bash
sema init ./mylib.db
```

After creating the database, switch to it with `sema use`:

```bash
sema use ./mylib.db
```

Every subsequent `sema` command (`search`, `apply`, `mcp`, `serve`, ...)
now reads from your private registry instead of the bundled one.

### build - Build a Project Database

Creates a new vocabulary database from a preset or a patterns file. The
bundled DB is read-only (overwritten on upgrade), so use `build` to create
a writable copy for your project.

```bash
# Full copy of the bundled vocabulary
sema build my_project.db --preset full

# Empty database (add patterns later with `apply`)
sema build my_project.db --preset empty

# Standard subset (curated default selection)
sema build my_project.db --preset standard

# Custom selection from a patterns file (one handle per line)
sema build my_project.db --from patterns.txt

# Build from a different source database or an installed library name
sema build my_project.db --preset full --source other.db
sema build editable-defi.db --preset full --source defi
```

Transitive dependencies are resolved automatically — the resulting DB is
self-contained. A managed installed-library source is verified before it is
copied, and the resulting project database is writable. After building, switch
to it with `sema use my_project.db`.

### package - Build a Publishable Library Release

Exports every pattern in a project database to a deterministic pattern ZIP,
generates `library.json`, and verifies the result through the same
card/closure/root/compiler path used during installation:

```bash
sema package ./defi-release.db \
  --name defi \
  --version 1.0.0 \
  --output-dir dist/defi-1.0.0 \
  --github-repo acme/sema-defi
```

This writes:

```text
dist/defi-1.0.0/library.json
dist/defi-1.0.0/defi-patterns-1.0.0.zip
```

`--github-repo OWNER/REPOSITORY` derives a stable published-manifest URL and
a version-pinned ZIP URL:

```text
https://github.com/OWNER/REPOSITORY/releases/latest/download/library.json
https://github.com/OWNER/REPOSITORY/releases/download/v1.0.0/defi-patterns-1.0.0.zip
```

For another HTTPS host, replace `--github-repo` with both explicit URLs:

```bash
sema package ./defi-release.db \
  --name defi \
  --version 1.0.0 \
  --output-dir dist/defi-1.0.0 \
  --update-url https://vocab.example/releases/latest/library.json \
  --artifact-url https://vocab.example/releases/1.0.0/defi-patterns-1.0.0.zip
```

The command packages every card in `SOURCE_DB`; it does not merge databases or
silently add the bundled vocabulary. To package selected entry points with a
complete transitive closure, first run:

```bash
sema build release.db --from handles.txt --source project.db
```

Packaging fails if the source is empty or invalid, the archive is not a
complete exact-ID closure, or the output directory already exists. A successful
command has already re-read the archive, recomputed its roots, compiled a fresh
SQLite read model, and verified that read model. See [Publishing and Installing
Vocabulary Libraries](../guides/libraries.md) for the complete GitHub Release
workflow.

### install - Install a Remote Library

The remote-library workflow installs and verifies the release named by a strict
`library.json` index:

```bash
sema install https://github.com/emergent-wisdom/sema/releases/latest/download/library.json
```

Pass a local `library.json` path or an HTTPS URL that resolves directly to the
published manifest file. A GitHub repository URL, branch, source archive, or
`blob/...` page is not an install source. For the generated `releases/latest`
URL, the release must be published and be the repository's latest ordinary
release; drafts and prereleases do not satisfy that pointer.

Installation downloads the declared pattern ZIP, validates every Pattern Card
and the complete dependency closure, builds a local read-only database, and
checks the pattern count plus semantic and catalog roots before registering the
library by name. Sema always compiles its local read model from the verified
JSON rather than accepting a publisher-supplied database. Installation does not
activate the library; follow it with `sema use <name>`, `sema list`, and
`sema root` to select and inspect the installed snapshot.

A bare name installs a library published on a hosted registry:

```bash
sema registry search reasoning
sema install reasoning
sema install reasoning --registry https://registry.example
```

A name installs exactly the release that the registry verified. Sema fetches
the library's stable `library.json` URL and, before it writes anything, checks
the manifest's name, version, both roots, and archive checksum against the
registry's listing; installation then verifies the release exactly as above.
If the publisher now serves a different release, such as a newer version that
the registry has not verified yet or a replacement after an account takeover,
nothing is installed, and the message gives the URL that installs the current
release explicitly. The check proves that you get the release the registry
verified, not that its content is harmless. Names use the registry selection
order described under `login`, and no account is needed.

See [Publishing and Installing Vocabulary Libraries](../guides/libraries.md) for the exact
manifest, artifact, verification, and trust contract.

### use - Switch Active Vocabulary

Switches which vocabulary database all `sema` commands read from.

```bash
# Switch to a project database
sema use my_project.db

# Switch to an installed remote library
sema use bootstrap

# Show current active database
sema use

# Reset to the bundled (default) vocabulary
sema use --default
```

The active DB and database registry are stored under
`$XDG_CONFIG_HOME/sema` when `XDG_CONFIG_HOME` is set. They default to
`~/.config/sema`. If `SEMA_DB_PATH` is set in the environment, it takes
priority over `sema use`.

An installed library name selects that library's verified snapshot; it does not
compose or merge it with the currently active vocabulary. `sema use --default`
resets the configured selection to the bundled vocabulary (an explicit
`SEMA_DB_PATH` still takes priority). Registered names take precedence over
same-named files in the current directory; use an explicit path such as `./defi`
when that collision is intentional.

### list - List Known Databases

Lists all vocabulary databases that Sema knows about, with the active one
marked.

```bash
sema list
```

Output shows each database's path, pattern count, and status (active,
read-only, missing).

### root - Print Aggregate Vocabulary Identities

Prints the active vocabulary's semantic-set root, catalog root, schemes,
pattern count, definition count, and database path:

```bash
sema root
```

The semantic root commits to the set of definitions. The catalog root also
commits to the exact handle-to-definition bindings. After installing or
updating a library, compare these values with `library.json` or the values
reported by `sema package`.

For compact diagnostics, print the semantic scheme and 16-character prefix:

```bash
sema root --short
```

### apply - Atomic Add/Remove

The `apply` command performs atomic add and remove operations. All changes are
validated before execution. A run that fails or is stopped leaves the library and
the card files as they were.

```bash
# Add a pattern
sema apply --add <path_to_json>

# Add multiple patterns (or a directory)
sema apply --add patterns/

# Remove a pattern
sema apply --remove <Handle>

# Replace a word by a changed card with the same handle
sema apply --add <path_to_json>

# Atomic add + remove (e.g., a word that gets another name)
sema apply --add NewPattern.json --remove OldPattern

# Explicitly retarget `extends` on staged cards to current parent IDs
sema apply --add reviewed-children/ --retarget-extends
```

`extends` is version-pinned by default. Updating a parent does not silently
change a child's hashed specialization claim. Because the current workspace
stores only one active definition per handle, apply fails before mutation if a
parent update would strand a child. Stage each reviewed child and use
`--retarget-extends` only when you intend to change its parent definition; the
option affects staged cards only. Keeping an older pin requires a historical
content store, which the current database does not yet provide.

**Note:** `apply` refuses to modify the bundled (pip-installed) vocabulary — it
is read-only and gets overwritten on upgrade. Run `sema build` + `sema use`
first to create a writable project database.

An ordinary link always follows the word that is active here. If a card names
another version of it, apply says so, moves the link and writes the current ID
into the file. Read that word before you keep the card. `--check` shows the same
line and changes nothing:

```
  ↻ NoonVote names another version of Vote. Its links move to the version here. Read that version first.
```

**Validation:**
- Patterns to remove must exist
- Patterns to add must pass schema validation
- Dependency graph is checked (cannot remove a pattern that others depend on, unless those are also being removed or re-added)

### categorize - Move a Word to Another Category

```bash
sema categorize Vote --path Society/Governance
```

Changes where a word of your active vocabulary is filed. Its ID stays the same,
because the path isn't part of the definition. An unknown path exits with an
error that lists the valid ones. The move is refused if the word would then
accept, or compose with, a word of a higher layer, and also if a word of a
lower layer builds on it in that way. The vocabulary inside an installed
package can't be changed. Run `sema build my-words.db --preset full` and
`sema use my-words.db` first to work in a copy of it.

### search - Search the Vocabulary

```bash
# Semantic search (default)
sema search "coordination"

# Keyword-only search
sema search --keyword-only "how to handle consensus"

# Verbose output with details
sema search -v "trust"

# JSON output
sema search --json "verification"

# Search inside one layer or category (case-insensitive)
sema search --category verification "release check"
sema search --layer Mind --category Strategy "stuck on a problem"

# Find a mechanism from an ordinary situation
sema search --keyword-only --json "reference resolves successfully but reaches wrong destination"
sema show ReferenceIntegrityCheck
sema search --keyword-only --json "keeping someone company"
sema show Care
```

If links in a report open the wrong pages, describe what failed.
Leave report titles and filenames out of the query. A definition you
already agreed on with another agent should be looked up by its full ID.
Pass a card ID to search by itself. A stale full ID is refused. A short
suffix can identify several candidates. In JSON, `_reference_match`
distinguishes `short` from `full`. Use `sema show --json "$agreed_id"`
to request the exact card.
An unknown layer or category exits with an error that lists the valid names.

For keyword results in Python JSON, look for `_matched_terms`,
`_matched_fields` and an optional `_search_hint`. A `_see_also` question can
point to a more useful neighbour. Confirm the mechanism in the full card.
A high score is a reason to read a definition. It says nothing about
the underlying facts.
The [native agents](../../rust/README.md#find-a-word) take a single
query string or JSON argument.

### resolve - Resolve Dependencies

Shows the dependency subgraph for a pattern. Accepts a bare handle,
`Handle#stub` or a full ID. A supplied digest is checked before expanding
the graph. The Python CLI follows direct dependencies, including the
exact parent named in `extends`. It checks each required ID against the
local definition and stops if a card is missing or different. A deeper
dependency still needs its own check. To read the original card while
recovering a missing dependency, use `sema show --json "$agreed_id"`.

```bash
sema resolve <Handle>
sema resolve 'Stigmergy#cb05'
```

### show - Print Pattern Definition

Read the card behind a reference. Use `--json` to send its original
fields, including the full IDs in its dependencies. The human-readable
view can expand placeholders and shorten links for reading.

```bash
sema show <Handle>
sema show 'StateLock#fbdc'
sema show --json Care
```

For an agreed full ID, use `sema show --json "$agreed_id"`. Both
`show` and `resolve` exit with an error on a missing or mismatched
reference. A short stub only compares the prefix. Never remove the
digest and retry by name to satisfy a pinned request. Ask the sender
for the exact card, its full ID and the canonicalization version.
See [how to check the returned card](../../rust/README.md#recover-a-missing-definition).

### coverage - See What a Rule Checks

```bash
sema coverage Rollout
sema coverage Rollout --depth 1
```

Prints the review of a bundled word as JSON. It says for each clause of the
definition whether the word's rule checks it, checks a part of it or leaves it
open. `--depth 1` adds the reviews of the words that it uses, and a higher
number follows their links further. A word of your own has no review. See
[clause coverage](../../verification/rattle/README.md#clause-coverage) for the
fields.

### check - Find Outdated References in a Text

```bash
sema check < message.txt
sema check --json < message.txt
```

Reads a text and compares each short reference in it, such as `Vote#78c8`, with
your active vocabulary. `KNOWN` means that the word is here with this ID.
`STALE` means that it has another ID here, and `UNKNOWN` that there is no word
of this name. `--db` names another vocabulary. The command ends with status 0
if nothing is stale, 3 if something is, and 1 after an error. It doesn't look
at full IDs. Compare those with `sema_handshake`.

### skeleton - Graph Overview

Displays the graph skeleton (layers, categories, counts).

```bash
sema skeleton
```

### update - Update an Installed Library

Checks the installed library's recorded `update_url` and explicitly replaces
its local snapshot with the newly declared release after full verification:

```bash
sema update defi
```

For a library installed by name, Sema remembers the registry that verified it.
Updates fetch that registry's current listing and require the publisher's
release to match its name, version, both roots, and archive checksum before
anything is written. Changing the default registry does not change this check.
If the registry cannot verify the release, the update stops.

Libraries installed directly from a URL or file continue to use their recorded
update pointer without a registry. Older development installations that did not
record a registry keep that behavior; reinstall the same verified release by
name to attach its registry without changing the active library.

Updates are never automatic and never merge vocabularies. If verification
fails, the installed release and the active vocabulary remain unchanged. See
[Publishing and Installing Vocabulary Libraries](../guides/libraries.md) for the release and
verification contract.

### login - Log In to a Hosted Registry

```bash
sema login
sema login --registry https://registry.example --no-browser
sema login --key -          # read a key from standard input
```

Starts an OAuth 2.0 device authorization (RFC 8628) against a hosted Sema
registry. The first-use default is `https://semahash.org`. A successful login
remembers the selected registry for later commands, so after
`sema login --registry https://registry.example`, plain `sema registry list`
uses that registry. Selection order is `--registry`, `SEMA_REGISTRY_URL`, the
remembered registry, then the first-use default. Failed logins and overrides
on other commands do not change the remembered choice. The command
prints a short code and an approval URL, opens the browser, and waits while you
sign in with GitHub and approve the code. The resulting bearer token is stored
per registry origin in `$XDG_CONFIG_HOME/sema/credentials.json` (default
`~/.config/sema/credentials.json`, mode `0600`) and expires after 90 days.
`SEMA_REGISTRY_TOKEN` overrides the stored token for CI jobs and agents.

`--key` stores a key that the account owner created on the registry's profile
page instead of starting a device login. This suits an agent that receives the
key in a chat: pass `-` and pipe the key on standard input so that it stays out
of the process list and shell history. Sema checks the key with the registry
before it stores it, and rejects a revoked or expired key.

### logout - Revoke and Forget the Registry Token

```bash
sema logout
```

Revokes the token on the registry (best effort) and removes it from the
credentials file. The remembered registry stays selected, so the next login
returns to the same registry. Tokens can also be revoked from the registry
profile page.

### whoami - Show the Logged-in Account

```bash
sema whoami
```

### registry - Find, Publish, and Manage Libraries

```bash
sema registry search [WORDS...]
sema registry show NAME
sema registry import https://github.com/USER/REPO/releases/latest/download/library.json
sema registry list
sema registry remove REPO
```

`search` lists the published libraries whose name, owner, or repository
contains every word, and `show` prints one library's version, source, semantic
root, license, and release URL. Neither needs an account.

`import` asks the registry to download, verify, and publish a `library.json`
release that you own on GitHub; the registry checks that the repository owner
matches your GitHub login and rejects downgrades. `list` shows the libraries
your account published. `remove` deletes the registry copy only; the GitHub
release and other people's installed copies are untouched. Every subcommand
accepts `--registry`, and none of them is needed for `sema install`, which works
from any URL without an account.

### pull - Sync Vocabulary from Upstream

Walks the upstream DAG in topological order and updates the active database
in place. Custom patterns the user added locally are preserved. Hashes
cascade automatically when their upstream deps change.

`pull` reconciles one local database with another local upstream database. It
is distinct from `sema update <name>`, which installs a complete, verified
remote release snapshot.

```bash
# Basic pull (bundled DB → active DB)
sema pull

# Preview what would change without writing
sema pull --dry-run

# Pull from a specific source DB instead of the bundled vocabulary
sema pull --source ./snapshots/2026-04-vocab.db

# Verify all hashes after the pull (extra safety check)
sema pull --verify

# Skip a specific upstream pattern (repeatable)
sema pull --exclude SomeHandle --exclude AnotherHandle

# Keep locally superseded patterns alongside their upstream replacements
sema pull --preserve-superseded

# Revert to the state before the last successful pull
sema pull --undo
```

**Recovery.** Each successful pull that changes something saves a pre-pull
snapshot as `<db>.pull_previous`. `sema pull --undo` restores from it using
SQLite's backup API (safe with WAL mode — a plain `cp` would leave an
orphaned -wal file that corrupts the DB on next open). The snapshot is
consumed by `--undo`; only one snapshot is kept (each successful pull with
changes replaces the previous). A no-op pull does NOT overwrite the
snapshot, so running `sema pull` twice in a row is safe.

Undoing a pull also takes away every word that you added after it. The state
before `--undo` is therefore kept as `<db>.undone`, until the next `--undo`. A
pull that was killed leaves its snapshot as `<db>.pull_bak`. If the database
differs from it, the next pull stops. A pull of Sema 0.11.0 or older looks the same
while it is still running, so let it finish first. If one of those was killed, half
of its changes can be in the database. In that case run `sema pull --undo`, which
restores the snapshot and keeps `<db>.undone` in the same way. Otherwise the pull
made all of its changes or none, so delete the file and pull again.

If the database is missing or can't be read, `--undo` restores it too, and moves a
damaged file to `<db>.damaged`. While a pull runs, a second pull or an `--undo`
stops and says so. While an `--undo` runs, a second one stops, and a pull stops or
waits for its end. An `--undo` also stops if any other program is just writing to
the database. If you have switched the database to WAL mode, it stops as long as
another program has it open.

**Behavior contract**

- **User-only patterns are never silently deleted.** Anything in your active
  DB that isn't in upstream stays put — with one explicit exception:
  supersession cleanup (below).
- **Upstream wins a shared name.** If you wrote or changed a word that upstream
  also has, the upstream card replaces yours. The preview and the result name
  every such word, and `sema_pull` lists them in `replaced_local`. To keep your
  text, save it with `sema show NAME --json > NAME.json` and add it under another
  name. `--exclude NAME` leaves it in place, and upstream words that use this name
  then link to your card.
- **A source can be older.** If it still has versions that your cards replaced,
  the pull takes these words back and says so (`earlier_version` in `sema_pull`).
- **`_meta` is field-merged.** Upstream owns `path`, `tier`, `ring` and
  `supersedes`. Pull preserves local `caution` and additional `related`
  links. A dependency takes precedence over an old related link to the
  same handle. Shared related links use the upstream spelling.
- **Review local annotations.** The preview lists every card whose merged
  `caution` or `related` field differs from upstream, including skipped
  cards. After a successful pull, a long list is summarized. Run
  `sema pull --dry-run` for the full list. The `sema_pull` MCP result
  includes the same handles in `annotation_differences.caution` and
  `annotation_differences.related`. Both fields are outside the roots.
- **Hash cascade is automatic.** When an upstream pattern's hash changes,
  your local patterns that depend on it get re-hashed too.
- **A pull can't correct your own words.** The preview and the result name the
  ones that need it. `layer_conflicts` in `sema_pull` pairs a word of yours with
  a word that upstream moved to a higher layer. Move yours up with
  `sema categorize NAME --path LAYER/CATEGORY`, or name the other word under
  `references`. `wrong_ids` lists words whose ID didn't belong to their text.
  `sema apply` in 0.11.0 could cause that, because it deleted the links to a word
  that it replaced. If such a word also uses a changed one, the pull gives it a
  new ID, but it doesn't bring the link back. After the pull, save the card with
  `sema show NAME --json > NAME.json`, correct it and run
  `sema apply --add NAME.json`. As long as the ID is wrong, `sema show` leaves it
  out and reports an error, and `sema pull --verify` stops.
- **Atomic.** All writes of a pull are one SQLite transaction, and `--verify`
  checks them before they are stored. A pull that fails or is stopped changes
  nothing. Until it ends, other programs read the old state. If they want to
  write, they wait up to a minute, and their words are then checked against the
  new state. Sema 0.11.0 and older wait only a few seconds. If one of them stops
  with `database is locked`, repeat its command after the pull. If a program wrote
  while the pull was reading, the pull stops and asks you to run it again.
- **Fast-path skip.** Preview and execution both skip a card when it has
  upstream's `sema_id`, its stored text gives that ID and its merged metadata
  match. A metadata-only edit appears under `updated` even if the definition
  keeps its ID.

**Supersession cleanup**

When an upstream pattern declares `_meta.supersedes: [<local_sema_id>]`,
upstream has explicitly said "this obsoletes that." By default pull acts
on that claim:

- The superseded local pattern is removed.
- The replacement is added in the same run.
- Output shows `→ OldHandle → NewHandle`.

Two guards keep this safe:

- **Orphan protection** — if a user-only local pattern still depends on the
  superseded one (references its `sema_id`), pull keeps the superseded
  pattern in place and warns. Fix the dependent and re-run.
- **Opt-out** — `--preserve-superseded` keeps the old handle alongside the
  replacement. Both coexist in the DB.

The pre-pull snapshot covers recovery either way: `sema pull --undo`
restores the exact prior state.

**Persistent exclusions**

For exclusions you want to keep across runs, write to
`$XDG_CONFIG_HOME/sema/excluded` (defaults to `~/.config/sema/excluded`).
One handle per line. `#` starts a comment. Blank lines are ignored.

```text
# patterns I don't want
LegacyDoodad

# pin local Foo against upstream changes (keep local copy AND exclude)
Foo
```

CLI `--exclude` flags are unioned with the file.

**Version pinning (emergent)**

If you exclude a handle but keep your local copy, dependents resolve against
your local (frozen) version. Useful when you've customized a pattern and
want upstream changes to propagate everywhere except that one. Its text stays
as it is. Its ID covers the words it uses, so the ID changes when one of them
does.

**Dependency safety**

If an upstream pattern depends on a handle that's excluded AND missing
locally, that pattern is auto-skipped (no abort). The same machinery also
shields you from malformed upstream graphs that ship with dangling refs.

**Refuses to modify the bundled DB.** Run `sema build` + `sema use` to
create a writable project DB first. See [lifecycle.md](../guides/lifecycle.md)
for the full conceptual model.

### serve - Start the Local View and API Server

Starts the REST API server and the local view, a web page that the package from
PyPI includes. A checkout of the repository starts the API only. See
[Local development](../../CONTRIBUTING.md#local-development) to run the page there.
Defaults to `127.0.0.1` (loopback only) so local-dev installs are not exposed
to the LAN. Pass `--host 0.0.0.0` explicitly when you actually want to bind on
all interfaces (e.g. when running inside a container or on a remote box).

```bash
sema serve                           # localhost only (recommended)
sema serve --open                    # also open the local view in a browser
sema serve --port 3001               # different port
sema serve --host 0.0.0.0 --port 80  # explicit external bind
```

The server opens the same database as the CLI and the MCP server: the
`SEMA_DB_PATH` override, else the vocabulary selected with `sema use`, else the
bundled catalog. It follows a later `sema use`, or an agent's `sema_use`, the
next time the local view polls; an explicit `SEMA_DB_PATH` pins it. The local
view checks for new patterns every three seconds, so a graph grows while an
agent mints.

Search for a word by describing the situation. For example, try
`Nobody answered when I asked for approval`. Compare the suggested words
and read the conditions on each card. Examples help with discovery.
They cannot grant approval. Pasting a full ID requests that definition.
A short suffix can match more than one definition.

Open **Optional formal checks** to inspect the scope of the rule, the
clauses it leaves open and the dependencies to review separately.
**Source JSON** gives the original fields and full dependency IDs.
**List JSON** contains display fields with abbreviated references.

HTTP clients can request `/api/patterns/{id}/source` and
`/api/patterns/{id}/coverage?depth=1`. Encode the entire ID as one path
segment, including `%23` for `#`. A conflict response means the requested
definition or review could not be matched. Ask for the exact record before
continuing the step that depends on it.

### mcp - Start MCP Server

Starts the Model Context Protocol server for AI integration.

```bash
sema mcp
```

## Validation Rules

The CLI enforces the following strictly:

1.  **Truth in Advertising:** If you declare a dependency in `dependencies`, you MUST use it in the text (e.g., `{{Dependency}}`).
2.  **Forward Declaration:** If you use `{{Handle}}` in text, it MUST be declared in `dependencies`.
3.  **Taxonomy:** Layer and Category must match the allowed list.
4.  **Schema:** Patterns in `Data Structures` must have a `data_schema`.
5.  **Signature:** Signatures must follow `Verb(Noun)` syntax.

For the complete rule set (Rules A-K), see [Validation Rules](../specification/validation.md).

## Troubleshooting

### Explicit Dependency Violation

```
Forward dependency violations: '{{tool_invoke}}' used in 'mechanism' but not declared in dependencies
```

**Fix:** Add `"tool_invoke": "sema:ToolInvoke#..."` to `dependencies.references` (or the appropriate category).

### Empty Field Violation

```
Empty dependency category 'references'. Omit the field instead of using empty dict.
```

**Fix:** Delete the field entirely. If a pattern has no dependencies, omit the `dependencies` block.

### Missing Metadata

```
_meta.ring; Field required
```

**Fix:** Ensure `_meta` has a valid `path` plus `ring` and `tier`.

## Best Practices

- **Validate first:** Always run with `--check` before applying
- **Small batches:** Debugging 3 new patterns is easier than 30
- **Review dependencies:** A dependency is a semantic claim. Don't auto-fix without understanding the relationship
- **Use staging:** In this repository, put work-in-progress patterns in `data/staging/` and apply them from there. `data/vocabulary/` is exported from the database, so never fill it by hand
