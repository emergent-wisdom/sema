# Sema for Rattle

The Rattle agent runs on x86-64 Linux with AVX2. It shares the 643
Bootstrap words, 184 Agent Skills, clause reviews and 816 Claims of the
[primary Rust agent](../rust/README.md). Both speak JSON over stdio MCP.
Programs are compiled locally. Peers exchange references and evidence.

## Try the standalone agent

In the unpacked agent directory run the local demo. It uses no Python,
Rust toolchain, network service, model, credentials or signing keys.

```sh
./sema-rattle-core demo
./sema-rattle-core --library claims demo
./sema-rattle-core claims Brakefade
./sema-rattle-core --library claims lookup RollbackSlower
./sema-rattle-core --library claims review CacheProfile
```

The demo checks one accepting and one rejecting example for each of the
643 Bootstrap cards and 184 Agent Skills. A mismatch exits nonzero. Read
the limits of a rule before acting on its result.

```sh
./sema-rattle-core coverage Brakefade
./sema-rattle-core coverage '{"ref":"FractalIntelligence","depth":1}'
./sema-rattle-core variant EffectBarrier
./sema-rattle-core check '{"ref":"Quorum","inputs":{"n_members":5,"n_initial_k":3,"n_current_k":3,"n_participants":3}}'
./sema-rattle-core --library agent-skills variant BehaviorTestSlices
./sema-rattle-core --library agent-skills coverage '{"ref":"BehaviorTestSlices","depth":1}'
```

Try changing `n_participants` to 2. A valid input that misses quorum gives
`predicate_result: false`. A missing input produces an error.

