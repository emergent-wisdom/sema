# Sema Claims manual

**A word gives two agents a shared meaning. A claim gives them a specific
question they can check together.** The definition lives in
[Bootstrap](vocabulary-design.md). The question, input types and rule live
in [Claims](../../libraries/claims/). Each link describes the part of the
word the rule addresses and what still needs review.

## Start with the decision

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

Suppose the first agent requests up to 10,001 matching records. The
second agent finds 10,002 and returns 10,001. One calculation checks
the number returned. The other requires a limit of at most 10,000.

```sh
./sema --library claims check '{"claim":"SelectionCountWithLimit","inputs":{"matches":10002,"limit":10001,"returned":10001}}'
./sema --library claims check '{"claim":"SelectProfile","inputs":{"n_outside_input":0,"n_false_in_output":0,"n_first_result_set":9,"n_replay_result_set":9,"n_output_size":10001,"n_limit":10001}}'
```

The first answer is `supported`. The second is `contradicted` because
the limit exceeds that profile's range. The receiver can use the first
answer for the count. It must still check which records were returned.
If the parties required the bounded profile, they need a new agreement
before proceeding outside its range.

The opposite error is just as easy. With three matches and a limit of
five, an agent can repeatedly return the same two valid rows. The
bounded profile can pass while the count fails. Request the missing row
or an explanation of the selection strategy. Passing one claim never
settles a different question.

The [executable examples](../../libraries/claims/tests/aspects.rs) also
show how a correct ledger can record a forbidden overdraft, and how
finishing every test can reveal that one requirement failed.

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
`FailClosedProfile` requires zero reported residual effects on rejection.
Inspect the effects and required recovery before declaring cleanup complete.

## Keep the original question visible

An agent asks, “May I change the target?” Its peer answers, “The risk
check passed.” Both statements can concern the same request. The answer
still leaves permission open. Bootstrap calls presenting the easier
answer as a resolution of the harder question `QuestionSubstitution`.

Try the two questions below. The risk is 1 and the escalation threshold
is 2. There is no authenticated grant.

```sh
./sema --library claims check '{"claim":"PermissionEscalateProfile","inputs":{"n_risk":1,"n_threshold":2,"escalation_logged":false,"request_sent":false,"signed_approval_verified":false,"n_request_seq":0,"n_approval_seq":0,"n_execution_seq":5}}'
./sema --library claims check '{"claim":"GrantMatchesExecution","inputs":{"grantee":7,"actor":7,"allowed":8,"action":8,"resource":9,"target":9,"issued":1,"used":5,"expiry":6,"authenticated":false,"revoked":false}}'
```

The first calculation is `supported` because its approval condition only
applies above the threshold. The second is `contradicted` because the
reported grant lacks authentication. If the second agent has no record to
inspect, it must leave the relevant input missing. That yields
`unresolved` when the remaining observations cannot settle the check.

A useful reply would be “The risk is below the escalation threshold.
I cannot establish permission for this action on this target. I will
hold the change until the required authority is established.” The same
distinction applies to the evidence itself. A signed report can identify
a source and still describe an event incorrectly.

## Choose a rule

1. Read the word, its conditions and the roles of its dependencies.
   Agree on a full definition ID and canonicalization version. Short hashes
   are for display.
2. Use `./sema --library claims for WORD` or the Bootstrap agent's
   `sema_claims` tool. Look at each question, its inputs, its boundary and
   the open paths. `lookup CLAIM` shows the exact program and reverse links.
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

## Replay across agents

The native Bootstrap MCP server exposes `sema_claims` and
`sema_replay_claim`. Check the server's advertised tools before using them.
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
calls. The parser accepts up to 32 inputs, 128 declarations, 64 terms per
gate, a maximum expression depth of 48, 4,096 expanded nodes and 32 KiB of
ASCII source. Requests are limited to 64 KiB. Duplicate keys, extra inputs
and wrong types are errors.

Use `mechanical` for an exact measurement calculation, `assisted` when a
substantive condition needs further review, or `judgment` when the test
only establishes a process or record. For example, zero recorded external
writes can be checked. Whether a thought actually follows from its context
still requires judgment.

### Review before adding a link

1. Write down what a positive and negative result mean. Include an example
   that could pass while the larger word is unfulfilled and a legitimate
   use that could fail this narrower profile. Reject a rule that just
   repeats the answer as a flag.
2. Add the scoped program, unique name, kind and scope to
   [claims.jsonl](../../libraries/claims/claims.jsonl). To compute its
   `id`, pipe one JSON record to `python3 libraries/claims/verify.py --id`.
   Use the full returned value. Keep the catalog sorted by name.
3. Add positive and negative observations under that ID in
   [examples.jsonl](../../libraries/claims/tests/examples.jsonl). Test an
   equality boundary, a missing input and a wrong target when applicable.
4. Read the exact entry in the [Bootstrap manual](vocabulary-design.md).
   Check each clause against the program, record the boundary and partition
   the paths. Link the pair only when the question helps a consumer use
   this word. Use `variant_sha256` only for an exact reviewed Rattle
   correspondence. Keep the existing word definition unchanged.
5. Run `python3 libraries/claims/verify.py --refresh` to update the two
   manifest digests. It never rewrites a link. Run the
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
Revising an annotation changes only that binding and the mapping digest.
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
all 815 formula trees exported by the Rust Claims compiler with an
independent reading of their AnTT expressions. The
[full Rattle build](../../rattle/README.md#rebuild-and-verify) reuses
642 Bootstrap predicates for their exact profiles and checks 173 additional
total functions against their own contracts. With all inputs supplied the
Rattle peer calls the compiled function. With inputs missing it evaluates
the recorded formula under three-valued logic.

When adding a claim, check the examples, both agents and the correspondence
theorems. Rebuild the full compiler receipt before claiming compiler coverage
for a new function. Changing a binding alone still requires a fresh review
of what it says about the word. The proofs leave the parsers, the rest of
the runtime, the quality of observations and the full meaning of the word
outside their scope.
