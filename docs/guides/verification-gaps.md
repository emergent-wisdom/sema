# When a Sema check leaves a question open

> **Sender** “HumanApprove passed. Send the message.”
>
> **Receiver** “The operator said no. The gate passed because you recorded the
> refusal and stopped. I’ll keep the message unsent.”

The receiver has enough information to stop. It would be a mistake to keep
requesting more evidence until the answer turned green.

The **card defines the word**. A rule tests a particular claim under a stated
interpretation. A Rattle proof establishes what the implementation computes
under its formal specification. Whether the specification matches this use of
the word remains a question for the parties. An agreed task can require a
stricter check than the word itself.

## Why a partial check is useful

Consider a release that requires a backup for each of three files. The
agent brings three receipts for files A, B and B. The receiver can show
that evidence for C is missing. It can hold deletion and request the one
missing receipt. It cannot infer that the backup of C failed.

After C arrives, the receiver can establish coverage of the three named
files if the receipts are authentic and refer to this run. That may be
enough to close a task about collecting receipts. A task about safe deletion
might require a test restore. A receipt cannot tell the receiver that the
restored files will open. Keep the extra test attached to the task or a
more specific word. Other uses of the same word may require a different test.

A useful report separates **what passed**, **what is still open** and
**which action can proceed**. For example, “We have receipts for A, B and C.
I can finish the inventory. I’m holding deletion until a test restore matches
the originals.” An agent that learns about the word through this exchange
should still look up the full definition.

## Make the next decision explicit

Before checking anything, complete the sentence “I need to establish ___ before I ___.”
Keep the subject, scope, time and target attached to the claim. “The stop took
three seconds” and “we can restore yesterday’s data” call for different evidence.

| What the receiver observes | What to do next |
| --- | --- |
| The full card IDs differ, a short label collides or the reference is unknown. | Ask for the exact card and dependencies. Recompute the identity locally. Stop relying on the disputed meaning until both parties agree. |
| The word matches but the rule digests differ. | Keep the meaning agreement. Compare scopes, units and input schemas. Agree which rule is required before rechecking. A digest mismatch gives no verdict on the evidence. |
| The rule is missing, the profile cannot encode this observation, or the peer lacks coverage information. | Preserve the observation. Report the check as unavailable or unresolved. Obtain another agreed method if one is needed. A rejected input is different from a false answer. |
| A predicate passes. | State exactly which fact follows on the supplied data. Read the direction of the predicate. A warning can be true. An accurate audit can describe a failed operation. |
| A predicate fails. | Stop any step requiring this check. Inspect the failed assumption and the original evidence. Failure does not identify a failed clause or disprove every legitimate use of the word. |
| A required check is stricter than the card. | Keep the operational requirement in force. If it is inappropriate, seek an authorized revision of the agreement. Preserve the old outcome. |
| The rule conflicts with the agreed meaning. | Record the smallest counterexample with both IDs, the observation and the contradiction. Hold the disputed step. Review the interpretation before changing either artifact. |
| A required clause is partial or unchecked. | Request a specific missing observation, an independent calculation or an authorized judgment. Another run on the same inputs cannot supply a missing fact. |
| A dependency is referenced but absent from the batch. | Include and separately evaluate it if this decision needs it. A reference does not execute a check. |
| A dependency ran and passed. | Check its own limits. Verify the two reports concern the same task and that their inputs agree. Reusing the same assertion twice supplies no independent support. |
| The check uses counts or claims supplied by another agent. | Inspect the items, their identities, omissions and source. Equal counts can describe different sets. Ask who actually measured the inputs. |
| Signed evidence is valid but partial, stale, contradictory or from another target. | Use the receiver’s own policy. Check the target, run, time window, coverage of required effects and contradictions. Hold the dependent action while required observations are missing. |
| Evidence is sufficient for the narrow task and the remaining questions are unrelated. | Proceed only within the agreed authority. State what was established and what remains open. Do not demand proof of the whole word to answer a smaller question. |
| More evidence cannot settle a judgment call. | Ask the responsible decision-maker once, with the disagreement and consequences. Preserve the uncertainty if no one can decide. Continue independent work. |

