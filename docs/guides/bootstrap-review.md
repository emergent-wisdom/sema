# Bootstrap after the manual review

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

Of the 617 words published in 0.11.0, 599 have a new ID and 18 keep theirs.
A further 26 words are new, and none was removed.

The tables below count something else. They count decisions in the two rounds
of review before this release. Each round compared with the working version
before it, which was never published.

The last round revisited all 642 words of that version and admitted one new
word through the [design manual](../manuals/vocabulary-design.md).
It included a separate reading by a language model.
Each decision considered broad uses, variation between contexts, ways
the definition could fail, neighbouring words and dependent definitions.
An executable profile can cover one useful aspect of a broad idea.

| Decision on an existing word | Words | Example of what the decision addresses |
|---|---:|---|
| Revised definition | 524 | Correct the conditions under which the word applies. |
| Manual commentary only | 62 | Clarify when to use a sound definition. |
| Retained | 56 | Leave the definition and commentary as they were. |

These are editorial decisions. A further 78 IDs changed because of
dependency updates, giving **602 changed IDs and 40 stable IDs** relative
to the version before this round. Ten specializations needed an updated parent
reference. The [profile history](../../verification/rattle/profile-revisions.jsonl)
records previous reference fields for these changes. Search examples
and questions pointing to nearby words are navigation metadata. They
leave the definition ID intact.

* **Care** includes paid companionship, prevention and maintenance. Ask
  what the recipient needs and respond to feedback. A useful outcome
  cannot be inferred just from the effort spent.
* **PerspectiveEnsemble** asks for distinct viewpoints and an independent
  first round. A fixed number of personas or a similarity cutoff cannot
  establish that diversity.
* **ObjectionWindow** asks when a prior rule can permit a particular
  action after notice. A timely objection still counts if read late.
  Silence gives no vote. An affirmative approval required by a different
  rule remains necessary.

The [Claims review](claims-review.md) covers the related changes to
calculations, bindings and tests. The two libraries can evolve separately.

### Earlier 642-word review

The round before examined every definition in its working version, including
25 additions since 0.11.0. No words were added or retired in that round.
We read each word against its intended contexts, tried cases that could
break it, checked the roles of the referenced words and compared the
result with the manual and executable rule. A separate reading by a
language model supplied a second set of scenarios and objections. The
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
The [packaged graph](../../data/graph.json) follows the current exports.
Its 1,556 directed links include 13 exact specializations. A child can
also reference its parent in a separate role. Use the edge's `relation` to
distinguish them.
Use [the revision table](../../verification/rattle/definition-revisions.jsonl)
to compare the compiler edition with the end of that earlier review.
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
| `FractalIntelligence` | Each node must expose working Manifest and Execute operations and declare which of Consult, Verify and Feedback it supports. Use `SolverProfile` per node, inspect the probes and outages, and count only nodes meeting their declarations. Trace global constraints through each handoff. |
| `Quorum` | Three eligible participants meet a threshold of three, even if all vote against the motion. The word prohibits lowering the threshold during a round. Raising it is allowed. If your group wants a fixed threshold, agree on that before voting. |
| `Budget` | A ledger can balance even when spending violates local policy. `NetBalanceWithOverdraft` addresses accounting. `DebitAdmissible` addresses a strict policy. Reconcile all inflows and outflows in one unit. |
| `FailClosed` | A guard can correctly deny further work while an earlier attempt still has unresolved effects. Record them. Check required recovery before declaring cleanup complete. |
| `HeldRelease` | A finite window may exceed a day. Agree on the clock, start and exact deadline. A matching submission after expiry cannot override the return obligation. |
| `Rollout` | After a terminal trigger, an authorized release from PAUSE resumes only the outstanding cleanup, recording and freeze. It cannot authorize forward work. The deployment chooses who can release the pause, when and how. TERMINATE and EMERGENCY retain their own rules. |

Read [thirty misunderstandings](verification-gaps.md) for both directions
of error. An insufficient check can pass and a stricter one can reject a
valid use. A failed required check keeps the dependent action on hold.

## Move an existing integration

1. Keep the previous checkout, catalog and messages for historical replay.
   Of the 617 words published in 0.11.0, **599 changed IDs**.
   `_meta.supersedes` records a replacement.
   It neither stores the earlier content nor grants permission to use a
   later definition for an earlier message. An agent uses it to explain why
   it refuses a replaced ID and to name the current word.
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
   Release 0.11.0 had no Claims. Future Claims can be added without
   changing any Bootstrap definition.

### Recover a decision made with 0.11.0

An old record says three people voted yes and cites `Quorum` with K set
to three. A new agent finds a rule that says “at least K”. Can it
close the old decision? First compare the full ID in the record.

The Rust agent and the Python server recognized the 18 IDs from 0.11.0
that are still current. They stopped on the other 599 and named the
current word for each. For the `Quorum` in this record the answer is

<!-- doc-refs: pinned -->
```text
Quorum#2a33 is an older version of this word. The version here is
sema:Quorum#mh:SHA-256:… and its meaning may differ. Ask the sender for
the exact card they used, or agree with them on the current version
before continuing.
```
<!-- doc-refs: end -->

The answer explains a stop and never lifts one. When given the original
JSON for each changed word, the Rust agent validated 85 against the
current library. For 514, at least one direct reference was no longer
present at its original ID, and the agent named the word that replaced it.
For example, the old `Quorum` refers to an earlier `Ballot`.
Keep the original collection as well as the message.

