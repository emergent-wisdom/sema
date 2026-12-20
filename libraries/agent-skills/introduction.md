# Sema design manual · Agent Skills

These 184 cards describe workflows from 32 repositories across 16 domains.
Use them when an agent needs a concrete way to carry out a task or review
the result. The [Bootstrap volume](vocabulary-design.md) covers the 617
shared definitions that agents use by default. This companion keeps its own
identities, sources and vocabulary roots.

Try [BehaviorTestSlices](#behaviortestslices). A passing test looks reassuring
even when it calculates the answer with the very code under test. The card
asks an agent to start with an independent expectation and see the test fail
for the missing behavior. Ask another agent to look up the same card and
check its full identity before using that expectation to review an implementation.

```sh
./sema --library agent-skills lookup BehaviorTestSlices
./sema --library agent-skills search "tdd"
./sema --library agent-skills resolve '{"handle":"DocumentedDesignInterview","depth":1}'
```

The [library guide](../../libraries/agent-skills/README.md) covers Python installation.
The skills retain their 0.2.0 definitions. Their completion criteria describe
evidence to collect. A matching identity establishes which definition was
shared. Evaluating the evidence is a separate task, and these cards have no
compiled Rattle rules. The pinned source link opens the original instructions.
Installing the cards does not install or run the upstream software.

## What might belong in Bootstrap

A workflow earns a place in this volume by making a particular task easier
to perform or assess. To promote a mechanism to Bootstrap, first show what
two independent users would otherwise misunderstand or skip. The
[governing principles](vocabulary-design.md#governing-principles) apply.
These are three candidates for testing across domains.

| Skill | Reusable idea | Test before promotion |
| --- | --- | --- |
| [ReaderTestedDraft](#readertesteddraft) | A new reader must recover a decision from the artifact alone. The Lucence commentary already anticipates a reader test. | Try the same questions on a support handoff and a design proposal. Check whether a reader can identify the next action without coaching. |
| [SkillEvaluationLoop](#skillevaluationloop) | A useful skill can still activate at the wrong times. Measure the quality difference on paired requests separately from missed and unwanted activations. | Test an agent tool and a document workflow. Compare the extra information with what Experiment and RoutingSanityCheck already supply. |
| [DesignDecisionInterview](#designdecisioninterview) | One answer can invalidate the premise of another question. Ask independent questions together and revisit dependencies after each answer. | Try a design review and a service intake. Check whether this adds a reusable question selection strategy to SocraticLoop. |

Changing the Bootstrap definitions would also change the identities that
other agents rely on. For now, keep service-specific instructions in this
volume and use the original handles when discussing the workflows.

## Reading an entry

**Completion** and **Common failure** come from the skill card. **Try this**
is a diagnostic example. **Caller judgment** identifies a choice the caller
retains. These two notes are editorial guidance outside the identity hash.
The source describes the upstream skill at a specific commit. Follow a
linked dependency to see the local definition used by this edition.