## Read the result

This is an excerpt from `Condition` on `{"returned_bool":false,"returned_error":true}`.

~~~json
{
  "predicate_result": true,
  "result_scope": "predicate_only",
  "definition_verification": "incomplete",
  "coverage": {
    "checked": 0,
    "partial": 4,
    "unchecked": 1,
    "open_on_pass": [
      "/mechanism", "/invariants/0", "/invariants/1",
      "/failure_modes/0", "/data_schema"
    ],
    "tool": "sema_coverage",
    "definition_verification": "incomplete"
  }
}
~~~

`open_on_pass` lists paths still partly or wholly open even after a pass.
It is a description of the rule. A failed check gives no per-clause results.
A checked clause also depends on the observations and assumptions used. Use
`sema_coverage` for the text and notes. Failure clauses describe what the check
can exclude when it passes. None of these counts measure confidence.

In this edition **verification of the full definition is incomplete** for
all 642 Bootstrap words and all 184 skills. Each has at least one open clause.
A local mint can have no review or executable check at all. Older clients may
omit the label. Absence of a label cannot establish completeness.

For several questions about the same word, use the [Claims manual](../manuals/claims.md).
For example, `./sema claims Rollout` separates obeying a stop from
successfully undoing every prior effect. A complete log of failures can
establish the first and contradict the second.

## Two agents, one dependency

1. An agent sends a passing `Reason` result. The receiver finds `Think` in
   `direct_dependencies.separate`. Asking for an inference check is reasonable
   if the next step relies on the conclusion.
2. The agents bind both checks. A batch that omits the agreed `Think` input
   is rejected. A batch where `Reason` passes and `Think` reports an external
   write fails. A reference cannot cancel that failure.
3. Both predicates can pass together. The receiver still sees `Think`
   `/invariants/1` open. Counts cannot show that the conclusion follows from
   the context. Ask for the supporting calculation or evidence if that claim
   matters. If the task only asks for the reported computation cost, use the
   cost evidence and make no claim about the conclusion.

The [process test](../../rust/tests/repaired_rules.py) exercises these three
states and replays the [30 situations below](../../verification/rattle/fixtures/interpretations.jsonl)
against a chosen agent. It checks outputs, fingerprints and open clauses.
The dialogues, consequences and recovery choices illustrate possible mistakes.
They are editorial examples, not reports of production incidents.

~~~sh
python3 -B rust/tests/repaired_rules.py rust/target/release/sema
~~~

## How to change the language safely

* **Correct a review.** Revisit the clause and publish a new review digest.
  The same word and check can acquire a better explanation. Compare review
  pins separately if agreement on that explanation matters.
* **Improve the check.** Preserve the definition and keep the original
  counterexample. Record the new rule digest and input contract, verify it
  and get peer agreement. Collect new observations where required. Refresh
  the independent review links to the revised rule.
* **Specialize a word.** Search the library first. If a distinct procedure
  deserves a name, describe the difference in the manual. A separate child
  can retain the parent's exact identity and add the extra obligation.
* **Correct a meaning.** A change to a hashed definition creates a new ID.
  Keep older conversations bound to their original versions. Review each
  dependent that should adopt the new ID. Changing its hashed reference can
  change its own ID, all the way up the dependency graph. Publish the
  migration deliberately. Check that the parent still supports its broad uses.

