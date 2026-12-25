# Rattle verification

Sema ships 827 typed Rattle predicates in two libraries. Each row binds a
full card ID to a function, an AnTT specification and a statement of scope.

| Library | Rules | Accepting and rejecting examples |
| --- | ---: | ---: |
| [Bootstrap](variants.jsonl) | 643 | [1,286](fixtures/predicates.jsonl) |
| [Agent Skills](skills/variants.jsonl) | 184 | [368](skills/fixtures/predicates.jsonl) |

The [Rattle agent](../../rattle/README.md) uses these 827 functions
directly. Its [Claims compiler](../../rattle/claim_rules.py) reuses the 643
Bootstrap predicates and generates 173 additional functions with AnTT
contracts. This brings the combined total to 1,000 distinct predicates.
The [full agent build](../../rattle/README.md#rebuild-and-verify) includes
these contracts, the effect library and the agent itself. The replay in
this directory checks the card libraries and pilot only.

The [first rule review](review.md) revised 190 Bootstrap and 19 skill
rules. The subsequent [word review](../../docs/guides/bootstrap-review.md)
changed 554 Bootstrap definition IDs while preserving the calculations.
The [binding history](definition-revisions.jsonl) records those changes.

The [next manual review](../../docs/guides/bootstrap-review.md) revisited
all 642 words and admitted `ObjectionWindow`. The parallel
[Claims review](../../docs/guides/claims-review.md) examined the questions
against those words. The [profile history](profile-revisions.jsonl)
records 617 changed rule digests and the new profile. Of the existing
predicates, 278 changed their calculation. The others have changes to
definition references, scope or other fields. The
[Claims manual](../../docs/manuals/claims.md) explains how to check a
particular observation and identify what remains open.
The process tests also run [Bootstrap](fixtures/regressions.jsonl) and
[skill](skills/fixtures/regressions.jsonl) regression cases.

The first 617 names come from Sema revision
`3c81b538d00181b7a7bf648930a2c319067fa92d`. The next three brought
Bootstrap to 620. A further 22 brought it to 642. The latest addition
distinguishes a standing rule for objections from a vote. The
[design manual](../../docs/manuals/vocabulary-design.md)
records the rationale and alternatives for each pattern. The
[companion](../../docs/manuals/agent-skills.md#what-entered-bootstrap)
links 16 of the first 25 additions to related workflows. The skill definitions keep their
own 0.2.0 identities. A change to a rule changes its rule digest independently
of the definition it describes.

A language model drafted expressions, scope notes and examples for the
184 skills and the first 25 Bootstrap additions. Review compared them with the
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
the same evidence offline. For the Rust agent, Rattle runs during verification.

Of the 643 Bootstrap rules, 218 check a mechanical condition, 248 require
review of a material condition, and 177 check only part of a task that
depends on judgment. One example is
[UnaidedRecallInterview](../../docs/manuals/vocabulary-design.md#unaidedrecallinterview9f10).
The order of the questions is observable. A reviewer
must still decide whether the first question suggested an answer.

## What the proof covers

> The sources in this revision are newer than the recorded compiler run.
> Until a new run is recorded, read this section as what the contracts state.
> The [offline check](#check-the-recorded-inputs-offline) stops at the difference.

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
participation inclusively and rejects ties. The current Vote card rounds
the product of eligible roster size and quorum fraction up to an integer.
Check that conversion separately before passing the threshold to the rule.
The handshake assumes
the caller supplies correct lookup and equality results. Its experimental
negotiation step also requires agreement on the executable profile.
The [smoke program](pilot/smoke/src/main.rt) calls all 12 functions and
requires exit code zero.

### How to read a passing check

Consider [Think](../../docs/manuals/vocabulary-design.md#think2c93). Its
definition asks the output to draw on the context and to claim no more
support than its premises provide. Read the definition and rule together,
then try the check.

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

The [Quorum card](../../docs/manuals/vocabulary-design.md#quorumab99)
now explicitly accepts equality. An earlier edition used “exceeds” in
its mechanism. The [pilot](pilot/src/lib.rt) implements both readings. With three
participants and a threshold of three, `quorum` returns true and
`exceeds` returns false. Each satisfies its own specification. The
Bootstrap rule counts eligible participants and accepts equality. Agents
must agree on the rule digest as well as the card ID before counting votes.

The [demo](../../rust/README.md) applies two new checks before a handoff.
[TargetBinding](../../docs/manuals/vocabulary-design.md#targetbinding3f5e) blocks a
write to item 42 in the wrong workspace. [EffectBarrier](../../docs/manuals/vocabulary-design.md#effectbarrier5a30)
holds the next step when the caller supplies an accurate count. For A, B,
C, C the correct count is three. A false count of four can pass the bare
predicate. In the signed demo, the receiver verifies and recounts readings. With independent,
timely evidence for A, B, C and D and the correct workspace, both checks
pass. The caller must establish which target each report actually concerns.

Here are three examples where a reviewer still has work to do.

| Pattern | What passing means | What still needs review |
| --- | --- | --- |
| [FreshReaderTest](../../docs/manuals/vocabulary-design.md#freshreadertest4830) | Every required question earned credit before a hint, with the same version, advance criteria and no recorded prior exposure. | Choose a suitable reader and judge each answer against the text. Assign distinct local integer labels to distinct versions. Never truncate a digest to create a label. |
| [SelectiveAidEvaluation](../../docs/manuals/vocabulary-design.md#selectiveaidevaluation4819) | The report covers paired outcomes and both held-out groups, with plausible counts of misses and unwanted activations. | Validate case selection and labels. Even an ineffective aid can have an accurate report. |
| [DependencyOrderedInterview](../../docs/manuals/vocabulary-design.md#dependencyorderedinterview67c3) | One nonempty round respects recorded prerequisites, accounts for replies and sets aside affected answers. | Find missing dependencies and judge whether the revised decisions reflect the replies. |

Each rule has a passing and a failing example. The replay script generates
35 Rattle programs that call the rules on all 1,654 examples. Each program
has a zero-exit postcondition, with a different nonzero return for each
mismatched call. It also runs the pilot smoke program. The
[Rust interoperability tests](../../rust/tests/interop.py) exercise the
same examples. The Rattle proofs do not establish correctness of Rust,
input provenance, distributed agreement or an entire workflow.

### Clause coverage

The card governs meaning. A rule can be too weak for a particular claim
or require extra evidence that the general word leaves to the caller.
Work through the [failure guide](../../docs/guides/verification-gaps.md)
and [30 replay inputs](fixtures/interpretations.jsonl) before treating a
check as a decision.

Each `sema-coverage-v2` record explicitly says
`definition_verification: "incomplete"`. Every reviewed word has at least
one open clause. This status concerns the fit of a rule to the entire
definition. A verified program can implement a partial rule exactly.
A review with every clause marked checked would still call for an
independent assessment of whether the specification captures the word.

The Rust and Rattle agents repeat the status and the full reference when
evaluating a rule. The `coverage.open_on_pass` array lists partial and
unchecked paths even on a failed check. After a failure, infer no individual
clause verdict. Older responses and unreviewed local mints can lack this
metadata. Treat them as unassessed. A review digest is edition-specific.
Upgrade the review data with its reader. Definition IDs, rule fingerprints,
the canonical card returned by lookup and signed messages exclude this status.

The [Bootstrap index](coverage.jsonl) maps 643 definitions to their rules.
The [Agent Skills index](skills/coverage.jsonl) maps 184 workflows to their
own rules. Each describes **what a pass would establish given the supplied
observations**. Reading the index runs no checks. A failed check gives no
per-clause verdict. The classifications are review judgments. Rattle proves
the function's agreement with its specification, leaving the mapping from
prose to that specification open to challenge.

Run these commands from a checkout, or call `sema_coverage` over MCP with
the same `ref` and optional `depth`.

```sh
./sema coverage Think
./sema --library agent-skills coverage '{"ref":"BehaviorTestSlices","depth":1}'
./sema coverage '{"ref":"Reason","depth":1}'
sema coverage Reason --depth 1     # Python CLI from this revision
```

In `records.Think.clauses`, each entry gives the source path, original
value, relevant input names and a note. Read the note alongside the
record's full predicate and scope.

| Status | Example from Think | What the caller still needs |
| --- | --- | --- |
| `checked` | `/preconditions/0` requires a positive context count. | Establish that the count is trustworthy. |
| `partial` | `/invariants/0` requires zero reported external writes. | Check for other ways the step could affect the world. |
| `unchecked` | `/invariants/1` says the output draws on the context and claims no more support than its premises provide. | Read the output beside the context, or obtain a derivation. |

For a failure mode, `checked` means a pass excludes that failure under
the stated assumptions. A flag supplied by an observer is only as good as
that observer. Input names identify the relevant observations. They do
not define an independently executable test for the clause.

The 4,657 entries preserve source positions. They cover one mechanism per
card, each precondition, invariant, postcondition, failure mode, parameter
and signature entry, and each data schema as one value. A compound entry
is partial if a material part remains open. The [current counts](../../docs/guides/claims-review.md)
give each clause one entry even when two clauses differ greatly in
importance. These counts cannot
measure the probability that a task succeeded. The separate payload
validator handles schemas. The [skills manual](../../docs/manuals/agent-skills.md) shows what the
rule covers for each of the 552 workflow, completion and failure clauses.
Of those, 117 are checked on the supplied inputs, 422 partial and 13
unchecked. The 111 direct skill links are independent of the Bootstrap graph.

### When a decision depends on another rule

At depth zero, a record lists all direct links with relation, alias, full
target ID, rule digest and `status: "separate"`. Depth one adds each linked
record once. Larger depths follow further links. The 1,556 links include
`accepts`, `yields`, `references`, `composes_with` and `extends`. Inspect the
links at the depth limit too. Following a link never executes its rule.

[Reason](../../docs/manuals/vocabulary-design.md#reasonfeb6) references
the definition of Think. Compare the bindings in these two proposals.

```sh
./sema propose_context '{"refs":["Reason"]}'
./sema propose_context '{"refs":["Reason","Think"]}'
```

Only the second proposal binds the Think rule. Include each rule the
decision relies on and supply its observations. If the task requires a
valid inference, neither proposal supplies a derivation.

On a native check, `result_scope: "predicate_only"` limits the result
to the supplied observations. In a coordination batch, look at each
check's `direct_dependencies.included` and `direct_dependencies.separate`.
The former names other predicates run in the batch. The latter names those
left out. The caller must establish that any two reports refer to the same
operation and that their evidence is consistent.

### Updating coverage without changing identities

Each review index has a separate SHA-256 pin. It contributes no bytes to the
card, rule, catalog roots or handshake. Peers that agree on a rule can
have different reviews. If local policy requires a particular review,
check that pin independently.

For a review correction, edit the corresponding compact UTF-8 line in
`coverage.jsonl` or `skills/coverage.jsonl`. Keep rows ordered by handle.
Review the clause against
the original text, typed inputs and predicate. Try to produce a passing
case that violates the claimed condition. If one exists under the stated
assumptions, narrow the claim. Update the reviewed digest in
[`coverage.py`](../../src/sema/core/coverage.py) and
[`build.rs`](../../rust/build.rs), then run the offline check and
`python3 -B -m unittest verification.rattle.test_clause_coverage`.
For skill reviews also run `python3 scripts/generate_design_manual.py`.
The verifier checks source values, bindings, input names, direct links
and the reviewed bytes. It cannot decide whether a review is sound.

A stronger check for the same definition changes the rule digest and
requires fresh compiler evidence. Existing card IDs stay stable. To see
how many IDs would change if the definition itself changed, run
`python3 scripts/audit/fan_in.py cascade Think` in the source checkout.
In this edition Think has 231 direct or indirect dependents, so the total
including Think is 232. This count follows ordinary dependencies only.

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
records SHA-256 values from the Linux compiler run. The current catalog
and compiled sources must match this receipt directly. Independently,
[the history reader](definition_history.py) restores prior rule fields and
examples, verifies the exact preceding edition, then reverses the earlier
definition migration. Neither reconstructed catalog can satisfy the
current compiler check. Offline verification detects drift. Executing
examples, rebuilding proofs and authenticating the record are separate steps.

To produce a candidate receipt for revised sources, use an empty output
location outside the checkout on the Linux build host. The
[recorder](record.py) builds the card rules, executes their example programs
and requires each deliberate mutation to fail before writing either file.
Review both files and rerun the independent agent build before adopting them.

```sh
python3 verification/rattle/record.py --archive /path/to/rattle.tar.gz \
  --compiler /path/to/rattle-compiler --output /path/to/new-rule-receipt
```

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
with its verdict and runs it. Then it compares all outputs with the 216
recorded digests.

The optional `--negative` step negates all function bodies together while
keeping the specifications fixed. This revision has 827. The recorded run
covers an edition with 826, and its compiler rejected each by name on its own
proof obligation. Replay requires one such diagnostic for every function. An
unrelated build failure cannot satisfy this check.
Changes to a rule require fresh review and new compiler evidence.
