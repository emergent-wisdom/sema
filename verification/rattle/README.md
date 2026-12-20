# Rattle verification

Each row of [variants.jsonl](variants.jsonl) pairs one Bootstrap ID with a
typed Rattle predicate, an AnTT specification and a statement of scope. The 617
rows use the original IDs at Sema revision
`3c81b538d00181b7a7bf648930a2c319067fa92d`. Eleven rows include a
`corrected_rule` explaining an interpretation of ambiguous or inconsistent
wording. These choices do not change the vocabulary.

## What the proof covers

Every predicate is total and its return value must equal its AnTT specification
for every input of the declared types. Both were generated from the same
reviewed expression. A mistaken interpretation can survive on both sides.
Read the row's `scope` before using its result. For example, CiteBack can
check passage identity and require a support flag. A reviewer still needs to
decide whether the passage actually supports the claim.

The [pilot](pilot/src/lib.rt) has 12 functions with separate
[specifications and lemmas](pilot/specs/). These cover binary voting, quorum,
a two-slot queue, a two-party write lock, citation checks and the handshake.
For example, the vote model uses a fixed positive integer threshold, counts
participation inclusively and rejects ties. Converting Vote's fractional
parameter to that integer requires an external policy. The handshake assumes
the caller supplies correct lookup and equality results. Its experimental
negotiation step also requires agreement on the executable profile.
The [smoke program](pilot/smoke/src/main.rt) calls all 12 functions and
requires exit code zero.

The native Rust runtime is tested for conformance. The
[1,234 examples](fixtures/predicates.jsonl) give one accepting and one rejecting
observation per predicate. The Rattle proofs do not establish correctness of
the Rust code, input provenance, distributed agreement or an entire card's
natural-language meaning.

## Check the recorded inputs offline

From the repository root, run with Python 3.10 or later.

```sh
python3 verification/rattle/verify.py
```

This uses only the standard library and writes no build files. It checks the
two JSONL files, each variant digest, and the exact sources reconstructed from
`rattle` and `specification` in row order. Each group of up to 24 functions
forms a library with a shared proof tactic. [verified.json](verified.json)
records SHA-256 values derived from the previous Linux run. The offline check
detects drift against that record. It does not execute examples, rerun the
compiler or authenticate the record itself.

For each package, the verifier sorts workspace-relative paths and hashes the
concatenation of lines of the form `<file SHA-256>  <path>\n` using lowercase
hex, two spaces, forward slashes and LF. The same convention covers the set of
26 mutated source files and the set of 84 outputs under `bazel-bin/`. A variant
digest covers the compact UTF-8 JSON object in stored key order. Preserve LF
line endings when checking out these files.

## Replay the compiler checks

Use an x86-64 Linux host with AVX2, Bazel 9.3.1, Git, tar, a C/C++ toolchain
and an executable temporary filesystem with room for a full build. Supply a
Git checkout of [Rattle at the pinned revision](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56)
and the matching Linux compiler. Pass the inner `rattle/` directory.

```sh
python3 verification/rattle/verify.py \
  --rattle /path/to/checkout/rattle \
  --compiler /path/to/rattle-binary \
  --negative
```

The compiler defaults to `build/rattle` inside the supplied directory.
The recorded run used a [community compiler build](https://github.com/Decryptu/rattle-prebuilt/releases/tag/build-3237c1496).
The script checks its exact SHA-256 before use. Review that trust decision
and [Rattle's assumptions](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md)
before running it. The script exports the pinned Git commit to a temporary
workspace and supplies no packaged proof cache. Bazel may fetch its own
dependencies. Sandboxed build actions use `--sandbox_default_allow_network=false`.

The recorded Linux builds used `--define checked=off`, which
[disables importing packaged results](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/bazel/checked.bzl).
Two builds agreed on all 84 retained outputs. Replay checks the theorem,
typing and contracts for each of the 26 rule libraries and the pilot, plus the
smoke executable, theorem and verdict. It checks the executable byte for byte
against its verdict and runs it.

The optional `--negative` step negates all 617 function bodies together while
keeping the specifications fixed. The recorded compiler rejected each by name
on its own proof obligation. Replay requires the same 617 diagnostics. An
unrelated build failure cannot satisfy this check. Changes to a rule require
fresh review and new compiler evidence.