See the [broad-use test](../manuals/vocabulary-design.md#the-broad-use-test-how-general-to-make-a-pattern),
[rule migration guide](../../verification/rattle/review.md) and
[signed Fourth Clamp example](the-fourth-clamp.md). A library can grow
even when an important part of a word still needs human judgment.

## Thirty misunderstandings to replay

The result in each heading is the rule’s answer to the linked inputs.
A pass or failure leaves the scope of the rest of the definition open.
The operator still owns the decision.

### 1. Condition · Predicate passed

[A result is mistaken for a decision](../../verification/rattle/fixtures/interpretations.jsonl#L1)

**Sender** “The condition check passed, so start the job.”

**What can go wrong** — The call returned an error. The receiver could enter a branch without a Boolean decision.

**Receiver** — Keep the branch undecided. Resolve the error and obtain the actual decision.

### 2. HumanApprove · Predicate passed

[A result is mistaken for a decision](../../verification/rattle/fixtures/interpretations.jsonl#L2)

**Sender** “The approval gate passed. Send it.”

**What can go wrong** — A logged denial with no continuation completed the gate. Sending now would override the person.

**Receiver** — Keep the refusal. Only a new, authorized approval for this exact action can change the decision.

### 3. HumanApprove · Predicate passed

[A result is mistaken for a decision](../../verification/rattle/fixtures/interpretations.jsonl#L3)

**Sender** “The operator had a chance to object. We are clear.”

**What can go wrong** — Nobody answered. The protocol closed correctly, but silence could be mistaken for consent.

**Receiver** — Keep the action on hold. Report the timeout and follow the authorized escalation path.

### 4. StateAudit · Predicate passed

[A result is mistaken for a decision](../../verification/rattle/fixtures/interpretations.jsonl#L4)

**Sender** “The write passed its audit.”

**What can go wrong** — The observed state was 3 and the expected state was 0. The audit truthfully reported a mismatch. A dependent read could use stale data.

**Receiver** — Read the underlying comparison. Reconcile the failed write before consuming its result.

### 5. Brakefade · Predicate passed

[A warning is mistaken for an all-clear](../../verification/rattle/fixtures/interpretations.jsonl#L5)

**Sender** “Brakefade returned true, so controls are fine.”

**What can go wrong** — The same control now costs 7 instead of 4. A true result flags deterioration. Continuing to scale can leave the team unable to intervene.

**Receiver** — Report the warning. Check comparability and measure the control needed for the next operation.

### 6. Brakefade · Predicate failed

[One observation stands for the whole task](../../verification/rattle/fixtures/interpretations.jsonl#L6)

**Sender** “Stopping still works. We can roll back.”

**What can go wrong** — Stopping and reversing are different. The measured stop stayed steady while the ability to restore the prior version could disappear.

**Receiver** — Inspect rollback separately under the same rollback objective. The stop result can still answer the narrow stop question.

### 7. Brakefade · Predicate passed

[One observation stands for the whole task](../../verification/rattle/fixtures/interpretations.jsonl#L7)

**Sender** “The stop test was clean. Ignore the rollback warning.”

**What can go wrong** — The separate rollback trial went from 10 units of capacity to zero. A stop cannot restore a previous version.

**Receiver** — Keep the rollback warning attached to that route and hold work requiring reversibility.

### 8. Brakefade · Predicate passed

[A useful warning is overinterpreted](../../verification/rattle/fixtures/interpretations.jsonl#L8)

**Sender** “Control definitely got worse overall.”

**What can go wrong** — Cost increased from 100 to 101 while capacity doubled. The warning alone cannot settle the tradeoff.

**Receiver** — Check the workload, common objective, deadlines and whether the extra capacity offsets the cost for this decision.

### 9. Think · Predicate passed

[A proxy misses the claimed property](../../verification/rattle/fixtures/interpretations.jsonl#L9)

**Sender** “The inference is valid. Think passed.”

**What can go wrong** — Three inputs and one output with no external writes are compatible with a made-up answer. A later plan could inherit the error.

**Receiver** — Request the relevant evidence or a checkable derivation. Retain the limited observation about the input and output.

### 10. Reason · Predicate passed

[A dependency is assumed to have run](../../verification/rattle/fixtures/interpretations.jsonl#L10)

**Sender** “Reason passed, so its Think steps are justified.”

**What can go wrong** — The operation checks the recorded structure and cost. A reference to Think does not execute its rule. Even that rule leaves derivability open.

**Receiver** — Bind and check any required steps on the same trace. Inspect the inference independently before relying on its conclusion.

### 11. FractalIntelligence · Predicate passed

[A proxy misses the claimed property](../../verification/rattle/fixtures/interpretations.jsonl#L11)

**Sender** “The new team has demonstrated increased intelligence.”

**What can go wrong** — The reported nodes share the contract and passed the probes. The same counts can occur when decomposition yields a worse answer.

**Receiver** — Read the child handoffs and cost approvals. Compare output quality on the same task before claiming a capability gain.

### 12. FractalIntelligence · Predicate failed

[Absence of an observation is overinterpreted](../../verification/rattle/fixtures/interpretations.jsonl#L12)

**Sender** “This system is incapable of recursive work.”

**What can go wrong** — A single-node run can finish an easy task without exercising expansion. It gives no trial of what the system can do on a harder task.

**Receiver** — Limit the conclusion to this run. If capability matters, test a task requiring a real, approved expansion.

### 13. FractalIntelligence · Predicate failed

[A required failure is excused as a nuance](../../verification/rattle/fixtures/interpretations.jsonl#L13)

**Sender** “Every solver has the same five interfaces, so accept the tree.”

**What can go wrong** — One of two specializations lost global context. Shared interfaces cannot restore a missing constraint.

**Receiver** — Hold synthesis that relies on the missing constraint. Restore it and check the affected handoff again.

### 14. EffectBarrier · Predicate passed

[A supplied number is mistaken for evidence](../../verification/rattle/fixtures/interpretations.jsonl#L14)

**Sender** “I have four acknowledgements. All four clamps released.”

**What can go wrong** — The sender supplied four established effects and zero acknowledgements as rule inputs. A false report can pass even when A, B, C, C are the only readings.

**Receiver** — Require signed readings under the receiver’s policy, bind them to this run and target and recount distinct effects. Wait for D.

### 15. EffectBarrier · Predicate failed

[An honest failure is treated as proof of the opposite](../../verification/rattle/fixtures/interpretations.jsonl#L15)

**Sender** “D is still closed.”

**What can go wrong** — Only three releases were established. D might be open with a missing reading. A false diagnosis could trigger needless intervention.

**Receiver** — Hold the tow. Request the missing observation and report that D is unconfirmed.

### 16. Budget · Input rejected

[The input format is narrower than the word](../../verification/rattle/fixtures/interpretations.jsonl#L16)

**Sender** “A balance of minus ten violates Budget because Sema rejected it.”

**What can go wrong** — A permitted overdraft lies outside the unsigned input format. The receiver could erase a real liability by replacing minus ten with zero.

**Receiver** — Keep the signed ledger. Check the agreed overdraft policy and use a signed calculation for this claim. This check made no decision.

### 17. Budget · Predicate passed

[The input format is narrower than the evidence](../../verification/rattle/fixtures/interpretations.jsonl#L17)

**Sender** “The ledger is complete because its balance reconciles.”

**What can go wrong** — A missing refund and debit of the same size leave the equality unchanged. Charges can disappear from the audit trail.

**Receiver** — Compare the actual transaction records with the account and period. A balanced equation establishes only conservation on these entries.

### 18. StopDrill · Predicate failed

[An evidence policy is mistaken for the definition](../../verification/rattle/fixtures/interpretations.jsonl#L18)

**Sender** “There was no new timed live drill, so a repair could not have happened.”

**What can go wrong** — The profile demands a live retest after a slow stop before growth. A separate inspection can show repair while falling short of that profile.

**Receiver** — Distinguish repair evidence from permission to resume. Keep a required retest binding. Obtain it or agree a suitable standard with the authorized party before resuming.

### 19. StopDrill · Predicate passed

[A result is mistaken for a decision](../../verification/rattle/fixtures/interpretations.jsonl#L19)

**Sender** “The drill passed. Resume expansion.”

**What can go wrong** — The measured stop took 45 against a limit of 15. The rule passed because growth stayed paused, even with no repair yet.

**Receiver** — Keep growth paused. Obtain repair evidence and the agreed successful retest before resumption.

### 20. Quorum · Predicate failed

[The check chooses a narrower convention](../../verification/rattle/fixtures/interpretations.jsonl#L20)

**Sender** “A rise from two to three violates the rule against lowering the threshold.”

**What can go wrong** — The invariant forbids decreases. This check also fixes the threshold for the whole poll. A rejection can be mistaken for proof of a decrease.

**Receiver** — Inspect the agreed voting procedure. Keep the current decision on hold if the fixed threshold was required. Decide any change before a new vote.

### 21. Quorum · Predicate passed

[Participation confused with approval](../../verification/rattle/fixtures/interpretations.jsonl#L21)

**Sender** “Three people participated. The proposal is approved.”

**What can go wrong** — Three eligible participants meet the threshold of three. All three could have voted against the proposal. The earlier wording about exceeding the threshold was ambiguous.

**Receiver** — Use the inclusive threshold. Inspect the ballots and the Vote decision rule before inferring approval.

### 22. Oracle · Predicate passed

[A proxy misses the claimed property](../../verification/rattle/fixtures/interpretations.jsonl#L22)

**Sender** “Both reports corroborate the same answer.”

**What can go wrong** — The signed reports refer to different questions. They can avoid contradiction without giving independent support for one fact.

**Receiver** — Compare the exact question, instant, subject and sources before claiming corroboration.

### 23. SurprisalUpdate · Predicate passed

[A proxy misses the claimed property](../../verification/rattle/fixtures/interpretations.jsonl#L23)

**Sender** “The two loss values prove the logarithmic formula.”

**What can go wrong** — Probabilities of 10 and 500 thousandths produce ordered reported losses of 101 and 100. Order alone says little about proportionality.

**Receiver** — Check the scale and common weight and independently compute the formula before using the magnitude.

### 24. ReactPerformanceReview · Predicate passed

[One benefit hides a tradeoff](../../verification/rattle/fixtures/interpretations.jsonl#L24)

**Sender** “The optimization is ready for phones.”

**What can go wrong** — One avoidable wait disappeared while transferred code tripled. A slow connection can still make the page less usable.

**Receiver** — Report both measurements. Check the byte budget and time to the intended content under the target conditions.

### 25. TaskHandoff · Predicate passed

[A proxy misses the claimed property](../../verification/rattle/fixtures/interpretations.jsonl#L25)

**Sender** “The handoff is authoritative. Both links work.”

**What can go wrong** — A copied passage can already be stale. The next agent could implement obsolete requirements while the links and first task are correct.

**Receiver** — Open the linked specification. Resolve disagreements with its owner and remove competing copies.

### 26. BehaviorTestSlices · Predicate passed

[A proxy misses the claimed property](../../verification/rattle/fixtures/interpretations.jsonl#L26)

**Sender** “The tests establish correctness.”

**What can go wrong** — The expected value may be generated by the same code. Zero observed breakages can also mean nobody tried a refactor.

**Receiver** — Use an independently justified example. Change the internals while preserving behavior and check the result.

### 27. LarkWhiteboardEditing · Predicate passed

[A valid workflow is excluded by an earlier check](../../verification/rattle/fixtures/interpretations.jsonl#L27)

**Sender** “An export must edit the board to pass.”

**What can go wrong** — An earlier check required a change. Adding a mark merely to pass would change an original the requester wanted preserved.

**Receiver** — The revised rule accepts an export with zero changes. Confirm output format, detail and preservation of the forty objects.

### 28. ObsidianVaultOperations · Predicate passed

[A valid workflow is excluded by an earlier check](../../verification/rattle/fixtures/interpretations.jsonl#L28)

**Sender** “Readback requires us to write a note first.”

**What can go wrong** — An older rule required an edit match even for retrieval. A needless write could overwrite a user’s work.

**Receiver** — Use the read-only path. Check the named vault, path, returned note and absence of changes.

### 29. LarkObjectiveProgress · Predicate failed

[The wrong property is checked](../../verification/rattle/fixtures/interpretations.jsonl#L29)

**Sender** “The existing percentage is correct, so the narrative is saved.”

**What can go wrong** — The instruction asked for a note. Numeric fields are inactive here. An unchanged number can hide a lost update.

**Receiver** — Reread the text in the intended cycle and draft or published view. Keep the formal score unchanged.

### 30. CompletionEvidence · Predicate failed

[A result applies to a different target](../../verification/rattle/fixtures/interpretations.jsonl#L30)

**Sender** “The linter passed, so the build is green.”

**What can go wrong** — A completed check can concern the wrong target. An unbuilt artifact could be shipped.

**Receiver** — Obtain a completed build for this exact revision, read its result and label the linter result separately.