When you only know the situation, try
`./sema-rattle-core search '{"query":"keeping someone company","limit":3}'`,
then `./sema-rattle-core lookup Care`. Follow the
[same steps as the Rust agent](../rust/README.md#find-a-word) to compare
nearby words and inspect what matched.

Look for `definition_verification: "incomplete"` on both outcomes.
Use the card for meaning. `coverage.open_on_pass` lists the clause paths
that remain open even after a pass. A failure grants no individual
clause verdict. See [30 failure cases](../docs/guides/verification-gaps.md)
for ways the check and the word can diverge.

Keep the data files beside the executable. It checks the selected catalog
and its reviews against compiled digests before serving any requests.
The demo checks the example digests too. To start a local, read-only MCP
server, point your client at the executable with argument `mcp` and set
`SEMA_DISABLE_MINT=true`.

```sh
SEMA_DISABLE_MINT=true ./sema-rattle-core mcp
```

Retain the license and notices when redistributing the package. The
Unicode tables used by Sema have a separate notice in
`notices/sema/unicode/LICENSE` alongside the Rattle library notices.

Without that flag, Bootstrap supports in-memory additions or an existing
private directory selected by `--workspace DIR`. Local additions carry
no compiled rule or clause review. Agent Skills and Claims are read-only. Network
publishing, the hosted service and Python's SQLite workflows stay separate.

## Choose a claim

Claims are optional. Start the server with `mcp --with-claims` to offer
`sema_claims` and `sema_replay_claim`. They let a receiver pin a definition,
a claim and the reviewed link between them. The 877 links support both
directions of lookup. To use Claims independently, run
`./sema-rattle-core --library claims help` for the read-only CLI.

For example, the cost of stopping a process can increase while its
capacity stays constant. The rollback time may be unknown. Ask each
question separately. A missing measurement leaves an answer `unresolved`
unless the other inputs settle the expression. A stale ID, a bad link
or an invalid type is an error. Read the [Claims manual](../docs/manuals/claims.md)
before using a `supported` or `contradicted` result in a decision.

## The Fourth Clamp

Run this from the source checkout after building the agent below. The
optional signed path uses Python 3 and PyNaCl for Ed25519 verification.
On Ubuntu 24.04 the package is `python3-nacl`. The Rust launcher uses
Cargo and a Rust 1.85+ toolchain on its first build.

```sh
./sema demo fourth-clamp --rattle .local-work/rattle-agent/sema-rattle
```

From the combined Linux package, run
`./sema demo fourth-clamp --rattle ./sema-rattle` without Cargo.

The Rust driver starts two independent MCP servers with the same fresh
operator policy. The ship is Rust and Nell, the tug, runs the compiled
Rattle agent. Simulated sensors sign readings. Signing keys remain with
the simulation. The peers compare full identities and the rule digest.

| Evidence | Decision |
| --- | --- |
| A, B, C, C | Hold. Only three distinct clamps are confirmed. D is missing. |
| C relabeled as D | Reject the packet because the signature fails. |
| A, B, C, D | All four readings pass the simulated check. |

Both agents first replay `EffectsCountedOnce` on the ship's reported
numbers. That answer is supported. A recount of A, B, C, C contradicts
it. When the fourth reading arrives, the recount supports it. The
separate signed evidence protocol establishes which readings earn credit
under the local policy. An action still requires authorization.

Pass a trusted local executable as the partner. Checking the MCP server
name detects an accidental second Rust peer. It cannot authenticate an
untrusted program. This simulation never operates machinery.

### Where trust enters

For your own [signed readings](../docs/guides/signed-evidence.md), use
`sema-rattle mcp` with a trusted local `SEMA_EVIDENCE_POLICY`. The
[launcher](sema-rattle) opens private pipes to the core. It answers only
public-key validity and signature checks on the exact message bytes from
Rattle. It does not interpret packets or choose the verdict. The Rust agent
uses ed25519-dalek independently. Missing verification support, an invalid
policy or an invalid signature prevents an all-clear. A peer cannot supply
its own trust policy through MCP.

The [Rattle receiver](src/evidence.rt) checks the policy digest, card and
variant bindings, run, target, source, time window and signatures. It
derives the rule inputs locally. Acknowledgements earn no credit. Repeating
a reading cannot fill another slot. A contradictory reading blocks credit
for that slot in either order. The receiver checks the claimed count as
well as the compiled `EffectBarrier` predicate.

A valid signature ties bytes to a key. The operator still has to trust the
sensor, its physical placement, the configured keys, the clock and the host.
A packet can omit observations. Independent verification here covers the
readings received under the local policy and gives no guarantee that a
sensor observed the physical world correctly.

## What the proof covers

The [recorded run](verified.json) checked the 1,000 predicates and the
three functions that govern the effect gate. It rejected each of the
1,000 negated predicates and all three deliberately broken gate functions.
Two Linux builds produced the same 270 outputs byte for byte.

* The [827 card rules](../verification/rattle/README.md) are total functions with
  AnTT postconditions. Both runtimes use the same definitions, rule hashes,
  input types and example sets. The Rattle agent calls the compiled Rattle
  functions directly. It never evaluates source supplied by a peer.
* Of the [816 Claims](../libraries/claims/README.md), 643 call the existing
  Bootstrap predicates. [The other 173](claim_rules.py) compile into separate
  total functions with AnTT contracts. That gives 1,000 distinct predicates
  across the three libraries. On complete inputs the agent calls the
  compiled function directly. On incomplete
  inputs it uses three-valued logic. The [Lean check](../libraries/claims/equivalence.py)
  compares all 816 compiled formula trees with their mathematical
  expressions. A proof about that model does not certify the parsers,
  the implementation of the evaluator or the observations.
* The [effect contracts](effects/src/lib.rt) and their
  [AnTT specifications](effects/specs/Lib.antt) cover the effect state
  transitions and release gate. A [loop invariant](effects/proofs/Invariants.antt)
  ties the actual scan to the list specification. An empty list or a
  single uncredited slot anywhere in the list blocks release, even if the
  counts agree. Authentication, assigning a reading to the correct slot,
  clocks and JSON parsing are outside these contracts.
* The rest of the [agent](src/main.rt) uses Rattle's Rust dialect. The
  compiler checks the executable under its stated assumptions. There is
  no end-to-end functional proof of the whole application. The Rust and
  Python programs, OS and signature libraries are outside this proof.
* Definitions and their clause reviews have independent hashes. The 643
  Bootstrap reviews describe 4,657 clauses and 1,556 links. Consult the
  [Claims review](../docs/guides/claims-review.md) for updated counts and
  limits. A dependency link does not imply a successful check of
  that dependency. The [184 skills](../docs/manuals/agent-skills.md) have a
  separate index of 552 clauses and 111 links. Each skill has a reviewed
  mechanism, completion criterion and failure mode. Across these reviews
  117 clauses are checked on supplied inputs, 422 are partial and 13 are unchecked.

A successful example checks a particular input. A proof establishes a
rule's stated contract. Neither decides whether the specification captures
the whole meaning of the word. For example, FractalIntelligence has four
partial clauses and two unchecked clauses.

The latest [word review](../docs/guides/bootstrap-review.md) changed 602
of the previous 642 definition IDs. The [Claims review](../docs/guides/claims-review.md)
changed 447 of the previous 815 Claim IDs. A further word and Claim cover
`ObjectionWindow`. Consult the [profile history](../verification/rattle/profile-revisions.jsonl),
[Claim revisions](../libraries/claims/revisions.jsonl) and
[earlier revisions](../verification/rattle/review.md) before exchanging
packets with a previous version. Renegotiate changed bindings.

## Rebuild and verify

From the repository root, check the recorded inputs offline with Python
3.10+ and the standard library. These commands do not run the compiler.

```sh
python3 -B rattle/build.py
python3 -B rattle/tests/test_build.py
```

For the full check, use an x86-64 Linux host with AVX2, Bazel 9.3.1, Git,
tar, a C/C++ toolchain and executable temporary storage. Review the
[pinned compiler and trust assumptions](../verification/rattle/README.md#replay-the-compiler-checks).
This build uses a community-built compiler at the recorded SHA-256.
Supply the inner `rattle/` directory of the pinned checkout and a fresh
output directory. No proof cache from the compiler distribution is used.

```sh
python3 -B rattle/build.py \
  --rattle /path/to/checkout/rattle \
  --compiler /path/to/rattle-binary \
  --negative --output .local-work/rattle-agent \
  --proofs .local-work/rattle-proofs
```

The alternative `--archive PATH` accepts the pinned GitHub source tarball
for revision `3237c1496bb7566637d2bacf51c67d8c984d4e56`. Its digest is
checked before extraction. Both paths reconstruct the 35 card libraries,
eight extra Claims libraries, pilot, 44 executable tests, effect library
and agent. The build compares 216 original outputs, 48 extra Claims outputs
and six agent and effect outputs against the recorded digests. The optional
`--proofs` directory includes all 270 outputs, both receipts and `SHA256SUMS`.
The negative run changes all 1,000 predicate bodies and requires an individual
proof failure for each. It also checks that the compiler rejects three deliberate errors
in the effect library, one each in acknowledgement handling, contradiction
handling and the final scan. A crash or unrelated error cannot count as success.

For a reviewed change to the agent, `--record --negative` writes a candidate
`verified.json` to the new output directory. Review the changes, run the
interop tests and reproduce the build before updating the
[checked-in receipt](verified.json). Hashes detect drift relative to a
trusted checkout. They cannot establish who produced the checkout.

To share the proof outputs, name the exported directory `proofs` or
rename the root when creating the archive. From a trusted checkout
compare the archive with both receipts without running any enclosed file.

```sh
python3 -B rattle/build.py
python3 -B rattle/check_proofs.py /path/to/sema-rattle-proof-outputs.tar.gz
```

This verifies the bytes against the recorded build. A fresh compiler
run is needed to reproduce the proofs and the negative tests.

## Test real processes

Use Python 3.12 with `cryptography>=40` for the independent issuer,
`jsonschema>=4` for payload tests and PyNaCl for the signature channel.
From the repository root run

```sh
cargo build --manifest-path rust/Cargo.toml --release --locked
agent="$PWD/.local-work/rattle-agent/sema-rattle"
native="$PWD/rust/target/release/sema"
python3 -B rattle/tests/distribution.py "$agent"
for peer in "$native" "$agent"; do
  python3 -B rust/tests/interop.py "$peer"
  python3 -B rust/tests/repaired_rules.py "$peer"
  python3 -B rust/tests/evidence.py "$peer"
  python3 -B rust/tests/payloads.py "$peer"
  python3 -B libraries/claims/tests/interop.py "$peer"
done
python3 -B rattle/tests/claims.py "$native" "$agent"
python3 -B rattle/tests/peers.py "$native" "$agent"
```

The mixed suite compares every card rule, both catalogs and clause
indexes, changed rule digests, examples and shared contexts. It also
compares 81 voting scenarios and sends signed packets in both directions.
The Claims suite compares all 877 links, including missing and boundary
values. Both peers must refuse stale and mixed references. The interop
suite also varies one observation at a time and withholds decisive
inputs. Use the `review` command above to read the examples and
assumptions behind a particular rule.
These are deterministic tests of the programs, independent of any model.
