# Sema design manual · Agent Skills

These 184 cards describe workflows from 32 repositories across 16 domains.
Use them when an agent needs a concrete way to carry out a task or review
the result. The [Bootstrap volume](vocabulary-design.md) covers the 620
shared definitions that agents use by default. This companion keeps its own
identities, sources and vocabulary roots.

Try [BehaviorTestSlices](#behaviortestslices). A passing test looks reassuring
even when it calculates the answer with the very code under test. The card
asks an agent to start with an independent expectation and see the test fail
for the missing behavior. Ask another agent to look up the same card and
check its full identity before using that expectation to review an implementation.

```sh
./sema --library agent-skills demo
./sema --library agent-skills variant BehaviorTestSlices
./sema --library agent-skills search "tdd"
./sema --library agent-skills resolve '{"handle":"DocumentedDesignInterview","depth":1}'
```

The [library guide](../../libraries/agent-skills/README.md) covers Python installation.
The skills retain their 0.2.0 definitions. Their separate
[Rattle rules](../../verification/rattle/README.md) check evidence supplied
by the caller. The source link opens the original instructions. Installing
a card leaves the upstream software untouched.

## What entered Bootstrap

We reviewed proposed definitions in the [Bootstrap manual](vocabulary-design.md)
before adding them. For this curated expansion the test was whether two agents
could use the mechanism across domains, identify a distinct failure and agree
on what evidence to collect. The review considered neighboring cards and
counterexamples. It establishes a reason to include the pattern without
claiming a measured improvement or a history of deployment incidents.

| Source skill | Bootstrap pattern | What another agent can now challenge |
| --- | --- | --- |
| [ReaderTestedDraft](#readertesteddraft) | [FreshReaderTest](vocabulary-design.md#freshreadertest4262) | A new reader of a proposal or handoff must recover the required answers from that version alone. An answer supplied after a hint gets no credit. |
| [SkillEvaluationLoop](#skillevaluationloop) | [SelectiveAidEvaluation](vocabulary-design.md#selectiveaidevaluation3794) | A tool or checklist can help when used and still activate on the wrong tasks. Compare paired outcomes separately from missed and unwanted activations. |
| [DesignDecisionInterview](#designdecisioninterview) | [DependencyOrderedInterview](vocabulary-design.md#dependencyorderedinterview6920) | In a design review or a service intake, an earlier choice can remove a later option. Set the dependent answer aside when its premise changes. |

These three cards have their own identities. The 184 workflows stay in this
library so a shared mechanism can travel without its originating tool,
vendor or editorial conventions. A workflow with no distinct general
mechanism can still be useful here.

## Reading an entry

**Completion** and **Common failure** come from the skill card. **Try this**
is a diagnostic example. **Caller judgment** identifies a choice the caller
retains. These notes and the rule sit outside the card identity. Follow a
linked dependency to see the local definition used by this edition.

**Mechanical** means the core result can be checked against supplied
observations, such as a set of returned IDs. **Assisted** means a reviewer
must establish a material condition, such as whether a citation supports a
claim. **Judgment** means the check covers only a process or evidence
requirement. A seed replay can reproduce a frame without telling you whether
the artwork succeeds.

For [BehaviorTestSlices](#behaviortestslices), try two behavior changes with
independent expectations. If only one test failed before the change and
passed afterward, the check fails even when both pass today. A reviewer
must still examine where the expectations came from.

Counts refer to distinct items in the stated set. Use the same units,
time window and population on both sides of a comparison. Supply actual
observations for every input. An unknown count must stay unknown until
measured. Entering zero can turn missing evidence into a false pass.
A proof establishes that a function computes its stated test for all typed
inputs. The agent collecting those inputs remains responsible for their accuracy.
