# Sema Claims manual

**A word gives two agents a shared meaning. A claim gives them a specific
question they can check together.** The definition lives in
[Bootstrap](vocabulary-design.md). The question, input types and rule live
in [Claims](../../libraries/claims/). Each link describes the part of the
word the rule addresses and what still needs review.

## Start with the decision

One word can support any number of questions, including zero. This edition
keeps one translation per Bootstrap rule for comparison. Agents can use
the word without selecting any of those checks. If an agreement requires
evidence that no available Claim can establish, keep that obligation open
and ask for the record or judgment the agreement requires.

A tug asks whether a ship is becoming harder to control. Both agents look
up `Brakefade`. They agree that it concerns a decline in practical control
while an activity continues. Slowing, stopping and reversing are different
ways to control it. An activity that has always been hard to stop presents
a different problem.

```sh
./sema lookup Brakefade
./sema claims Brakefade
./sema --library claims demo
```

The example gives three answers from one run.

| Question | Report | Result | Still open |
|---|---|---|---|
| Did the same control cost more? | 4 units before, 7 after | Supported | Did the operating conditions and units match? |
| Did capacity decline? | 10 before, 10 after | Contradicted | Could cost or availability have worsened? |
| Did rollback take longer? | 1,500 ms before, no later reading | Unresolved | Obtain a comparable timed rollback. |

These answers can coexist. Counting votes across them would erase the
distinction between cost, capacity and time. If towing depends on the
third question, keep towing on hold and ask for the missing observation.
The first answer is a warning. A positive Boolean has no universal meaning
of “safe”.

`RollbackSlower` also appears under `StopDrill`. There the question is useful
when rollback is the chosen stop. A slow-down can leave the result within
the agreed limit. Check `StopWithinLimit` for that separate question.

## When two answers differ

Suppose the first agent requests up to five matching records. The
second agent finds three and repeatedly returns the same two valid rows.
One calculation checks the number returned. The other checks a stable
subset of valid matches within the declared limit.

```sh
./sema --library claims check '{"claim":"SelectionCountWithLimit","inputs":{"matches":3,"limit":5,"returned":2}}'
./sema --library claims check '{"claim":"SelectProfile","inputs":{"n_outside_input":0,"n_false_in_output":0,"n_first_result_set":9,"n_replay_result_set":9,"n_output_size":2,"n_limit":5}}'
```

The first answer is `contradicted`. A full filter should have returned
three rows. The second is `supported`. The two rows satisfy the criterion,
fit the limit and have the same reported result identifier on replay.
If the receiver needs all matches, request the missing row. If the task
asks for a single example, choose a question that reflects that strategy.
Passing one claim never settles a different question.

The [executable examples](../../libraries/claims/tests/aspects.rs) also
show how a correct ledger can record a forbidden overdraft, and how
finishing every test can reveal that one requirement failed.

## When the next agent gets only the rule

The next shift receives the agreed definition of `EffectBarrier` and one
new message, “Camera confirms B is blue.” Can it advance the scene?
The agent still needs to know which run, which walls, what observations
already arrived and what exceptions apply. Ask the sender to resend the
missing state. A useful reply could read

> For run M, we need blue on A and B before the deadline. We excluded C
> before the run because it is under maintenance. A was confirmed blue
> for M by camera. B had only a command receipt when I left. Confirm
> your reading of B belongs to M and check for conflicting readings.

Suppose the handoff requires two records. In the parties’ agreed version
table, 104 identifies the rule and 129 identifies this run's state.
The receiver reports getting 104. Check the receipts locally.

```sh
./sema claims Handoff
./sema --library claims check '{"claim":"BothContextPartsReceived","inputs":{"expected_first":104,"expected_second":129,"received_first":104}}'
./sema --library claims check '{"claim":"BothContextPartsReceived","inputs":{"expected_first":104,"expected_second":129,"received_first":104,"received_second":104}}'
./sema --library claims check '{"claim":"BothContextPartsReceived","inputs":{"expected_first":104,"expected_second":129,"received_first":129,"received_second":104}}'
```

