# Bootstrap after the 642-word review

Two agents ask whether they can undo a release. One has a receipt showing
that deployment stopped. The other needs evidence that the earlier state
was restored. Both agents can agree on the definition of `Rollout` and
still need different answers.

```sh
./sema lookup Rollout
./sema claims Rollout
./sema coverage '{"ref":"Rollout","depth":1}'
```

The [vocabulary manual](../manuals/vocabulary-design.md) governs the word.
The [Claims manual](../manuals/claims.md#what-did-the-operator-release)
shows a stopped run in which one recovery action failed. Check the
original log before relying on any reported count.

## What changed

We reviewed every definition in the 642-word candidate, including the 25
additions since 0.11.0. No words were added or retired in this review.
We read each word against its intended contexts, tried cases that could
break it, checked the roles of the referenced words and compared the
result with the manual and executable rule. A separate reading by Fable
5.2 on Extra supplied a second set of scenarios and objections. The
[review method](review-method.md) and the [design commentary](../../data/design_critique.json)
explain how to evaluate a proposed repair. A recommendation alone did
not decide an edit.

| Editorial decision | Words | What it means |
|---|---:|---|
| Revised definition | 468 | A change to a hashed field, including clarifications, narrower obligations removed, corrected roles and repaired schemas. |
| Commentary only | 76 | The existing contract survived the examples. The manual needed correction or clarification. |
| Retained | 98 | The review supported the existing wording. |

These are decisions about wording. They measure neither the number of bugs
nor the percentage of meaning proved. A second count tracks identity.
Alongside the 468 direct changes, 86 words acquired new IDs solely because
their dependencies changed. Of these 86, 46 also had commentary updates.
That makes **554 changed IDs and 88 stable IDs**. Seven revised children
were reviewed against exact new parents.

| Parent | Specializations |
|---|---|
| Task | BoundedTask |
| Lock | Mutex |
| PolymorphicSolver | OptimisticSolver, RigorousSolver |
| Interpret | RequestFraming |
| Monitor | RolloutWatch |
| ConceptualDecomposition | SolverDecomposition |

The review also corrected category placement and navigation links.
Navigation metadata and commentary live outside the definition hash.
The [packaged graph](../../data/graph.json) now follows the same exports.
Its 1,556 directed links include 13 exact specializations. A child can
also reference its parent in a separate role. Use the edge's `relation` to
distinguish them.
Use [the revision table](../../verification/rattle/definition-revisions.jsonl)
to compare the full earlier and current definition and variant IDs.
`change` distinguishes a direct revision from a dependency update.
The pre-review snapshot is `e2df747b`.

There is a limit to the evidence for breadth. In 31 entries the prior
manual gave no explicit list of requirements shared by every context.
We used the existing tensions, tradeoffs, critique and examples for those
decisions. A newly invented intersection would only confirm the reviewer's
own assumptions. The manual preserves these gaps. For example, `ReAttempt`
names a repeated call after a delay. A caller still needs a reason to
believe that repeating an operation with side effects is safe.

## Where a narrower question helps

| Word | What the receiver needs to distinguish |
|---|---|
| `Brakefade` | A decline in control needs a comparable objective. Control cost can rise while capacity and availability hold. Its unchanged definition now has five questions, including `RollbackSlower`. A true warning is a reason to investigate. |
| `FractalIntelligence` | Each node must expose Manifest and Execute and declare support for Consult, Verify and Feedback. The expanded-run profile requires five successful probes per node. A solver with only the required operations can fail that profile. Check `SolverProfile` per node and inspect global constraints through each handoff. |
| `Quorum` | Three eligible participants meet a threshold of three, even if all vote against the motion. The word prohibits lowering the threshold. The fixed-threshold profile can also reject a rise. Establish which policy applies before voting. |
| `Budget` | A ledger can balance even when spending violates local policy. `NetBalanceWithOverdraft` addresses accounting. `DebitAdmissible` addresses a strict policy. Reconcile all inflows and outflows in one unit. |
| `FailClosed` | A guard can correctly deny further work while an earlier attempt still has unresolved effects. Record them. Check required recovery before declaring cleanup complete. |
| `HeldRelease` | A finite window may exceed a day. Agree on the clock, start and exact deadline. A matching submission after expiry cannot override the return obligation. |
| `Rollout` | After a terminal trigger, an authorized release from PAUSE resumes only the outstanding cleanup, recording and freeze. It cannot authorize forward work. The deployment chooses who can release the pause, when and how. TERMINATE and EMERGENCY retain their own rules. |

Read [thirty misunderstandings](verification-gaps.md) for both directions
of error. An insufficient check can pass and a stricter one can reject a
valid use. A failed required check keeps the dependent action on hold.

## Move an existing integration

1. Keep the previous checkout, catalog and messages for historical replay.
   Of the 617 words published in 0.11.0, **549 changed IDs**. Five of the
   later additions changed too. `_meta.supersedes` records a replacement.
   It neither stores the earlier content nor grants permission to use a
   later definition for an earlier message.
2. Resolve the exact words used by the task, including their dependencies.
   Compare the new definitions and any changed data schemas before migrating
   stored payloads. Validate concrete values with `./sema payload` as in
   the [runtime examples](../../rust/README.md#check-the-shape-of-an-incoming-message).
3. Exchange full references, canonicalization versions and required rule
   digests. A strict comparison of different catalogs halts. For a smaller
   task, explicitly agree on the [required context](../../rust/README.md#replay-a-handshake).
   Never follow a short name across versions to rescue a failed comparison.
4. For a Claims exchange, pin the definition, claim and binding together.
   Verify evidence independently, then replay on the receiver. A new review
   of a relationship can change its binding while preserving both endpoints.
   The 815 claim identities survived this migration. Future claims can be
   added without changing any Bootstrap definition.

### Upgrade from 0.11.0

After installing the new Python package, the bundled read-only snapshot
already contains the new words. For a named read-only library, run
`sema update bootstrap` when the release is available through its source.
For a **writable** workspace, keep a separate copy for historical replay,
then run these commands against the active database.

```sh
sema pull --dry-run
sema pull --verify
sema root
```

On a copy of the bundled 0.11.0 database with no local edits, the preview
adds 25 words, updates 567 and skips 50. Of the 567, 549 change identity
and 18 change only metadata. A second pull has no work. `sema pull --undo`
restores the last snapshot that changed the workspace. It does not roll
back the Python package. Local edits or exclusions can change these counts.

The [overlay rules](lifecycle.md#what-pull-does) matter here. In 0.11.0
`Retry` already named `Backoff` as both a dependency and a related word.
Pull keeps the dependency. A local navigation hint can still name an
absent word. For example, a writable copy can retain `SafetyCartographer`
under `Sandbox` even though the new archive drops that hint. Navigation
hints are outside both roots. In this example the merged copy retains
16 different cautions and 11 different lists of related words. A saved
caution can come from an older release or a personal edit. Compare it
with the current card before acting on it. The preview and the
`annotation_differences` field in `sema_pull` identify the affected
words even when a second pull skips every card.

For historical replay, Python can also open a published Bootstrap ZIP or
an existing installation from 0.5.0 through 0.11.0. These editions share
three redundant hints. The reader matches the release name, version and
archive digest, then omits those exact hints from its working copy of
`Retry`, `PropheticQuorum` and `RecursionDive`. It checks every dependency,
ID and both roots as usual. The original files stay untouched. Relabeling
a new archive with an old version does not give it this treatment.

## What was verified

* The database, exports and manual agree. A deterministic rebuild reproduces
  the 642 IDs. Rust and Python compare the same 120 instance schemas on
  accepting and rejecting examples. A valid payload still needs a review
  of what its values mean.
* The [Rattle clause index](../../verification/rattle/coverage.jsonl)
  records 4,436 paths across the 642 rules. On the declared observations
  456 paths are checked, 2,512 partly checked and 1,468 unchecked. All 642
  definitions retain the label `incomplete`. The 1,556 dependency links
  identify further questions. Following a link never executes a check.
* The earlier [full compiler run](../../verification/rattle/README.md)
  applies to the unchanged Rattle programs and AnTT specifications.
  An [offline check](../../verification/rattle/definition_history.py)
  restores the exact earlier catalog and checks its digest. This review
  changed references and recalculated variant digests. It made no new
  compiler run and confers no proof of the revised English definitions.
* [Claims](../../libraries/claims/README.md) contains 642 translations of
  those scoped calculations and 173 further questions. The 876 links cover
  all 642 words. 179 words have multiple claims and 44 claims occur under
  multiple words. Lean checks the correspondence of the 642 translated
  expressions with their AnTT counterparts. The additional claims have
  typed programs and examples. No Rattle proof is asserted for them.

To reproduce the checks, run the vocabulary workflow from a development
checkout, then follow the [Claims checks](../../libraries/claims/README.md#check-the-edition).

```sh
python3 scripts/verify_vocabulary_change.py
python3 -B verification/rattle/verify.py
python3 -B libraries/claims/verify.py
./sema --library claims demo
python3 -B rust/tests/repaired_rules.py rust/target/release/sema
python3 -B rust/tests/payloads.py rust/target/release/sema
```
