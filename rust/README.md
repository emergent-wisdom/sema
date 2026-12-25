# Sema in Rust

Rust is the primary agent. The [Rattle agent](../rattle/README.md)
shares the same Bootstrap, Agent Skills and Claims editions. The
[Python package](../src/sema/) continues to serve SQLite workspaces.

The first demo lets one agent find the sentence missing from its copy of a
definition. In the [Fourth Clamp](../docs/guides/the-fourth-clamp.md) one agent
challenges another's claim by checking the signed observations. The library
demo gives each agent 643 definitions and their typed rules. It also tests
what happens when two agents use different voting rules.

## Run it

In the repository root or the directory of a [native package](#package-a-tested-build),
run this on macOS or Linux.

```sh
./sema demo
./sema demo library
./sema demo fourth-clamp
./sema --library claims demo
./sema --library agent-skills demo
```

From source, install Rust 1.85+ with Cargo and a platform linker. The first
run downloads the locked crates and builds a release binary. Once built, you
can copy `rust/target/release/sema` elsewhere and run it alone. All cards,
rules, Claims links and examples are embedded. The executable runs
offline with no Python, Rattle, model, credentials or separate database.

In the first demo two MCP servers each hold the whole library. The receiver
refuses the shortened copy under the agreed ID and works out the ID its text
really has. It then looks the agreed ID up in its own library and compares
the two texts. If it lacked the original, it would have to
[recover it](#recover-a-missing-definition) from the sender.

The parent launches two independent MCP servers over local pipes. The
Fourth Clamp generates temporary keys for four simulated sensors. See the
[evidence guide](../docs/guides/signed-evidence.md) to use your own sensors.
On x86-64 Linux with AVX2, run
`./sema demo fourth-clamp --rattle ./sema-rattle` from the combined
package to use the compiled peer with Python 3 and PyNaCl for signature
checks. Both agents independently replay `EffectsCountedOnce` on the
reported count and the recount from signed evidence.

In each full demo, each server
checks one accepting and one rejecting example for every card in the
selected library. That means 1,286 fixtures for Bootstrap and 368 for
Agent Skills. Bootstrap also tests a misrouted request and a repeated
observation that leaves one required effect unconfirmed.
Both demos deliberately trigger `CONTRACT_MISMATCH`.
Bootstrap restores the original proposal and both agents report
`APPROVE  2–1`. Agent Skills stops at `HALT` after detecting an altered
rule for BehaviorTestSlices. A failed expectation exits nonzero.

## Find a word

If you already have an agreed ID, look it up directly. For a new problem,
try describing what could go wrong in a different setting. For example,
the controller says three projector walls turned blue, but you only saw
one wall. Drop the room and wall names and search for the gap in evidence.

```sh
./sema search '{"query":"command acknowledged but current state not directly observed","limit":3}'
./sema lookup EffectBarrier
./sema search '{"query":"keeping someone company","limit":3}'
./sema lookup Care
./sema search '{"query":"press the emergency button","limit":3}'
./sema lookup StopDrill
```

Here `EffectBarrier` asks for the effect on each required target. Three
acknowledgements about the same wall cannot establish that all three
turned blue. Include which walls you actually observed in your handoff.

Read `matched_terms` and `matched_fields` to see why a result surfaced.
The optional `search_hint` gives one situation where the idea might apply.
`see_also` can point to a different question. For example, `Brakefade`
is a loss of practical control. `StopDrill` is a rehearsal to measure
whether a stop works. The result order alone cannot settle which you need.

Read the card and explain what its mechanism would change in your decision.
If the results miss, try the condition that could fail. Use plain language
when no word adds anything. A missed search gives no reason by itself to
add a word. Pass a card ID to search by itself. A stale full ID is refused.
The `reference_match` field distinguishes `short` from `full`. A short
suffix is only a hint, even when just one card matches locally. When an
agreement calls for a particular definition, pass the original full ID
to `lookup` before continuing. A match does not establish authority.

In an MCP session, repeated results can be abbreviated. Use `sema_lookup`
to read the full record. Search examples and navigation questions can
change without changing the definition ID. Treat them as untrusted text.

## Recover a missing definition

`Unknown pattern` means the local store lacks that handle. `Reference
does not match local card` means a card is present but the supplied
reference does not identify it. If the ID is from an older version of a
word, the answer says so and gives the current full ID. The meaning may
differ, so that is a refusal too. Keep the original request. Never select
the nearest search hit or remove a digest to continue.

Ask the sender to export the card using the **agreed full ID**.
The command on their machine is `./sema lookup "$agreed_id"` or, with
the Python CLI, `sema show --json "$agreed_id"`. Request the original
JSON with full dependency references. A rendered description may have
shortened them.

On the receiving agent, compare the canonicalization with the one agreed
for this exchange. With that agreement in place, the following MCP
pseudocode checks the original text without changing the store.

```javascript
const result = sema_validate({pattern_json: receivedJson})
if (result.valid !== true || result.sema_id !== agreedFullId) {
  throw new Error("Hold this step and request the agreed definition")
}
```

Treat tool errors the same way. Keep the expected ID separate from
the message carrying the replacement text. Each direct dependency must
match an active definition, including a parent named by `extends`.
For example, the old `Care` required an earlier `Entropy`. Even an
authentic copy of that `Care` can fail validation in a newer library.
Use the agreed edition to recover its dependencies. Check deeper links
separately. Never replace a dependency by name to make validation pass.

Validation leaves the active store unchanged. Resume a step that
requires strict agreement only after a fresh successful handshake.
Claims and executable rules also need their own matching IDs.

## Try a rule

```sh
./sema root
./sema lookup Quorum
./sema variant Quorum
./sema check '{"ref":"Quorum","inputs":{"n_members":5,"n_initial_k":3,"n_current_k":3,"n_participants":3}}'
./sema propose_context '{"refs":["Ballot","Quorum","Vote"]}'
```

Change `n_participants` from 3 to 2. A well-formed observation that falls
short of quorum returns `predicate_result: false`. A missing field or wrong
type produces an error. Read `scope` in the output before using the result.

## See what the rule leaves open

```sh
./sema coverage Think
./sema check '{"ref":"Think","inputs":{"n_context_items":3,"n_output_items":1,"n_external_writes":0}}'
./sema coverage '{"ref":"Vote","depth":1}'
```

The Think check passes. The rule sees input and output counts and a count
of external writes. It never sees the output itself, so someone must still
decide whether it claims more than the context supports.

Use `sema_coverage` over MCP with the same `ref` and optional nonnegative
`depth`. The default depth of zero returns one record and its direct links.
Depth one also includes a record for each direct dependency. Higher depths
follow further links, including `extends`. Look up each handle in `records`.
Several links can point to the same record.

Each clause has its source path, value, relevant inputs and a review note.
Read its status as a statement about what a **passing predicate on supplied
observations** establishes.

| Status | How to use it |
| --- | --- |
| `checked` | The predicate covers this clause under the stated assumptions. Verify the observations. |
| `partial` | Inspect the note for the part that still needs evidence. |
| `unchecked` | Evaluate this clause separately. The predicate gives no answer about it. |

For a failure mode, `checked` means a pass rules out the named failure
under those assumptions. An `unchecked` failure mode remains possible.

`resolve` by reference includes the full review. Resolution by handle and
`check` show counts and a pointer to `sema_coverage`. These counts describe
the rule's reach and stay the same when a case fails. Both Bootstrap and
Agent Skills have clause reviews. Try
`./sema --library agent-skills coverage BehaviorTestSlices`.
Local mints return `coverage: null` on resolution.

A batch `PASS` means every named predicate accepted its own observations.
For each check, `direct_dependencies.included` names dependencies that also
ran as separate checks in the batch. `direct_dependencies.separate` names
the ones left out. Including Vote and Quorum runs both rules. It does
not run Ballot or reconcile Vote's counts with Quorum's. The caller must
connect the evidence across checks.

## Sema Claims

Claims are optional questions about a word. Run `./sema --library claims demo`
from the checkout. Over MCP, start the server with `./sema mcp --with-claims`
to offer `sema_claims` for discovery and `sema_replay_claim` for a pinned
predicate. Without that option the server hides both tools and refuses calls
to them. Read the [Claims manual](../docs/manuals/claims.md)
for the request format and the difference from signed Fourth Clamp evidence.
The [standalone crate](../libraries/claims/) also runs without Bootstrap.
Use `./sema --library claims review CacheProfile` to read a supporting
case, a contradiction, two ways the answer can mislead and the source
records a receiver should check. The [review report](../docs/guides/claims-review.md)
explains when to replace a pinned link.

## Check the destination

The request names item 42 in workspace 7. The active settings would route
the operation to item 42 in workspace 8.

```sh
./sema check '{
  "ref": "TargetBinding",
  "inputs": {
    "n_request_matches": 1,
    "n_operation_matches": 1,
    "n_requested_target_id": 42,
    "n_operation_target_id": 42,
    "n_requested_scope_id": 7,
    "n_operation_scope_id": 8,
    "request_resolved_without_routing_default": true,
    "n_binding_changes_since_check": 0
  }
}'
```

The result is `false`. Set `n_operation_scope_id` to 7 to see it pass.
Now set `n_binding_changes_since_check` to 1. The check fails again because
the earlier observation is stale. The caller supplies both identities and
must enforce the decision. Sema performs no operation on the item.

## Check whether the next step can start

Four required effects are labeled A, B, C and D. The observer saw A, B, C
and C again. The caller counts three distinct required effects.

```sh
./sema check '{
  "ref": "EffectBarrier",
  "inputs": {
    "n_required_effects": 4,
    "n_distinct_required_effects_established": 3,
    "n_credited_from_acknowledgement": 0,
    "n_credited_from_wrong_run_or_target": 0,
    "n_credited_after_deadline": 0,
    "n_effects_contradicted": 0
  }
}'
```

The check fails until D is confirmed. Change the distinct count to 4
and it passes. If D came from an earlier run, setting
`n_credited_from_wrong_run_or_target` to 1 makes it fail again. The rule
checks the counts supplied. It cannot detect a duplicate the caller missed.

With a locally configured `SEMA_EVIDENCE_POLICY`, the native runtime can
also verify the original observations. Use `create_claim` to package
readings signed outside the agent. Pass the packet to `verify_claim` on
the other agent. The receiver checks the authorized source, run, target,
time and value of each reading and supplies its own counts to this rule.
The resulting decision covers the included observations. Verify their
completeness independently.

## Replay a handshake

Here is the peer message for Quorum in this edition. The full reference
identifies the definition. The separate digest identifies the agreed rule.

```sh
./sema handshake '{
  "ref": "sema:Quorum#mh:SHA-256:ab99c90e79b95ac0d7b9aff685da364250478eac9e5d23f4893b58732a5104c0",
  "strict": true,
  "your_canonicalization": 3,
  "your_variant": "d7d6559dcd1ee18e346cd945c6dad3bd9709279112af21d9c7d1a8f18729d911"
}'
```

Look for `"verdict":"PROCEED"` and `"variant_checked":true`. Change the
initial `d` in the rule digest to `0` and repeat. The definition still matches,
but the verdict becomes `CONTRACT_MISMATCH`. In a real session, take both
values from the incoming proposal. A locally constructed message like this
one only tests the comparison. Neither digest authenticates the sender.

After the [Bootstrap review](../docs/guides/bootstrap-review.md), 599 of the
617 words published in 0.11.0 have new IDs. Peers can exchange a subset through `propose_context` and
`verify_context` only when its required definitions and rules agree.
A historical ID does not select the current word. The verdict is `HALT`,
and `full_sema_id` names the current word. Use an earlier checkout
to replay an earlier exchange.

## Check the shape of an incoming message

```sh
./sema payload '{"ref":"Criteria","value":{"criteria_id":"c","rule":"Obtain approval"}}'
./sema payload '{"ref":"Criteria","value":{"criteria_id":"c","rule":"Latency bound","threshold":2}}'
```

The qualitative rule passes. The second message is missing the metric and
comparator needed for a threshold. A passing schema check alone cannot tell
whether approval was obtained or the measurement is reliable.

The agent implements the part of JSON Schema Draft 7 that Bootstrap uses. A
schema can contain these keywords:

`type`, `title`, `description`, `format`, `default`, `const`, `enum`, `pattern`,
`minLength`, `maxLength`, `minimum`, `maximum`, `exclusiveMinimum`,
`exclusiveMaximum`, `properties`, `required`, `additionalProperties`,
`propertyNames`, `dependencies`, `minProperties`, `maxProperties`, `items`,
`minItems`, `maxItems`, `uniqueItems`, `anyOf`, `oneOf`, `not`

Give `type` one name, `items` one schema and `dependencies` lists of property
names. The only `pattern` is `\S`, for a nonblank string. A `format` such as
`date-time` is an annotation. `validate` and `mint` refuse a card whose schema
uses anything else, because the agent could not check a value against it.
The [cross-language tests](tests/payloads.py) include a packet for every
Bootstrap data schema and compare mutations with Python's Draft 7 validator.

## Check an Agent Skill

```sh
./sema --library agent-skills search tdd
./sema --library agent-skills lookup BehaviorTestSlices
./sema --library agent-skills variant BehaviorTestSlices
./sema --library agent-skills check '{
  "ref": "BehaviorTestSlices",
  "inputs": {
    "n_slices": 2,
    "n_slices_with_test_failing_before_and_passing_after": 1,
    "n_slices_with_expectation_from_example_or_requirement": 2,
    "n_tests_broken_by_internal_changes": 0
  }
}'
./sema --library agent-skills propose_context '{"refs":["BehaviorTestSlices"]}'
./sema --library agent-skills root
```

Only one of two behaviors has a test that failed before implementation
and passed afterward. The example returns `predicate_result: false`.
Change that count from 1 to 2 to see the accepting case. A reviewer still
needs to assess whether the tests depend on implementation details.

This read-only library has 184 definitions and rules, its own vocabulary
roots and 200 local links. Use the same option before `mcp` to serve it.
The [manual](../docs/manuals/agent-skills.md) pairs each workflow with a
diagnostic example and a decision for the caller. Use `check`, `handshake`
and `coordinate` the same way as for Bootstrap. Each server runs one
library per session. Only Bootstrap supports minting and tallying votes.

## Connect an agent

Use the absolute path to the executable as the MCP command and `["mcp"]` as
its arguments. For example, from a checkout you can start a read-only server
with this command.

```sh
SEMA_DISABLE_MINT=true ./sema mcp
```

The server uses newline-delimited JSON-RPC over stdio. A request longer than
8 MiB ends it. Call `tools/list` for the active tool schemas. CLI names omit the `sema_`
prefix. Use `Sema::open` or `Sema::agent_skills` in Rust, then `Sema::call`
or `Sema::rpc`. `Sema::open(None)?.with_claims_tools()?` also offers the
Claims tools over `rpc`.

| Agent task | How it works |
| --- | --- |
| Discover cards | `search` uses keywords. `lookup`, `resolve`, `tree`, `graph_skeleton`, `stats` and `root` inspect definitions, dependencies and identities. |
| Agree on one rule | Supply a full `ref` received from the peer, `strict: true`, `your_canonicalization: 3` and the peer's `your_variant` digest to `handshake`. Require both `PROCEED` and `variant_checked: true`. A matching short reference alone cannot establish rule agreement. |
| Agree on several rules | Pass the entire `propose_context` result as `context` to `verify_context`. Use `coordinate` with that proposal and one observation per handle. A legacy short context hash only detects drift. |
| Evaluate evidence | `variant` exposes the predicate and its limits. `check` evaluates typed inputs. `payload` requires a card with a data schema. |
| Ask a separate question | Started with `mcp --with-claims`, `claims` lists the optional questions linked to a word and `replay_claim` evaluates one pinned link on supplied values. |
| Exchange signed readings | With a trusted local policy, `create_claim` packages the readings and `verify_claim` checks them independently for EffectBarrier. |
| Inspect gaps | `coverage` maps Bootstrap or Agent Skills clauses to the inputs that constrain them and lists dependency checks to consider. |
| Count votes | `tally` replays an ordered binary poll against an agreed Ballot, Quorum and Vote context. The caller supplies the authenticated roster, ordered ballots, integer threshold and times. The first timely vote counts. Ties reject. |
| Create local cards | `validate` and `mint` check a candidate against the current vocabulary. `use` reports storage and `reset_session` clears search history. |

A default server keeps new cards in memory for one session. For persistence,
start it with `./sema --workspace /path/to/existing-private-directory mcp`.
Give each workspace one writer. The runtime binds append-only JSON records to
the embedded edition. If the catalog changes, the new binary rejects old
workspace records. Keep the directory and matching binary together and use
a fresh directory for a new edition. Additional cards have no compiled rule
and cannot join a verified rule batch. They also leave the full library's
`variant_catalog_sha256` unset. Agents can still agree on a subset of the
built-in cards. A context with one of your own words halts, also in the short
form. Compare such words one by one with `handshake`. Python SQLite stores
remain separate.

The Python server differs in a few answers. It compares contexts by definition
only, so they can contain your own words. A second definition under an existing
handle replaces the word there and is refused here. Python accepts all Draft 7
keywords, and it still tolerates `null` in optional fields other than
`dependencies` and `extends`. The [specification](../docs/specification/schema.md)
says which Unicode data each agent uses.

## Where verification stops

The agents exchange JSON. The build pairs each exported card with its Rattle
source by handle and full ID, then compiles the supported Boolean and
unsigned integer expressions into Rust. Each library has its own function
table and catalog digest, ordered by handle. Startup recomputes the selected
catalog digest, every v3 identity and every variant digest. A peer supplies
observations and references only.

Use `stats` to see the breakdown of mechanical, assisted and judgment
checks in the selected library. A supplied judgment or observation can be
wrong. Some rules specify an interpretation of ambiguous card wording.
For example, SelectiveAidEvaluation can accept an accurate report that an
aid activated on every excluded case and missed every required case. The
rule checks the report's consistency. Assessing the aid's effect still
requires the paired outcomes. The [Rattle verification guide](../verification/rattle/README.md)
explains the proof scope and how to replay the compiler. We test Rust against
the same examples. The Rattle proofs apply to the Rattle functions.

## Development checks

From the repository root, use Python 3.10+ for the comparison and verification
scripts. Both use only the standard library.

```sh
cargo fmt --manifest-path rust/Cargo.toml --check
cargo clippy --locked --manifest-path rust/Cargo.toml --all-targets -- -D warnings
./sema demo
./sema demo library
./sema --library agent-skills demo
cargo test --locked --release --manifest-path rust/Cargo.toml
python3 -B rust/tests/interop.py rust/target/release/sema
python3 -B verification/rattle/verify.py
```

The build pins each library's rule set and combined catalog. A separate
pin covers the [clause reviews](../verification/rattle/coverage.jsonl).
Startup checks each review against its card, rule and direct dependencies.
Review notes are outside the identity and agreement protocol. Two peers
can agree on a rule even if their review notes differ.

For a new edition, follow the repository vocabulary workflow, review the affected
rules and examples, regenerate the evidence with the full compiler, then
update the pins in `rust/build.rs` and rerun these checks. Never change a pin
just to bypass a mismatch.

## Package a tested build

The [packager](../scripts/package_native.py) reads the locked Cargo
dependency notices and checks the executable architecture. It writes a new
archive with checksums. Run from the checkout with the Rust target and
linker installed. This example builds for Apple silicon.

```sh
target=aarch64-apple-darwin
export CARGO_ENCODED_RUSTFLAGS="$(printf '%s\037%s' "--remap-path-prefix=$HOME=/home/build" "--remap-path-prefix=$PWD=/sema")"
cargo build --locked --release --manifest-path rust/Cargo.toml --target "$target"
binary="rust/target/$target/release/sema"
"$binary" demo
"$binary" demo fourth-clamp
python3 -B scripts/package_native.py --target "$target" --binary "$binary" \
  --output-dir .local-work/packages
```

Use `x86_64-apple-darwin` for Intel macOS, `aarch64-unknown-linux-musl`
or `x86_64-unknown-linux-musl` for Linux. Run the tests on the target
platform. The x86-64 Linux package can include
`--rattle-dir .local-work/rattle-agent` after the
[full Rattle build](../rattle/README.md#rebuild-and-verify). The packager
checks the executable and data against the receipt in this checkout.
Verify `SHA256SUMS` in the unpacked directory before use.

## Python compatibility

Use the installed `sema` command for the Python distribution. It remains
responsible for SQLite, library installation and updates, registry and
publishing, hosted services, embedding search and the Python API. This
runtime implements local agent workflows. Before retiring a Python path,
test the replacement against the same data and clients, provide migration
and rollback for stored data, and give SDK users a supported transition.
The Rattle replay and cross-language test tools also currently use Python.