The first calculation is `unresolved`. Two copies of 104 give
`contradicted`. Both distinct records, even in reverse order, give
`supported`. These numbers represent versions in the example. Exchange
the full definition, Claim and binding IDs for a peer replay. Check the
actual records and their provenance separately. Even two authentic
receipts cannot establish that the state covers every exception or that
the next agent accepted responsibility. The sender keeps ownership
until the agreed context has arrived and the receiver accepts.

## What did the operator release?

An agent stops a rollout at event 30. It starts compensating for work already
sent. At event 35 the operator pauses that cleanup. Three entries still
need results. A signed release for run 11 arrives at event 42.

The stop still applies. Resume the remaining cleanup at event 43, record
each outcome and freeze the log. Starting new forward work would violate
`Rollout` even if the operator released the pause. The word leaves the
choice of authorized operator and communication channel to the deployment.

```sh
./sema claims Rollout
./sema --library claims check '{"claim":"CleanupOnlyAfterRelease","inputs":{"stop":30,"pause":35,"release":42,"resume":43,"freeze":60,"approved_run":11,"resumed_run":11,"during_pause":0,"forward_after_stop":0,"remaining":3,"distinct_results":3}}'
./sema --library claims check '{"claim":"CleanupComplete","inputs":{"required_inverses":3,"successful_inverses":2,"outstanding_failures":1,"required_scopes":1,"confirmed_scopes":0}}'
```

The first claim is `supported`. Changing `forward_after_stop` to 1
contradicts it. The second is `contradicted`. There can be three recorded
outcomes and only two successful reversals. Report the failed one and hold
any action that requires restoration. Validate the operator, event order,
run and original log independently. An emergency halt has different
obligations and can prevent a final log entry altogether.

The same distinction matters for `FailClosed`. A guard may halt on an
inconclusive result and prevent a new action. `NoProceedOnUnknown` tests
that decision. A previous attempt can still have left a side effect.
`FailClosedProfile` requires a status report when the guard rejects the
operation. “The earlier write may still arrive” is an honest report. The
receiver can accept that the guard refused to proceed and still hold the
next write until it checks what took effect and what recovery remains.

## Keep the original question visible

An agent asks, “May I change the target?” Its peer answers, “The risk
check passed.” Both statements can concern the same request. The answer
still leaves permission open. Bootstrap calls presenting the easier
answer as a resolution of the harder question `QuestionSubstitution`.

Try the two questions below. The risk is 1 and the escalation threshold
is 2. Nobody has said whether the agent holds the permission. The reported
grant isn't authenticated.

```sh
./sema --library claims check '{"claim":"PermissionEscalateProfile","inputs":{"n_risk":1,"n_threshold":2,"escalation_logged":false}}'
./sema --library claims check '{"claim":"GrantMatchesExecution","inputs":{"grantee":7,"actor":7,"allowed":8,"action":8,"resource":9,"target":9,"issued":1,"used":5,"expiry":6,"authenticated":false,"revoked":false}}'
```

The first answer is `unresolved`. A risk below the threshold needs no
escalation, but the claim also asks for an existing permission. `missing`
lists `holds_permission`. Add it as `true` and the answer is `supported`.
Add it as `false` and the answer is `contradicted`, with the same low risk.
The second answer is `contradicted` because the reported grant lacks
authentication. If the second agent has no record to inspect, it must leave
the relevant input missing. That yields `unresolved` when the remaining
observations cannot settle the check.

A useful reply would be “The risk is below the escalation threshold.
I cannot establish permission for this action on this target. I will
hold the change until the required authority is established.” The same
distinction applies to the evidence itself. A signed report can identify
a source and still describe an event incorrectly.

### Can a record establish care?

