# Sema in Rust

Two agents can agree on the word **Quorum** while using different thresholds
to count votes. The demo gives each agent all 617 Bootstrap definitions and
the typed rule attached to each one. It deliberately changes one rule digest
and checks that the second agent refuses to tally the poll.

## Run it

In the repository root or the directory containing the unpacked executable,
run this on macOS or Linux.

```sh
./sema demo
```

From source, install Rust 1.85+ with Cargo and a platform linker. The first
run downloads the locked crates and builds a release binary. Once built, you
can copy `rust/target/release/sema` elsewhere and run it alone. All cards,
rules and 1,234 examples are embedded. The executable runs offline with no
Python, Rattle, model, credentials or separate database.

The parent launches two independent MCP servers over local pipes. Each
checks the same 617 positive and 617 negative examples. The intentional
`CONTRACT_MISMATCH` is part of the test. After restoring the original
proposal both agents should report `APPROVE  2–1`. A failed expectation
exits nonzero.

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

## Replay a handshake

Here is the peer message for Quorum in this edition. The full reference
identifies the definition. The separate digest identifies the agreed rule.

```sh
./sema handshake '{
  "ref": "sema:Quorum#mh:SHA-256:2a33f05d34bfb2667645680393ca37865d4a7d05d2056eddf4c9df0c13b21744",
  "mode": "strict",
  "your_canonicalization": 3,
  "your_variant": "b0779516f06d3aa5fc9ef08038e4f4e7d29da86b6be73f2aa4a4dedba1070e44"
}'
```

Look for `"verdict":"PROCEED"` and `"variant_checked":true`. Change the
initial `b` in the rule digest to `0` and repeat. The definition still matches,
but the verdict becomes `CONTRACT_MISMATCH`. In a real session, take both
values from the incoming proposal. A locally constructed message like this
one only tests the comparison. Neither digest authenticates the sender.

## Browse Agent Skills

```sh
./sema --library agent-skills search tdd
./sema --library agent-skills lookup BehaviorTestSlices
./sema --library agent-skills root
```

This read-only library has 184 definitions, its own vocabulary roots, and
200 local links. Use the same option before `mcp` to serve this collection.
The [manual](../docs/manuals/agent-skills.md) pairs each workflow with a
diagnostic example and a decision for the caller. Agents can compare card
identities. The skills have no Rattle variants, so requests to check a
compiled rule or negotiate a rule batch fail.

## Connect an agent

Use the absolute path to the executable as the MCP command and `["mcp"]` as
its arguments. For example, from a checkout you can start a read-only server
with this command.

```sh
SEMA_DISABLE_MINT=true ./sema mcp
```

The server uses newline-delimited JSON-RPC over stdio with an 8 MiB request
limit. Call `tools/list` for the 19 tool schemas. CLI names omit the `sema_`
prefix. The Rust library exposes `Sema::open`, `Sema::call` and `Sema::rpc`.

| Agent task | How it works |
| --- | --- |
| Discover cards | `search` uses keywords. `lookup`, `resolve`, `tree`, `graph_skeleton`, `stats` and `root` inspect definitions, dependencies and identities. |
| Agree on one rule | Supply a full `ref` received from the peer, `mode: "strict"`, `your_canonicalization: 3` and the peer's `your_variant` digest to `handshake`. Require both `PROCEED` and `variant_checked: true`. A matching short reference alone cannot establish rule agreement. |
| Agree on several rules | Pass the entire `propose_context` result as `context` to `verify_context`. Use `coordinate` with that proposal and one observation per handle. A legacy short context hash only detects drift. |
| Evaluate evidence | `variant` exposes the predicate and its limits. `check` evaluates typed inputs. `payload` validates data for the 120 cards with a data schema and returns an error for the other 497. |
| Count votes | `tally` replays an ordered binary poll against an agreed Ballot, Quorum and Vote context. The caller supplies the authenticated roster, ordered ballots, integer threshold and times. The first timely vote counts. Ties reject. |
| Create local cards | `validate` and `mint` check a candidate against the current vocabulary. `use` reports storage and `reset_session` clears search history. |

A default server keeps new cards in memory for one session. For persistence,
start it with `./sema --workspace /path/to/existing-private-directory mcp`.
Give each workspace one writer. The runtime binds append-only JSON records to
the embedded edition. Keep that directory intact. Additional cards have no
compiled rule and cannot be used in a verified rule batch. The operator alone
chooses the directory. Python SQLite stores remain separate.

## Where verification stops

The agents exchange JSON. The build pairs each exported card with the exact
Rattle source for its rule and compiles the supported Boolean and unsigned
integer expressions into Rust. Startup recomputes each v3 identity and
variant digest. A peer can supply data, never new executable code.

The rules cover 211 mechanical checks, 230 assisted checks and 176 checks
that depend on judgment. A supplied judgment or observation can be wrong.
Eleven rules specify an interpretation of ambiguous card wording. Original
card IDs and the Python vocabulary are unchanged. The [Rattle
verification guide](../verification/rattle/README.md) explains the proof
scope and how to replay the compiler. We test Rust against the same examples.
The Rattle proofs apply to the Rattle functions.

## Development checks

From the repository root, use Python 3.10+ for the comparison and verification
scripts. Both use only the standard library.

```sh
cargo fmt --manifest-path rust/Cargo.toml --check
cargo clippy --locked --manifest-path rust/Cargo.toml --all-targets -- -D warnings
./sema demo
cargo test --locked --release --manifest-path rust/Cargo.toml
python3 -B rust/tests/interop.py rust/target/release/sema
python3 -B verification/rattle/verify.py
```

The build pins the rule set and the combined Bootstrap catalog. For a new
edition, follow the repository vocabulary workflow, review the affected
rules and examples, regenerate the evidence with the full compiler, then
update the pins in `rust/build.rs` and rerun these checks. Never change a pin
just to bypass a mismatch.

## Python compatibility

Use the installed `sema` command for the Python distribution. It remains
responsible for SQLite, library installation and updates, registry and
publishing, hosted services, embedding search and the Python API. This
runtime implements local agent workflows. Before retiring a Python path,
test the replacement against the same data and clients, provide migration
and rollback for stored data, and give SDK users a supported transition.
The Rattle replay and cross-language test tools also currently use Python.
