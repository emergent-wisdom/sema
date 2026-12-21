# Sema Claims

Check a precise statement against observations. Each claim has its own identity.
The optional [mapping](bootstrap.jsonl) connects a particular statement to
one or more exact [Bootstrap definitions](../../data/vocabulary/). The words
remain usable without Claims.

The first edition contains 815 claims. Of these, 642 express the scoped
Bootstrap predicates and 173 address additional questions. There are 876
reviewed links. 179 words have multiple claims and 44 claims are useful
under more than one word. An independent claim requires no Rattle installation.

The [Rust](../../rust/README.md) and [Rattle](../../rattle/README.md)
agents expose the same `sema_claims` and `sema_replay_claim` tools in
Bootstrap mode. Both also provide a read-only `--library claims` CLI.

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

## Check the edition

Run in the source checkout. The first command checks identities and clause
paths. The second runs the examples over the native agent protocol. The
last uses Lean to compare all 815 compiled formula trees to their AnTT specifications.

```sh
python3 -B libraries/claims/verify.py
cargo build --locked --release --manifest-path rust/Cargo.toml
python3 -B libraries/claims/tests/interop.py rust/target/release/sema
python3 -B libraries/claims/equivalence.py
```

The [full Rattle build](../../rattle/README.md#rebuild-and-verify) checks
642 existing predicates and 173 additional Claims functions. Its
[comparison suite](../../rattle/tests/claims.py) tests both agents across
all 876 bindings. Neither a proof of a predicate nor a valid
binding certifies a report about the outside world.