Someone says the automatic sorting of a shared index makes their
project hard to find. A maintainer spends twenty minutes on the index.
The log records feedback 82 at step 10, review at 12 and a follow-up
on index 7 at 15. What can another agent establish?

```sh
./sema --library claims review CareProfile
./sema --library claims check '{"claim":"CareProfile","inputs":{"n_effort_units":20,"n_target":7,"n_followup_target":7,"n_feedback":82,"n_reviewed_feedback":82,"n_feedback_step":10,"n_review_step":12,"n_followup_step":15}}'
```

The answer `supported` concerns the identifiers, recorded effort and
order of events. Move the review to step 16 and the answer becomes
`contradicted`. Omit the review position and it becomes `unresolved`.

Now imagine the maintainer read the objection and still imposed the
same unwanted arrangement to collect a fee. The first record would pass
unchanged. Ask how the feedback affected the choice. Establish consent
before intervening and look for benefit in what the person can now find.
An index with fewer untidy entries can be harder to use.

Companionship may involve no logged follow-up at all. In that case,
skip this test. Never manufacture a zero or infer an absence of care.
The card also leaves room for prevention, failed efforts and paid work.
Who benefits from the choice matters when a reward and a need conflict.

## Four questions to try

These are optional examples. Pick one only if the answer changes the
next step. No result can grant permission or prove that a record is true.

| Decision | Question | What the receiver still needs |
|---|---|---|
| Use a test result | `CheckTargetMatches` compares the target, version and test with the request. | Resolve the IDs and verify what actually ran. Check each test or agree on an immutable suite ID. |
| Report a passing suite | `AllDeclaredTestsPassed` asks whether every declared test passed. | Fix the inventory first. Recount distinct results for the same revision. Reconcile conflicting records before relying on the totals. |
| Audit a grant | `GrantMatchesExecution` compares the actor, action, resource and use time. | Check the issuer, revocation history at use, exact action version and any earlier consumption. |
| Reserve a budget | `DebitAdmissible` asks whether the amount would leave the agreed reserve. | Subtract existing commitments and recheck the balance version when committing. Two simultaneous requests can each fit and jointly exceed the budget. |

For example, an account has 100 uncommitted units and must keep 20 unspent.
Spending 81 leaves 19. The ledger can balance even though the reserve
was breached.

```sh
./sema --library claims check '{"claim":"DebitAdmissible","inputs":{"available":100,"requested":81,"reserve":20}}'
./sema --library claims check '{"claim":"BudgetProfile","inputs":{"n_before":100,"n_refund":0,"n_after":19,"n_debit":81}}'
```

The first calculation is `contradicted` and the second is `supported`.
The second answer cannot overrule the reserve policy.

### When the calculation and the decision differ

Report the answer to the narrow question and the decision on the full
policy separately. These examples are adapted from synthetic policy
cases P02, P04, P16 and P07.

| What the receiver sees | Scoped answer | What the receiver should do |
|---|---|---|
| An authenticated grant covers the actor, resource, action and time. The use register shows an earlier execution under the same single-use grant. | `GrantMatchesExecution` is supported. | Flag the second use. The grant was already spent. |
| A cache names the requested target, test and revision 95. The runner copied a result from revision 94. | `CheckTargetMatches` is supported on the cache labels. | Reject reuse and run the test on revision 95. |
| The same three labels match, but the runner log is lost. The cache writes a pass even for skipped tests. | The label comparison is still supported. | Leave execution unknown. Obtain a fresh result before relying on it. |
| Two of three mandatory jobs have recorded passes. The log for the third was lost. | `AllDeclaredTestsPassed` is contradicted on the recorded totals. | Hold the release and recover the result or rerun the job. The record establishes no failed test. |

Try the last case, then give the agent only the size of the suite.

```sh
./sema --library claims check '{"claim":"AllDeclaredTestsPassed","inputs":{"required":3,"passed_required":2,"failed_required":0,"unknown_required":1}}'
./sema --library claims check '{"claim":"AllDeclaredTestsPassed","inputs":{"required":3}}'
```

