# Reviewing Sema Claims 0.2.0

Did an emergency stop reach every machine? Twelve machines are connected
and twelve report a stop. The deployment roster contains fifteen. The
missing three may still be running.

## What changed for a receiver

This is the first published edition of Claims. Edition 0.1.0 was a working
version, and this page says what its review changed. If you never tried that
version, nothing needs to move.

The earlier `EjectionSeatProfile` compared stops with connected targets.
The revised question uses the full declared scope. Include disconnected
targets and count distinct confirmed stops in that set.

```sh
./sema --library claims review EjectionSeatProfile
./sema --library claims check '{"claim":"EjectionSeatProfile","inputs":{"operator_authenticated":true,"independent_channel":true,"n_stopped":12,"n_agent_approvals_required":0,"n_in_scope":15}}'
```

The answer is `contradicted`. Replacing 15 with 12 produces `supported`.
Omitting `n_in_scope` gives `unresolved` with the other observations
unchanged. A receiver must reconstruct the roster from deployment records,
bind the observations to this stop and check actual cessation. A receipt
can precede a stop. No verdict grants permission to restart.

| Question | What the review found | Receiver action |
|---|---|---|
| `CacheProfile` | A reported miss could excuse returning an expired stored entry. | Distinguish serving the previous entry from fetching a fresh copy that happens to have the same bytes. |
| `BeamSearchProfile` | A width of 101 failed an arbitrary maximum. | Check the positive width, active count, cut and ties against the actual frontier. |
| `AtomicBidProfile` | Matching turns and a favorable order can belong to different actions. | Check the identity and arguments in both entries. The coverage leaves that association open. |
| `DeliberativeAlignProfile` | A revision could be mistaken for renewed clearance. | A revised plan needs a fresh review after the last edit and before the first tool call. Use `ExecutedPlanCleared` to check that the reviewed plan and policy match the ones used. |
| `DecayProfile` | Removal at a positive floor was rejected. | Use one fixed floor, check the endpoints and confirm that the policy permits retirement there. |
| `CostBreakdownTestProfile` | Measuring one component twice passed even when the workload had six components. | Supply the declared count and reconcile both sets of measured component IDs against the same inventory. |
| `FailureTraceProfile` | A clause lookup can succeed against a superseded specification. | Resolve the clause in the version named by the trace. Coverage is partial. |
| `StrategyProfile` | A single target can leave a second goal unmeasured. | Check that every stated goal has an applicable criterion. Coverage is partial. |
| `AllDeclaredTestsRun` | A test outside the inventory fails the check even if every declared test finished. | Agree on a closed suite and count only conclusive outcomes. The scope now states both requirements. |
| `NoDuplicateEffectAfterRetry` | A limit of eleven attempts fails even if the second attempt produced the only effect. | The standalone scope now states the same ceiling of ten total attempts as the linked retry policy. |
| `GrantMatchesExecution` | A revocation after use can be mistaken for a revocation before use. | Read the revocation history at the instant of execution. A successful match still leaves prior consumption open. |

## Reading the results

The review covered all 815 earlier questions. A new question about an
objection period brings the total to **816 Claims** and **877 links**
to 643 words. Of those words, 179 have multiple Claims. A Claim can also
serve more than one word. There are 44 such questions.

| Compared with the working version 0.1.0 | Count |
|---|---:|
| Existing Claims with a changed program | 290 |
| Existing Claims with a changed ID and the same program | 157 |
| Existing Claims with an unchanged ID | 368 |
| Existing links with a changed binding | 855 of 876 |
| New Claims and links | 1 each |

Two agents can agree on the calculation while disagreeing about the word,
scope or link. A client that caches a prior answer by handle alone can
silently apply it to a different question.

Each [review](../../libraries/claims/reviews.jsonl) is keyed by a full
Claim ID. The [manual](../manuals/claims.md#five-tests-for-a-useful-claim)
describes the five tests. The positive and negative cases are executable.
The other notes explain a passing result that could mislead, a legitimate
case at the limit of the question and the evidence to obtain. For each
linked word, `remaining` identifies further work under that binding.

The [input pairs](../../libraries/claims/tests/input-pairs.jsonl) answer
a separate question. Can changing just one reported field ever change the
answer? The tests also omit that field while holding every other input
fixed. If two completions have opposite results, the partial observation
must remain unresolved. These synthetic values test the implementation.
They give no independent evidence about a deployment. The test data
include 1,632 examples, 38 additional regression cases and 4,846 pairs
across the declared inputs.

### Reading the coverage counts

The [Bootstrap index](../../verification/rattle/coverage.jsonl) records
4,657 clause entries and 1,556 direct dependencies. Across all primary
profiles, 224 clauses are checked on the inputs. Another 2,801 are partial and
1,632 are unchecked. **All 643 words remain incomplete under their
profiles.** The counts describe review judgments. They give each entry
equal weight even when an unchecked condition decides whether to act.
Following a link to another word settles none of its clauses.

For example, `Care` can mean spending time with someone whose problem
cannot be fixed. `CareProfile` asks a narrower question about a recorded
sequence of feedback, review and follow-up. A pass cannot show the action
helped. A visit with no such sequence can still be care.

`ObjectionWindowProfile` checks a report at the time of proposed use.
An objection received by the agreed deadline can block action even if
someone reads it later. Examine the rule, the delivery record, the actor
and action, the current grant and any separate approval. Silence supplies
zero affirmative votes. A supported answer cannot grant permission.

## Moving from the working version 0.1.0

If you tried Claims from an earlier checkout, keep the prior request with
its full IDs for the audit trail. Find the rule in the
[revision list](../../libraries/claims/revisions.jsonl). Each entry names the
previous and current rule IDs, affected bindings and the reason for the change. A boundary correction can change the binding
while keeping the calculation fixed. An editorial change to a clause
note can leave both IDs intact.

Resolve the word again with `./sema --library claims for WORD` and read
the new question. Reconstruct changed inputs from the original evidence.
If needed observations are unavailable, leave them missing. Never relabel
an old connected count as a full roster. Supply the definition, Claim and
binding IDs from the same link. An obsolete pin is a protocol error. It
gives no answer to the new question.

The [Bootstrap review](bootstrap-review.md) describes the separate changes
to word definitions in this release. The [compiler checks](../../rattle/README.md#rebuild-and-verify)
concern the stated computations. The accuracy of observations, the choice
of claim, dependency checks and the decision to act remain separate.
