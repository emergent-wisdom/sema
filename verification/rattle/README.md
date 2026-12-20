# Rattle verification

Sema ships 826 typed Rattle predicates in two libraries. Each row binds a
full card ID to a function, an AnTT specification and a statement of scope.

| Library | Rules | Accepting and rejecting examples |
| --- | ---: | ---: |
| [Bootstrap](variants.jsonl) | 642 | [1,284](fixtures/predicates.jsonl) |
| [Agent Skills](skills/variants.jsonl) | 184 | [368](skills/fixtures/predicates.jsonl) |

The original 617 Bootstrap rows and examples retain their bytes from
the first verification and their card IDs from Sema revision
`3c81b538d00181b7a7bf648930a2c319067fa92d`. Eleven rows document interpretations of
ambiguous wording in `corrected_rule`. The next three rows brought Bootstrap to 620.
All 620 rows and their examples retain their original bytes. The last 22
follow in alphabetical order. The [design manual](../../docs/manuals/vocabulary-design.md)
records the rationale and alternatives for each pattern. The
[companion](../../docs/manuals/agent-skills.md#what-entered-bootstrap)
links 16 of the 25 additions to related workflows. The skill definitions keep their
own 0.2.0 identities. A change to a rule changes its rule digest independently
of the definition it describes.

Fable 5.2 on Extra drafted expressions, scope notes and examples for the
184 skills and the 25 Bootstrap additions. Review compared them with the
source cards, challenged acceptance of missing or inconsistent evidence
and revised the tests before translation into typed contracts. The
[companion](../../docs/manuals/agent-skills.md#where-judgment-is-essential)
identifies the 21 outcomes that require judgment even when every process
check passes. Another 98 skills need review of a material condition, and
65 have a directly measurable core result given trustworthy observations.

## From the manual to a running agent

The manual describes the decision in words. Each rule names its card by
full ID and declares typed observations. Its own digest covers the
function, specification, input types and scope. A caller can inspect both
identities with `./sema variant EffectBarrier`. The [Rust build](../../rust/build.rs)
checks the pinned set and compiles the supported Boolean expressions
directly into the executable. Agents exchange JSON over MCP and can check
the same evidence offline. Rattle runs during verification.

Of the 642 Bootstrap rules, 219 check a mechanical condition, 246 require
review of a material condition, and 177 check only part of a task that
depends on judgment. Among the 22 latest additions, eight are mechanical,
13 need review, and [UnaidedRecallInterview](../../docs/manuals/vocabulary-design.md#unaidedrecallinterview4bf5)
depends on judgment. The order of the questions is observable. A reviewer
must still decide whether the first question suggested an answer.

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

### How to read a passing check

Consider [Think](../../docs/manuals/vocabulary-design.md#think5177). Its
definition requires the conclusion to follow from the context. Read the
definition and rule together, then try the check.

```sh
./sema resolve '{"ref":"Think"}'
./sema check '{"ref":"Think","inputs":{"n_context_items":3,"n_output_items":1,"n_external_writes":0}}'
```

The check passes. Change the write count to one and it fails. Replace a
sound conclusion with nonsense and keep the counts fixed, and the result
stays the same. The function never sees the conclusion. This is why the
runtime returns the scope and classifies this rule as `judgment`.

Use `variant.kind` and `variant.scope` on the resolved record. A plain
`lookup` returns the card alone. A direct check repeats `kind` and
`scope`, as does each entry in a coordination result's `checks` array.
Read these even on `PASS`. Leave a required claim unresolved if it falls
outside the rule and you have no other evidence for it.

The [Quorum card](../../docs/manuals/vocabulary-design.md#quorum2a33)
describes a minimum in its gloss and uses “exceeds” in its mechanism.
The [pilot](pilot/src/lib.rt) implements both readings. With three
participants and a threshold of three, `quorum` returns true and
`exceeds` returns false. Each satisfies its own specification. The
Bootstrap rule counts eligible participants and accepts equality. Agents
must agree on the rule digest as well as the card ID before counting votes.

The [demo](../../rust/README.md) applies two new checks before a handoff.
[TargetBinding](../../docs/manuals/vocabulary-design.md#targetbinding11c2) blocks a
write to item 42 in the wrong workspace. [EffectBarrier](../../docs/manuals/vocabulary-design.md#effectbarrier5a30)
keeps the next step waiting when the four reports are A, B, C, C. The
caller counts only three distinct required effects. With independent,
timely evidence for A, B, C and D and the correct workspace, both checks
pass. The caller must establish which target each report actually concerns.

Here are three examples where a reviewer still has work to do.

| Pattern | What passing means | What still needs review |
| --- | --- | --- |
| [FreshReaderTest](../../docs/manuals/vocabulary-design.md#freshreadertest4262) | Every required question earned credit before a hint, with the same version, advance criteria and no recorded prior exposure. | Choose a suitable reader and judge each answer against the text. Assign distinct local integer labels to distinct versions. Never truncate a digest to create a label. |
| [SelectiveAidEvaluation](../../docs/manuals/vocabulary-design.md#selectiveaidevaluation3794) | The report covers paired outcomes and both held-out groups, with plausible counts of misses and unwanted activations. | Validate case selection and labels. Even an ineffective aid can have an accurate report. |
| [DependencyOrderedInterview](../../docs/manuals/vocabulary-design.md#dependencyorderedinterview6920) | One nonempty round respects recorded prerequisites, accounts for replies and sets aside affected answers. | Find missing dependencies and judge whether the revised decisions reflect the replies. |

Each rule has a passing and a failing example. The replay script generates
35 Rattle programs that call the rules on all 1,652 examples. Each program
has a zero-exit postcondition, with a different nonzero return for each
mismatched call. It also runs the pilot smoke program. The
[Rust interoperability tests](../../rust/tests/interop.py) exercise the
same examples. The Rattle proofs do not establish correctness of Rust,
input provenance, distributed agreement or an entire workflow.

### When a decision depends on another rule

[Reason](../../docs/manuals/vocabulary-design.md#reason81ec) references
the definition of Think. Compare the bindings in these two proposals.

```sh
./sema propose_context '{"refs":["Reason"]}'
./sema propose_context '{"refs":["Reason","Think"]}'
```

Only the second proposal binds the Think rule. Include each rule the
decision relies on and supply its observations. If the task requires a
valid inference, neither proposal supplies a derivation.

A stronger check for the same definition changes the rule digest and
requires fresh compiler evidence. Existing card IDs stay stable. To see
how many IDs would change if the definition itself changed, run
`python3 scripts/audit/fan_in.py cascade Think` in the source checkout.
The 642-card edition has 254 direct or indirect dependents, so the total
including Think is 255. This count follows ordinary dependencies only.

## Check the recorded inputs offline

From the repository root, run with Python 3.10 or later.

```sh
python3 verification/rattle/verify.py
```

This uses only the standard library and writes no build files. It checks the
two sets of variants and examples, card IDs, variant digests, the output
manifest, expected mutation names and the exact sources reconstructed from
`rattle` and `specification` in row order. Each group of up to 24 functions
forms a library with a shared proof tactic. [verified.json](verified.json)
records SHA-256 values derived from the previous Linux run. The offline check
detects drift against that record. It does not execute examples, rerun the
compiler or authenticate the record itself.

For each package, the verifier sorts workspace-relative paths and hashes the
concatenation of lines of the form `<file SHA-256>  <path>\n` using lowercase
hex, two spaces, forward slashes and LF. The same convention covers the set of
35 mutated source files and the [216 outputs](outputs.sha256) under
`bazel-bin/`. The digest of rejected names covers their ASCII function names
in sorted order with a newline after each. A variant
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
Replay checks the theorem, typing and contracts for each of the 35 rule
libraries and the pilot. For each of the 36 programs it checks the
executable, theorem and verdict, compares the executable byte for byte
with its verdict and runs it. The original build and a fresh replay from
the pinned Git revision on x86-64 Linux agreed on all 216 output digests.

The optional `--negative` step negates all 826 function bodies together
while keeping the specifications fixed. The recorded compiler rejected
each by name on its own proof obligation. Replay requires the same set of
826 diagnostics. An unrelated build failure cannot satisfy this check.
Changes to a rule require fresh review and new compiler evidence.
