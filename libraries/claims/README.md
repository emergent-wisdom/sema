# Sema Claims

Check a precise statement against observations. Each claim has its own identity.
The optional [mapping](bootstrap.jsonl) connects a particular statement to
one or more exact [Bootstrap definitions](../../data/vocabulary/). The words
remain usable without Claims.

The research catalog contains 816 claims. Of these, 643 express the scoped
Bootstrap predicates and 173 address additional questions. There are 877
reviewed links. 179 words have multiple claims and 44 claims link to more
than one word. The catalog keeps all translations for reproducible comparisons.
Select zero, one or several questions for a decision. A link alone says
nothing about whether the question is useful in your workflow.
An independent claim requires no Rattle installation.

The [Rust](../../rust/README.md) and [Rattle](../../rattle/README.md)
agents offer the same `sema_claims` and `sema_replay_claim` tools when an
operator starts Bootstrap with `mcp --with-claims`. Both also provide a
read-only `--library claims` CLI.

From the repository root, try the example and look up both directions.

```sh
./sema --library claims demo
./sema claims Brakefade
./sema --library claims lookup RollbackSlower
./sema --library claims check '{"claim":"NoExternalWrites","inputs":{"n_external_writes":0}}'
```

As a standalone Rust library this directory needs no Bootstrap database,
Python, Rattle or Lean at runtime. Build it with Rust 1.85+ and Cargo.

```sh
cargo run --locked --release --manifest-path libraries/claims/Cargo.toml -- stats
cargo test --locked --release --manifest-path libraries/claims/Cargo.toml
```

[Read the Claims manual](../../docs/manuals/claims.md) before relying on an
answer, publishing a rule or reviewing a link. The [manifest](manifest.json)
pins the [catalog](claims.jsonl) and the mapping separately. A `Profile`
is a translation of a scoped rule. It can leave central aspects of the
definition open.

Read the [five tests](../../docs/manuals/claims.md#five-tests-for-a-useful-claim)
for a specific claim with either agent or in the source checkout. The [reviews](reviews.jsonl)
give example observations, possible misunderstandings and the evidence
needed for each use. They are editorial guidance and do not change the
identity of a rule or word.

The [review report](../../docs/guides/claims-review.md) explains the changes
in edition 0.2.0. Use the [revision list](revisions.jsonl) to locate a
previous rule ID or binding. Resolve a fresh link before replaying. An
old request can describe different units or a smaller population.

```sh
./sema --library claims review BeamSearchProfile
python3 -B libraries/claims/verify.py --review BeamSearchProfile
```

## Check the edition

Run in the source checkout. The first command checks identities, clause
paths and review coverage. Build the native agent, then run both the
compiler examples and the review cases over its protocol. The
last uses Lean to compare all 816 compiled formula trees to their AnTT specifications.

```sh
python3 -B libraries/claims/verify.py
cargo build --locked --release --manifest-path rust/Cargo.toml
python3 -B libraries/claims/tests/interop.py rust/target/release/sema
python3 -B libraries/claims/equivalence.py
```

[Input pairs](tests/input-pairs.jsonl) exercise each observation separately.
Under each field name the first array gives a supporting observation in
declaration order. Replace just that field with the following value to
get a contradiction. Omit it and the same question must stay unresolved.
The interop test repeats these checks on either agent. These are synthetic
inputs for testing the calculation. Use the review for realistic examples
and the source records needed in an actual decision.

The [full Rattle build](../../rattle/README.md#rebuild-and-verify) checks
643 existing predicates and 173 additional Claims functions. Its
[comparison suite](../../rattle/tests/claims.py) tests both agents across
all 877 bindings. Neither a proof of a predicate nor a valid
binding certifies a report about the outside world.