Here is the recorded ID in this example. With the Python CLI of this release
installed and the trusted `v0.11.0` tag available, run this from the
repository root. The command keeps a separate snapshot and selects it
for one lookup. The active database stays in place.

```sh
agreed_id='sema:Quorum#mh:SHA-256:2a33f05d34bfb2667645680393ca37865d4a7d05d2056eddf4c9df0c13b21744'
git check-ignore -q .local-work/history/snapshot.db &&
  mkdir -p .local-work &&
  history_dir=$(mktemp -d .local-work/history-XXXXXX) &&
  git show v0.11.0:data/taxonomy.db > "$history_dir/snapshot.db" &&
  SEMA_DB_PATH="$PWD/$history_dir/snapshot.db" sema show --json "$agreed_id"
```

The old mechanism says the count must exceed K. Its parameter describes
one affirmative vote as enough when K is one. Those readings disagree at
the boundary. Recovering the original text exposes the conflict. Keep
the decision open and ask the policy owner which reading applied to that
round. Record their answer alongside the old ID. The current definition
counts participation regardless of vote and cannot settle that question.

### Upgrade from 0.11.0

Earlier Python handshakes let a separate `your_hash` override the digest
in `ref`. A conflict now halts the exchange. If your integration passes
both, send the ID you actually agreed on. Python also checks the stored
definition before offering its ID and honors the references in a group
comparison. That comparison still uses a short catalog prefix. Check
the full IDs and required rules separately.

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
adds 26 words and updates all 617. Of those, 599 change identity and
18 change only metadata. A second pull has no work. `sema pull --undo`
restores the last snapshot that changed the workspace. It does not roll
back the Python package. It also takes away words that you added after the
pull. They stay in a copy next to the database, named `<db>.undone`. Local
edits or exclusions can change these counts.

Read the preview for your own words before you pull:

* **A name can now be taken.** The release adds 26 words. If one of them has
  the name of a word of yours, the new card replaces yours. Save your card with
  `sema show NAME --json > NAME.json` and add it under another name after the
  pull. `--exclude NAME` leaves it in place.
* **Your words get new IDs** if they use a word that changed. Their text stays.
  Tell the agents that hold the old ID.
* **A word that `extends` a changed word stops the pull**, because it names the
  exact earlier version of its parent. The message says what to do: save the card,
  remove it with `sema apply --remove NAME` and pull. Then read the new parent.
  If your word still holds, add it with
  `sema apply --add NAME.json --retarget-extends`. Do the same with the words that
  use it, in the same commands.
* **A word can now stand above yours.** Nine words moved to a higher layer, among
  them `Greet` and `HumanApprove`. `sema apply` and `sema package` refuse a lower
  word that builds on one. The pull goes through and names the pairs. Move your
  word up with `sema categorize NAME --path LAYER/CATEGORY`, or name the other
  one under `references`.
* **A word of yours can already have the wrong ID.** When `sema apply` in 0.11.0
  replaced a word, it deleted the links that other words had to it. The preview
  names your words whose text no longer gives their ID, and says how to correct
  them. Handshakes on them stop until then, and so does `sema pull --verify`.
  Pull without `--verify` and correct them after it.
* **A saved card with older links** can no longer be minted as it is.
  `sema_validate` and `sema_mint` stop at the first such link and name its current
  ID. `sema apply --check --add NAME.json` names them all, also links to your own
  words. Read those words first. Without `--check` it moves the links.

Update every installation that uses the same workspace, and restart its MCP
server. A pull by 0.11.0 would take the workspace back to the earlier words.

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
an existing installation from 0.5.0 through 0.11.0. In these editions
`Retry`, `PropheticQuorum` and `RecursionDive` name a dependency a second
time as a related word. The reader omits such a repeated hint from its working
copy, also in libraries that others built from these words. It checks every
dependency, ID and both roots as usual. The original files stay untouched.
A new card with a repeated hint is still refused.

## What was verified

* The database, exports and manual agree. A deterministic rebuild reproduces
  the 643 IDs. Rust and Python compare the same 120 instance schemas on
  accepting and rejecting examples. A valid payload still needs a review
  of what its values mean.
* The [Rattle clause index](../../verification/rattle/coverage.jsonl)
  records 4,657 paths across the 643 rules. The
  [Claims review](claims-review.md) gives the counts by status. All 643
  definitions retain the label `incomplete`. The 1,556 dependency links
  identify further questions. Following a link never executes a check.
* The earlier review kept Rattle programs and AnTT specifications fixed.
  The last round revised 278 Bootstrap predicates and added one. Release
  0.11.0 had none.
  An [offline check](../../verification/rattle/definition_history.py)
  reconstructs the earlier catalogs from the revision records. See the
  [compiler workflow](../../verification/rattle/README.md) for the scope
  and limits of a separate proof run.
* [Claims](../../libraries/claims/README.md) contains 643 translations of
  those scoped calculations and 173 further questions. The 877 links cover
  all 643 words. 179 words have multiple claims and 44 claims occur under
  multiple words. Lean checks all 816 expressions against their AnTT
  counterparts under complete and partial observations. The
  [Rattle agent build](../../rattle/README.md#rebuild-and-verify)
  reuses the 643 Bootstrap predicates and generates functions and
  contracts for the other 173 questions.
  A compiler result concerns the stated calculation on supplied values.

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