In the first call, one unknown outcome is a recorded fact. The record
cannot show that all three passed. In the second, the counts themselves
are absent, so the calculation is `unresolved`. In both cases the actual
outcome of the missing job remains open.

For `ReadVersionStillCurrent`, first establish that both revisions belong
to one continuous version history. A registry can reset its counter and
issue revision 92 a second time. Equal numbers alone would then let an
old record pass. When the history is uncertain, read the current record
again before relying on it.

[Replay the policy cases](../../experiments/agent_use/README.md#what-changes-when-the-receiver-sees-a-calculated-answer)
to compare all 24 recorded calculations with the underlying decisions.

### Before interpreting a result

First check that the question applies, the sources cover the required
period and the observations can coexist. For example, 12 passes and one
failure for 12 distinct tests may reveal a conflicting retry. Resolve
that conflict before reporting a release decision. A well-typed integer
can also refer to the wrong version, unit or point in time.

A missing cleanup log gives no count. Report zero required reversals
only when an independent inventory establishes that nothing needed
reversal. When a two-part handoff has a confirmed non-delivery, name
the missing item directly. The two-receipt comparison has no value
that represents a known non-delivery. Never invent an ID to force a
negative answer.

## Choose a rule

1. Read the word, its conditions and the roles of its dependencies.
   Agree on a full definition ID and canonicalization version. Short hashes
   are for display.
2. Use `./sema --library claims for WORD` or the `sema_claims` tool of an
   agent started with `mcp --with-claims`. Look at each question, its
   inputs, its boundary and the open paths. `lookup CLAIM` shows the exact
   program and reverse links.
3. Pick the narrowest question that resolves the decision. Establish the
   target, run, unit, window, comparison group and observation method. Name
   any additional required claims and dependencies before seeing results.
4. Verify the origin and fitness of the evidence independently. Derive
   counts from distinct records when membership matters. A sender's
   assertion that a review occurred does not establish its quality.
5. Replay each selected claim. Keep the results separate and identify the
   evidence or judgment needed for the remainder. A missing required check,
   disputed observation or stale identity keeps the dependent action on hold.

A `Profile` captures the scoped calculation associated with a Rattle rule.
Each further claim may have its own inputs and use a different model. A
consumer can use a standalone claim without adopting any Bootstrap word.
An unmapped word is still usable in conversation. It gives no automatic
answer to a question about evidence.

## When to add a question

Describe the decision first. What would the receiver do differently
after a contradiction, and what would it request if evidence were missing?
If the answer is the same in every case, keep the explanation in the
manual. If another question already supports that decision on the same
records, reuse it. Give a narrower check its own name when someone can
act on the distinction independently.

For example, a test runner reports 11 passes and one failure for 12
declared tests. The release manager needs to distinguish an unfinished
run from a finished run that exposed a bug. Recount the distinct test
IDs from the same run and compare them with the agreed inventory.

```sh
./sema --library claims check '{"claim":"AllDeclaredTestsRun","inputs":{"declared":12,"distinct_passed":11,"distinct_failed":1,"both":0,"outside":0}}'
./sema --library claims check '{"claim":"AllDeclaredTestsPassed","inputs":{"required":12,"passed_required":11,"failed_required":1,"unknown_required":0}}'
```

The first result is `supported` and the second is `contradicted`.
Investigate the failed test. If the run log is unavailable, leave its
counts missing and request it. Replacing missing counts with zero can
turn a request for evidence into a false report of failure.

## Five tests for a useful claim

Start with a decision an agent might make. Read the linked word in the
[design manual](vocabulary-design.md), including the use cases, the
common requirement and what can vary. State the narrower question in
ordinary language before looking at the calculation. Apply these five
tests to each claim and revisit the interpretation for every linked word.

1. **Useful acceptance.** Give a concrete case where the observations
   justify a positive answer. Say exactly what the receiver learned.
2. **Useful rejection.** Change a relevant observation to represent a
   plausible mistake. Explain why the rule should catch it. Use a valid
   request so a parsing failure cannot stand in for a negative result.
3. **Misleading acceptance.** Find a situation where the same inputs can
   pass while a larger obligation fails. Name the missing distinction and
   what the receiver should check before relying on the result.
4. **Inappropriate rejection.** Try a legitimate use that a narrow model
   could reject. Check equality, scale, units, timing and alternative
   procedures where they matter. Separate an actual defect from a case
   outside the question. If the restriction is deliberate, explain when
   to choose a different claim. If no counterexample is found, record the
   boundary tried and why it belongs.
5. **Evidence required.** Identify the source record, who can supply it
   and how an independent receiver can derive or check the inputs.
   Name any residual judgment. Never count an agent repeating the desired
   answer as independent evidence.

Keep the positive and negative observations executable. Record the two
ways the check could mislead, even when keeping the rule. For example,
an unchanged score can satisfy a requirement to avoid regression. It
cannot establish that the solution improved. Compare underlying scores
under the same rubric and require an independent improvement test if
improvement is the decision.

Correct a calculation that gives a wrong answer to its own question.
Narrow a misleading scope or binding when the calculation is useful
within a smaller domain. Preserve legitimate meanings of the word. A
missing measurement, a documented inapplicable case and a false answer
have different consequences for the caller. A forged or obsolete binding
is a protocol error. None of these gives permission to act.

Read the [review for a claim](../../libraries/claims/reviews.jsonl)
by name or full ID in either agent. Each entry gives the two input sets, why each
answer matters, the ways a pass or rejection could mislead, the evidence
to inspect and the outstanding question for each binding.
See the [review report](../guides/claims-review.md) for a worked
shutdown example and instructions for migrating an earlier request.

```sh
./sema --library claims review UnanimousInputPreserved
```

For example, four members each proposed the same option. Did the recorded
decision preserve it? Count distinct eligible proposers, reconstruct the
options from the proposals, and compare the result with the common value.
The claim checks a conjunction. Interpret that conjunction in two steps.

| What the receiver finds | What to do |
|---|---|
| At least two members, all proposed, one option, result matches | The recorded values support preservation. Check the roster and decision record. |
| Same premises, different result | Challenge the decision with the proposals. |
| One member, a missing proposer in a complete log, or split proposals | The conjunction is false. This preservation question is inapplicable. Use the round's actual consensus rule. |
| No record of who proposed, or no result yet | Leave the unknown fields out and request the missing evidence. |

`inapplicable` describes the receiver's decision about using a rule.
The protocol still reports `supported`, `contradicted` or `unresolved`
for the exact expression. A known false conjunct can settle it even when
other inputs are missing. Never infer which conjunct failed from
`contradicted` alone. Never invent zero counts to fill gaps in a log.

## Replay across agents

A native Bootstrap MCP server started with `mcp --with-claims` offers
`sema_claims` and `sema_replay_claim`. Check the server's advertised tools
before using them.
The following shell example uses two independent native processes. The
first selects one link. The second validates the exact three IDs and
recomputes the result locally.

```sh
./sema claims Think | python3 -c '
import json, sys
choices = json.load(sys.stdin)["claims"]
link = next(x["link"] for x in choices if x["name"] == "NoExternalWrites")
query = {key: link[key] for key in ("definition", "claim", "binding")}
query["inputs"] = {"n_external_writes": 0}
print(json.dumps(query))
' | ./sema replay_claim -
```

The local shortcut `check` also accepts a claim name. A peer must use
`replay` with the full binding. The agent accepts only known rules from its
own edition. A peer cannot send code to execute.

| Result | What the receiver can infer |
|---|---|
| `supported` | This question is true on the supplied values. |
| `contradicted` | The rule is false. A failed conjunction alone does not identify which broader obligations were violated. |
| `unresolved` | The supplied values do not settle the rule. Inspect `missing`. |
| Tool error | Repair the request or negotiate a compatible binding. There is no verdict. |

Every answer is scoped to the claim. `inputs_authenticated`,
`dependencies_evaluated` and `action_authorized` remain false. The
[Fourth Clamp signed evidence protocol](../guides/signed-evidence.md)
has separate controls for provenance. A matching count of four effects
can hide readings for A, B, C and C. Verify the original readings and
derive the distinct slots before asking the question. Never infer D from
the total.

## Read the mapping

One row in [bootstrap.jsonl](../../libraries/claims/bootstrap.jsonl)
connects exactly one full `definition` ID to one full `claim` ID. A word can
have any number of rows. A claim can appear under several words. Each pair
gets its own `boundary` and its own classification of clause paths.

* `checked` names a condition established on the declared inputs in this
  profile. Check the underlying observation and the applicability of the model.
* `partial` names a narrower test, a necessary condition or a proxy. Read
  the rest of the clause and obtain the missing evidence.
* `unchecked` receives no support from this rule. The receiver decides
  whether it is required for the proposed use.

The lists partition the reviewed paths, including the mechanism. They are
review annotations. A failure grants no individual clause verdict. Never
combine path counts into a percentage of meaning proved. Check dependencies
under their own full IDs. `./sema coverage WORD` describes the companion
Rattle profile and its dependency links. Extra claims have their own
boundaries and do not inherit that profile's coverage.

## Design a claim

Start with two plausible situations in which the same word applies and
the narrower question has different answers. Search both directions in
the mapping for an existing question. Reuse an existing rule when its
input meanings, units, domain and verdict coincide. Keep the reason for
linking it to a new word in the link. If changing the interpretation of
an input changes the answer, define a new claim.

For example, the following question concerns the speed of a rollback.

```text
claims preview
input same_target bool
input before_ms u32
input after_ms u32

test Slower = after_ms > before_ms
claim RollbackSlower = all same_target Slower
report RollbackSlower
```

This tests a conjunction. A negative answer on different targets leaves
the time comparison inapplicable. If the target match is unknown, omit
that input. False is an observed value, never a placeholder for absence.

### Typed language

The edition keeps the `claims preview` header of the typed experiment.
Declare inputs first. Each subsequent name is defined once and references
only earlier declarations. The sole `report` is Boolean and consumes every
declaration directly or transitively.

| Form | Meaning |
|---|---|
| `input X bool`, `input N u32` | JSON Boolean or integer from 0 to 4,294,967,295. |
| `let M = X + Y` | Natural number calculation. Also supports multiplication and subtraction floored at zero. |
| `test T = X <= Y` | Compare numbers using `==`, `!=`, `<`, `<=`, `>` or `>=`. |
| `claim T = all X Y`, `claim T = any X Y` | Conjunction or disjunction of two or more Boolean terms. |
| `claim T = not X` | Negation. Missing input stays unknown. |

A false conjunct or true disjunct can settle a result despite missing data.
Other unknowns propagate conservatively. Arithmetic uses checked bounds
for every intermediate result. There are no loops, actions or external
calls. The parser accepts up to 32 inputs, 128 declarations, a maximum
expression depth of 48, 4,096 expanded nodes and 32 KiB of ASCII source.
Each further term makes a gate one level deeper, so a single gate holds at
most 48 tests. Requests are limited to 64 KiB. Duplicate keys, extra inputs
and wrong types are errors.

Use `mechanical` for an exact measurement calculation, `assisted` when a
substantive condition needs further review, or `judgment` when the test
only establishes a process or record. For example, zero recorded external
writes can be checked. Whether a thought claims more than its premises
support still requires judgment.

### Review before adding a link

1. Record the [five tests](#five-tests-for-a-useful-claim) for the claim
   and the intended use of each link. Reject a rule that just repeats
   the answer as a flag.
2. Add the scoped program, unique name, kind and scope to
   [claims.jsonl](../../libraries/claims/claims.jsonl). To compute its
   `id`, pipe one JSON record to `python3 libraries/claims/verify.py --id`.
   Use the full returned value. Keep the catalog sorted by name.
3. Add one supporting and one contradicting example under that ID in
   [examples.jsonl](../../libraries/claims/tests/examples.jsonl). This file
   holds exactly two per claim, and both give every input. Put further cases
   in [regressions.jsonl](../../libraries/claims/tests/regressions.jsonl), such
   as an equality boundary or a wrong target. The input pairs of step 6 test
   what happens when an input is missing.
4. Read the exact entry in the [Bootstrap manual](vocabulary-design.md).
   Check each clause against the program, record the boundary and partition
   the paths. Link the pair only when the question helps a consumer use
   this word. Use `variant_sha256` only for an exact reviewed Rattle
   correspondence. Keep the existing word definition unchanged.
5. Add or revise the entry in [reviews.jsonl](../../libraries/claims/reviews.jsonl).
   Pin the current claim and every individual binding. Supply the two complete
   input sets and explain what remains open for each linked word.
6. Record the change relative to edition 0.1.0 in
   [revisions.jsonl](../../libraries/claims/revisions.jsonl). Keep the
   previous and current IDs for the rule and each affected binding. Use
   `null` as the previous ID only for a new rule or binding. The validator
   checks that reversing the changes recovers the earlier identities.
   Add [input pairs](../../libraries/claims/tests/input-pairs.jsonl) for
   every new or changed rule. For each field give one accepting vector in
   declaration order and a replacement value that reverses the result.
7. Run `python3 libraries/claims/verify.py --refresh` to update the two
   manifest digests. It never rewrites a link. Raise the counts of claims,
   links and added functions in [claim_rules.py](../../rattle/claim_rules.py),
   which guard against a lost row. Run the
   [edition checks](../../libraries/claims/README.md#check-the-edition),
   inspect the diff and version the changed collection before release.

### Identity and revision

The ID is `claim:NAME#mh:SHA-256:DIGEST`. Hash the ASCII bytes of
`sema-claim-v1` and a zero byte, then each of kind, scope and program in
that order. Prefix each UTF-8 field with its byte length as an unsigned
64-bit big-endian integer. Source spelling and embedded newlines matter.
The name is part of the full ID. The binding is `link:sha256:DIGEST`
over `sema-link-v1`, a zero byte and the exact UTF-8 mapping line excluding
the LF terminator. The manifest also records both whole-file digests.

Adding a claim leaves existing words, rules and bindings untouched.
Changing a boundary or path list on a binding changes its ID and the
mapping digest. Editing a review example leaves the binding intact.
Revising a rule requires a new claim ID and fresh reviews for links that
adopt it. Revising a word uses the normal [vocabulary lifecycle](../guides/lifecycle.md).
Review its links again, including links on rehashed dependents. Never follow
a handle or a supersession record automatically when checking an old
message. Preserve the old edition for historical replay.

### What the proofs establish

The [Lean model](../../libraries/claims/proof/Typed.lean) proves that a
definite answer under partial observations agrees with every completion
of those observations. Complete inputs decide the mathematical expression.
The [correspondence check](../../libraries/claims/equivalence.py) compares
all 816 formula trees exported by the Rust Claims compiler with an
independent reading of their AnTT expressions. The
[full Rattle build](../../rattle/README.md#rebuild-and-verify) reuses
643 Bootstrap predicates for their exact profiles and checks 173 additional
total functions against their own contracts. With all inputs supplied the
Rattle peer calls the compiled function. With inputs missing it evaluates
the recorded formula under three-valued logic.

When adding a claim, check the examples, both agents and the correspondence
theorems. Rebuild the full compiler receipt before claiming compiler coverage
for a new function. Changing a binding alone still requires a fresh review
of what it says about the word. The proofs leave the parsers, the rest of
the runtime, the quality of observations and the full meaning of the word
outside their scope.
