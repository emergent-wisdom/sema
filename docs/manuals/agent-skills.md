<!-- Generated with scripts/generate_design_manual.py from the skills library and Rattle rules. -->

# Sema design manual · Agent Skills

These 184 cards describe workflows from 32 repositories across 16 domains.
Use them when an agent needs a concrete way to carry out a task or review
the result. The [Bootstrap volume](vocabulary-design.md) covers the 642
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
./sema --library agent-skills coverage '{"ref":"BehaviorTestSlices","depth":1}'
./sema --library agent-skills search "tdd"
./sema --library agent-skills resolve '{"handle":"DocumentedDesignInterview","depth":1}'
```

The [library guide](../../libraries/agent-skills/README.md) covers Python installation.
The skills retain their 0.2.0 definitions. Their separate
[Rattle rules](../../verification/rattle/README.md) check evidence supplied
by the caller. The source link opens the original instructions. Installing
a card leaves the upstream software untouched.

## When the check covers only part of the work

The card defines the workflow. The rule tests a particular claim about it.
For example, `ReactPerformanceReview` can pass after removing one wait even
if the code download triples. A receiver protecting a download budget needs
the byte counts and a separate limit. A receiver checking only whether the
wait was removed can proceed on trustworthy measurements of that change.

Read the clause notes after either answer. Ask for the missing evidence
that the next decision depends on. Keep agreed requirements in force until
both parties explicitly change the plan. See [failure cases and recovery](../guides/verification-gaps.md).

## What entered Bootstrap

We reviewed proposed definitions in the [Bootstrap manual](vocabulary-design.md)
before adding them. For this curated expansion the test was whether two agents
could use the mechanism across domains, identify a distinct failure and agree
on what evidence to collect. The review considered neighboring cards and
counterexamples. It establishes a reason to include the pattern without
claiming a measured improvement or a history of deployment incidents.

| Related skills | Bootstrap pattern | What another agent can now challenge |
| --- | --- | --- |
| [ReaderTestedDraft](#readertesteddraft) | [FreshReaderTest](vocabulary-design.md#freshreadertest4262) | A new reader of a proposal or handoff must recover the required answers from that version alone. An answer supplied after a hint gets no credit. |
| [SkillEvaluationLoop](#skillevaluationloop) | [SelectiveAidEvaluation](vocabulary-design.md#selectiveaidevaluation0f6c) | A tool or checklist can help when used and still activate on the wrong tasks. Compare paired outcomes separately from missed and unwanted activations. |
| [DesignDecisionInterview](#designdecisioninterview) | [DependencyOrderedInterview](vocabulary-design.md#dependencyorderedinterview6920) | In a design review or a service intake, an earlier choice can remove a later option. Set the dependent answer aside when its premise changes. |
| [AnalyticsEventDiscovery](#analyticseventdiscovery), [AnalyticsInstrumentationPlan](#analyticsinstrumentationplan), [EventMeasurementPlan](#eventmeasurementplan) | [AttemptOutcomeAccounting](vocabulary-design.md#attemptoutcomeaccounting53a4) | Two success records refer to one request. A second request still needs an outcome. |
| [AnimationFrameBudget](#animationframebudget), [BrowserPerformanceAudit](#browserperformanceaudit), [ReactNativeListPerformance](#reactnativelistperformance), [ReactPerformanceReview](#reactperformancereview), [MeasuredPerformanceChange](#measuredperformancechange) | [CostBreakdownTest](vocabulary-design.md#costbreakdownteste817) | Faster packing saves no delivery time if a parallel approval still takes longer. Measure both the part and the whole. |
| [ArchitectureOpportunityReview](#architectureopportunityreview), [DeepModuleDesign](#deepmoduledesign) | [DecisionRedistributionTest](vocabulary-design.md#decisionredistributiontest037f) | After removing a central desk, who now decides whether each exception qualifies? Count new decisions at every affected team. |
| [HyperFramesComposition](#hyperframescomposition), [RemotionFrameDrivenMarkup](#remotionframedrivenmarkup), [SeededGenerativeArt](#seededgenerativeart), [HyperFramesMediaAssets](#hyperframesmediaassets) | [DeclaredInputReplay](vocabulary-design.md#declaredinputreplaydb47) | Replay the same inputs after a different navigation history. A changed result reveals a missing dependency. |
| [WordDocumentEditing](#worddocumentediting), [SpreadsheetFormulaEditing](#spreadsheetformulaediting), [CopyEditingPasses](#copyeditingpasses), [LarkDocumentEditing](#larkdocumentediting), [LarkWhiteboardEditing](#larkwhiteboardediting) | [EditBoundaryCheck](vocabulary-design.md#editboundarycheck994d) | A spreadsheet can display the same total after a formula becomes a constant. Check the protected formula as well as the displayed number. |
| [VerticalSliceTickets](#verticalslicetickets) | [EndToEndIncrement](vocabulary-design.md#endtoendincrement441a) | Saving a request falls short of a promised round trip when the recipient cannot retrieve it. |
| [ActivationJourney](#activationjourney) | [LeadingIndicatorTest](vocabulary-design.md#leadingindicatortest780b) | Reconstruct the first-week groups using only records available then. Later outcomes cannot decide who was engaged in week one. |
| [ConversionExperiment](#conversionexperiment) | [PrespecifiedAnalysis](vocabulary-design.md#prespecifiedanalysiseb37) | Keep a neutral primary result visible when a later subgroup search looks promising. Test the new hypothesis on fresh cases. |
| [ObsidianCanvasGraph](#obsidiancanvasgraph), [ObsidianNote](#obsidiannote) | [ReferenceIntegrityCheck](vocabulary-design.md#referenceintegritycheck92ee) | Check links in every component of a diagram. A walk from the first node can miss an entire disconnected group. |
| [RegressionFeedbackLoop](#regressionfeedbackloop), [BehaviorTestSlices](#behaviortestslices), [RedGreenRefactor](#redgreenrefactor), [RootCauseComparison](#rootcausecomparison) | [RegressionWitness](vocabulary-design.md#regressionwitness4fd4) | An old version that times out before reaching the assertion gives no evidence that the test detects the defect. |
| [DocumentedResearchReproduction](#documentedresearchreproduction), [ResearchRunEvidence](#researchrunevidence), [PaperImplementationEvidence](#paperimplementationevidence) | [ReproductionCheck](vocabulary-design.md#reproductioncheckda4b) | Two reports show 94 percent. Check whether both counted incomplete cases the same way before accepting a match. |
| [GoogleDriveFileLookup](#googledrivefilelookup), [LarkTaskLookup](#larktasklookup), [LarkBaseRecordWork](#larkbaserecordwork), [BrowserSnapshotActions](#browsersnapshotactions), [NeonDatabaseConnection](#neondatabaseconnection), [AzureValidatedDeployment](#azurevalidateddeployment), [LarkMeetingArtifactLookup](#larkmeetingartifactlookup), [PrismaPostgresProvisioning](#prismapostgresprovisioning), [NeonBranchStorage](#neonbranchstorage), [NeonBackendSelection](#neonbackendselection), [FirebaseProjectSetup](#firebaseprojectsetup) | [TargetBinding](vocabulary-design.md#targetbinding11c2) | When two accounts each have an Orders inbox, an agent must check which one will receive the write. |
| [UserInterviewGuide](#userinterviewguide) | [UnaidedRecallInterview](vocabulary-design.md#unaidedrecallinterview4bf5) | A delay first mentioned by the interviewer cannot count as a reason the respondent volunteered. |

These 16 patterns have their own identities. The 184 workflows stay in this
library so a shared mechanism can travel without its originating tool,
vendor or editorial conventions. A workflow with no distinct general
mechanism can still be useful here.

## Reading an entry

**Completion** and **Common failure** come from the skill card. **Try this**
is a diagnostic example. **Caller judgment** identifies a choice the caller
retains. These notes and the rule sit outside the card identity. Follow a
linked dependency to see the local definition used by this edition.

Each skill has three reviewed clauses. Read **Workflow** for the mechanism,
**Completion** for the desired result and **Failure** for the risk the
workflow addresses. A `checked` clause follows from a pass given the stated
input meanings and truthful observations. For a failure, that means the
pass excludes it on those assumptions. `partial` identifies an open part.
`unchecked` means the rule provides no evidence about the clause.
**Verification of the full definition is incomplete for every skill in this
edition.** Use the three notes to decide which observations matter to the
next step. When a review is missing, leave the question open.

Use the coverage command above to see the observations behind each judgment.
Depth one also shows the reviews of directly referenced skills. Those links
identify separate checks. Looking them up never runs them. A stronger review
can change the notes while preserving the original card and rule identities.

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

| Check type | Skills | What a passing result establishes |
| --- | ---: | --- |
| Mechanical | 65 | The supplied measurements meet the stated test. |
| Assisted | 98 | The measurable conditions hold, subject to review. |
| Judgment | 21 | There is a record of the process or evidence. |

## Where judgment is essential

A passing check for any of the following skills only establishes that the listed process or evidence conditions hold. A person still has to assess the outcome.

- **Agent workflows** · [DesignDecisionInterview](#designdecisioninterview) · [DesignPlayback](#designplayback)
- **Design** · [InterfaceMotionReview](#interfacemotionreview) · [SeededGenerativeArt](#seededgenerativeart) · [SubjectLedInterface](#subjectledinterface) · [VisualArtDirection](#visualartdirection)
- **Documents** · [InternalUpdateWriting](#internalupdatewriting)
- **Engineering** · [ArchitectureDecisionRecord](#architecturedecisionrecord) · [ArchitectureOpportunityReview](#architectureopportunityreview) · [ConversationToSpec](#conversationtospec) · [DeepModuleDesign](#deepmoduledesign) · [DomainGlossary](#domainglossary)
- **Learning** · [MissionBasedLessons](#missionbasedlessons)
- **Marketing** · [CopyEditingPasses](#copyeditingpasses) · [ProductPositioningBrief](#productpositioningbrief)
- **Research** · [IndependentDraftCritique](#independentdraftcritique) · [MarketplaceProductViability](#marketplaceproductviability) · [PressureTestAnIdea](#pressuretestanidea) · [UserInterviewGuide](#userinterviewguide)
- **Writing** · [CollectWritingFragments](#collectwritingfragments) · [DevelopAnArticle](#developanarticle)

## Browse by domain

- [Agent workflows](#agent-workflows) (15)
- [Business operations](#business-operations) (1)
- [Cloud operations](#cloud-operations) (19)
- [Collaboration](#collaboration) (13)
- [Data engineering](#data-engineering) (20)
- [Design](#design) (12)
- [Documents](#documents) (6)
- [Engineering](#engineering) (19)
- [Knowledge management](#knowledge-management) (6)
- [Learning](#learning) (2)
- [Marketing](#marketing) (19)
- [Media](#media) (13)
- [Research](#research) (15)
- [Testing](#testing) (7)
- [Web development](#web-development) (14)
- [Writing](#writing) (3)

## Agent workflows

[BrowserSnapshotActions](#browsersnapshotactions) · [DesignDecisionInterview](#designdecisioninterview) · [DesignPlayback](#designplayback) · [DocumentedDesignInterview](#documenteddesigninterview) · [FindAgentSkills](#findagentskills) · [GoogleAgentDevelopment](#googleagentdevelopment) · [GoogleAgentScaffolding](#googleagentscaffolding) · [GoogleAgentTelemetry](#googleagenttelemetry) · [IndependentAgentTasks](#independentagenttasks) · [InlinePlanExecution](#inlineplanexecution) · [ReviewedAgentImplementation](#reviewedagentimplementation) · [SkillBehaviorTrials](#skillbehaviortrials) · [SkillEvaluationLoop](#skillevaluationloop) · [StartDesignInterview](#startdesigninterview) · [TaskHandoff](#taskhandoff)

### BrowserSnapshotActions

`BrowserSnapshotActions#94e1` · Drive a browser task using a version-matched guide and references to elements in the current page state. [agent-browser]

Read the installed agent-browser core guide and select a session for the task. Navigate to the relevant page and capture its interactive accessibility tree. Act on an element from that snapshot, wait for the resulting state and refresh the snapshot after navigation or a meaningful change.

**Completion**  The final page state directly shows the requested result in the same task session.

**Common failure**  An element reference from an earlier page state can select the wrong control or disappear after the page rerenders.

**Try this**  Sort a shopping cart by price. Check whether the reference for the third item still selects the same product before changing its quantity.

**Caller judgment**  Choose a stable product identifier and an observable sign that the update succeeded.

**Rattle check · assisted**  Checks each element action used a current snapshot and targeted the intended element, with an observed result in the task session. A reviewer judges element identity and whether that sign proves success.

- **Workflow** · `partial` · Current snapshots, intended targets and a same-session outcome are required. Inspect navigation, waiting and refresh history separately.
- **Completion** · `partial` · The final session must show a success sign. A stale banner can be a poor witness for this action.
- **Failure** · `checked` · A reference from an earlier page state cannot count as a current snapshot action.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L28) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L28) · `./sema --library agent-skills coverage BrowserSnapshotActions`

[vercel-labs/agent-browser / agent-browser](https://github.com/vercel-labs/agent-browser/blob/f0a98351ec920bd826b22c98dacf8414f04b9832/skills/agent-browser/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L28)

### DesignDecisionInterview

`DesignDecisionInterview#f4b5` · Resolve interacting design choices in an order that lets each answer inform the next round. [grilling]

Draw the open choices as a tree of prerequisites. Look up factual questions in the project. Present the currently independent decisions together, each with a recommendation, then revise the tree from the answers.

**Completion**  The participants agree on the design and can account for every branch that affected it.

**Common failure**  Asking dependent questions in the same round bakes an unconfirmed decision into later answers.

**Try this**  Ask whether caching is warranted before comparing cache providers. If the answer is no, the second decision disappears.

**Caller judgment**  Choose which open decisions are independent enough to settle together.

**Rattle check · judgment**  Checks branch accounting, recommendations on presented decisions, prerequisite order and participant confirmation. Participants judge whether branches were correctly pruned and everyone understands the same design.

- **Workflow** · `partial` · Recommendations, order and branch dispositions are counted. The graph, factual research and changes after answers require inspection.
- **Completion** · `partial` · Confirmation and a recorded disposition for every listed branch cannot show that everyone understood each choice.
- **Failure** · `checked` · A dependent question asked with an unsettled prerequisite would raise the forbidden early count.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L45) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L45) · `./sema --library agent-skills coverage DesignDecisionInterview`

[mattpocock/skills / grilling](https://github.com/mattpocock/skills/blob/6f7f7831a625f040a8e06a0e7954826b87ce775a/skills/productivity/grilling/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L45)

### DesignPlayback

`DesignPlayback#a8ed` · Develop a design with the requester before writing its implementation plan. [brainstorming]

Inspect the existing project to separate known facts from open decisions. Discuss the viable approaches and the trade-offs that would change the choice. Play back the proposed design, capture it at an appropriate level of detail and obtain agreement before planning. The upstream skill also refers to [ImplementationPlan](#implementationplan).

**Completion**  The requester has reviewed the actual design and its alternatives, and the written version is ready for planning.

**Common failure**  A positive reaction to an idea can be mistaken for approval of details the user has yet to see.

**Try this**  Show the requester the proposed design alongside the main alternative. Confirm that agreement covers the specific trade-off before planning.

**Caller judgment**  You judge how much detail the written design needs before planning can safely begin.

**Rattle check · judgment**  Checks review of the written design, alternatives and trade-offs, with approval covering the current design before planning begins. A reviewer judges whether agreement covers the decisive trade-offs and the design has sufficient detail.

- **Workflow** · `partial` · The written version, alternatives, trade-offs and approval timing are covered. Check the original facts and depth of discussion separately.
- **Completion** · `partial` · Showing alternatives and obtaining approval for the written version cannot establish readiness for planning.
- **Failure** · `checked` · A reaction to an unseen idea cannot supply both presentation and approval of the current design.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L46) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L46) · `./sema --library agent-skills coverage DesignPlayback`

[obra/superpowers / brainstorming](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/brainstorming/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L46)

### DocumentedDesignInterview

`DocumentedDesignInterview#0b90` · Pair a design interview with a living project glossary and a record of important trade-offs. [grill-with-docs]

Use grilling to resolve open decisions by dependency. Alongside it, use domain-modeling to probe ambiguous terms against code examples. Record agreed vocabulary as it emerges and capture a decision record when a consequential trade-off warrants one. The upstream skill also refers to [DomainGlossary](#domainglossary), [DesignDecisionInterview](#designdecisioninterview).

**Completion**  The conversation's resolved terms appear in the right glossary, and consequential decisions have a retrievable rationale.

**Common failure**  Running only the interview leaves future readers without the terminology that made the decision intelligible.

**Try this**  Hand the decision to someone who missed the conversation. If they must ask what a key word meant, the glossary entry is missing even though the interview finished.

**Caller judgment**  Which trade-offs are consequential enough to earn a decision record is a threshold you set.

**Rattle check · assisted**  Checks the interview resolved terms or decisions, each agreed term appears in its glossary and each consequential decision has a rationale. A reviewer identifies consequential choices and judges clarity.

- **Workflow** · `partial` · Checks glossary entries and consequential rationales. The interview order and code probes are unobserved.
- **Completion** · `partial` · Counts require the agreed terms and recorded reasons. Inspect retrieval, clarity and whether all consequential choices were identified.
- **Failure** · `partial` · A missing agreed entry fails. A key term never recognized as needing agreement can still be lost.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L49) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L49) · `./sema --library agent-skills coverage DocumentedDesignInterview`

[mattpocock/skills / grill-with-docs](https://github.com/mattpocock/skills/blob/6f7f7831a625f040a8e06a0e7954826b87ce775a/skills/engineering/grill-with-docs/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L49)

### FindAgentSkills

`FindAgentSkills#f8c2` · Find an existing agent skill for a concrete job and provide the user with a traceable choice. [find-skills]

Describe the task using its domain and intended output. Check the popular directory entries, then search narrower task terms or a known owner. Compare fit, publisher and adoption evidence, and report the exact skill name, source, directory link and installation instruction.

**Completion**  A user can distinguish the suggested skill from similarly named packages and inspect its source before choosing it.

**Common failure**  Searching broad terms and returning the first hit can recommend a popular skill that solves a different task.

**Try this**  Ask whether the user could tell two skills called pdf-tools apart from your report alone, using only the publisher, source link and install line you gave.

**Caller judgment**  Weighing adoption evidence against a closer fit from a lesser-known publisher is a judgment you must own.

**Rattle check · assisted**  Checks that every recommended skill carries its publisher, source link and install instruction and that each link leads to the named skill. A reviewer judges whether the skill fits the task and how adoption evidence was weighed.

- **Workflow** · `partial` · Publisher, source, installation details and link destinations are checked. Search strategy, directory entry and adoption comparisons need review.
- **Completion** · `partial` · Named source links and publishers help disambiguate packages. Check that the installer selects the same package and a user can tell them apart.
- **Failure** · `unchecked` · No input measures search specificity, candidate comparison or suitability for the task.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L58) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L58) · `./sema --library agent-skills coverage FindAgentSkills`

[vercel-labs/skills / find-skills](https://github.com/vercel-labs/skills/blob/57217cf86ba38148a57af9e90d14a4c049558330/skills/find-skills/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L58)

### GoogleAgentDevelopment

`GoogleAgentDevelopment#7c04` · Take a Google agent from a defined task through evaluation and deployment. [google-agents-cli-workflow]

Record the goal, tools and acceptance examples. Study a relevant recipe, scaffold or enhance the project, then implement the behavior in that structure. Run the evaluation before deployment and inspect real telemetry afterward when the deployment supports it.

**Completion**  The result includes a runnable agent and evaluation evidence tied to the original task.

**Common failure**  Jumping from a working demo to deployment leaves no repeatable way to catch regressions.

**Try this**  A demo that handles your favorite prompt is convincing. The stronger evidence is the recorded acceptance examples passing in an evaluation you can rerun after the next change.

**Caller judgment**  What evaluation result is good enough to justify deployment is a bar you set.

**Rattle check · assisted**  Checks a runnable agent and evaluation of the task examples, with deployment conditional on prior evaluation meeting the caller's bar. A reviewer judges example coverage and whether the bar is sufficient.

- **Workflow** · `partial` · Execution, evaluated examples and conditional deployment timing and threshold are checked. Recipe choice, tool set and live telemetry need review.
- **Completion** · `checked` · The agent must run and every declared task acceptance example must be evaluated. Success on all examples is a separate choice.
- **Failure** · `partial` · A deployment needs prior evaluation. No input shows that the examples or environment can be rerun.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L69) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L69) · `./sema --library agent-skills coverage GoogleAgentDevelopment`

**Related skills**  [GoogleAgentEvaluation](#googleagentevaluation) · [GoogleAgentScaffolding](#googleagentscaffolding) · [GoogleAgentTelemetry](#googleagenttelemetry)

[google/agents-cli / google-agents-cli-workflow](https://github.com/google/agents-cli/blob/ea7a3c9003d11514c5ba5a46a7ceaffb333e5b76/skills/google-agents-cli-workflow/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L69)

### GoogleAgentScaffolding

`GoogleAgentScaffolding#4dca` · Create or extend a Google agent project with the right evaluation and deployment layout. [google-agents-cli-scaffold]

Clarify the task, tools and prototype or deployment requirements first. Choose the matching template and check whether the repository needs a new project or an enhancement. Inspect the generated entry point, evaluation files and infrastructure before modifying agent behavior.

**Completion**  The scaffold runs in the selected language and includes the files needed for the requested development path.

**Common failure**  Creating a new scaffold over an established project can discard working code or conventions.

**Try this**  A scaffold that runs proves the template works. Open its evaluation files and infrastructure and ask whether they fit the development path the user requested.

**Caller judgment**  Whether the work is a prototype or headed for deployment is your call, and it selects the template.

**Rattle check · assisted**  Check the prior project inspection, reported unintended replacements, execution, entry point review and files for the development path. Review the diff, preservation of existing behavior and template fit separately.

- **Workflow** · `partial` · Require a prior inspection and no recorded unintended replacements as well as the scaffold checks. Review template selection and existing project conventions.
- **Completion** · `partial` · The scaffold must run and provide the listed files. Verify that the list reflects the actual development path.
- **Failure** · `partial` · A reported unintended overwrite fails. Inspect the preexisting tree and actual changes for unnoticed losses.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L71) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L71) · `./sema --library agent-skills coverage GoogleAgentScaffolding`

**Related skills**  [GoogleAgentDevelopment](#googleagentdevelopment) · [GoogleAgentEvaluation](#googleagentevaluation)

[google/agents-cli / google-agents-cli-scaffold](https://github.com/google/agents-cli/blob/ea7a3c9003d11514c5ba5a46a7ceaffb333e5b76/skills/google-agents-cli-scaffold/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L71)

### GoogleAgentTelemetry

`GoogleAgentTelemetry#550c` · Choose and verify an observability tier for an agent deployment. [google-agents-cli-observability]

Identify the runtime, target deployment and whether the need is tracing, prompt-response logs or aggregate analytics. Check which telemetry the runtime supports and what infrastructure that tier requires. Send one representative request and follow its trace or record into the chosen destination.

**Completion**  The observed request can be matched to its deployment and to the chosen trace, log or analytics record.

**Common failure**  Assuming every language exports the same signals leaves an apparently configured deployment with no usable traces.

**Try this**  Send a synthetic request with a distinct marker and record the time and deployment. Find the matching trace, log entry or change in the selected metric.

**Caller judgment**  You choose between tracing, prompt-response logs and aggregate analytics according to the question you need answered.

**Rattle check · assisted**  Checks each test request was served by the intended deployment and correlated with telemetry at the chosen destination. A reviewer judges whether the evidence, especially an aggregate metric change, identifies that request.

- **Workflow** · `partial` · Requests must reach the target and have a reported correlation. Inspect runtime support, signal type and infrastructure separately.
- **Completion** · `partial` · All test requests have reported matches at the destination. An aggregate increment may still belong to a different request.
- **Failure** · `partial` · Missing correlations fail. The selected signal could be a metric even when the needed trace is unavailable.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L72) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L72) · `./sema --library agent-skills coverage GoogleAgentTelemetry`

**Related skills**  [GoogleAgentDevelopment](#googleagentdevelopment) · [GoogleAgentScaffolding](#googleagentscaffolding)

[google/agents-cli / google-agents-cli-observability](https://github.com/google/agents-cli/blob/ea7a3c9003d11514c5ba5a46a7ceaffb333e5b76/skills/google-agents-cli-observability/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L72)

### IndependentAgentTasks

`IndependentAgentTasks#0aec` · Use parallel agents when several investigations can proceed without shared mutable state. [dispatching-parallel-agents]

Group issues by independent cause or subsystem. Give each agent a bounded question, evidence and expected return format. Review their reports together, inspect overlapping edits and run the integrated checks.

**Completion**  The combined changes pass the relevant suite and every worker's conclusion survives a spot check.

**Common failure**  Splitting symptoms of one underlying defect across workers can produce conflicting fixes.

**Try this**  Two workers each report a passing fix, yet both edited the same config default in opposite directions. Their separate green results say nothing until the integrated suite runs.

**Caller judgment**  How finely to cut the groups is yours to set, and each boundary is a bet about hidden coupling.

**Rattle check · assisted**  Checks integrated tests passed, each worker's conclusions survived spot checks and overlapping edits were inspected. A reviewer assesses those checks and whether the split concealed shared causes.

- **Workflow** · `partial` · Integrated tests, worker conclusions and overlapping edits are checked. Cause grouping and task briefs need inspection.
- **Completion** · `partial` · A nonempty combined suite and upheld conclusions are required. Confirm that the suite covers the relevant interaction.
- **Failure** · `partial` · A failing suite or unexamined overlap blocks acceptance. Two fixes in separate files may still conflict.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L86) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L86) · `./sema --library agent-skills coverage IndependentAgentTasks`

[obra/superpowers / dispatching-parallel-agents](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/dispatching-parallel-agents/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L86)

### InlinePlanExecution

`InlinePlanExecution#08f7` · Carry a written implementation plan through one session with a durable record of evidence. [executing-plans]

Check the plan against its spec and initialize or resume its progress ledger. Implement each task against its brief and compare observed output with the expected behavior. Record decisions and test evidence before advancing, then review the complete change. The upstream skill also refers to [BranchIntegrationChoice](#branchintegrationchoice), [RootCauseComparison](#rootcausecomparison), [RedGreenRefactor](#redgreenrefactor), [IsolatedWorktreeBaseline](#isolatedworktreebaseline), [CompletionEvidence](#completionevidence).

**Completion**  Each finished task has a corresponding result in the ledger and the complete branch has received a final review.

**Common failure**  An in-memory checklist loses decisions on context reset and can cause an already completed task to be repeated.

**Try this**  Pretend the session ended now and a stranger opened the ledger. They should be able to name the next task and the reason behind the last decision.

**Caller judgment**  When observed output differs from the plan, you decide whether the code or the plan is wrong.

**Rattle check · mechanical**  Checks completion against the current plan, ledger results and test evidence per finished task, decisions on deviations and final review of the current branch. A reviewer assesses the evidence and decisions.

- **Workflow** · `partial` · Task totals, evidence, decisions and final review are checked. Inspect the opening comparison and the time of each ledger entry.
- **Completion** · `checked` · Every finished task has a ledger result and the final review must cover the current branch.
- **Failure** · `partial` · Ledger results and recorded decisions are required. Their durability and behavior after a context reset are untested.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L88) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L88) · `./sema --library agent-skills coverage InlinePlanExecution`

**Related skills**  [ImplementationPlan](#implementationplan)

[obra/superpowers / executing-plans](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/executing-plans/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L88)

### ReviewedAgentImplementation

`ReviewedAgentImplementation#f635` · Give each independently scoped plan task a fresh implementer and a separate review. [subagent-driven-development]

Create a plan-specific ledger and capture the revision before dispatch. Supply the task brief to its implementer. Give a fresh reviewer the completed report and entire task diff, then record fixes and dispositions before final whole-branch review. The upstream skill also refers to [BranchIntegrationChoice](#branchintegrationchoice), [IsolatedWorktreeBaseline](#isolatedworktreebaseline).

**Completion**  The ledger identifies the implemented revision and review result for every task, including unresolved findings.

**Common failure**  Reviewing only the last commit of a multi-commit task hides earlier changes from the reviewer.

**Try this**  Pick a change from the first of several task commits that survives in the final tree. Ask the reviewer to locate it in the diff they received.

**Caller judgment**  Which unresolved findings may ride into the final whole-branch review remains the caller's judgment.

**Rattle check · mechanical**  Checks the ledger records implemented revisions and review results per task, full diffs received fresh review, findings have statuses and a branch review is recorded. A reviewer judges which unresolved findings can carry forward.

- **Workflow** · `partial` · Per-task results, full reviews, dispositions and branch review are covered. Dispatch briefs and the order of reviews need inspection.
- **Completion** · `checked` · Every task needs its implemented revision and review result and every reported finding needs a status, including unresolved ones.
- **Failure** · `checked` · A last-commit-only review cannot count as a fresh review of the entire task diff when earlier changes survive.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L161) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L161) · `./sema --library agent-skills coverage ReviewedAgentImplementation`

[obra/superpowers / subagent-driven-development](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/subagent-driven-development/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L161)

### SkillBehaviorTrials

`SkillBehaviorTrials#6576` · Test a proposed agent skill against the behavior it is supposed to change. [writing-skills]

Create a realistic pressure scenario and observe baseline agent responses without the skill. Write guidance for the specific mistake, exercise it with independent runs and manually inspect apparent successes. Revise the wording where responses still diverge. The upstream skill also refers to [RedGreenRefactor](#redgreenrefactor).

**Completion**  The revised skill produces the desired behavior across repeat trials and the supporting examples have been inspected.

**Common failure**  A keyword counter can mistake a quoted bad example for evidence that an agent followed the guidance.

**Try this**  If every baseline run succeeds, try a realistic case that exposes the target mistake. A perfect baseline leaves no room to measure improvement on that outcome.

**Caller judgment**  You set how much pressure makes the scenario realistic and how many repeat trials count as enough.

**Rattle check · assisted**  Checks a baseline mistake and repeated independent trials meeting the agreed count, with desired behavior and manual inspection for every success. A reviewer assesses the behavior and realism of the scenario.

- **Workflow** · `partial` · A baseline error, enough independent trials, reported behavior and inspection are required. Inspect the scenario and revisions separately.
- **Completion** · `checked` · At least two trials and the agreed minimum are required. Every observed trial must show the desired behavior and get manual inspection.
- **Failure** · `partial` · Every reported success needs a human check. A reviewer can still mistake a quotation for behavior.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L165) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L165) · `./sema --library agent-skills coverage SkillBehaviorTrials`

[obra/superpowers / writing-skills](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/writing-skills/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L165)

### SkillEvaluationLoop

`SkillEvaluationLoop#3fff` · Compare skill-assisted work with a baseline and test whether the skill triggers on the right requests. [skill-creator]

Choose representative requests and define what success looks like before examining the outputs. Run each task with the draft skill and a baseline, grade both against the same criteria, and ask a reviewer to inspect the artifacts. Revise the skill and rerun on fresh examples. Check its description separately with requests that should and should not trigger it.

**Completion**  Paired outputs, observable acceptance checks and reviewer feedback support the changes. Held-out trigger examples reveal both missed and unwanted activations.

**Common failure**  A description can trigger more often while output quality stays flat, and repeated tuning on the same requests can hide that failure.

**Try this**  Hide which outputs used the skill and grade each pair. A higher activation rate can mask worse results on the tasks that triggered it.

**Caller judgment**  Choose representative requests and decide how to weigh missed activations against unnecessary ones.

**Rattle check · assisted**  Checks paired grading against prior criteria, reviewer feedback, fresh post-revision trials and separate held-out activation tests in both directions. A reviewer judges whether the evidence justifies the changes and how to weigh activation errors.

- **Workflow** · `partial` · Paired grading, prior criteria, reviewer feedback, fresh tasks and both trigger classes are checked. Inspect selection and what changed.
- **Completion** · `partial` · Review and trigger scores must exist. No input reports actual improvements, error rates or the relevance of the feedback.
- **Failure** · `partial` · Fresh tasks and separate trigger cases constrain reuse. Their presence does not rule out flat or declining quality.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L166) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L166) · `./sema --library agent-skills coverage SkillEvaluationLoop`

[anthropics/skills / skill-creator](https://github.com/anthropics/skills/blob/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/skill-creator/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L166)

### StartDesignInterview

`StartDesignInterview#1f6c` · Use the short grill-me invocation to start Matt Pocock's design interview. [grill-me]

Resolve the upstream alias to grilling. Identify the choices the plan leaves open, look up project facts, and discuss the choices whose prerequisites are settled. Revisit dependent choices after the user answers. The upstream skill also refers to [DesignDecisionInterview](#designdecisioninterview).

**Completion**  The alias leads to a completed decision interview with the user's agreement on the outcome.

**Common failure**  Treating the alias as a separate interview method can produce two conflicting sets of answers.

**Try this**  Look at where the answers landed. One plan with one set of decisions means the alias resolved to grilling, while a parallel answer sheet means it forked.

**Caller judgment**  Ask the user to confirm the proposed decisions and identify anything they still want to leave open.

**Rattle check · assisted**  Checks the alias reached the intended interview and the user confirmed an outcome accounting for each open choice in one plan. A reviewer checks prerequisite order and whether deferred choices were explicit.

- **Workflow** · `partial` · Alias resolution, one decision record, accounting and confirmation are checked. Fact lookup, prerequisite order and revisits need review.
- **Completion** · `partial` · The right interview and user confirmation are reported. Accounting for a choice may still conceal an unclear deferral.
- **Failure** · `partial` · A separate recorded interview would fail. Unrecorded conflicting answers may never reach the plan.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L170) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L170) · `./sema --library agent-skills coverage StartDesignInterview`

[mattpocock/skills / grill-me](https://github.com/mattpocock/skills/blob/6f7f7831a625f040a8e06a0e7954826b87ce775a/skills/productivity/grill-me/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L170)

### TaskHandoff

`TaskHandoff#c54f` · Give a fresh agent the context needed for its next task without copying the entire conversation. [handoff]

Identify the incoming session's focus. Summarize the outstanding decisions and link to existing specs, diffs and issues. Add relevant skills, redact sensitive details and save the handoff in the operating system's temporary directory.

**Completion**  A new agent can find the supporting artifacts and identify its first task from the handoff alone.

**Common failure**  Copying long-lived documents into the handoff creates competing versions of facts that those documents already own.

**Try this**  Read the handoff as if you had no history. You should reach the first task and every linked artifact, and find no paragraph lifted from the spec.

**Caller judgment**  You decide which outstanding decisions the next session needs and which details count as sensitive.

**Rattle check · assisted**  Checks recipient access to linked artifacts, unaided identification of the first task, temporary storage and a redaction review. A reviewer decides which outstanding decisions matter and checks for remaining sensitive details.

- **Workflow** · `partial` · Reader success, accessible links, temporary storage and a redaction review are required. Check which decisions and skills were included and what sensitive details remain.
- **Completion** · `checked` · All linked artifacts must be accessible and a fresh reader must recover the first task from the handoff alone. Unlinked artifacts are outside this result.
- **Failure** · `unchecked` · No input compares the text to existing documents or detects a competing copy.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L174) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L174) · `./sema --library agent-skills coverage TaskHandoff`

[mattpocock/skills / handoff](https://github.com/mattpocock/skills/blob/6f7f7831a625f040a8e06a0e7954826b87ce775a/skills/productivity/handoff/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L174)

## Business operations

[LarkObjectiveProgress](#larkobjectiveprogress)

### LarkObjectiveProgress

`LarkObjectiveProgress#b0c2` · Update the intended Lark objective or key result while keeping draft and published cycles distinct. [lark-okr]

Locate the person's planning cycle and fetch the relevant objective and key result. Establish whether the requested edit belongs in a draft or the published cycle. Apply numeric progress to the indicator or narrative progress to its record, then reread the same cycle and object.

**Completion**  The intended objective shows the requested progress in the specified draft or published view.

**Common failure**  Treating a report of seventy-five percent completion as a request to edit the formal score changes a different field.

**Try this**  For a requested 75% progress update, reread the same key result in the specified cycle. Confirm the progress represents 75% and the formal score is unchanged.

**Caller judgment**  Confirm whether the requester wants the draft or published cycle updated before recording progress.

**Rattle check · mechanical**  For one objective or key result verify the selected view and cycle, each requested progress update and an unchanged formal score. For a narrative-only update encode both unused percentage fields as zero. Only report a narrative match when requested. Inspect text, target and actual changes.

- **Workflow** · `partial` · Check the reread object, cycle, view and the requested updates. Use zero in the inactive numeric fields. Confirm the requester’s intent and the edit sequence separately.
- **Completion** · `partial` · Check the number directly for numeric requests and require a reported text match for narrative requests. Inspect the change and how the match was determined.
- **Failure** · `checked` · A formal score change fails even when the requested progress was also written.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L103) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L103) · `./sema --library agent-skills coverage LarkObjectiveProgress`

[larksuite/cli / lark-okr](https://github.com/larksuite/cli/blob/c5fbf1a52df77d5cb9cac2b1501770b2fb9af7d2/skills/lark-okr/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L103)

## Cloud operations

[ApplicationInsightsSetupGuide](#applicationinsightssetupguide) · [AzureArchitectureDiagram](#azurearchitecturediagram) · [AzureComputeSizing](#azurecomputesizing) · [AzureDeploymentPlan](#azuredeploymentplan) · [AzureDeploymentPreflight](#azuredeploymentpreflight) · [AzureMessageDiagnosis](#azuremessagediagnosis) · [AzureQuotaHeadroom](#azurequotaheadroom) · [AzureReliabilityAssessment](#azurereliabilityassessment) · [AzureResourceInventory](#azureresourceinventory) · [AzureServiceDiagnosis](#azureservicediagnosis) · [AzureStorageSelection](#azurestorageselection) · [AzureValidatedDeployment](#azurevalidateddeployment) · [CloudflareCliOperation](#cloudflareclioperation) · [FirebaseFullStackHosting](#firebasefullstackhosting) · [FirebaseProjectSetup](#firebaseprojectsetup) · [FirebaseStaticHosting](#firebasestatichosting) · [PrismaComputePreview](#prismacomputepreview) · [WorkerRuntimeProfile](#workerruntimeprofile) · [WranglerProjectChange](#wranglerprojectchange)

### ApplicationInsightsSetupGuide

`ApplicationInsightsSetupGuide#a590` · Choose an Application Insights instrumentation path for an Azure application. [appinsights-instrumentation]

Identify the language, framework and hosting platform. Check whether automatic instrumentation supports that combination. If it needs application changes, identify the matching SDK and connection configuration and hand implementation to the deployment preparation workflow. The upstream skill also refers to [AzureDeploymentPlan](#azuredeploymentplan).

**Completion**  The guidance names a supported instrumentation method and a request or trace the operator can use to verify telemetry.

**Common failure**  Enabling two instrumentation paths can record the same request twice.

**Try this**  Follow one known request. If you see duplicate records, check for overlapping instrumentation. If the request is missing, check sampling and delivery.

**Caller judgment**  Where automatic instrumentation is supported, you still choose whether application changes are worth making.

**Rattle check · assisted**  Checks recommendations cite stack support, identify a test request or trace and name the SDK and connection setting when code changes are needed. A reviewer verifies compatibility and checks for overlapping instrumentation.

- **Workflow** · `partial` · Requires support citations, a probe and conditional SDK information. Inspect the actual stack, alternatives and deployment handoff.
- **Completion** · `partial` · A recommendation cites compatibility and names a request or trace. Verify the source and that the probe can expose delivery.
- **Failure** · `unchecked` · Recommended method counts say nothing about which paths are enabled or duplicate telemetry.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L11) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L11) · `./sema --library agent-skills coverage ApplicationInsightsSetupGuide`

[microsoft/azure-skills / appinsights-instrumentation](https://github.com/microsoft/azure-skills/blob/7847020998043c6231929b364c35393b7cdab270/skills/appinsights-instrumentation/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L11)

### AzureArchitectureDiagram

`AzureArchitectureDiagram#73df` · Draw an Azure architecture diagram from the selected resource group's configuration. [azure-resource-visualizer]

Inventory the group and read resource settings that identify network, compute, storage and service relationships. Connect resources using those identifiers, group them by function and render the Mermaid diagram. Mark any relationship that still needs confirmation.

**Completion**  Each depicted connection can be traced to a setting or is identified as an inference.

**Common failure**  Drawing edges between resources merely because they share a group invents architecture.

**Try this**  Point at any edge and ask which setting holds the other resource's identifier. An edge with no such setting and no inference mark is a guess drawn as fact.

**Caller judgment**  Functional groupings are an editorial choice, and yours will shape how readers understand the system.

**Rattle check · mechanical**  Checks depicted resources against the inventory and each edge for a setting linking the endpoints or an explicit inference mark. A reviewer judges completeness and functional grouping.

- **Workflow** · `partial` · Resource membership and edge provenance are checked. Inventory completeness, grouping and rendering remain open.
- **Completion** · `checked` · Every drawn edge must have a matching endpoint setting or an explicit inference label.
- **Failure** · `partial` · An unmarked group-only guess fails. A marked inference may still be a poor architectural guess.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L14) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L14) · `./sema --library agent-skills coverage AzureArchitectureDiagram`

[microsoft/azure-skills / azure-resource-visualizer](https://github.com/microsoft/azure-skills/blob/7847020998043c6231929b364c35393b7cdab270/skills/azure-resource-visualizer/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L14)

### AzureComputeSizing

`AzureComputeSizing#2fea` · Route an Azure VM request to the right sizing or provisioning workflow. [azure-compute]

Distinguish bare VM or scale-set work from deploying an application. For sizing, collect CPU, memory, storage, region and availability constraints before comparing options. For a capacity reservation or provisioning request, use its dedicated workflow and verify the target family and location. The upstream skill also refers to [AzureDeploymentPlan](#azuredeploymentplan).

**Completion**  The recommendation identifies the workload constraints, resource family, region and next provisioning step.

**Common failure**  A price comparison assumes capacity is reserved or available without checking the requested region.

**Try this**  A cheapest-option table looks decisive. Ask whether the chosen family is actually obtainable in the requested region, because a price for unavailable capacity compares nothing.

**Caller judgment**  Ranking the constraints is yours, since CPU, memory, region and availability rarely all win at once.

**Rattle check · assisted**  For a sizing recommendation compare one or more candidate families, check all required constraints, regional availability and a named provisioning step. A fixed-family provisioning request belongs to a separate workflow. Review tradeoffs and actual capacity separately.

- **Workflow** · `partial` · Check constraint coverage, comparison, reported regional availability and next step. Review routing and the quality of comparisons separately.
- **Completion** · `partial` · Check coverage, availability and a named next step. Read the actual recommendation for family, region and constraints.
- **Failure** · `partial` · The selected family must be available locally. This supplies no evidence of a reservation or availability for the other options.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L15) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L15) · `./sema --library agent-skills coverage AzureComputeSizing`

[microsoft/azure-skills / azure-compute](https://github.com/microsoft/azure-skills/blob/7847020998043c6231929b364c35393b7cdab270/skills/azure-compute/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L15)

### AzureDeploymentPlan

`AzureDeploymentPlan#5baa` · Prepare deployment artifacts for an application using Azure Developer CLI (azd). [azure-prepare]

Use this workflow when the project has azure.yaml or the user explicitly selects azd. Start .azure/deployment-plan.md, inventory the runtime and services, and fill in the target architecture and provisioning approach. After plan approval, generate the application and infrastructure configuration and hand it to validation.

**Completion**  The plan identifies the target and deployment approach, and the generated files cover the application and its required services.

**Common failure**  Scaffolding resources before understanding the runtime produces infrastructure that validates but cannot host the app.

**Try this**  Trace one request from the app's start command through each planned service. If the runtime needs a worker or database the plan omits, valid infrastructure still cannot host it.

**Caller judgment**  Agree on the target architecture and provisioning approach before generating application and infrastructure configuration.

**Rattle check · assisted**  Checks the plan names a target and approach, approval preceded generation and the application and listed services have configuration. A reviewer judges whether the inventory covers the runtime's needs.

- **Workflow** · `partial` · Approval precedes generation and listed components have configuration. Check the runtime inventory and handoff separately.
- **Completion** · `checked` · The plan names the target and approach and configuration covers the app and each declared required service.
- **Failure** · `partial` · Approval is a timing constraint. It may come before anyone understands the runtime.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L16) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L16) · `./sema --library agent-skills coverage AzureDeploymentPlan`

**Related skills**  [AzureDeploymentPreflight](#azuredeploymentpreflight) · [AzureValidatedDeployment](#azurevalidateddeployment)

[microsoft/azure-skills / azure-prepare](https://github.com/microsoft/azure-skills/blob/7847020998043c6231929b364c35393b7cdab270/skills/azure-prepare/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L16)

### AzureDeploymentPreflight

`AzureDeploymentPreflight#a1f0` · Check an Azure deployment against its approved preparation artifacts. [azure-validate]

Read the prepared deployment plan and verify its approval status. Use the upstream validation workflow to check the selected configuration and prerequisites. Record the actual results, repair failures and repeat the affected checks before handing off to deployment.

**Completion**  The validation workflow reports a pass for this plan and records the checks it performed.

**Common failure**  Manually marking a plan validated bypasses the condition the deployment step relies on.

**Try this**  Match the plan’s validation status to the results recorded for this configuration. Look for an environment change since the last check.

**Caller judgment**  After a repair, you decide which checks the change touched and must run again.

**Rattle check · mechanical**  Checks the workflow reports a pass for the approved plan and current configuration, with current passes for each required check and no open failures. A reviewer identifies which repairs require reruns.

- **Workflow** · `partial` · The check requires a current pass and approval. People must choose which checks to rerun and how to repair failures.
- **Completion** · `checked` · The workflow must pass on this configuration with recorded current passes for all required checks and no remaining failure.
- **Failure** · `checked` · A manual status alone cannot supply an actual workflow pass and current records.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L17) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L17) · `./sema --library agent-skills coverage AzureDeploymentPreflight`

**Related skills**  [AzureDeploymentPlan](#azuredeploymentplan) · [AzureValidatedDeployment](#azurevalidateddeployment)

[microsoft/azure-skills / azure-validate](https://github.com/microsoft/azure-skills/blob/7847020998043c6231929b364c35393b7cdab270/skills/azure-validate/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L17)

### AzureMessageDiagnosis

`AzureMessageDiagnosis#dc4e` · Diagnose processing failures in Azure Service Bus or Event Hubs. [azure-messaging]

Identify the service, SDK, receiver type and observed error. Check namespace connectivity and identity, then inspect the service-specific state, such as message locks and renewal or consumer-group checkpoints. Compare handler duration, retries and redelivery with the symptom. The upstream skill also refers to [AzureServiceDiagnosis](#azureservicediagnosis).

**Completion**  The explanation connects the observed failure to the right service mechanism and includes a way to verify normal processing.

**Common failure**  Tuning Event Hubs checkpointing cannot fix a Service Bus receiver that loses its message lock.

**Try this**  Compare handler duration with the lock duration. A Service Bus message redelivered after a handler that outlasts its lock points at renewal, and no checkpoint setting explains it.

**Caller judgment**  Which observation would convince you that normal processing has returned is yours to specify.

**Rattle check · assisted**  Checks connectivity and identity were examined, at least one failure is linked to a mechanism of the identified service and a recovery check exists. A reviewer weighs conflicting evidence and judges causation.

- **Workflow** · `partial` · A connectivity and identity review, one service link and a recovery check are required. Inspect receiver type, timing and retry data.
- **Completion** · `partial` · A reported mechanism link and recovery test do not establish that the explanation fits this failure.
- **Failure** · `partial` · An unrelated mechanism alone cannot supply an in-service link. Correct evidence for one failure can mask a bad diagnosis for another.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L18) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L18) · `./sema --library agent-skills coverage AzureMessageDiagnosis`

[microsoft/azure-skills / azure-messaging](https://github.com/microsoft/azure-skills/blob/7847020998043c6231929b364c35393b7cdab270/skills/azure-messaging/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L18)

### AzureQuotaHeadroom

`AzureQuotaHeadroom#1f8b` · Check quota headroom before choosing a region or resource size. [azure-quotas]

Map the desired resource family to the provider's quota name. Read the subscription's current usage and limit in each candidate region, then compare headroom to the requested quantity. Identify whether a limiting quota can be raised.

**Completion**  The comparison uses the same resource family, units, subscription and region for both usage and limit.

**Common failure**  Free regional quota for a different VM family looks sufficient until provisioning starts.

**Try this**  Read the quota name beside the number. Forty free cores in one VM family say nothing about the family you requested, even in the same region and subscription.

**Caller judgment**  You decide whether to wait on a quota increase or move to a region with headroom.

**Rattle check · mechanical**  Checks each region's comparison uses the requested quota, units and subscription and records whether limiting quotas can increase. A reviewer verifies the family mapping and decides whether to wait or move.

- **Workflow** · `partial` · All regions need comparable inputs, a quantity comparison and recorded options for limits. Inspect family mapping and arithmetic independently.
- **Completion** · `checked` · On the supplied family mapping each region must use the requested quota and units and local usage and limit in the target subscription.
- **Failure** · `partial` · A quota mismatch fails. An error in mapping a family to the provider's quota name can precede this check.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L19) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L19) · `./sema --library agent-skills coverage AzureQuotaHeadroom`

[microsoft/azure-skills / azure-quotas](https://github.com/microsoft/azure-skills/blob/7847020998043c6231929b364c35393b7cdab270/skills/azure-quotas/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L19)

### AzureReliabilityAssessment

`AzureReliabilityAssessment#808c` · Assess zone redundancy and failover for Azure Functions or App Service. [azure-reliability]

Discover the supported applications and their hosting plans, then inspect their tier, zone configuration and regional deployment. Record findings per resource and propose a specific configuration or infrastructure-as-code change. After an approved change, rerun the assessment. The upstream skill also refers to [AzureValidatedDeployment](#azurevalidateddeployment), [AzureDeploymentPlan](#azuredeploymentplan), [AzureDeploymentPreflight](#azuredeploymentpreflight).

**Completion**  The checklist distinguishes verified redundancy from unsupported or unknown settings and records the reassessed state.

**Common failure**  A region that supports zones is taken as proof that a particular hosting plan uses them.

**Try this**  Take two apps in the same zone-capable region on different plans. An assessment giving both one verdict without citing each plan's zone setting has read only the region.

**Caller judgment**  Which applications justify the cost of redundancy, and which may knowingly stay single-zone, is yours to settle.

**Rattle check · assisted**  Checks coverage including unsupported and unknown states, a plan setting per redundancy claim and reassessment after changes. A reviewer confirms whether each plan's configuration actually provides redundancy.

- **Workflow** · `partial` · Checks classification, plan citations and reassessment. Approval, tier inspection and the proposed changes need review.
- **Completion** · `partial` · Classification and rechecks are counted. The cited plan may contradict the classification and the updated state needs inspection.
- **Failure** · `checked` · Region support alone supplies no citation to the application's own plan setting.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L20) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L20) · `./sema --library agent-skills coverage AzureReliabilityAssessment`

[microsoft/azure-skills / azure-reliability](https://github.com/microsoft/azure-skills/blob/7847020998043c6231929b364c35393b7cdab270/skills/azure-reliability/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L20)

### AzureResourceInventory

`AzureResourceInventory#8c32` · Find Azure resources across subscriptions and resource groups. [azure-resource-lookup]

Set the subscription scope and the resource types or tags to find. Use a dedicated listing operation when available, otherwise query Azure Resource Graph with the scope and filters. Return stable IDs alongside names and group results by subscription when needed.

**Completion**  Each returned resource satisfies the filter and includes enough identity to retrieve it again.

**Common failure**  A query scoped to the current subscription silently omits resources in the other requested subscriptions.

**Try this**  When three subscriptions were requested, the result should account for all three, even with zero matches. A tidy list from one reads as complete while omitting the others.

**Caller judgment**  The resource types or tags that define a match are your choice and shape everything returned.

**Rattle check · mechanical**  Checks that every requested subscription is accounted for and every returned resource matches the filter and carries a stable ID. It cannot tell whether the chosen types or tags capture what the requester meant to find.

- **Workflow** · `partial` · Counts the requested subscriptions covered, filter matches and stable IDs. Listing method, query parameters and grouping need inspection.
- **Completion** · `checked` · Count matches and stable IDs within the returned set. Both must cover every returned resource.
- **Failure** · `checked` · A requested subscription must be accounted for even if it has no matches.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L21) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L21) · `./sema --library agent-skills coverage AzureResourceInventory`

[microsoft/azure-skills / azure-resource-lookup](https://github.com/microsoft/azure-skills/blob/7847020998043c6231929b364c35393b7cdab270/skills/azure-resource-lookup/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L21)

### AzureServiceDiagnosis

`AzureServiceDiagnosis#b0fa` · Narrow an Azure production incident using service-specific evidence. [azure-diagnostics]

Identify the affected resource, time window and symptom. Check resource health and recent changes, then follow the diagnostic path for its service and correlate logs or metrics with the failure. Record the evidence that supports a cause and a check that will distinguish recovery.

**Completion**  The diagnosis names the affected service, time window and observation linking the symptom to a cause.

**Common failure**  A subscription-wide chart or stale alert can make an unrelated fault look causal.

**Try this**  Compare the symptom timeline with changes on the resource and its dependencies. Look for a link to the failing requests before naming a cause.

**Caller judgment**  Naming a cause requires your judgment that the correlated evidence is strong enough.

**Rattle check · assisted**  Checks at least one cited observation links the failure to a cause in the named service and time window and a recovery check exists. A reviewer judges whether the evidence supports causation.

- **Workflow** · `partial` · Evidence and a recovery check are required. No test reconstructs the diagnostic path or correlates individual logs.
- **Completion** · `checked` · The named scope needs at least one observation reported to link the failure and cause within it. Causation remains a judgment.
- **Failure** · `partial` · At least one in-scope observation is required. Other stale alerts can still influence the diagnosis.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L22) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L22) · `./sema --library agent-skills coverage AzureServiceDiagnosis`

[microsoft/azure-skills / azure-diagnostics](https://github.com/microsoft/azure-skills/blob/7847020998043c6231929b364c35393b7cdab270/skills/azure-diagnostics/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L22)

### AzureStorageSelection

`AzureStorageSelection#0d33` · Match an Azure storage workload to its data-access model. [azure-storage]

Identify whether the workload needs object reads, shared file access, queues, keyed entities or a hierarchical namespace. Select the corresponding service and compare relevant access tiers and redundancy requirements. Inspect the selected account and target container, share or queue.

**Completion**  The proposed service supports the required access protocol, data shape and retention or availability needs.

**Common failure**  A file workload that depends on SMB semantics is routed to an object container.

**Try this**  Ask which clients must share files and which locking semantics they require. Check that the proposed service supports those operations.

**Caller judgment**  You weigh retention and availability needs when choosing an access tier and a redundancy level.

**Rattle check · assisted**  Count only the required operations supported by the proposed service. Require the tier and redundancy comparison and a target inspection. Review the workload, protocol details, retention and availability separately.

- **Workflow** · `partial` · Check coverage of actual required operations, tier comparison and target inspection. Inspect workload analysis and tradeoffs.
- **Completion** · `partial` · Check coverage of required operations. Comparing tiers alone cannot establish retention and availability.
- **Failure** · `partial` · Unrelated operations cannot replace a required SMB mount or lock. Verify that the inventory includes all required file semantics.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L23) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L23) · `./sema --library agent-skills coverage AzureStorageSelection`

[microsoft/azure-skills / azure-storage](https://github.com/microsoft/azure-skills/blob/7847020998043c6231929b364c35393b7cdab270/skills/azure-storage/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L23)

### AzureValidatedDeployment

`AzureValidatedDeployment#20d8` · Deploy the Azure application described by a validated plan. [azure-deploy]

Locate the deployment plan, check the Validated status and read its Validation Proof section. Confirm the subscription, environment and provisioning approach, then run the deployment workflow for that plan. Inspect the resulting resources and application endpoint or service status.

**Completion**  The service reached by the planned endpoint or resource identifier belongs to the intended environment and responds as expected.

**Common failure**  A valid deployment command can succeed against a different subscription or environment.

**Try this**  A green deployment says the command ran. Check the subscription and environment of the resource that answers against the plan, since success elsewhere looks identical in the log.

**Caller judgment**  What response from the endpoint counts as the application behaving as expected is for you to define.

**Rattle check · assisted**  Checks validation status and ties successful response checks to the planned endpoint or resource, subscription and environment. A reviewer determines which responses demonstrate the intended behavior.

- **Workflow** · `partial` · Target and response checks accompany a reported validation. Read the proof and confirm the provisioning method separately.
- **Completion** · `partial` · The answering target, environment and subscription must match. A weak response test can still miss a broken application.
- **Failure** · `checked` · A successful command in a different subscription or environment cannot satisfy the answering-resource checks.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L24) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L24) · `./sema --library agent-skills coverage AzureValidatedDeployment`

**Related skills**  [AzureDeploymentPlan](#azuredeploymentplan) · [AzureDeploymentPreflight](#azuredeploymentpreflight)

[microsoft/azure-skills / azure-deploy](https://github.com/microsoft/azure-skills/blob/7847020998043c6231929b364c35393b7cdab270/skills/azure-deploy/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L24)

### CloudflareCliOperation

`CloudflareCliOperation#db53` · Select a Cloudflare CLI operation using the project configuration and the command schema. [cf-cli]

Inspect the project configuration before choosing how to run development, builds or deployments. Use cf for a cloudflare.config.ts project and keep the Wrangler lifecycle for a Wrangler-only project. For a cf resource operation, confirm the cf identity, search for the command, inspect its schema and preview the request with --dry-run before applying an authorized change. Read the resource back to verify its state.

**Completion**  The preview targets the intended account and resource, and an independent read confirms the requested change.

**Common failure**  An unattended delete can report that it was aborted while returning exit code zero. Treating exit status as confirmation leaves the original resource in place.

**Try this**  Read the dry-run preview for the account identifier before anything else. A flawless request aimed at a personal account when you meant the company one still previews cleanly.

**Caller judgment**  Authorization to move from preview to applied change must come from you.

**Rattle check · mechanical**  Checks the preview targeted the intended account and resource, the applied request matched it and had authorization, and a separate read confirmed each change there. A reviewer assesses whether the change is appropriate.

- **Workflow** · `partial` · Authorization, preview and readback are checked for a change. Tool selection and command discovery are outside this test.
- **Completion** · `checked` · The applied request must match the previewed target and a separate read there must confirm all changes.
- **Failure** · `checked` · A zero exit code alone supplies no independent confirmation of deletion.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L30) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L30) · `./sema --library agent-skills coverage CloudflareCliOperation`

[cloudflare/skills / cf-cli](https://github.com/cloudflare/skills/blob/ff191de7d903788eceaf516a514ae7d3b56b924a/skills/cf-cli/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L30)

### FirebaseFullStackHosting

`FirebaseFullStackHosting#1714` · Deploy a server-rendered application with a Firebase App Hosting backend. [firebase-app-hosting-basics]

Check framework support, the Firebase project and its billing plan. Choose source deployment or a connected repository, configure the backend and its build settings, then inspect the rollout. Exercise a route that requires server-side rendering.

**Completion**  The rollout completes and the deployed server-rendered route returns the expected result.

**Common failure**  A static homepage can appear healthy while the server-side build or runtime is broken.

**Try this**  Fetch the raw HTML of a server-rendered route. Vary a harmless test input and verify the expected change before client JavaScript runs.

**Caller judgment**  You choose between deploying from local source and connecting a repository, which shapes every later rollout.

**Rattle check · mechanical**  Checks completed rollout and expected server output on the deployed target before client scripts run. A reviewer confirms the chosen route requires server rendering.

- **Workflow** · `partial` · The rollout and raw responses on the deployed target are checked. Support, billing and backend setup require inspection.
- **Completion** · `checked` · Rollout must finish and every sampled server-rendered response on the target must match the expected output.
- **Failure** · `checked` · A static-only test supplies no server-rendered route observation when the route is classified correctly.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L61) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L61) · `./sema --library agent-skills coverage FirebaseFullStackHosting`

[firebase/agent-skills / firebase-app-hosting-basics](https://github.com/firebase/agent-skills/blob/99954a30898bb5ddc8152ee10e124dc3b4106bf7/skills/firebase-app-hosting-basics/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L61)

### FirebaseProjectSetup

`FirebaseProjectSetup#503d` · Connect a local app to the intended Firebase project and registration. [firebase-basics]

Check the available Firebase tooling and authenticated account. Resolve the intended project before creating or selecting an app registration, then obtain the configuration for that platform. Verify the app and project identifiers against the working environment.

**Completion**  The local configuration and CLI agree on the project and registered application.

**Common failure**  A stale default project can route otherwise valid setup commands to another environment.

**Try this**  A config with the right project identifier can still carry the app identifier of a sibling registration, such as the Android entry in a web build. Match both.

**Caller judgment**  Reusing an existing app registration or creating a new one for this platform is a decision you own.

**Rattle check · mechanical**  Checks the authenticated CLI and local configuration against full project and registered app identifiers for the intended platform. A reviewer confirms the target and whether to reuse the registration.

- **Workflow** · `partial` · Identity checks bind account use, project and app. They leave tool discovery and the sequence of registration choices open.
- **Completion** · `checked` · The CLI and local config must both point at the target project and its intended platform registration.
- **Failure** · `partial` · A stale active default fails target comparison. No command history rules out earlier use of a different default.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L63) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L63) · `./sema --library agent-skills coverage FirebaseProjectSetup`

[firebase/agent-skills / firebase-basics](https://github.com/firebase/agent-skills/blob/99954a30898bb5ddc8152ee10e124dc3b4106bf7/skills/firebase-basics/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L63)

### FirebaseStaticHosting

`FirebaseStaticHosting#1bb1` · Deploy a built static site through Firebase Hosting. [firebase-hosting-basics]

Identify the Firebase project, build directory and routing needs. Configure the public path, rewrites and other Hosting settings in firebase.json. Serve locally or use a preview channel to check a direct deep link and asset paths before a live release.

**Completion**  The preview serves the built files and a direct request to an application route reaches the intended page.

**Common failure**  Publishing the source directory instead of the build output ships missing or stale assets.

**Try this**  Request a route two segments deep on the preview and watch the stylesheet load. Relative asset paths that work at the root break silently at depth.

**Caller judgment**  Unknown paths can fall through to the app shell or return a missing page, and you choose which.

**Rattle check · mechanical**  Checks the preview serves the build, direct application route requests reach expected pages and referenced assets load. A reviewer chooses routes that exercise the application's routing needs.

- **Workflow** · `partial` · Build output, deep requests and loaded assets are checked. Project selection, rewrite configuration and release timing remain open.
- **Completion** · `checked` · The preview must serve the build and every tested direct route must reach the expected page.
- **Failure** · `partial` · A source-only preview fails. The later public release could still point to a different directory.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L65) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L65) · `./sema --library agent-skills coverage FirebaseStaticHosting`

[firebase/agent-skills / firebase-hosting-basics](https://github.com/firebase/agent-skills/blob/99954a30898bb5ddc8152ee10e124dc3b4106bf7/skills/firebase-hosting-basics/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L65)

### PrismaComputePreview

`PrismaComputePreview#d7fd` · Deploy a Prisma Composer app to a named preview stage and verify each service. [prisma-compute]

Inspect the Prisma 8 CLI version, Composer packages and module.ts service declarations. Use the package-shipped prisma-platform-core-concepts and prisma-composer-core-concepts guides for version-specific APIs. Build the application, run it locally and request every service URL. Deploy the built module to a named preview stage. Query that stage’s services and request the URLs returned by the deployment.

**Completion**  The requested stage lists the expected service IDs and its endpoints serve the intended build.

**Common failure**  A deploy can accept an old build when the build step was skipped, or a service listing can show production when the preview branch was omitted.

**Try this**  Request a build identifier from each preview URL and compare it with the build you deployed. Check the stage and routing before attributing a mismatch to a stale build.

**Caller judgment**  Reusing an existing preview stage or naming a new one for this change is your call.

**Rattle check · mechanical**  Checks the preview stage, expected service IDs, endpoint set and build identifier returned by every URL. The caller defines which endpoints should exist.

- **Workflow** · `partial` · Stage, service and endpoint evidence is checked. No input establishes a local build, package review or local service test.
- **Completion** · `checked` · The requested preview lists every expected ID and the matching endpoint set reports the intended build at every URL.
- **Failure** · `partial` · A production listing or another build ID fails. Skipping a build may go unnoticed if the chosen ID itself is stale.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L129) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L129) · `./sema --library agent-skills coverage PrismaComputePreview`

[prisma/skills / prisma-compute](https://github.com/prisma/skills/blob/a6f192959cf43b08aa330fe1ffca090267215812/prisma-compute/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L129)

### WorkerRuntimeProfile

`WorkerRuntimeProfile#e00b` · Distinguish CPU hotspots from allocation pressure in a deployed Worker. [workers-profiling]

Identify the symptom and pin the account, Worker, environment and deployed version. Choose the appropriate CPU or heap profile and collect it during representative traffic. Rank the expensive stacks and compare the same workload after one targeted change.

**Completion**  The finding links a measured stack or allocation site to a specific deployment and symptom.

**Common failure**  Profiling the wrong version turns a real hotspot into an irrelevant recommendation.

**Try this**  Compare slow and healthy intervals on the same deployment. If CPU activity looks similar, check allocation profiles and time spent waiting on dependencies before attributing the delay.

**Caller judgment**  You pick the traffic window that fairly represents the reported symptom.

**Rattle check · assisted**  Checks deployment identity, samples in the symptom window, a finding tied to a measured stack or allocation site and comparison after one change. A reviewer assesses workload representativeness and causality.

- **Workflow** · `partial` · Deployment, symptom samples, rankings and a one-change comparison are required. Inspect profile choice and traffic representativeness separately.
- **Completion** · `checked` · The finding must connect a measured site to the symptom on the identified deployment. This records a link without establishing causation.
- **Failure** · `checked` · A different deployment version prevents acceptance of the hotspot report.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L183) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L183) · `./sema --library agent-skills coverage WorkerRuntimeProfile`

[cloudflare/skills / workers-profiling](https://github.com/cloudflare/skills/blob/ff191de7d903788eceaf516a514ae7d3b56b924a/skills/workers-profiling/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L183)

### WranglerProjectChange

`WranglerProjectChange#3452` · Change an existing Wrangler project with its own configuration and tool version. [wrangler]

Identify its Wrangler config, package manager, local version and environment-specific bindings. Inspect the matching command or configuration documentation, apply the smallest change and validate in that environment. Use a preview or dry run where it covers the requested operation. The upstream skill also refers to [CloudflareCliOperation](#cloudflareclioperation).

**Completion**  The project's own Wrangler version accepts the configuration and resolves the intended environment's bindings.

**Common failure**  Using a globally installed CLI can accept a field the project's pinned version rejects.

**Try this**  A change validated in the default environment can pass while the staging environment never received the new binding. Validate in the environment the request actually named.

**Caller judgment**  You judge whether a preview or dry run truly covers the operation or leaves part of it untested.

**Rattle check · mechanical**  Checks the project's Wrangler version accepted the configuration in the requested environment and each expected binding resolves to its intended target. A reviewer verifies whether the preview covered the operation.

- **Workflow** · `partial` · The project CLI, target, acceptance and expected bindings are checked. Documentation choice, change size and preview coverage remain open.
- **Completion** · `checked` · The project's version must accept the configuration in the requested environment and resolve every expected binding correctly.
- **Failure** · `checked` · Approval by a different globally installed version cannot replace acceptance by the project version.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L184) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L184) · `./sema --library agent-skills coverage WranglerProjectChange`

[cloudflare/skills / wrangler](https://github.com/cloudflare/skills/blob/ff191de7d903788eceaf516a514ae7d3b56b924a/skills/wrangler/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L184)

## Collaboration

[GmailThreadTriage](#gmailthreadtriage) · [GoogleDriveFileLookup](#googledrivefilelookup) · [LarkBaseRecordWork](#larkbaserecordwork) · [LarkCalendarScheduling](#larkcalendarscheduling) · [LarkDailyAgenda](#larkdailyagenda) · [LarkDocumentEditing](#larkdocumentediting) · [LarkDriveFileOperations](#larkdrivefileoperations) · [LarkIdentityAndOutput](#larkidentityandoutput) · [LarkMeetingArtifactLookup](#larkmeetingartifactlookup) · [LarkMeetingDigest](#larkmeetingdigest) · [LarkTaskLookup](#larktasklookup) · [LarkTypedSheetEdit](#larktypedsheetedit) · [LarkWhiteboardEditing](#larkwhiteboardediting)

### GmailThreadTriage

`GmailThreadTriage#939c` · Turn unread Gmail entries into an actionable thread summary. [gws-gmail]

Use the triage helper to collect unread senders, subjects and dates. Read the relevant message bodies and inspect the enclosing threads before summarizing. For a requested reply, keep the thread and recipient context attached.

**Completion**  Each action item points to its originating message or thread and uses the latest relevant reply.

**Common failure**  A subject line alone hides a later reply that already resolved the request.

**Try this**  Pick an unread message titled as an urgent request and open its thread. If a colleague answered it yesterday, a subject-only summary would have listed a dead task.

**Caller judgment**  You still choose which unread entries are relevant enough to read in full.

**Rattle check · assisted**  Checks distinct relevant threads were read and each action has a source and latest reply check with no previously settled actions listed. A reviewer judges relevance and whether replies resolve requests.

- **Workflow** · `partial` · The unread list, complete relevant threads, sources and later resolutions are checked. Reply recipients and conversation context need review.
- **Completion** · `partial` · Each action requires a source and a check of the latest reply. Inspect whether that reply is actually reflected in the action.
- **Failure** · `checked` · Full relevant threads and current reply checks are required and no item already settled may be listed.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L68) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L68) · `./sema --library agent-skills coverage GmailThreadTriage`

[googleworkspace/cli / gws-gmail](https://github.com/googleworkspace/cli/blob/8e945eed02a8230af122ec6247cc218d28c1f1ce/skills/gws-gmail/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L68)

### GoogleDriveFileLookup

`GoogleDriveFileLookup#55fe` · Find a Drive file and retrieve the exact metadata or content needed. [gws-drive]

Choose the files resource and inspect the method schema. Filter the search by the known parent, name or type and request the fields needed to distinguish candidates. Follow result pages and fetch the selected file by ID.

**Completion**  The response identifies the intended file, parent and type, and any subsequent operation uses that ID.

**Common failure**  Acting on a display name alone selects the wrong copy in a shared drive.

**Try this**  Find two budget sheets with the same title. Match the requested folder and file type, then fetch the chosen sheet by ID.

**Caller judgment**  When several candidates legitimately match, the caller names the one that was meant.

**Rattle check · mechanical**  Checks complete pagination, ambiguity resolution, matching file identity and metadata, and use of the full fetched ID on any subsequent operations. A reviewer confirms caller intent.

- **Workflow** · `partial` · Page coverage, candidate resolution, metadata and later IDs are checked. Inspect search filters and schema selection separately.
- **Completion** · `checked` · The fetched ID, parent and type must match selection and every later operation must use that ID.
- **Failure** · `checked` · Multiple candidates require a caller choice and subsequent operations need the fetched ID, excluding name-only actions.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L73) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L73) · `./sema --library agent-skills coverage GoogleDriveFileLookup`

[googleworkspace/cli / gws-drive](https://github.com/googleworkspace/cli/blob/8e945eed02a8230af122ec6247cc218d28c1f1ce/skills/gws-drive/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L73)

### LarkBaseRecordWork

`LarkBaseRecordWork#8e63` · Locate and edit the correct record or table in Lark Base. [lark-base]

Resolve the shared URL to a base and its target object. Inspect the table, view and field definitions before constructing a record query or edit. Use the returned record identifiers and read back the selected fields with the same actor. The upstream skill also refers to [LarkIdentityAndOutput](#larkidentityandoutput), [LarkTypedSheetEdit](#larktypedsheetedit).

**Completion**  The record ID, field names and values agree with the requested table and view.

**Common failure**  A BaseApp page or dashboard token can be mistaken for a table identifier.

**Try this**  Ask whether the read-back names the table and view. Two tables in one base can both hold a row called Q3 Budget, and only one was requested.

**Caller judgment**  If several rows match, confirm the record ID with the requester before editing.

**Rattle check · mechanical**  Checks the table, view, record ID and all requested field names and values on a read-back by the same actor. The caller must resolve ambiguous records first.

- **Workflow** · `partial` · The resolved record, fields, table, view and reading actor are checked. Inspect the URL and schema lookup before the operation separately.
- **Completion** · `checked` · The requested table and view, resolved ID and each field's readback must match the request.
- **Failure** · `partial` · A wrong table fails readback. The original token type and any earlier mistaken lookup are unobserved.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L95) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L95) · `./sema --library agent-skills coverage LarkBaseRecordWork`

**Related skills**  [LarkDocumentEditing](#larkdocumentediting) · [LarkDriveFileOperations](#larkdrivefileoperations)

[larksuite/cli / lark-base](https://github.com/larksuite/cli/blob/c5fbf1a52df77d5cb9cac2b1501770b2fb9af7d2/skills/lark-base/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L95)

### LarkCalendarScheduling

`LarkCalendarScheduling#bc2a` · Find a meeting time and update the right Lark calendar event. [lark-calendar]

Identify the calendar owner and express the time window with a timezone. Use scheduling suggestions for an open window and check availability for a specific room and time. When changing a recurring event, explicitly select the occurrence or series and read back the result. The upstream skill also refers to [LarkMeetingArtifactLookup](#larkmeetingartifactlookup), [LarkIdentityAndOutput](#larkidentityandoutput), [LarkTaskLookup](#larktasklookup).

**Completion**  The event shows the intended local time, calendar, participants and recurrence scope.

**Common failure**  Applying a change to the series moves future meetings when only one occurrence was requested.

**Try this**  After moving one Tuesday standup, look at the following Tuesday. If it also moved, the edit reached the series, whatever the confirmation for the first event showed.

**Caller judgment**  You choose whose timezone anchors the window when participants are spread across several.

**Rattle check · mechanical**  Checks the local interval, calendar, exact participant set and requested recurrence scope, including unchanged neighboring occurrences for a single edit. The caller supplies the intended timezone.

- **Workflow** · `partial` · Timezone, participants, owner and recurrence constraints are checked. Inspect room availability and how the event was read back.
- **Completion** · `checked` · Match local time, calendar, participant set and requested scope. Moving another occurrence also fails a single edit.
- **Failure** · `checked` · A change confined by request to one occurrence cannot move another in the same series.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L96) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L96) · `./sema --library agent-skills coverage LarkCalendarScheduling`

[larksuite/cli / lark-calendar](https://github.com/larksuite/cli/blob/c5fbf1a52df77d5cb9cac2b1501770b2fb9af7d2/skills/lark-calendar/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L96)

### LarkDailyAgenda

`LarkDailyAgenda#9b24` · Combine a person's calendar and unfinished tasks into one daily brief. [lark-workflow-standup-report]

As the signed-in user, resolve the day into a bounded local-time interval and fetch the calendar agenda. List tasks with --complete=false, using --page-all when the brief requires all pending work. Sort meetings by time, flag overlaps and distinguish overdue tasks from later work. The upstream skill also refers to [LarkCalendarScheduling](#larkcalendarscheduling), [LarkIdentityAndOutput](#larkidentityandoutput), [LarkTaskLookup](#larktasklookup).

**Completion**  The brief contains events in the requested timezone and each task listed as pending is still open.

**Common failure**  The default task listing mixes completed work into a morning to-do list.

**Try this**  Pick a task the person finished yesterday and search the brief for it. Its presence suggests the listing ran without the open-only filter, however tidy the layout.

**Caller judgment**  You decide whether the brief lists all pending work or only what today can hold.

**Rattle check · mechanical**  Checks a complete calendar window, matching event IDs and open status of listed tasks. A request for all pending work also requires complete pagination and exact task coverage. The caller chooses the timezone and scope.

- **Workflow** · `partial` · Calendar scope and open tasks are covered with conditional pagination. Identity, ordering, overlaps and overdue labels require inspection.
- **Completion** · `checked` · Events must match the requested local window and each task presented as pending must remain open.
- **Failure** · `checked` · Even one completed task presented as pending fails, including in a short selection.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L97) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L97) · `./sema --library agent-skills coverage LarkDailyAgenda`

[larksuite/cli / lark-workflow-standup-report](https://github.com/larksuite/cli/blob/c5fbf1a52df77d5cb9cac2b1501770b2fb9af7d2/skills/lark-workflow-standup-report/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L97)

### LarkDocumentEditing

`LarkDocumentEditing#7e03` · Route a Lark document request to the appropriate content operation. [lark-doc]

Resolve the document or block link and establish whether the task is reading, creating, importing or editing. Fetch existing content before a revision and use the update operation scoped to the intended document or block. Fetch it again to check the result. The upstream skill also refers to [LarkIdentityAndOutput](#larkidentityandoutput).

**Completion**  The addressed block contains the requested revision and adjacent content is intact.

**Common failure**  Using the import operation for a revision creates another document and leaves the requested one unchanged.

**Try this**  Reopen the original link and inspect the requested block. Confirm the revision appears there and the neighboring blocks remain intact.

**Caller judgment**  You judge whether the request touches one block or justifies rewriting the surrounding section.

**Rattle check · assisted**  Checks the refetched original document shows the revision in the target block, no other block changed and no new document appeared. A reviewer judges whether the wording meets the request and whether one block was the right extent.

- **Workflow** · `partial` · Before and after reads constrain a single-block revision. The link-resolution steps and other operation types need separate handling.
- **Completion** · `partial` · The target has a reported revision and other blocks remain unchanged. Review the text against the request.
- **Failure** · `checked` · A newly created document or a missing revision at the original target blocks acceptance.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L98) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L98) · `./sema --library agent-skills coverage LarkDocumentEditing`

**Related skills**  [LarkDriveFileOperations](#larkdrivefileoperations) · [LarkWhiteboardEditing](#larkwhiteboardediting)

[larksuite/cli / lark-doc](https://github.com/larksuite/cli/blob/c5fbf1a52df77d5cb9cac2b1501770b2fb9af7d2/skills/lark-doc/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L98)

### LarkDriveFileOperations

`LarkDriveFileOperations#36bf` · Resolve and copy a Lark file without losing its online structure. [lark-drive]

Identify the resource type and token from the shared URL or narrow a title search to one result. For an online copy, use the native copy operation and identify its destination folder. Resolve wiki nodes through their own workflow and verify the resulting file's parent and type. The upstream skill also refers to [LarkIdentityAndOutput](#larkidentityandoutput), [LarkTypedSheetEdit](#larktypedsheetedit).

**Completion**  The copy opens as the same document type in the intended location with its online structure available.

**Common failure**  An export and reimport round trip can lose features that a native copy would preserve.

**Try this**  Open the copy and check its reported type and parent folder. A file with the right title and words can still be an imported lookalike of another type.

**Caller judgment**  If a title search returns several files, you determine which is the original worth copying.

**Rattle check · assisted**  Checks source selection, native copy, type, destination and a successful open with native structure. A reviewer must assess whether the online features that matter survived.

- **Workflow** · `partial` · Source selection and the resulting native copy are checked. Inspect the resource token and any wiki resolution separately.
- **Completion** · `checked` · The copy must match the source type, have the intended parent and open with native structure. Inspect individual features separately.
- **Failure** · `partial` · Native copy is required. The flag does not describe any additional export or import steps.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L99) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L99) · `./sema --library agent-skills coverage LarkDriveFileOperations`

**Related skills**  [LarkBaseRecordWork](#larkbaserecordwork) · [LarkDocumentEditing](#larkdocumentediting) · [LarkWikiNavigation](#larkwikinavigation)

[larksuite/cli / lark-drive](https://github.com/larksuite/cli/blob/c5fbf1a52df77d5cb9cac2b1501770b2fb9af7d2/skills/lark-drive/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L99)

### LarkIdentityAndOutput

`LarkIdentityAndOutput#957e` · Choose the Lark actor and interpret the CLI response correctly. [lark-shared]

Determine whether the target belongs to the signed-in person or the application and select that actor explicitly. Inspect the operation's help for supported arguments and check the JSON response for success or an error. Resolve a missing permission in the same identity context.

**Completion**  The operation names the intended actor and the response identifies the expected resource or a specific error.

**Common failure**  A bot query can succeed with an empty result when the resource belongs to the user.

**Try this**  A bot search for the user's own file returns success and zero rows. Ask the same question as the signed-in person before reporting that the file is missing.

**Caller judgment**  Use the actor authorized for the requested resource and action. Clarify whose identity to use if needed.

**Rattle check · mechanical**  Checks the intended actor and an inspected response with either the expected resource or a specific error. An empty success is insufficient. This checks response handling, without granting permission or assuring operation success.

- **Workflow** · `partial` · Owner alignment and response handling are checked. Explicit argument selection, help inspection and permission repair remain open.
- **Completion** · `partial` · The selected actor must match and the checked response must identify a resource or an error. Verify that the actor was named explicitly.
- **Failure** · `checked` · Both an actor mismatch and empty success prevent treating this response as adequate evidence.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L100) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L100) · `./sema --library agent-skills coverage LarkIdentityAndOutput`

[larksuite/cli / lark-shared](https://github.com/larksuite/cli/blob/c5fbf1a52df77d5cb9cac2b1501770b2fb9af7d2/skills/lark-shared/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L100)

### LarkMeetingArtifactLookup

`LarkMeetingArtifactLookup#34f1` · Find the right Lark artifact for a recording, transcript or summary. [lark-meeting]

Carry the same user or application identity through the lookup. Resolve the meeting ID, inspect the resulting note and minutes tokens, then choose the artifact matching the request. Follow the transcript or document route associated with that artifact type. The upstream skill also refers to [LarkDriveFileOperations](#larkdrivefileoperations), [LarkIdentityAndOutput](#larkidentityandoutput).

**Completion**  The returned source belongs to the requested meeting and contains the requested kind of content.

**Common failure**  Confusing the calendar's meeting notes with the generated meeting summary can return a different document.

**Try this**  Ask for what was decided in a meeting that has both handwritten notes and a generated summary. A returned document with the correct title can still be the wrong kind.

**Caller judgment**  Whether a verbatim transcript or a condensed summary serves the request is your reading to make.

**Rattle check · assisted**  Checks identity continuity and an opened artifact from the requested meeting of the requested kind, with at least one matching token inspected. A reviewer judges the content.

- **Workflow** · `partial` · Requires consistent identity, inspected tokens, matching meeting and kind, and a successful open. The path from token to content needs review.
- **Completion** · `partial` · Reported meeting and type match on an opened artifact. Read it to confirm it contains what was requested.
- **Failure** · `checked` · Returning meeting notes for a requested generated summary fails the kind check.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L101) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L101) · `./sema --library agent-skills coverage LarkMeetingArtifactLookup`

[larksuite/cli / lark-meeting](https://github.com/larksuite/cli/blob/c5fbf1a52df77d5cb9cac2b1501770b2fb9af7d2/skills/lark-meeting/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L101)

### LarkMeetingDigest

`LarkMeetingDigest#4ec5` · Turn a bounded meeting history into a digest with traceable notes. [lark-workflow-meeting-summary]

Use the signed-in user’s meeting history. Split long date ranges into intervals of at most one month with inclusive end dates, then paginate each interval. Resolve each meeting’s note IDs to documents, checking for a minutes artifact when notes are missing. Attribute decisions and follow-ups to the meeting that produced them. The upstream skill also refers to [LarkDocumentEditing](#larkdocumentediting), [LarkMeetingArtifactLookup](#larkmeetingartifactlookup), [LarkIdentityAndOutput](#larkidentityandoutput).

**Completion**  Each meeting in the requested window has either a linked source or an explicit record of missing material.

**Common failure**  Stopping on the first results page produces a polished digest with entire meetings missing.

**Try this**  Compare meeting IDs across every history page with the IDs in the digest. Check each meeting has a linked source or an explicit note about missing material.

**Caller judgment**  Which remarks count as decisions worth attributing, and which were only discussion, is your judgment.

**Rattle check · assisted**  Checks that month-sized or shorter intervals cover the window, pagination finished and meeting IDs match. Each meeting needs a source or a missing-material note. A reviewer judges attribution.

- **Workflow** · `partial` · Window coverage, interval size, pages, IDs and source accounting are checked. Inspect identity, artifact lookup and decision attribution separately.
- **Completion** · `checked` · A complete history, equal ID sets and source or missing-material entries cover each meeting in the requested window.
- **Failure** · `checked` · Outstanding result pages prevent a pass even when the visible page and digest agree.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L102) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L102) · `./sema --library agent-skills coverage LarkMeetingDigest`

[larksuite/cli / lark-workflow-meeting-summary](https://github.com/larksuite/cli/blob/c5fbf1a52df77d5cb9cac2b1501770b2fb9af7d2/skills/lark-workflow-meeting-summary/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L102)

### LarkTaskLookup

`LarkTaskLookup#d848` · Resolve tasks and task groups by their owner and identifiers. [lark-task]

Determine whether the target section belongs to a task list or the user's own tasks. Use a supplied section ID directly, or list sections within that owner and disambiguate matching names. Use a keyword search only when there is an actual search term. The upstream skill also refers to [LarkMeetingArtifactLookup](#larkmeetingartifactlookup), [LarkIdentityAndOutput](#larkidentityandoutput).

**Completion**  The chosen section and task IDs belong to the intended list or personal view.

**Common failure**  Picking the first name match can return a section from a different list.

**Try this**  Look up Backlog in two lists with identically named sections. Confirm the returned section ID belongs to the requested list.

**Caller judgment**  When names collide, you infer the owner from context or put the question to the requester.

**Rattle check · mechanical**  Checks section selection and ID within the requested owner and excludes returned tasks from other sections or owners. The caller must supply the intended owner.

- **Workflow** · `partial` · Selection, section identity and owner restrictions are present. No input checks how a keyword search was used.
- **Completion** · `checked` · The section must match its resolved ID and owner and no returned task may fall outside either.
- **Failure** · `checked` · Even a unique name match fails when it resolves to another owner's list.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L104) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L104) · `./sema --library agent-skills coverage LarkTaskLookup`

[larksuite/cli / lark-task](https://github.com/larksuite/cli/blob/c5fbf1a52df77d5cb9cac2b1501770b2fb9af7d2/skills/lark-task/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L104)

### LarkTypedSheetEdit

`LarkTypedSheetEdit#0dae` · Preserve cell types during a targeted Lark Sheets edit. [lark-sheets]

Inspect the target range with cell metadata when formulas or styles matter. Use a typed table write for numbers and dates, explicit text for identifiers with leading zeroes, and a cell-level write for formulas. Read the range back with types and formulas visible. The upstream skill also refers to [LarkIdentityAndOutput](#larkidentityandoutput).

**Completion**  Identifiers, quantities and formulas still have their intended representations after the edit.

**Common failure**  A plain CSV write lets the service reinterpret account codes or dates.

**Try this**  Look at a row holding account code 00417 beside a total formula. After the edit the code should keep its zeroes and the total should still be a formula.

**Caller judgment**  You rule on whether a value like 2026-03 is a date, a label or a version.

**Rattle check · mechanical**  Checks types and values across the requested range, exact identifier text and formula contents at their intended addresses. The caller must settle ambiguous representations such as dates and version labels.

- **Workflow** · `partial` · A typed readback covers cell values, text and formulas. Initial inspection, styles and choice of write method need review.
- **Completion** · `checked` · Each cell must retain its intended value and type, with exact identifier text and correctly placed formulas.
- **Failure** · `partial` · A changed code or date fails readback. The rule cannot observe automatic conversion during a write that was later corrected.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L105) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L105) · `./sema --library agent-skills coverage LarkTypedSheetEdit`

[larksuite/cli / lark-sheets](https://github.com/larksuite/cli/blob/c5fbf1a52df77d5cb9cac2b1501770b2fb9af7d2/skills/lark-sheets/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L105)

### LarkWhiteboardEditing

`LarkWhiteboardEditing#d6f6` · Update or export a Lark diagram using a representation that preserves the requested detail. [lark-whiteboard]

Inspect the existing board and choose a preview, SVG or source export to suit the task. For an edit, distinguish appending from replacing a board and keep the original representation when practical. Export a new preview after the change. The upstream skill also refers to [LarkIdentityAndOutput](#larkidentityandoutput), [LarkTypedSheetEdit](#larktypedsheetedit).

**Completion**  The preview shows the requested diagram and existing content outside the edit remains visible.

**Common failure**  Rebuilding a nonempty board from an exported image can lose its editable objects.

**Try this**  Count the objects on the board before and after. A preview can look identical when forty editable shapes have become one flat picture with the new box added.

**Caller judgment**  Whether the request extends the existing diagram or replaces it outright is a reading you must make.

**Rattle check · assisted**  Check the inspected board and delivery in the requested format. An export alone has zero requested edits and all original objects outside the edit. For edits require a fresh preview showing every requested change. Inspect visual accuracy, object editability and the original selection separately.

- **Workflow** · `partial` · Inspection, preservation, requested output and the edit preview are represented. Check the original board, requested format and decision to append or replace.
- **Completion** · `partial` · Require delivery and preserved outside objects. For edits require visibility in a fresh preview. Inspect the rendered diagram and preservation of detail yourself.
- **Failure** · `partial` · Flattened objects outside the authorized edit cannot count as preserved. Confirm that editable objects really survived.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L106) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L106) · `./sema --library agent-skills coverage LarkWhiteboardEditing`

**Related skills**  [LarkBaseRecordWork](#larkbaserecordwork) · [LarkDocumentEditing](#larkdocumentediting)

[larksuite/cli / lark-whiteboard](https://github.com/larksuite/cli/blob/c5fbf1a52df77d5cb9cac2b1501770b2fb9af7d2/skills/lark-whiteboard/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L106)

## Data engineering

[AnalyticsChangeBrief](#analyticschangebrief) · [AnalyticsEventDiscovery](#analyticseventdiscovery) · [AnalyticsInstrumentationPlan](#analyticsinstrumentationplan) · [AnalyticsTaxonomyAudit](#analyticstaxonomyaudit) · [AnalyticsTrackingConventions](#analyticstrackingconventions) · [FirebaseMobileEventVerification](#firebasemobileeventverification) · [FirestoreAccessRules](#firestoreaccessrules) · [FirestoreEditionWorkflow](#firestoreeditionworkflow) · [KustoQueryAnalysis](#kustoqueryanalysis) · [NeonBackendSelection](#neonbackendselection) · [NeonBranchStorage](#neonbranchstorage) · [NeonDatabaseConnection](#neondatabaseconnection) · [NeonIdentityIntegration](#neonidentityintegration) · [NeonLiveQuery](#neonlivequery) · [PostgresPerformanceReview](#postgresperformancereview) · [PrismaOrmConnectionSetup](#prismaormconnectionsetup) · [PrismaPostgresProvisioning](#prismapostgresprovisioning) · [PrismaQueryDesign](#prismaquerydesign) · [PrismaSevenCliWorkflow](#prismasevencliworkflow) · [PrismaSevenMigration](#prismasevenmigration)

### AnalyticsChangeBrief

`AnalyticsChangeBrief#4e81` · Turn a code change into input for an analytics review. [diff-intake]

Identify the base and head revisions and classify the changed files. Read the application changes, describe their user-visible effects and identify the screens, handlers or APIs involved. Emit YAML change_brief with the scope and supporting file locations.

**Completion**  Each claimed behavior change can be traced to the diff, and generated or documentation-only changes are distinguishable.

**Common failure**  A long list of filenames gives the next reviewer no evidence about what a user can now do.

**Try this**  Read each scope line as a sentence starting with a user. Anything that only names a file, like a renamed handler, describes the diff without any behavior.

**Caller judgment**  Choose a base revision that captures the whole feature while excluding unrelated changes.

**Rattle check · assisted**  Checks file classification and either a diff location per behavior claim or an explicit finding of no behavior change. A reviewer checks the base revision and whether the diff supports that account.

- **Workflow** · `partial` · Classifications, locations and an explicit empty case are checked. Inspect revision choice, application paths and YAML separately.
- **Completion** · `partial` · All files have classifications and every claim a location. Check the categories and whether each cited change affects behavior.
- **Failure** · `partial` · No claims require an explicit empty finding. The rule cannot distinguish a behavior statement from a filename in a populated brief.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L4) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L4) · `./sema --library agent-skills coverage AnalyticsChangeBrief`

**Related skills**  [AnalyticsEventDiscovery](#analyticseventdiscovery) · [AnalyticsInstrumentationPlan](#analyticsinstrumentationplan)

[amplitude/mcp-marketplace / diff-intake](https://github.com/amplitude/mcp-marketplace/blob/86ac8bd403e11080b2a3c555d7475b449f9e4a29/plugins/amplitude/skills/diff-intake/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L4)

### AnalyticsEventDiscovery

`AnalyticsEventDiscovery#ffae` · Find measurable product decisions in a changed user journey. [discover-event-surfaces]

Read the YAML change_brief and trace each changed journey from entry to outcome through real handlers. Identify attempted, completed and failed actions at the relevant boundaries. Emit YAML event_candidates with the product question, code location and priority from 1 to 3 for each candidate. The upstream skill also refers to [AnalyticsTaxonomyAudit](#analyticstaxonomyaudit).

**Completion**  Each proposed event has a user-visible meaning and a code location where the relevant outcome is known.

**Common failure**  Recording a click as a success overstates conversion when an asynchronous operation later fails.

**Try this**  Trace a save that the server rejects. Record the tap as an attempt and count a completed save only after confirmation.

**Caller judgment**  Ranking which product questions deserve the highest priority is a judgment about the business.

**Rattle check · assisted**  Checks each candidate has a code location and product question, with success events placed after confirmation. A reviewer traces the handlers to verify what counts as success and ranks product questions.

- **Workflow** · `partial` · Questions, locations and success timing are covered. Journey completeness, priority range and output format need review.
- **Completion** · `partial` · Each candidate has a question and location and successes follow confirmation. Inspect whether other boundaries expose meaningful outcomes.
- **Failure** · `checked` · A success placed at an initial click before later confirmation fails the timing condition.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L5) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L5) · `./sema --library agent-skills coverage AnalyticsEventDiscovery`

**Related skills**  [AnalyticsChangeBrief](#analyticschangebrief) · [AnalyticsTrackingConventions](#analyticstrackingconventions)

[amplitude/mcp-marketplace / discover-event-surfaces](https://github.com/amplitude/mcp-marketplace/blob/86ac8bd403e11080b2a3c555d7475b449f9e4a29/plugins/amplitude/skills/discover-event-surfaces/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L5)

### AnalyticsInstrumentationPlan

`AnalyticsInstrumentationPlan#01b8` · Turn reviewed product events into an implementable tracking plan. [instrument-events]

Read the YAML event_candidates and take the priority-3 events. If none qualify, report that finding. Otherwise use repository conventions and app routing to locate each call, define its properties and identify how to verify it. Emit the result as a JSON trackingPlan. The upstream skill also refers to [AnalyticsTaxonomyAudit](#analyticstaxonomyaudit).

**Completion**  An engineer can implement each proposed call with the correct wrapper, destination and observable success condition.

**Common failure**  Routing an accurately named event to the wrong analytics project leaves the intended funnel empty.

**Try this**  Trace one planned call through its wrapper to the destination project. Could the team measuring this funnel see it there?

**Caller judgment**  Select the properties each event truly needs to answer its product question.

**Rattle check · assisted**  Checks coverage of distinct priority-three events, with wrapper, destination and verification step per call or an explicit empty finding. A reviewer confirms routing and property choices against the application.

- **Workflow** · `partial` · Priority coverage, per-call fields and empty output are checked. Inspect properties, routing conventions and plan format.
- **Completion** · `partial` · A wrapper, destination and check must be named. Confirm the wrapper is usable and the check observes success.
- **Failure** · `partial` · A destination must be present. Its identity is never compared with the intended analytics project.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L6) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L6) · `./sema --library agent-skills coverage AnalyticsInstrumentationPlan`

**Related skills**  [AnalyticsEventDiscovery](#analyticseventdiscovery) · [AnalyticsTrackingConventions](#analyticstrackingconventions)

[amplitude/mcp-marketplace / instrument-events](https://github.com/amplitude/mcp-marketplace/blob/86ac8bd403e11080b2a3c555d7475b449f9e4a29/plugins/amplitude/skills/instrument-events/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L6)

### AnalyticsTaxonomyAudit

`AnalyticsTaxonomyAudit#346f` · Audit a tracking vocabulary against its actual use and naming standard. [taxonomy]

Retrieve the event and property catalog across pages and identify the organization's naming conventions. Look for duplicate meanings, missing descriptions and stale events, then inspect usage before suggesting consolidation. Propose exact changes with before-and-after examples.

**Completion**  Each proposed cleanup cites observed catalog data and distinguishes an event's usage volume from the number of event types.

**Common failure**  Removing a low-volume event can break a valuable dashboard or a rare but important funnel.

**Try this**  Find an event fired twenty times a month and look at what queries it. If it marks enterprise contract signings, low volume was the wrong reason to cut it.

**Caller judgment**  Of two names with one meaning, you decide which survives as the standard.

**Rattle check · assisted**  Checks that every catalog page was retrieved, every proposal cites catalog data and every proposed removal had its dependent queries inspected. A reviewer decides which of two names survives and whether a rarely fired event still matters.

- **Workflow** · `partial` · Page retrieval, citations and dependency checks leave naming and consolidation decisions to the reviewer.
- **Completion** · `partial` · Every proposal has a citation. No input separates event volume from the number of types.
- **Failure** · `partial` · A query inspection is required for each removal. Inspecting a dashboard can still lead to breaking it.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L7) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L7) · `./sema --library agent-skills coverage AnalyticsTaxonomyAudit`

[amplitude/mcp-marketplace / taxonomy](https://github.com/amplitude/mcp-marketplace/blob/86ac8bd403e11080b2a3c555d7475b449f9e4a29/plugins/amplitude/skills/taxonomy/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L7)

### AnalyticsTrackingConventions

`AnalyticsTrackingConventions#ea91` · Identify how an application actually emits analytics events. [discover-analytics-patterns]

Read any repository-specific instrumentation policy. Sample real product events and properties, find their call sites and group them by tracking wrapper or SDK. Record the naming conventions and one concrete example for each implementation pattern. The upstream skill also refers to [AnalyticsTaxonomyAudit](#analyticstaxonomyaudit).

**Completion**  A developer can locate a representative call and add a consistent event without guessing the wrapper or naming style.

**Common failure**  Inferring naming conventions from automatically generated system events misleads later instrumentation.

**Try this**  Check where your sample events came from. If the names all match what the SDK emits on its own, you have documented the vendor's style and missed the team's.

**Caller judgment**  Where two wrappers coexist, someone must say which one new events should follow.

**Rattle check · assisted**  Checks sampled product events have call sites and each wrapper or SDK pattern has a naming example, with guidance where several coexist. A reviewer verifies the sample reflects the team's practice.

- **Workflow** · `partial` · Checks call sites, examples and guidance for multiple patterns. Repository policy and property sampling need inspection.
- **Completion** · `partial` · Recorded locations and examples help a developer. They may represent legacy practice or omit which exceptions matter.
- **Failure** · `partial` · The declared sample needs product call sites. Its actual provenance and the source of the naming rule remain untested.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L8) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L8) · `./sema --library agent-skills coverage AnalyticsTrackingConventions`

**Related skills**  [AnalyticsInstrumentationPlan](#analyticsinstrumentationplan)

[amplitude/mcp-marketplace / discover-analytics-patterns](https://github.com/amplitude/mcp-marketplace/blob/86ac8bd403e11080b2a3c555d7475b449f9e4a29/plugins/amplitude/skills/discover-analytics-patterns/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L8)

### FirebaseMobileEventVerification

`FirebaseMobileEventVerification#1f35` · Verify mobile analytics against events seen by the linked Firebase project. [firebase-analytics]

Identify the registered Android or iOS app and its linked analytics property. Configure the platform SDK and instrument a representative screen or product event. Trigger it on a debug device and inspect its name and properties in DebugView. The upstream skill also refers to [FirebaseProjectSetup](#firebaseprojectsetup).

**Completion**  A single test interaction appears in the intended property with the expected event and parameter values.

**Common failure**  Debugging the wrong app configuration can make valid events look as though they were dropped.

**Try this**  Tap once and find the event in the intended property’s DebugView. Check the device, event name, parameter values and whether the same tap produced a duplicate.

**Caller judgment**  Pick the screen or event representative enough to stand for the whole integration.

**Rattle check · mechanical**  Checks full property identity and exactly one expected event with matching parameters per tested interaction on the debug device. A reviewer decides whether that interaction represents the integration.

- **Workflow** · `partial` · Property, debug device, event multiplicity and parameters are checked. Inspect app registration, SDK setup and event selection separately.
- **Completion** · `checked` · Every tested interaction on the designated device must yield one expected event in the intended property with the expected parameters.
- **Failure** · `partial` · A different property or test device fails. No app ID distinguishes two registrations sharing that property.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L62) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L62) · `./sema --library agent-skills coverage FirebaseMobileEventVerification`

[firebase/agent-skills / firebase-analytics](https://github.com/firebase/agent-skills/blob/99954a30898bb5ddc8152ee10e124dc3b4106bf7/skills/firebase-analytics/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L62)

### FirestoreAccessRules

`FirestoreAccessRules#3e43` · Author Firestore Security Rules from the application’s actual data model, queries and access policy. [firestore-rules-creation]

Inventory client collection paths, queries, read and write operations, and the identities intended to perform them. Define permissions for each operation and validate allowed fields, types and ownership changes. Check representative permitted and denied operations with test identities, validate the proposed rules syntax and record the assumptions for review.

**Completion**  The intended client can perform each documented operation, unauthorized operations are denied, and the rules pass syntax validation.

**Common failure**  A rule that checks only the owner on update can still accept changes to fields that the product intended to keep immutable.

**Try this**  In an isolated test, let a test owner edit a permitted field, then try changing a protected field such as the account role. Expect the second write to fail.

**Caller judgment**  Which fields stay immutable after creation is a product policy the rules cannot infer.

**Rattle check · assisted**  Check syntax, allowed operations, denials for the unauthorized test set and a separate denial of the owner’s attempted protected change when applicable. Inspect the actual identities, target field and policy coverage.

- **Workflow** · `partial` · Require a protected-field denial for the test owner when relevant, in addition to the documented operation checks. Review coverage, policy and the actual identities.
- **Completion** · `partial` · Check the declared operations and explicit denials on the reported tests. Other unauthorized operations may remain possible.
- **Failure** · `partial` · A reported attempt alone cannot establish denial. Inspect the actual field, identity, result and persistence after the write.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L66) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L66) · `./sema --library agent-skills coverage FirestoreAccessRules`

[firebase/agent-skills / firestore-rules-creation](https://github.com/firebase/agent-skills/blob/99954a30898bb5ddc8152ee10e124dc3b4106bf7/skills/firestore-rules-creation/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L66)

### FirestoreEditionWorkflow

`FirestoreEditionWorkflow#b772` · Select the correct Firestore APIs and access rules for a database. [firebase-firestore]

Identify the database, edition and access mode before choosing its query or administration guide. For native mobile or web clients, connect the intended rules file in firebase.json and test requests as a client. For MongoDB-compatible access, inspect the applicable IAM controls and test with the intended identity. The upstream skill also refers to [FirestoreAccessRules](#firestoreaccessrules).

**Completion**  The operation succeeds against the intended database and client access follows the deployed rules.

**Common failure**  An Admin SDK read can succeed while ordinary clients are blocked or governed by different rules.

**Try this**  Send a request that should fail under the test identity. If it succeeds, check the selected database, effective permissions and client identity before changing the rules.

**Caller judgment**  You choose which identity stands for an ordinary user in the test, because access differs by who asks.

**Rattle check · mechanical**  Checks the intended project, database and test identity, with expected successes and explicit denials for prohibited operations. A reviewer chooses representative requests and verifies the applicable access policy.

- **Workflow** · `partial` · Target, identity and allowed and denied outcomes are checked. Guide selection and the specific deployed rules or permissions need inspection.
- **Completion** · `partial` · The intended identity must see the expected results on the tested database. Compare with deployed policy and test additional access paths.
- **Failure** · `partial` · An unintended administrator identity fails. A mistakenly designated privileged test identity can still bypass ordinary client behavior.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L67) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L67) · `./sema --library agent-skills coverage FirestoreEditionWorkflow`

[firebase/agent-skills / firebase-firestore](https://github.com/firebase/agent-skills/blob/99954a30898bb5ddc8152ee10e124dc3b4106bf7/skills/firebase-firestore/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L67)

### KustoQueryAnalysis

`KustoQueryAnalysis#eb08` · Build a scoped KQL query from the actual telemetry schema. [azure-kusto]

Locate the candidate cluster and database, inspect the table columns and sample a few rows. Apply a time filter before aggregating or joining and choose grouping intervals that fit the question. Check other candidate workspaces before concluding the table is absent.

**Completion**  The result states its source, time interval and aggregation grain, and a sample supports the interpretation.

**Common failure**  Searching the wrong workspace or guessing a timestamp column yields a misleading empty result.

**Try this**  For an empty result, verify the workspace and database, then inspect sample timestamps against the filter window before interpreting the count.

**Caller judgment**  You pick the grouping interval, trading smoothness against the ability to see short spikes.

**Rattle check · assisted**  Checks the result names its source, time window and grain, a sample confirmed the timestamp column, and an empty result came after checking every candidate workspace. A reviewer judges whether the grain suits the question.

- **Workflow** · `partial` · Source, window, grain, sample, timestamp and the empty-result branch are covered. Query order and workspace selection require inspection.
- **Completion** · `partial` · A timestamp sample and stated context do not establish that the sample supports the interpretation.
- **Failure** · `partial` · An empty result requires checking all candidate workspaces and confirming a timestamp. An omitted workspace or wrong filter may still mislead.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L94) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L94) · `./sema --library agent-skills coverage KustoQueryAnalysis`

[microsoft/azure-skills / azure-kusto](https://github.com/microsoft/azure-skills/blob/7847020998043c6231929b364c35393b7cdab270/skills/azure-kusto/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L94)

### NeonBackendSelection

`NeonBackendSelection#d0c1` · Choose the Neon services an application needs and test them on the intended database branch. [neon]

Inventory the application’s existing database driver, identity provider and file storage. Map the missing capabilities to the corresponding Neon services and confirm their availability in the project region. Link the intended project and branch, apply only the required configuration, and exercise a real application flow.

**Completion**  A representative action such as sign-in, a file upload or a database-backed request succeeds on the intended branch.

**Common failure**  Checking that environment variables exist can miss an application still pointed at another branch or service.

**Try this**  On a development branch, create a uniquely labeled test record through the app and confirm it appears on the intended branch under the expected role.

**Caller judgment**  Whether to keep a working identity provider or storage service you already have is your decision.

**Rattle check · mechanical**  Checks each missing capability has a service in the region, the linked branch is intended, and a labeled record created through the app appears there under the expected role. It cannot decide which existing services to keep.

- **Workflow** · `partial` · Regional capability coverage, a branch, a flow and a test record are checked. Inventory and the extent of configuration need review.
- **Completion** · `partial` · One successful flow with a uniquely labeled record supports the target choice. Inspect whether that flow is representative.
- **Failure** · `partial` · Configuration alone fails. The record must be observed under the expected role but other services in the flow are untested.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L111) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L111) · `./sema --library agent-skills coverage NeonBackendSelection`

**Related skills**  [NeonBranchStorage](#neonbranchstorage) · [NeonDatabaseConnection](#neondatabaseconnection) · [NeonIdentityIntegration](#neonidentityintegration) · [NeonLiveQuery](#neonlivequery)

[neondatabase/agent-skills / neon](https://github.com/neondatabase/agent-skills/blob/d3601d9e1f9398b96a1ee25047bafba5f04199eb/skills/neon/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L111)

### NeonBranchStorage

`NeonBranchStorage#b764` · Keep preview files together with the Neon branch that refers to them. [neon-object-storage]

Identify the target Neon project and branch. Use the Neon Files adapter, or configure an S3 client with that branch’s endpoint, path-style addressing and SigV4. Test an upload and download. On a preview branch, verify the file and its database record together.

**Completion**  The file referenced by a row is retrievable in that branch and a preview write stays scoped to the preview.

**Common failure**  A hardcoded production endpoint can make a preview modify live files while its database writes stay isolated.

**Try this**  Check the preview endpoint before uploading a uniquely named test file. Verify the file and its row together and confirm it is absent from a separate test branch.

**Caller judgment**  The caller selects either the Neon Files adapter or a configured S3 client.

**Rattle check · mechanical**  Checks the target endpoint, round trip of a uniquely named file, one row referencing it and absence from the other branches tested. Untested branches remain outside this check.

- **Workflow** · `partial` · Endpoint, file transfer, a row and branch comparisons are covered. Client setup and addressing choices need separate review.
- **Completion** · `partial` · The referenced test file must round-trip and be absent on checked branches. Other branches remain unexamined.
- **Failure** · `partial` · An incorrect tested endpoint or observed duplicate fails. Secondary writes to unexamined locations remain possible.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L112) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L112) · `./sema --library agent-skills coverage NeonBranchStorage`

**Related skills**  [NeonBackendSelection](#neonbackendselection)

[neondatabase/agent-skills / neon-object-storage](https://github.com/neondatabase/agent-skills/blob/d3601d9e1f9398b96a1ee25047bafba5f04199eb/skills/neon-object-storage/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L112)

### NeonDatabaseConnection

`NeonDatabaseConnection#a064` · Connect an application to the intended Neon database and branch. [neon-postgres]

Reuse an existing project reference or database URL when supplied. Identify the branch and role, choose a pooled or direct connection appropriate for the driver and operation, then test the connection and schema path. Run migration checks against a development branch first.

**Completion**  The connection reports the intended database and role, and a representative query works through the application's driver.

**Common failure**  Using the wrong branch can produce a successful query against an empty or unrelated schema.

**Try this**  A simple query can succeed on any branch, so ask for a table only the intended one holds. Success there says more than a returned constant ever could.

**Caller judgment**  Which role the application connects as, and how much that role may change, is yours to set.

**Rattle check · mechanical**  Check the reported database, role, app query and a distinguishing table. For planned migration require a development check, before any run elsewhere. Inspect permissions, connection reuse, table uniqueness and the migration trace independently.

- **Workflow** · `partial` · Check the reported database and role, driver execution, a distinguishing table and the order of migration checks. Review pooling, actual branch identity and reuse separately.
- **Completion** · `partial` · The driver runs a query and a branch-specific table is found. Judge whether this represents application work.
- **Failure** · `partial` · A table unique to the intended branch distinguishes it only if the caller confirmed uniqueness and used that connection.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L113) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L113) · `./sema --library agent-skills coverage NeonDatabaseConnection`

**Related skills**  [NeonBackendSelection](#neonbackendselection) · [NeonIdentityIntegration](#neonidentityintegration) · [NeonLiveQuery](#neonlivequery)

[neondatabase/agent-skills / neon-postgres](https://github.com/neondatabase/agent-skills/blob/d3601d9e1f9398b96a1ee25047bafba5f04199eb/skills/neon-postgres/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L113)

### NeonIdentityIntegration

`NeonIdentityIntegration#699a` · Choose an identity provider for a Neon application and verify the full user session lifecycle. [neon-auth]

Inspect the existing login system and list the features the application needs. Keep the existing provider when it meets those requirements, or check Managed Better Auth support before configuring it for the target branch. Wire sign-in and session handling into the application and exercise the supported user flows.

**Completion**  A test account can sign up, sign in, reload a protected page with the session intact, then sign out and lose protected access.

**Common failure**  Enabling authentication on a Neon branch can look like complete integration while the client never establishes or restores a session.

**Try this**  Sign out of a test account and make a fresh request to a protected page. Check for private content and distinguish any cached page from a new response.

**Caller judgment**  Keeping the existing provider or adopting Managed Better Auth depends on requirements only you can rank.

**Rattle check · mechanical**  Checks sign-up, sign-in, a protected page after reload and denied access on a fresh request after sign-out, with no private items returned. Other accounts and routes require separate tests.

- **Workflow** · `partial` · The observed login cycle and a fresh denial are covered. Provider selection, feature review and branch setup remain open.
- **Completion** · `partial` · Sign-up, entry, reload and exit are observed. Page availability alone cannot identify the session restored after reload.
- **Failure** · `partial` · A sign-in and protected reload are required. A cached page could mimic a restored session.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L114) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L114) · `./sema --library agent-skills coverage NeonIdentityIntegration`

**Related skills**  [NeonBackendSelection](#neonbackendselection)

[neondatabase/agent-skills / neon-auth](https://github.com/neondatabase/agent-skills/blob/d3601d9e1f9398b96a1ee25047bafba5f04199eb/skills/neon-auth/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L114)

### NeonLiveQuery

`NeonLiveQuery#01f6` · Keep a client view synchronized with an authorized, read-only Neon query as its result changes. [neon-realtime]

Identify the target branch and a stable key for each result row. Authorize the user on the server and seal a deterministic query scoped to their data. Subscribe from the client, verify the initial result and a committed change, and renew the subscription only for the same session.

**Completion**  An authorized change appears in the live view under the same stable row key, and switching identity clears the previous session’s view.

**Common failure**  Reusing the previous user’s subscription after a session change can leave rows from that session visible.

**Try this**  Change a field that leaves sorting and filtering intact. Confirm the row keeps its key, then switch test accounts and check that the previous account’s rows disappear.

**Caller judgment**  Choose the column that keeps each row's identity stable while its contents change.

**Rattle check · mechanical**  Checks a server-authorized change appeared in the live view under an unchanged row key and the earlier account's rows vanished after switching accounts. It cannot choose which column gives rows a stable identity.

- **Workflow** · `partial` · An authorized update, key continuity and cleared rows are tested. Inspect query determinism, branch choice and renewal behavior separately.
- **Completion** · `checked` · A committed authorized change needs a stable key and the observed rows of the earlier account must disappear on switching.
- **Failure** · `partial` · A retained earlier row fails. A subscription might survive and return data later even after an empty snapshot.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L115) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L115) · `./sema --library agent-skills coverage NeonLiveQuery`

**Related skills**  [NeonBackendSelection](#neonbackendselection)

[neondatabase/agent-skills / neon-realtime](https://github.com/neondatabase/agent-skills/blob/d3601d9e1f9398b96a1ee25047bafba5f04199eb/skills/neon-realtime/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L115)

### PostgresPerformanceReview

`PostgresPerformanceReview#6d8b` · Choose a Postgres optimization from the query plan and workload. [supabase-postgres-best-practices]

Start with the slow query or constrained connection pool. Read the relevant Supabase rule, inspect the query plan and identify the work that dominates execution. Try one matching index, query or pooling change and compare against the same workload.

**Completion**  The plan or measured connection behavior explains the improvement, and the query returns the same intended rows.

**Common failure**  Adding indexes without identifying the costly access path increases write cost while leaving the read unchanged.

**Try this**  Repeat the same query before and after the change under comparable cache conditions. Check whether the plan uses the new index and whether the costly step got cheaper.

**Caller judgment**  How much extra write cost a faster read deserves depends on a workload only you know.

**Rattle check · mechanical**  Checks that one change was applied, the same workload returns identical rows, the plan or pool figures show the change in use and the dominant step got cheaper. It cannot weigh added write cost against the faster read.

- **Workflow** · `partial` · One observed change, row equality, comparable conditions and a cheaper step are required. Rule selection and the original cost diagnosis need review.
- **Completion** · `partial` · Row equality and cost reduction support the result. Inspect the mechanism, end-to-end effect and whether the original rows were intended.
- **Failure** · `partial` · The change must appear in the evidence and reduce the measured step. Index write overhead is unmeasured.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L124) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L124) · `./sema --library agent-skills coverage PostgresPerformanceReview`

[supabase/agent-skills / supabase-postgres-best-practices](https://github.com/supabase/agent-skills/blob/c9be0e931b7930f7d02126d04774d904c381e7d7/skills/supabase-postgres-best-practices/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L124)

### PrismaOrmConnectionSetup

`PrismaOrmConnectionSetup#ba81` · Set up or repair Prisma against the application's intended database. [prisma-orm-setup]

Read the manifest, lockfile, generator, configuration and client imports to establish the application's ORM major version. Use that version's setup path, preserving any existing provider. Configure the connection and verify it through client generation and a small database operation. The upstream skill also refers to [PrismaSevenMigration](#prismasevenmigration).

**Completion**  The application's generated client connects to the intended provider on its existing or explicitly selected version.

**Common failure**  Inferring the app version from the CLI alone can turn a connection repair into an accidental major upgrade.

**Try this**  Compare the ORM major version in the lockfile with the intended version after the repair. Investigate any unplanned change even if the connection works.

**Caller judgment**  Staying on the existing major version or explicitly selecting a newer one is a choice for the caller.

**Rattle check · mechanical**  Checks that the lockfile major version equals the intended one, the provider is the intended one, the client generated and a small database operation succeeded. It cannot choose which major version the caller wants.

- **Workflow** · `partial` · Checks the final lockfile, provider, generation and operation. It leaves discovery of the original version and setup steps open.
- **Completion** · `partial` · Generation and a small operation are reported separately. Confirm that the application ran that query through this client.
- **Failure** · `partial` · An unplanned major change fails against an independently supplied target. A target inferred from the same CLI can mask it.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L130) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L130) · `./sema --library agent-skills coverage PrismaOrmConnectionSetup`

[prisma/skills / prisma-orm-setup](https://github.com/prisma/skills/blob/a6f192959cf43b08aa330fe1ffca090267215812/prisma-orm-setup/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L130)

### PrismaPostgresProvisioning

`PrismaPostgresProvisioning#572c` · Connect an application to its intended Prisma Postgres database and verify the connection. [prisma-postgres-setup]

Inspect the framework, driver and configured connection without printing secrets. Reuse an existing database when it fits. If a new one is needed, distinguish temporary from persistent provisioning and use the platform integration where appropriate. Configure the selected driver, use the ORM setup guide when the project uses Prisma ORM, and query the target from the application. The upstream skill also refers to [PrismaOrmConnectionSetup](#prismaormconnectionsetup).

**Completion**  A query succeeds through the application’s configured client against the intended project and environment, and the owner knows whether the database expires.

**Common failure**  Provisioning a fresh database while repairing an existing connection can make a healthy application appear to have lost its data.

**Try this**  Compare the connected project and environment with the deployment record, then check for a known migration through the application client without logging credentials or customer data.

**Caller judgment**  You pick a persistent database or a temporary one, and you tell the owner which.

**Rattle check · mechanical**  Check the application query, deployment target, creation totals and overlap with planned database identities, expiry notice and secret output. Verify the actual project, environment and database identities and assess reuse separately.

- **Workflow** · `partial` · Match the creation inventory to distinct planned databases. Inspect the connection, reuse decision, driver and credentials handling separately.
- **Completion** · `partial` · The application query and target must match and expiry must be communicated. The owner's understanding is outside the report.
- **Failure** · `partial` · Require full overlap between the planned and created sets and a matching target. Check deployment identities and whether creating anything was appropriate.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L131) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L131) · `./sema --library agent-skills coverage PrismaPostgresProvisioning`

[prisma/skills / prisma-postgres-setup](https://github.com/prisma/skills/blob/a6f192959cf43b08aa330fe1ffca090267215812/prisma-postgres-setup/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L131)

### PrismaQueryDesign

`PrismaQueryDesign#5891` · Express a database operation through the actual Prisma model and generated client. [prisma-client-api]

Inspect the schema, generated entry point and project version. Choose a model method that matches the operation, define relation filters and project only the fields the caller needs. Group writes that must succeed together in a transaction and exercise the empty and multiple-match cases.

**Completion**  The returned fields, cardinality and transaction behavior match what the calling code expects.

**Common failure**  Using a first-match query where uniqueness is required hides duplicate records.

**Try this**  In an isolated test database, attempt to insert two users with the same email. If the lookup requires uniqueness, check that the second insert fails or the lookup reports ambiguity.

**Caller judgment**  You decide whether an empty result is a normal answer or an error for the calling code.

**Rattle check · mechanical**  Checks field coverage and cardinality examples. When atomic writes are required, a forced failure must leave no partial writes. The caller defines the expected empty and multiple-match outcomes.

- **Workflow** · `partial` · Required fields, extra fields, example outcomes and conditional rollback are checked. Schema review, methods and filters need inspection.
- **Completion** · `partial` · Projection and two cardinality examples must match. A forced failure where required cannot cover all transaction paths.
- **Failure** · `partial` · An observed multiple-match error fails against a uniqueness expectation. The rule cannot determine what uniqueness should mean.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L132) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L132) · `./sema --library agent-skills coverage PrismaQueryDesign`

[prisma/skills / prisma-client-api](https://github.com/prisma/skills/blob/a6f192959cf43b08aa330fe1ffca090267215812/prisma-client-api/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L132)

### PrismaSevenCliWorkflow

`PrismaSevenCliWorkflow#e57b` · Use Prisma ORM 7's project-local CLI for a schema or migration task. [prisma-cli]

Identify the ORM version from the project, locate its configuration and choose the matching development or deployment command. Inspect the migration and target database before applying a change. Generate the client when its schema changes and check migration status afterward. The upstream skill also refers to [PrismaComputePreview](#prismacomputepreview), [PrismaOrmConnectionSetup](#prismaormconnectionsetup), [PrismaPostgresProvisioning](#prismapostgresprovisioning).

**Completion**  The project-local CLI reports the expected migration state and the generated client matches the schema.

**Common failure**  Development migration commands run against a deployment database can make unintended schema changes.

**Try this**  Before applying, name the database the configuration resolves to. A clean migration status is only reassuring when it describes the database you meant to change.

**Caller judgment**  Whether this change is a development iteration or a deployment to shared data is your classification.

**Rattle check · mechanical**  Checks the intended database, command selection, final migration IDs and counts reported by the project CLI, and client freshness. The caller classifies the change as development or deployment.

- **Workflow** · `partial` · Target, command class, post-change status, migration set and current client are checked. Inspect version discovery and preflight review separately.
- **Completion** · `checked` · The checked project CLI migration IDs and totals must match and the generated client must reflect the current schema.
- **Failure** · `partial` · A mismatched command or target fails. Incorrectly classifying a deployment as development can still admit the wrong command.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L133) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L133) · `./sema --library agent-skills coverage PrismaSevenCliWorkflow`

[prisma/skills / prisma-cli](https://github.com/prisma/skills/blob/a6f192959cf43b08aa330fe1ffca090267215812/prisma-cli/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L133)

### PrismaSevenMigration

`PrismaSevenMigration#ec66` · Migrate a SQL-backed Prisma 6 project to version 7. [prisma-upgrade-v7]

Inventory the generator, imports, SQL provider and connection URL. Update the generator output and CLI configuration, then choose the direct driver adapter or Prisma Accelerate migration path to match the existing connection. Regenerate the client and verify it with a real query.

**Completion**  Generation, type checking and a query against the intended database succeed using the new client import.

**Common failure**  Updating the package version alone leaves client imports or connection initialization pointing at the old layout.

**Try this**  Search for the old client import. For each match, check whether the file still ships and whether it uses the newly generated client.

**Caller judgment**  You choose between the direct driver adapter and Accelerate based on how the project connects today.

**Rattle check · mechanical**  Checks that generation and type checking pass, no shipped file imports the old client, some import the new one and a real query reached the intended database. It cannot choose between the direct driver adapter and Accelerate.

- **Workflow** · `partial` · Checks generated imports, type results and a query. Provider inventory, driver choice and CLI configuration remain outside the test.
- **Completion** · `checked` · Generation, a type check with no errors and a new-client query on the intended database must succeed with a shipped new import.
- **Failure** · `partial` · Old shipped imports fail. An unused initialization path may still reference the old layout.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L134) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L134) · `./sema --library agent-skills coverage PrismaSevenMigration`

[prisma/skills / prisma-upgrade-v7](https://github.com/prisma/skills/blob/a6f192959cf43b08aa330fe1ffca090267215812/prisma-upgrade-v7/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L134)

## Design

[AnimationFrameBudget](#animationframebudget) · [GsapReactLifecycle](#gsapreactlifecycle) · [GsapScrollScene](#gsapscrollscene) · [GsapSequence](#gsapsequence) · [InterfaceMotionReview](#interfacemotionreview) · [InterruptibleDrag](#interruptibledrag) · [RealisticUiStressTest](#realisticuistresstest) · [SeededGenerativeArt](#seededgenerativeart) · [SlackLoopAnimation](#slackloopanimation) · [SleekMobileScreen](#sleekmobilescreen) · [SubjectLedInterface](#subjectledinterface) · [VisualArtDirection](#visualartdirection)

### AnimationFrameBudget

`AnimationFrameBudget#32ef` · Diagnose which part of the browser pipeline makes a motion sequence stutter. [animation-performance]

Capture the troublesome interaction on representative hardware and inspect layout, paint, compositing and main-thread activity. Identify the expensive operation and try a targeted change, such as replacing a geometric animation with a transform or removing repeated layout reads. Repeat the same recording and compare frame times. The upstream skill also refers to [InterfaceMotionReview](#interfacemotionreview).

**Completion**  The report identifies a cause, the test device and a before-and-after frame trace for the same interaction.

**Common failure**  Adding promotion hints throughout a page can consume extra layers without addressing a blocked main thread.

**Try this**  A fix that looks smooth on a development laptop may only be hiding behind fast hardware. Repeat the same interaction on the original test device and compare frame times.

**Caller judgment**  Which hardware counts as representative is for you to say, and it sets how strict the budget is.

**Rattle check · assisted**  Checks for a named operation and a comparison of frame timings for the same interaction on the recorded device. A reviewer assesses causality and whether the device represents users.

- **Workflow** · `partial` · A named operation and repeated timings on one device are required. No test establishes which layers were profiled or what changed.
- **Completion** · `partial` · The interaction, device and comparison are recorded. Frame counts supply neither the traces themselves nor causal evidence.
- **Failure** · `partial` · An expensive operation must be named. Unnecessary layers and persistent blocking can go unnoticed.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L9) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L9) · `./sema --library agent-skills coverage AnimationFrameBudget`

[emilkowalski/skills / animation-performance](https://github.com/emilkowalski/skills/blob/64eb3deb9a5fbfa041faf783e0bc3fd635872e9c/skills/animation-performance/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L9)

### GsapReactLifecycle

`GsapReactLifecycle#d84a` · Scope GSAP animation to a React component's lifetime. [gsap-react]

Attach a container ref and initialize the animation in a client-side useGSAP hook or a scoped GSAP context. Associate delayed handlers and event-created animations with that context. Revert it when the component unmounts or when a dependency update requires a rebuild.

**Completion**  Mounting two instances and then unmounting one leaves the surviving instance animated with one set of triggers.

**Common failure**  An unscoped selector can animate another component instance and leave triggers behind after navigation.

**Try this**  Mount two instances, unmount one, then trigger the survivor. Confirm it animates once and the removed instance leaves no active triggers.

**Caller judgment**  Choosing which dependency changes justify a full rebuild of the animation falls to you.

**Rattle check · mechanical**  For the two-instance trial require exactly the expected surviving triggers, none on the removed instance and one play per activation. Inspect selectors, actual trigger identities, delayed handlers and update policy.

- **Workflow** · `partial` · Check mount, unmount and activation outcomes against the expected trigger inventory. Inspect selector scope, delayed callbacks and rebuild policy separately.
- **Completion** · `partial` · Require exact reported trigger overlap and one play per activation. Confirm identities and the survivor’s actual animation.
- **Failure** · `partial` · Removed triggers must be gone. A selector may still animate another instance while both are mounted.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L74) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L74) · `./sema --library agent-skills coverage GsapReactLifecycle`

**Related skills**  [GsapScrollScene](#gsapscrollscene) · [GsapSequence](#gsapsequence)

[greensock/gsap-skills / gsap-react](https://github.com/greensock/gsap-skills/blob/aed9cfd3277740755f6bfc1155c7aa645403b760/skills/gsap-react/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L74)

### GsapScrollScene

`GsapScrollScene#eec6` · Connect a GSAP timeline to a deliberate region of a scrollable page. [gsap-scrolltrigger]

Choose the trigger and scroll container, define the start and end boundaries, and attach the trigger to the controlling timeline. Choose scrubbing for scroll-linked progress or toggle actions for a discrete transition. Inspect both boundaries and refresh geometry after layout-changing content loads.

**Completion**  Scrolling forward and backward places the scene at its expected progress, including after a viewport or content size change.

**Common failure**  A nested tween with its own scroll controller can receive contradictory playhead positions from its parent.

**Try this**  Load a tall image above the trigger after setup, then scroll back up. A scene that only looked right on first pass can start late or end early.

**Caller judgment**  The caller must settle whether progress follows the scrollbar continuously or fires as one discrete transition.

**Rattle check · mechanical**  Checks expected progress at sampled positions, including both boundaries, in both directions before and after a layout change. A reviewer chooses the expected behavior and representative layout changes.

- **Workflow** · `partial` · Both directions, boundaries and changed geometry are sampled. Trigger configuration and the refresh implementation remain open.
- **Completion** · `partial` · Progress must match at each sampled checkpoint before and after the change. Intermediate positions may still drift.
- **Failure** · `partial` · An observed disagreement fails. The inputs do not identify nested controllers or conflicting updates between samples.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L75) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L75) · `./sema --library agent-skills coverage GsapScrollScene`

**Related skills**  [GsapReactLifecycle](#gsapreactlifecycle) · [GsapSequence](#gsapsequence)

[greensock/gsap-skills / gsap-scrolltrigger](https://github.com/greensock/gsap-skills/blob/aed9cfd3277740755f6bfc1155c7aa645403b760/skills/gsap-scrolltrigger/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L75)

### GsapSequence

`GsapSequence#0926` · Coordinate overlapping animation beats on one GSAP timeline. [gsap-timeline]

Give the timeline shared defaults, name the major beats with labels, and position child tweens relative to their beat or a preceding tween. Nest reusable sequences and let the parent control playback. Scrub the sequence in both directions to check overlap.

**Completion**  Seeking each named beat shows the intended pose and overlap, and reversing the parent replays the sequence in reverse order.

**Common failure**  Independent delay values drift apart when an earlier animation changes length.

**Try this**  Lengthen the first tween and scrub through the next two labeled beats. Check whether each overlap still follows its intended cue.

**Caller judgment**  Deciding which moments are beats worth naming is a matter of taste the timeline cannot supply.

**Rattle check · assisted**  Checks each labeled beat was sought and reviewed for the expected pose and overlap and parent reversal mirrors forward order. A reviewer assesses poses, overlap and which moments merit labels.

- **Workflow** · `partial` · Beat reviews and reversal are checked. Defaults, parent control, nesting and relative offsets need inspection.
- **Completion** · `checked` · Every named beat needs a reviewed seek and expected pose and overlap, and reverse order must mirror forward.
- **Failure** · `partial` · A wrong overlap fails now. No input represents a later change to tween duration.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L76) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L76) · `./sema --library agent-skills coverage GsapSequence`

**Related skills**  [GsapReactLifecycle](#gsapreactlifecycle) · [GsapScrollScene](#gsapscrollscene)

[greensock/gsap-skills / gsap-timeline](https://github.com/greensock/gsap-skills/blob/aed9cfd3277740755f6bfc1155c7aa645403b760/skills/gsap-timeline/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L76)

### InterfaceMotionReview

`InterfaceMotionReview#5bb7` · Review interaction motion for purpose, timing, origin and accessibility. [review-animations]

List the transitions touched by a change and identify what each communicates and how often it occurs. Check the easing, duration and origin against the action, then examine rapid reversals, keyboard use and reduced-motion settings. Record the current behavior, a proposed adjustment and the visible consequence for each finding.

**Completion**  Each finding identifies a particular transition and an observable improvement that another reviewer can check.

**Common failure**  Approving a transition after one pointer-driven demonstration misses repeated keyboard use and interrupted exits.

**Try this**  Open and close the menu five times quickly with the keyboard. A transition that charmed once with the mouse may stack, stutter or strand focus on the fifth pass.

**Caller judgment**  You judge whether a motion that plays a hundred times daily still earns its duration.

**Rattle check · judgment**  Checks keyboard, reversal and reduced motion coverage and a named transition, change and visible effect per finding. A reviewer judges whether the change improves the interaction.

- **Workflow** · `partial` · Keyboard, reversal and reduced motion walks cover all touched transitions. Frequency, easing and origin still need inspection.
- **Completion** · `partial` · Each finding names the transition, change and visible effect. Whether that effect improves use needs an observer.
- **Failure** · `partial` · A pointer demonstration alone fails. Separate keyboard and reversal tests might still miss rapid keyboard interruptions.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L89) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L89) · `./sema --library agent-skills coverage InterfaceMotionReview`

[emilkowalski/skills / review-animations](https://github.com/emilkowalski/skills/blob/64eb3deb9a5fbfa041faf783e0bc3fd635872e9c/skills/review-animations/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L89)

### InterruptibleDrag

`InterruptibleDrag#41bb` · Make a dragged interface follow the pointer and settle naturally. [gestures]

Map pointer displacement directly to the element's transform while contact is held. At release, choose the destination using both distance and velocity and carry the release velocity into the settling motion. Allow a new gesture to pick up the element at its current position and test a short fast flick.

**Completion**  Dragging tracks the finger immediately and grabbing a partly settled element produces no visible jump.

**Common failure**  A spring applied during tracking causes the object to lag behind the finger, even if the final resting position is correct.

**Try this**  Release the sheet at the same displacement once slowly and once with a fast flick. Check both outcomes against the intended velocity thresholds.

**Caller judgment**  Tune how strongly velocity outweighs distance when the two disagree at release.

**Rattle check · assisted**  Checks immediate tracking on sampled drags, continuity within a chosen tolerance on regrabs and expected release destinations including a fast flick. A reviewer judges visible jumps and velocity tuning.

- **Workflow** · `partial` · Reports immediate tracking, regrabs, a flick and destinations. Inspect velocity transfer and the actual distance and speed calculation.
- **Completion** · `partial` · Samples must track immediately and land within tolerance. Decide whether that tolerance still permits a visible jump.
- **Failure** · `partial` · Lag at sampled instants fails. The inputs cannot rule out spring-induced lag between samples.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L91) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L91) · `./sema --library agent-skills coverage InterruptibleDrag`

[emilkowalski/skills / gestures](https://github.com/emilkowalski/skills/blob/64eb3deb9a5fbfa041faf783e0bc3fd635872e9c/skills/gestures/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L91)

### RealisticUiStressTest

`RealisticUiStressTest#a6ee` · Expose layout and state defects using plausible production data. [break-ui]

Enumerate the fields and states the component renders. Feed long and short names, missing optional fields, singular counts, empty lists and translated labels through the normal fixture or props boundary. Make both the ordinary and stress datasets easy to switch between and report the broken states. The upstream skill also refers to [InterfaceMotionReview](#interfacemotionreview).

**Completion**  Each reported defect reproduces by toggling the same unmodified component to a named dataset.

**Common failure**  Editing markup to simulate overflow tests the investigator's markup change instead of the component's handling of real inputs.

**Try this**  Try two plausible names of equal length, one hyphenated and one unbroken. Compare wrapping and check whether either name covers the adjacent control.

**Caller judgment**  Which extremes are plausible in production and which exist only in a test is a judgment call.

**Rattle check · assisted**  Checks that the unedited component ran every listed state from at least two named datasets and every reported defect reproduced that way. A reviewer judges whether each state looks broken and whether the extremes are plausible.

- **Workflow** · `partial` · Unmodified source, dataset count, exercised states and defect reproduction are checked. Verify that realistic extremes reached the normal input boundary.
- **Completion** · `checked` · Every reported defect must reproduce by switching named data with the component unchanged.
- **Failure** · `checked` · Changing the component's source to force overflow violates the unmodified-source requirement.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L143) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L143) · `./sema --library agent-skills coverage RealisticUiStressTest`

[emilkowalski/skills / break-ui](https://github.com/emilkowalski/skills/blob/64eb3deb9a5fbfa041faf783e0bc3fd635872e9c/skills/break-ui/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L143)

### SeededGenerativeArt

`SeededGenerativeArt#2d94` · Build interactive generative artwork whose variations can be reproduced. [algorithmic-art]

Express a visual idea as rules governing particles, forces, noise or repetition. Implement the rules in a seeded p5.js sketch, expose a few parameters with visible effects, and add controls for exploring and revisiting seeds. Deliver the sketch with a viewer and a description of the generative idea.

**Completion**  Re-entering a seed with the same parameters recreates its composition, while changing a meaningful parameter yields a visibly related variation.

**Common failure**  Unseeded randomness inside the draw path makes a favored variation impossible to recover.

**Try this**  Save a frame, move a slider away and back, then re-enter the seed. Compare the same frame at the same canvas size to check for state the controls failed to reset.

**Caller judgment**  You choose which few parameters to expose, favoring ones whose effect a viewer can see immediately.

**Rattle check · judgment**  Checks replay at fixed settings reproduces the saved frame and changing an exposed parameter changes the image. A viewer judges whether the variation is visible, related and expressive of the intended idea.

- **Workflow** · `partial` · Saved frames and parameter effects are compared. Inspect the generative rules, controls and delivery separately.
- **Completion** · `partial` · Sampled replays must match and at least one control must change the frame. Only a viewer can judge relatedness or visibility.
- **Failure** · `partial` · A changed replay fails. Unseeded randomness may not affect a particular sampled frame.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L164) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L164) · `./sema --library agent-skills coverage SeededGenerativeArt`

[anthropics/skills / algorithmic-art](https://github.com/anthropics/skills/blob/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/algorithmic-art/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L164)

### SlackLoopAnimation

`SlackLoopAnimation#f65e` · Fit an animated reaction into Slack's small display and file budget. [slack-gif-creator]

Choose the emoji or message display size and storyboard a short loop that reads at that size. Render the frames, encode the GIF, then adjust the frame rate and palette to reduce its weight. Validate the resulting file for its intended Slack use.

**Completion**  The encoded GIF meets the selected size constraints and the action is legible when played at display size.

**Common failure**  An intricate design that looks clear in an enlarged frame can become an unreadable patch at emoji size.

**Try this**  Play the encoded GIF at emoji size. If a viewer cannot name the action within two loops, the storyboard carries more detail than the display can hold.

**Caller judgment**  Trading smoothness against color fidelity is your decision when the file must shrink.

**Rattle check · assisted**  Checks nonempty GIF size against the byte limit, positive dimensions matching the selected size and playback at display size. A viewer judges whether the action remains legible there.

- **Workflow** · `partial` · Positive dimensions, byte budget and display-size playback are checked. Inspect encoding choices, frame rate and storyboard separately.
- **Completion** · `partial` · File measurements must match the limits and playback is required. A viewer must recognize the action.
- **Failure** · `partial` · Playing at the intended size is required. Recognition remains unmeasured.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L167) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L167) · `./sema --library agent-skills coverage SlackLoopAnimation`

[anthropics/skills / slack-gif-creator](https://github.com/anthropics/skills/blob/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/slack-gif-creator/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L167)

### SleekMobileScreen

`SleekMobileScreen#e48c` · Turn a mobile brief into a reviewed Sleek screen and a matching implementation. [design-mobile-apps]

Use the authenticated Sleek project to send the design brief and keep the project, screen and version identifiers distinct. Inspect a full-height shot of each component to catch content below the fold, then share the phone-viewport framing. When implementing, use the chosen screen version as the reference for native or HTML controls.

**Completion**  The selected screen version and its implementation agree at phone size, and the full-height review includes content that initially sits off-screen.

**Common failure**  Using a project ID where a screen or version ID is expected can fetch the wrong artifact despite identical-looking ID formats.

**Try this**  The phone-viewport shot can look finished while the full-height shot reveals a cut-off pricing table below the fold, so compare the two before sharing either.

**Caller judgment**  Picking which screen version becomes the implementation reference is yours once several look acceptable.

**Rattle check · assisted**  Checks each component received full-height review and the implementation was compared with the chosen version at phone size. A reviewer judges visual agreement and looks for clipped content below the fold.

- **Workflow** · `partial` · Full-height reviews, version identity and phone comparison are required. Inspect project credentials, brief and framing separately.
- **Completion** · `partial` · All components need a full-height review and the phone comparison must use the chosen version. Actual agreement is ungraded.
- **Failure** · `partial` · A wrong version fails. No check inspects how project and screen identifiers were routed.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L168) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L168) · `./sema --library agent-skills coverage SleekMobileScreen`

[designed-by-ai/skills / design-mobile-apps](https://github.com/designed-by-ai/skills/blob/03c20aec6dcedb5fabfb03dc37982eb52ef19ed6/skills/design-mobile-apps/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L168)

### SubjectLedInterface

`SubjectLedInterface#c032` · Give an interface a visual identity drawn from its real subject and audience. [frontend-design]

Identify the audience and the primary task. Compare layout sketches using real content, choose the typography and palette that suit the subject, and build the first view around its most characteristic material or action. Critique the result against the brief and remove ornamental text that competes with the task.

**Completion**  A reviewer can identify the product's purpose from the first view and explain how its type, imagery and layout serve that purpose.

**Common failure**  Swapping in a product name late can leave a polished page visually interchangeable with unrelated products.

**Try this**  Swap the product name for one from an unrelated industry. If the first view still looks plausible, its type, palette and layout came from habit.

**Caller judgment**  You choose which material or action is most characteristic of the subject and deserves the first view.

**Rattle check · judgment**  Checks comparison of layouts using real content, a critique against the brief and a reviewer's account of purpose and visual choices. A human judges whether typography, imagery and layout serve that purpose.

- **Workflow** · `partial` · Real-content alternatives, a critique and a reviewer's explanation are recorded. Inspect task definition, fit and visual distractions separately.
- **Completion** · `partial` · A reviewer named the purpose and explained choices. Check whether the account actually relates each visual decision to that purpose.
- **Failure** · `unchecked` · No input tests whether the first view would still fit an unrelated product after a name swap.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L172) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L172) · `./sema --library agent-skills coverage SubjectLedInterface`

[anthropics/skills / frontend-design](https://github.com/anthropics/skills/blob/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/frontend-design/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L172)

### VisualArtDirection

`VisualArtDirection#c807` · Turn a visual concept into a finished static poster or artwork. [canvas-design]

Write a short design statement defining the work's use of space, scale, rhythm and color. Express it on a canvas with deliberate placement and limited text, then inspect the exported PNG or PDF and refine the composition before delivery.

**Completion**  The export communicates its central idea through the composition, and the essential text fits cleanly at the intended size.

**Common failure**  Using paragraphs of explanatory copy to carry the concept leaves the visual composition underdeveloped.

**Try this**  Blur the export until no word is readable. If the central idea still registers through scale and color, the composition is doing the work.

**Caller judgment**  The intended viewing size is yours to settle, since a poster and a thumbnail demand different text.

**Rattle check · judgment**  Checks a design statement, review of the exported composition against it at intended size and no clipped essential text. A viewer judges how the composition conveys the central idea.

- **Workflow** · `partial` · A statement, size-specific inspection and unclipped essential text are required. Composition, refinement and visual expression remain open.
- **Completion** · `partial` · No clipping was reported in a review at intended size. Legibility and communication of the central idea need a viewer.
- **Failure** · `unchecked` · No input measures dependence on explanatory paragraphs or a viewer's understanding without the words.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L179) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L179) · `./sema --library agent-skills coverage VisualArtDirection`

[anthropics/skills / canvas-design](https://github.com/anthropics/skills/blob/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/canvas-design/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L179)

## Documents

[InternalUpdateWriting](#internalupdatewriting) · [PdfPageProcessing](#pdfpageprocessing) · [PowerPointDeckEditing](#powerpointdeckediting) · [ReaderTestedDraft](#readertesteddraft) · [SpreadsheetFormulaEditing](#spreadsheetformulaediting) · [WordDocumentEditing](#worddocumentediting)

### InternalUpdateWriting

`InternalUpdateWriting#6610` · Fit an internal message to its audience and purpose. [internal-comms]

Determine whether the reader needs a team update, newsletter, FAQ or another brief. Use the corresponding example in the source folder to gather material and organize it. For a team update, distinguish completed work, upcoming work and current problems.

**Completion**  The draft answers the reader's question in the format used by that audience, with actual developments in each populated section.

**Common failure**  A newsletter-style recap buries the blocker that a project update was supposed to surface.

**Try this**  Imagine a reader who stops after the first screen. If they cannot name the current blocker, the format has hidden the point of a team update.

**Caller judgment**  When one message serves two audiences, you judge whose format wins.

**Rattle check · judgment**  Checks audience format, sourced developments in each populated section and separation of completed work, plans and problems for team updates. A reviewer judges whether the draft answers the reader's question.

- **Workflow** · `partial` · Format, sourced developments and team categories are represented. Check the choice of example and how material was gathered.
- **Completion** · `partial` · Format and sources are required. The answer's relevance and accuracy need a reader.
- **Failure** · `partial` · Team categories must be separated in the right format. A distinct blocker section can still be buried at the end.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L90) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L90) · `./sema --library agent-skills coverage InternalUpdateWriting`

[anthropics/skills / internal-comms](https://github.com/anthropics/skills/blob/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/internal-comms/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L90)

### PdfPageProcessing

`PdfPageProcessing#f354` · Choose a PDF operation from the structure of the pages. [pdf]

Check whether the source has a text layer. Use a page library to reorder or merge pages, a layout-aware extractor for tables, and OCR for scanned pages. Reopen the result and compare the page sequence and a representative extracted passage or table row to the original.

**Completion**  The requested pages or records appear in the intended order and a sample matches the visible source.

**Common failure**  An empty text extraction from a scan is mistaken for an empty page.

**Try this**  Extract a row with a wrapped cell. Compare the row count and column boundaries with the visible table.

**Caller judgment**  You choose which passage or table row is representative enough to stand for the whole document.

**Rattle check · assisted**  Checks requested page order, agreement with sampled source values and OCR where required. A reviewer validates the sample against the visible pages and judges its coverage.

- **Workflow** · `partial` · Page positions, source samples and OCR coverage are checked. Inspect the text-layer analysis, reopening and table extraction method.
- **Completion** · `partial` · The requested pages are in place and sampled values match. Record order within a table and sample quality need inspection.
- **Failure** · `partial` · A known scan requiring OCR cannot be skipped. An undetected scan or blank OCR result may remain.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L123) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L123) · `./sema --library agent-skills coverage PdfPageProcessing`

[anthropics/skills / pdf](https://github.com/anthropics/skills/blob/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/pdf/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L123)

### PowerPointDeckEditing

`PowerPointDeckEditing#412b` · Build or revise a slide deck against its layouts and rendered output. [pptx]

Read the slide text and make a thumbnail grid to identify layouts. For a template, duplicate the closest slide and update its content and relationships. Render the finished deck and review every slide for text overflow, cropping and misplaced elements.

**Completion**  The expected slides appear in order and a rendered review finds every intended label and figure legible.

**Common failure**  Text extraction alone misses objects that overflow the slide or cover other objects.

**Try this**  Give the duplicated slide a distinctive test value. Render both slides and confirm the new value appears only on the copy.

**Caller judgment**  When new content fits no layout well, the caller picks which compromise the deck can live with.

**Rattle check · assisted**  Checks the rendered count, order, review coverage, absence of reported layout and legibility issues, and media links. A reviewer judges whether each label and figure can be read.

- **Workflow** · `partial` · Counts, order, rendered inspection and linked media are checked. Template handling and initial layout selection remain open.
- **Completion** · `partial` · Every expected slide needs a rendered review with no reported issue. A missing label may escape a review without an inventory.
- **Failure** · `checked` · A text-only review cannot supply an inspection of each rendered slide.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L125) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L125) · `./sema --library agent-skills coverage PowerPointDeckEditing`

[anthropics/skills / pptx](https://github.com/anthropics/skills/blob/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/pptx/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L125)

### ReaderTestedDraft

`ReaderTestedDraft#c77d` · Find missing context in a proposal or specification before distributing it. [doc-coauthoring]

Establish the intended reader and the decision they should make. Draft and refine sections with the author. Give a fresh reader the document and questions that its audience should be able to answer. Revise passages where the reader needed background from the drafting conversation.

**Completion**  A reader with only the document can answer the agreed questions and identify the requested action.

**Common failure**  A document feels complete to its authors because they remember decisions the text never records.

**Try this**  Give the proposal to a reader who missed the meeting. Ask them to identify the decision, the person responsible and the next step.

**Caller judgment**  Agree beforehand which answers the intended audience must be able to recover unaided.

**Rattle check · assisted**  Checks an uninvolved reader given only the document and agreed questions identified the action and answered each question correctly. A reviewer assesses the answers and whether the questions represent the intended audience.

- **Workflow** · `partial` · A fresh reader must recover the action and agreed answers unaided. Drafting, revisions and audience selection need separate review.
- **Completion** · `checked` · A reader with only the document and questions must answer every agreed item correctly and identify the action.
- **Failure** · `partial` · The uninvolved reader tests explicit questions. An unasked missing decision can still go unnoticed.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L142) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L142) · `./sema --library agent-skills coverage ReaderTestedDraft`

[anthropics/skills / doc-coauthoring](https://github.com/anthropics/skills/blob/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/doc-coauthoring/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L142)

### SpreadsheetFormulaEditing

`SpreadsheetFormulaEditing#6cb5` · Deliver a workbook whose calculations can be inspected and recalculated. [xlsx]

Read formula strings and cached values separately. Preserve sheet names and ranges, put input assumptions in cells, and express dependent results as formulas. Recalculate with a spreadsheet engine, reopen the workbook and inspect error cells and representative totals.

**Completion**  An input change propagates to the expected results and any inherited calculation errors are identified against the original.

**Common failure**  Saving only cached values silently replaces the model's formulas.

**Try this**  A total can match the expected figure because a growth rate was typed inside the formula. Search formula strings for bare constants that belong in assumption cells.

**Caller judgment**  Whether an inherited error cell gets repaired or only reported against the original is for you to say.

**Rattle check · mechanical**  Checks the reopened workbook reflects expected changes after recalculation, preserves dependent formulas and identifies inherited errors without introducing new ones. A reviewer chooses representative inputs and expected results.

- **Workflow** · `partial` · Recalculation, propagation, formula preservation and error comparison are checked. Inspect cached values, ranges and embedded constants separately.
- **Completion** · `checked` · Every declared result change must be observed after recalculation and all inherited errors identified against the original.
- **Failure** · `checked` · A dependent formula replaced by a cached value blocks acceptance even when totals agree.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L169) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L169) · `./sema --library agent-skills coverage SpreadsheetFormulaEditing`

[anthropics/skills / xlsx](https://github.com/anthropics/skills/blob/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/xlsx/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L169)

### WordDocumentEditing

`WordDocumentEditing#8da5` · Preserve the structure of a Word document while changing its contents. [docx]

For a new file, define page geometry, real heading levels and table widths before writing text. For a template or existing document, edit the relevant XML parts in a copy and keep relationships and numbering intact. Repackage the file and inspect its rendered pages.

**Completion**  The file opens, headings appear in navigation and the edited tables fit within the page margins.

**Common failure**  Recreating a template from extracted text drops styles, comments and other package parts.

**Try this**  Add a list item in the middle of a numbered sequence and view the render. Numbering that restarts or skips exposes a reference the edit broke.

**Caller judgment**  A table that outgrows the margins forces a choice among fewer columns, smaller text and different page geometry.

**Rattle check · mechanical**  Check opening, page review, heading navigation, table fit and numbering. For edits compare the original package for unintended part or comment loss and broken relationships. Review intended deletions, styles and actual layout separately.

- **Workflow** · `partial` · Check the output and, when editing, package preservation. Inspect the XML changes, page geometry and rendered result separately.
- **Completion** · `checked` · The file must open without repair, all intended headings must appear in navigation and every edited table must fit the margins.
- **Failure** · `partial` · For existing packages require comparison and no unexpected missing parts, lost comments or broken relationships. Style changes inside a retained part may still escape detection.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L182) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L182) · `./sema --library agent-skills coverage WordDocumentEditing`

[anthropics/skills / docx](https://github.com/anthropics/skills/blob/e4bb5d960d87126ff3b3a8af1a104b7db67560ba/skills/docx/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L182)

## Engineering

[ArchitectureDecisionRecord](#architecturedecisionrecord) · [ArchitectureOpportunityReview](#architectureopportunityreview) · [BranchIntegrationChoice](#branchintegrationchoice) · [ConversationToSpec](#conversationtospec) · [DecisionTicketMap](#decisionticketmap) · [DeepModuleDesign](#deepmoduledesign) · [DesignQuestionPrototype](#designquestionprototype) · [DomainGlossary](#domainglossary) · [ImplementationPlan](#implementationplan) · [IncrementalDeprecation](#incrementaldeprecation) · [IsolatedWorktreeBaseline](#isolatedworktreebaseline) · [IssueTriage](#issuetriage) · [MeasuredPerformanceChange](#measuredperformancechange) · [ProductionSignalDesign](#productionsignaldesign) · [PublicAPIContract](#publicapicontract) · [ReviewFeedbackVerification](#reviewfeedbackverification) · [ReviewRequest](#reviewrequest) · [TwoAxisCodeReview](#twoaxiscodereview) · [VerticalSliceTickets](#verticalslicetickets)

### ArchitectureDecisionRecord

`ArchitectureDecisionRecord#d384` · Preserve a consequential engineering choice and keep the surrounding documentation aligned with the product. [documentation-and-adrs]

Locate the project's existing decision-record convention. Describe the constraint, alternatives, chosen approach and consequences. Check the affected public documentation against code and inspect revision history for signs it needs an update.

**Completion**  A maintainer can recover both why the choice was made and which trade-offs would justify revisiting it.

**Common failure**  Treating a recently edited document as correct without checking the behavior can perpetuate a stale example.

**Try this**  Read only the consequences section and ask what future fact would reopen the choice. A record listing benefits alone gives a maintainer no trigger for revisiting it.

**Caller judgment**  Whether a choice is consequential enough to earn a record is left to you.

**Rattle check · judgment**  Checks for the constraint, choice, rationale, alternatives and consequences and a code comparison for affected documentation. A maintainer judges whether the trade-offs explain when to reopen the decision.

- **Workflow** · `partial` · Decision components and document comparisons are required. Check the local convention and revision history separately.
- **Completion** · `partial` · Reasons and consequences are recorded. A maintainer still needs to recognize the trade-offs that would reopen the choice.
- **Failure** · `checked` · Every affected document needs a code comparison, so recency alone cannot qualify it.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L12) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L12) · `./sema --library agent-skills coverage ArchitectureDecisionRecord`

[addyosmani/agent-skills / documentation-and-adrs](https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/documentation-and-adrs/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L12)

### ArchitectureOpportunityReview

`ArchitectureOpportunityReview#634e` · Turn evidence of shallow modules into architectural alternatives a maintainer can evaluate. [improve-codebase-architecture]

Inspect actual callers to locate decisions spread across modules. Apply the deletion test and draw the existing and proposed interfaces for each candidate in an HTML report. Discuss the selected candidate's constraints, test surface and domain terminology with the maintainer. The upstream skill also refers to [DeepModuleDesign](#deepmoduledesign), [DomainGlossary](#domainglossary), [DesignDecisionInterview](#designdecisioninterview).

**Completion**  A candidate explains what complexity moves behind the proposed interface and shows which callers or tests benefit.

**Common failure**  A diagram that rearranges boxes without walking the callers can disguise an extra layer as a simplification.

**Try this**  Walk one real caller through both interfaces. Which decisions move behind the proposed boundary, and which does the caller still make?

**Caller judgment**  You and the maintainer still weigh whether the migration cost is worth the complexity each candidate hides.

**Rattle check · judgment**  Checks that each candidate had a real caller walked through both drawn interfaces and that the discussed selection moves a decision behind its boundary. The maintainer judges whether the hidden complexity is worth the migration cost.

- **Workflow** · `partial` · Caller walks, paired drawings and a discussion of the selection are required. The deletion test and discussion contents remain open.
- **Completion** · `partial` · Some decision moves behind the interface. Read the report for the specific benefit to a caller or test.
- **Failure** · `checked` · Every candidate must have a real caller walk. Whether the new layer simplifies that call still needs judgment.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L13) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L13) · `./sema --library agent-skills coverage ArchitectureOpportunityReview`

[mattpocock/skills / improve-codebase-architecture](https://github.com/mattpocock/skills/blob/6f7f7831a625f040a8e06a0e7954826b87ce775a/skills/engineering/improve-codebase-architecture/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L13)

### BranchIntegrationChoice

`BranchIntegrationChoice#7e44` · Finish a verified feature branch according to the maintainer's integration choice. [finishing-a-development-branch]

Run the relevant checks and identify the actual base and working-tree state. Present the applicable integration or retention options. Carry out the selected option and verify the resulting state before cleaning up an owned temporary worktree.

**Completion**  The selected branch outcome is observable, and merged code, when applicable, passes the relevant checks.

**Common failure**  Removing the working tree before confirming the merge can discard the easiest recovery path.

**Try this**  Checks that passed on the branch prove little once the base has moved. The good result is green on the merged state, which the branch alone cannot show.

**Caller judgment**  The maintainer picks the outcome from the options presented, and passing checks never make that choice.

**Rattle check · mechanical**  Checks the observed branch state matches the selection, cleanup waited for verification and every required merge check passed on the merged code where applicable. A maintainer selects the outcome and required checks.

- **Workflow** · `partial` · Selection, outcome, cleanup order and merged checks are covered. The base, option list and ownership need inspection.
- **Completion** · `checked` · The observed outcome must match the selection and a merge must pass its nonempty set of required checks on the combined code.
- **Failure** · `checked` · Reporting removal before verification blocks acceptance even when merge tests passed.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L26) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L26) · `./sema --library agent-skills coverage BranchIntegrationChoice`

[obra/superpowers / finishing-a-development-branch](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/finishing-a-development-branch/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L26)

### ConversationToSpec

`ConversationToSpec#58f5` · Turn an already-discussed feature into a specification a project contributor can implement. [to-spec]

Check the discussion against the existing code, glossary and decisions. Agree where public behavior will be tested. Draft the user problem, stories, settled design choices, test scope and exclusions, then place the approved artifact in the configured tracker.

**Completion**  Readers can identify the expected behavior, where it will be observed, and what falls outside the work.

**Common failure**  A transcription of the conversation preserves implementation guesses while leaving the intended user outcome unclear.

**Try this**  Strike every sentence that names a file, class or library. If no user outcome survives, the draft transcribed implementation guesses and a contributor cannot tell what done means.

**Caller judgment**  Sorting discussed ideas into scope and exclusions is a decision the draft cannot make for you.

**Rattle check · judgment**  Checks every story names an outcome, scope exclusions are addressed, the test location is agreed and approval preceded filing. A reviewer judges whether readers can tell what completion means.

- **Workflow** · `partial` · Outcomes, exclusions, an agreed test location and filing after approval are represented. Compare the earlier discussion to project decisions separately.
- **Completion** · `partial` · The required elements are present. Only a reader can establish that the observable behavior and limits are clear.
- **Failure** · `partial` · A story missing its outcome fails. A vague placeholder or technical guess can still pass as an outcome.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L34) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L34) · `./sema --library agent-skills coverage ConversationToSpec`

[mattpocock/skills / to-spec](https://github.com/mattpocock/skills/blob/6f7f7831a625f040a8e06a0e7954826b87ce775a/skills/engineering/to-spec/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L34)

### DecisionTicketMap

`DecisionTicketMap#04aa` · Plan work too large for one session by tracking the decisions that currently block progress. [wayfinder]

Agree on the destination and list unknowns. Create a map and child tickets only for decisions or research that can already be specified. Connect blockers after the ticket identifiers exist and fold resolved decisions back into the map. The upstream skill also refers to [DomainGlossary](#domainglossary), [DesignDecisionInterview](#designdecisioninterview), [PrimarySourceBrief](#primarysourcebrief).

**Completion**  The map shows the destination, settled decisions, work that can start now and questions still too vague to ticket.

**Common failure**  Creating the whole backlog at once gives speculative downstream decisions the status of settled facts.

**Try this**  A ticket to build the sync worker, written before anyone chose push or polling, treats a guess as settled. It belongs on the map as an open question.

**Caller judgment**  You judge when an unknown has become specific enough to deserve its own ticket.

**Rattle check · assisted**  Checks the map names the destination, includes listed unknowns and decisions and links known blockers without assuming their outcomes. A reviewer decides which questions can be ticketed and which work can begin.

- **Workflow** · `partial` · Destination, issue coverage, unresolved assumptions and blocker links are checked. Ticket sizing and the order of linking remain open.
- **Completion** · `partial` · The map must include known decisions and unknowns. No test distinguishes work ready to start from a question too vague to ticket.
- **Failure** · `partial` · A ticket admitting an unsettled assumption fails. Unrecognized speculation can still shape the backlog.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L43) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L43) · `./sema --library agent-skills coverage DecisionTicketMap`

[mattpocock/skills / wayfinder](https://github.com/mattpocock/skills/blob/6f7f7831a625f040a8e06a0e7954826b87ce775a/skills/engineering/wayfinder/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L43)

### DeepModuleDesign

`DeepModuleDesign#a65b` · Choose a module interface that hides decisions callers would otherwise repeat. [codebase-design]

List what each caller must learn, including preconditions and error behavior. Imagine deleting the module and trace where its decisions reappear. Compare candidate interfaces by the work each lets callers perform and the behaviors a test can observe through it.

**Completion**  A representative caller and its tests can exercise the behavior through the same small interface.

**Common failure**  Counting implementation lines rewards bulk and misses an interface that still exposes every internal choice.

**Try this**  A function with seven optional flags can look small on paper. Count the decisions a caller makes to use it, and the flags reveal every internal choice.

**Caller judgment**  You choose which decisions callers genuinely need to control and which the module should own.

**Rattle check · judgment**  Checks candidate interfaces list caller decisions and the representative caller's sampled behaviors are tested through the same interface. A reviewer judges whether the chosen boundary hides the right decisions.

- **Workflow** · `partial` · Compares candidate coverage of caller decisions and checks observable test paths. No deletion experiment is required.
- **Completion** · `partial` · Sampled caller behaviors need tests through the same interface. Its size and representativeness require judgment.
- **Failure** · `partial` · Listing decisions makes exposed choices visible. Nothing limits them or prohibits ranking by lines of code.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L44) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L44) · `./sema --library agent-skills coverage DeepModuleDesign`

[mattpocock/skills / codebase-design](https://github.com/mattpocock/skills/blob/6f7f7831a625f040a8e06a0e7954826b87ce775a/skills/engineering/codebase-design/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L44)

### DesignQuestionPrototype

`DesignQuestionPrototype#a643` · Build a disposable demonstration that settles a specific design question. [prototype]

Identify whether the uncertainty concerns state transitions or visual design. For logic, expose the model in a runnable interactive file. For appearance, make distinct variants easy to switch between. Show the state or variant after each choice and record the verdict with a pointer to the experiment.

**Completion**  A reviewer can run the demonstration, exercise the disputed case and state which decision the result supports.

**Common failure**  Adding persistence or production polish consumes time without improving the experiment's answer.

**Try this**  Name the result that would overturn your preferred design. A demo in which every outcome supports the same decision is a showcase that settles no question.

**Caller judgment**  The single disputed case the demonstration must make easy to exercise is yours to pick.

**Rattle check · assisted**  Checks the disputed case ran, its resulting state or variant was visible and each verdict points to an experiment. A reviewer judges whether the result distinguishes the available choices.

- **Workflow** · `partial` · A visible result per run and an experiment pointer per verdict are required. Technique selection and interaction quality need review.
- **Completion** · `partial` · Execution and verdict links are recorded. The result may not distinguish the options for a reviewer.
- **Failure** · `unchecked` · No input measures effort spent on persistence or polish or how it affected the answer.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L47) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L47) · `./sema --library agent-skills coverage DesignQuestionPrototype`

[mattpocock/skills / prototype](https://github.com/mattpocock/skills/blob/6f7f7831a625f040a8e06a0e7954826b87ce775a/skills/engineering/prototype/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L47)

### DomainGlossary

`DomainGlossary#ae40` · Make disputed terms precise enough that project participants describe the same behavior. [domain-modeling]

Find the glossary for the relevant project context. Test an ambiguous word with a concrete counterexample and compare the proposed meaning with code. Record the agreed definition and reserve a decision record for a costly choice a later maintainer would question.

**Completion**  An edge case that previously admitted two interpretations now has an agreed description in the glossary.

**Common failure**  Putting implementation details in the glossary couples domain vocabulary to today's code structure.

**Try this**  Ask whether a cancelled order that was later refunded counts as an order. If two readers of the new definition still answer differently, the entry is unfinished.

**Caller judgment**  When code and proposed meaning disagree, you decide which one should move.

**Rattle check · judgment**  Checks an ambiguous term was tested against an example and code, with agreement recorded in the relevant glossary. A reviewer decides whether the definition resolves the example and how to reconcile discrepancies.

- **Workflow** · `partial` · Requires the counterexample, code comparison and a recorded agreement. Check project context and any separate design decision record.
- **Completion** · `partial` · Prior ambiguity and an agreed entry are recorded. Two readers may still disagree on the edge case.
- **Failure** · `unchecked` · No field distinguishes domain language from transient implementation details in the definition.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L51) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L51) · `./sema --library agent-skills coverage DomainGlossary`

[mattpocock/skills / domain-modeling](https://github.com/mattpocock/skills/blob/6f7f7831a625f040a8e06a0e7954826b87ce775a/skills/engineering/domain-modeling/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L51)

### ImplementationPlan

`ImplementationPlan#e5a7` · Turn an agreed design into tasks a fresh contributor can implement and verify. [writing-plans]

Map affected files and interfaces and separate independently reviewable deliverables. For each task, specify concrete changes, verification commands and expected results. Check coverage against the design and offer an execution approach suited to the dependencies. The upstream skill also refers to [ReviewedAgentImplementation](#reviewedagentimplementation).

**Completion**  A contributor can start any unblocked task and determine from its stated check whether it is complete.

**Common failure**  A vague step such as adding validation leaves the policy and its success criterion to the implementer.

**Try this**  Give one task to someone who missed every design discussion. If their first question is what counts as valid input, the task left a policy decision to them.

**Caller judgment**  You choose how finely to cut the tasks, trading review clarity against coordination overhead.

**Rattle check · assisted**  Checks each task states a change, verification command and expected result, with coverage of the listed design requirements. A reviewer judges whether contributors can start unblocked work and recognize completion.

- **Workflow** · `partial` · Named changes, checks, expectations and listed requirements are counted. Task boundaries and execution order require review.
- **Completion** · `partial` · Every task needs an expected result and command. Neither proves a contributor can execute it or recognize completion.
- **Failure** · `partial` · A missing change or criterion fails. A vague placeholder can occupy either field.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L83) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L83) · `./sema --library agent-skills coverage ImplementationPlan`

**Related skills**  [InlinePlanExecution](#inlineplanexecution)

[obra/superpowers / writing-plans](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/writing-plans/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L83)

### IncrementalDeprecation

`IncrementalDeprecation#a910` · Retire a public interface or data representation while old and new consumers coexist. [deprecation-and-migration]

Provide the replacement and a migration guide. Measure use of the old path and migrate consumers in small batches. For a schema change, introduce a compatible form, backfill and switch reads before retiring old writes and storage.

**Completion**  Evidence shows that active consumers have moved, and the compatibility period preserved correct behavior for both versions.

**Common failure**  Dropping an old column in the same deployment that starts reading the new one can break older application instances.

**Try this**  Ask which consumers run rarely before trusting quiet usage numbers. A week of silence on the old path can hide a quarterly billing job that still reads the old column.

**Caller judgment**  You set how long the old path must stay quiet before it is retired.

**Rattle check · assisted**  Checks migration of identified active consumers, a measured quiet period meeting the chosen duration in common units and passing checks for both versions during overlap. A reviewer judges whether rare consumers were covered.

- **Workflow** · `partial` · Known migrations, quiet time and overlap checks are required. The guide, batch strategy and schema cutover sequence remain open.
- **Completion** · `partial` · Counts cover known consumers and overlap tests. Rare consumers and untested behavior may still be missed.
- **Failure** · `partial` · Quiet usage and overlap tests give some warning. The deployments that switched reads and dropped storage are unidentified.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L85) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L85) · `./sema --library agent-skills coverage IncrementalDeprecation`

[addyosmani/agent-skills / deprecation-and-migration](https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/deprecation-and-migration/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L85)

### IsolatedWorktreeBaseline

`IsolatedWorktreeBaseline#bfbf` · Establish an isolated working tree and a known starting test result for feature work. [using-git-worktrees]

Determine whether the current checkout is already an isolated worktree. Reuse it or create one according to project convention, checking ignore rules for local directories. Install the project's dependencies and run the baseline checks before implementation.

**Completion**  The working directory is the intended isolated checkout, and the starting test result is recorded.

**Common failure**  An unverified baseline makes pre-existing failures look like regressions introduced by the feature.

**Try this**  A baseline reading all green in two seconds may have run zero tests because dependencies never installed. Check that the recorded result includes a test count.

**Caller judgment**  Proceeding on a baseline with known failures or pausing until they are explained is the caller's decision.

**Rattle check · mechanical**  Checks the working path identifies the intended isolated checkout and a nonempty baseline test result with consistent counts was recorded before implementation. The caller decides whether to proceed with known failures.

- **Workflow** · `partial` · Checkout identity, test count and recording time are constrained. Ignore rules and dependency setup need independent checks.
- **Completion** · `checked` · A nonempty result with at most one failure per counted test must be recorded before work in the intended isolated checkout.
- **Failure** · `partial` · An absent, late or empty result fails. A different test suite can still hide a pre-existing fault.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L92) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L92) · `./sema --library agent-skills coverage IsolatedWorktreeBaseline`

[obra/superpowers / using-git-worktrees](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/using-git-worktrees/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L92)

### IssueTriage

`IssueTriage#34d3` · Convert an incoming issue or contribution into a verified disposition and an actionable brief. [triage]

Read the complete issue history and any proposed diff. Search the code for existing behavior and past exclusions, then verify the claim against the current project. Discuss the recommended state and record the next action or the missing information. The upstream skill also refers to [DomainGlossary](#domainglossary), [DesignDecisionInterview](#designdecisioninterview).

**Completion**  The triage record distinguishes confirmed behavior from an open question and identifies who can advance the issue.

**Common failure**  A label chosen from the title alone can reopen a resolved debate or commission work already present.

**Try this**  Tag each sentence of the record as observed today or reported by someone. A disposition resting only on reported sentences looks decisive while verifying nothing.

**Caller judgment**  You recommend a state, and whether a past exclusion still applies is a judgment to discuss.

**Rattle check · assisted**  Checks every statement has a source tag, the observed support count is positive and bounded by the record size, and a next actor and action or information gap are recorded. Reviewers assess the disposition.

- **Workflow** · `partial` · Source tags, observed support and a next actor with an action or gap are checked. Inspect issue history, code search and discussion separately.
- **Completion** · `partial` · The record has tags and an owner. Check which statements establish behavior and whether open questions are clear.
- **Failure** · `partial` · Observed support is required. Its relevance to a prior exclusion or already completed change needs review.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L93) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L93) · `./sema --library agent-skills coverage IssueTriage`

[mattpocock/skills / triage](https://github.com/mattpocock/skills/blob/6f7f7831a625f040a8e06a0e7954826b87ce775a/skills/engineering/triage/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L93)

### MeasuredPerformanceChange

`MeasuredPerformanceChange#b81a` · Keep performance changes whose user-visible benefit can be distinguished from measurement noise. [performance-optimization]

Measure the workload repeatedly under fixed conditions and locate the dominant cost with a profile. Change one thing, rerun the identical workload and compare the difference with baseline variation. Record the result and guard a meaningful gain with a budget or monitor.

**Completion**  The improvement exceeds normal run-to-run variation and existing behavior still passes its checks.

**Common failure**  Comparing a cold-cache baseline with a warm-cache result credits the patch for an environmental difference.

**Try this**  Run the unchanged baseline twice and compare those two results first. If they differ by eight percent, a patch showing six percent has demonstrated nothing yet.

**Caller judgment**  How large a gain must be to earn a guarding budget is your judgment.

**Rattle check · mechanical**  Checks repeated baseline runs under the same conditions, a single change, a gain larger than the baseline spread, and all behavior checks passing. It cannot say whether the gain is large enough to deserve a guarding budget.

- **Workflow** · `partial` · Requires repeated baseline runs, stable conditions, one change, a gain beyond spread and passing checks. Inspect the profile, result log and guard separately.
- **Completion** · `checked` · Under the supplied measure of normal variation the gain must strictly exceed it and every executed behavior check must pass.
- **Failure** · `checked` · Comparing a cold run with a warm one violates the same-conditions input.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L109) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L109) · `./sema --library agent-skills coverage MeasuredPerformanceChange`

[addyosmani/agent-skills / performance-optimization](https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/performance-optimization/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L109)

### ProductionSignalDesign

`ProductionSignalDesign#9008` · Instrument a feature around the questions its operator must answer when it goes wrong. [observability-and-instrumentation]

Define the observable signs of healthy behavior. Map questions to structured events, bounded metric labels or traces and carry a correlation identifier across calls. Tie actionable alerts to a runbook and exercise a controlled failure in staging. The upstream skill also refers to [MeasuredPerformanceChange](#measuredperformancechange).

**Completion**  An operator can identify the staged failure from telemetry and follow the alert to a concrete first diagnostic step.

**Common failure**  Putting a user identifier or raw URL in metric labels creates ever-growing series and can overwhelm the monitoring system.

**Try this**  Simulate a dependency timeout in an isolated staging test. Give the alert to an operator unfamiliar with the feature and see whether they can find the failing call.

**Caller judgment**  Decide which conditions deserve to wake a person and which are merely recorded.

**Rattle check · assisted**  Checks a staged actionable alert, runbook coverage, correlation IDs, bounded labels and an operator locating the failure. A reviewer judges whether the runbook gives a concrete first step.

- **Workflow** · `partial` · Staged alerts, runbooks, correlation, label bounds and operator detection are checked. Inspect health definitions and signal choice independently.
- **Completion** · `partial` · An operator found the failure and all alerts have runbooks. The first useful diagnostic step remains untested.
- **Failure** · `checked` · An identified unbounded label blocks acceptance. Classification of a label's possible values remains with the observer.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L136) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L136) · `./sema --library agent-skills coverage ProductionSignalDesign`

[addyosmani/agent-skills / observability-and-instrumentation](https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/observability-and-instrumentation/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L136)

### PublicAPIContract

`PublicAPIContract#9d01` · Design a public interface that clients can validate, retry and evolve against. [api-and-interface-design]

Specify the input, result and error shapes before coding. Validate at the boundary and prefer compatible additions. For retryable mutations, associate a stable key with the caller's intent, claim it atomically and define what duplicate requests may receive. The upstream skill also refers to [IncrementalDeprecation](#incrementaldeprecation).

**Completion**  The contract covers an ordinary call, invalid input and a retried mutation, including reuse of a key with a different payload.

**Common failure**  Generating a fresh key on each retry can cause a single logical operation to produce duplicate effects.

**Try this**  In a test environment, retry a request under the same caller and key with a different amount. Check the response and confirm that no second payment was created.

**Caller judgment**  Settle whether a duplicate request receives the stored result or a conflict error.

**Rattle check · mechanical**  Check ordinary and invalid requests, the two documented key-reuse responses, one cumulative effect and one stable key across real retry attempts for one caller intent. Review atomicity, identity and response policy separately.

- **Workflow** · `partial` · Check sample responses, one effect and stability of the observed client key for a retried intent. Inspect design timing, caller identity and atomic handling separately.
- **Completion** · `checked` · All four prescribed cases must match the declared contract and both retry sequences must retain exactly one effect.
- **Failure** · `partial` · Require one distinct client key across two or more attempts for the same intent. Check that the observed requests represent real caller retries.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L137) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L137) · `./sema --library agent-skills coverage PublicAPIContract`

[addyosmani/agent-skills / api-and-interface-design](https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/api-and-interface-design/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L137)

### ReviewFeedbackVerification

`ReviewFeedbackVerification#7a92` · Evaluate incoming review suggestions against the local code before applying them. [receiving-code-review]

Read the full review and clarify ambiguous requests. Check proposed changes against current behavior, callers and project constraints. Apply supported fixes one at a time and test each, or explain a disagreement with concrete evidence.

**Completion**  Each material comment has a verified change, a clarification request or a documented technical reason for declining it.

**Common failure**  Applying individually plausible suggestions without checking callers can break behavior the reviewer never saw.

**Try this**  Take a suggestion to rename a helper for clarity and search for string-based callers. A reply that cites the callers it checked earned its agreement.

**Caller judgment**  Decide which preferences fit the project’s conventions. Record the evidence behind any decision to decline a substantive change.

**Rattle check · assisted**  Checks every material comment has a listed disposition, applied fixes were verified individually and declines cite evidence. A reviewer judges the dispositions and evidence.

- **Workflow** · `partial` · Dispositions, individual checks and evidence for declines are counted. The full discussion and caller impact are unobserved.
- **Completion** · `partial` · All material comments need dispositions and recorded applied fixes need verification. Inspect whether each promised fix was actually applied and each decline justified.
- **Failure** · `partial` · Applied fixes need individual checks. Tests may never exercise the affected callers.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L159) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L159) · `./sema --library agent-skills coverage ReviewFeedbackVerification`

[obra/superpowers / receiving-code-review](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/receiving-code-review/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L159)

### ReviewRequest

`ReviewRequest#6da1` · Give a reviewer the exact change and expectations needed for an independent assessment. [requesting-code-review]

Record the base and ending revisions. Supply the implementation summary, intended requirements and diff range. Ask for prioritized findings, investigate substantive defects and record the disposition of the feedback.

**Completion**  The reviewer can reproduce the diff and connect each material finding to a requirement or a concrete code location.

**Common failure**  Using the most recent commit alone can omit earlier changes that are essential to the review.

**Try this**  Have the reviewer regenerate the diff from the two recorded revisions. If a migration from three commits back is absent, the range began too late.

**Caller judgment**  You decide which findings to act on and record why the others were declined.

**Rattle check · mechanical**  Checks recorded revisions cover all change commits, the reviewed diff reproduces and every material finding has a reference and disposition. A reviewer judges whether the references substantiate each finding.

- **Workflow** · `partial` · Revision coverage, reproducibility, references and dispositions are checked. Inspect the summary, priority and investigation separately.
- **Completion** · `checked` · The reviewer must be able to reproduce the recorded comparison and every material finding needs a location or requirement.
- **Failure** · `checked` · A range limited to the last commit fails when it omits other declared change commits.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L160) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L160) · `./sema --library agent-skills coverage ReviewRequest`

[obra/superpowers / requesting-code-review](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/requesting-code-review/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L160)

### TwoAxisCodeReview

`TwoAxisCodeReview#765a` · Review the same diff independently against project conventions and the originating requirements. [code-review]

Pin the comparison revision. Identify the project's standards and the spec or issue. Give each reviewer one question and the same diff, then present standards findings and requirement gaps separately with supporting locations.

**Completion**  Each report identifies its comparison point and evidence, and a missing spec is explicitly recorded.

**Common failure**  A conventional implementation can satisfy every style rule while omitting the feature the issue actually requested.

**Try this**  Picture a diff that adds a tidy, well-tested settings page when the issue asked for CSV export. The standards report passes and only the requirements report catches the gap.

**Caller judgment**  When the two reports pull in different directions, weighing a standards finding against a requirement gap falls to you.

**Rattle check · mechanical**  Checks separate standards and requirements reports identify the same comparison, locate every finding and consistently record any missing specification. A reviewer judges accuracy, completeness and conflicts between findings.

- **Workflow** · `partial` · Both reports use one diff, separate the questions and locate findings. Check the actual briefs, standards and completeness.
- **Completion** · `partial` · Both reports name the revision and a missing specification must be recorded. A location alone may supply weak evidence.
- **Failure** · `partial` · A separate requirements report creates a place for a missed feature. No test establishes that a reviewer caught it.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L175) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L175) · `./sema --library agent-skills coverage TwoAxisCodeReview`

[mattpocock/skills / code-review](https://github.com/mattpocock/skills/blob/6f7f7831a625f040a8e06a0e7954826b87ce775a/skills/engineering/code-review/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L175)

### VerticalSliceTickets

`VerticalSliceTickets#7a5a` · Translate a specification into a set of independently demonstrable tickets with explicit prerequisites. [to-tickets]

Read the source issue and its comments. Cut narrow paths through the affected layers and identify which tickets genuinely block each other. For a broad mechanical migration, stage compatibility, batches and cleanup. Confirm the proposed graph and record the tickets in dependency order.

**Completion**  Each ticket names a verifiable result and every blocking link resolves to a real prerequisite.

**Common failure**  Dividing tickets by database, API and interface leaves completed tickets with no observable behavior.

**Try this**  Ask what you could demonstrate after closing only this ticket. A ticket that adds an orders table shows nothing, while one that saves and displays a single order does.

**Caller judgment**  It falls to you to call whether a change is a feature to slice or a migration to stage.

**Rattle check · assisted**  Checks that every ticket states a result to verify, blocking links point to existing tickets without cycles, the recorded order follows them and the user confirmed the graph. A reviewer judges whether each result is demonstrable alone.

- **Workflow** · `partial` · Verifiable results, real links, cycles, order and approval are checked. Review the issue, slicing and migration strategy separately.
- **Completion** · `partial` · Each ticket needs a result and every blocker an existing target. An existing ticket may still be a false prerequisite.
- **Failure** · `partial` · A ticket with no verifiable result fails. A database-only check may still supply a result without visible user behavior.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L178) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L178) · `./sema --library agent-skills coverage VerticalSliceTickets`

[mattpocock/skills / to-tickets](https://github.com/mattpocock/skills/blob/6f7f7831a625f040a8e06a0e7954826b87ce775a/skills/engineering/to-tickets/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L178)

## Knowledge management

[LarkWikiNavigation](#larkwikinavigation) · [ObsidianBaseView](#obsidianbaseview) · [ObsidianCanvasGraph](#obsidiancanvasgraph) · [ObsidianNote](#obsidiannote) · [ObsidianVaultOperations](#obsidianvaultoperations) · [WebArticleExtraction](#webarticleextraction)

### LarkWikiNavigation

`LarkWikiNavigation#6978` · Find the right knowledge-space node and its underlying document. [lark-wiki]

Choose the identity that owns or can read the space, resolve the wiki node and inspect its object type and token. Use the matching content operation for the underlying object. For a move, verify the node's final space and parent. The upstream skill also refers to [LarkIdentityAndOutput](#larkidentityandoutput), [LarkTypedSheetEdit](#larktypedsheetedit).

**Completion**  The returned node belongs to the intended space and opens the requested object.

**Common failure**  A successful listing under the application identity can omit an entire personal knowledge space.

**Try this**  A node titled Onboarding can exist in two spaces. Check which space the returned node reports before trusting the title, especially when the listing came through the application identity.

**Caller judgment**  Confirm the destination space and parent with the requester if more than one location fits the move.

**Rattle check · mechanical**  Checks one node was resolved under an identity that can read the space, its reported space is the intended one, the object opened, and a move landed under the intended parent. It cannot choose between several fitting destinations.

- **Workflow** · `partial` · Read access, a single node, object operation and conditional move parent are checked. Inspect how the token and destination were selected.
- **Completion** · `checked` · The resolved node must be unique, in the intended space and open the requested object.
- **Failure** · `partial` · Inability to read the intended space fails. No check enumerates every personal space omitted from a broader listing.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L107) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L107) · `./sema --library agent-skills coverage LarkWikiNavigation`

**Related skills**  [LarkBaseRecordWork](#larkbaserecordwork) · [LarkDocumentEditing](#larkdocumentediting) · [LarkDriveFileOperations](#larkdrivefileoperations)

[larksuite/cli / lark-wiki](https://github.com/larksuite/cli/blob/c5fbf1a52df77d5cb9cac2b1501770b2fb9af7d2/skills/lark-wiki/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L107)

### ObsidianBaseView

`ObsidianBaseView#a218` · Build a live view over matching notes in an Obsidian vault. [obsidian-bases]

Define a .base file with filters for the intended folder, tags or properties. Declare any formulas, then select the displayed properties and their order for each view. Validate the YAML and open the base with at least one known matching note.

**Completion**  The expected note is present, excluded notes stay out and each computed column has a value for valid input.

**Common failure**  Referencing an undeclared formula leaves a plausible-looking view with missing values.

**Try this**  Seed one note that should match and one near miss with the wrong tag. A full-looking table means little until the near miss is absent and formulas show values.

**Caller judgment**  Decide whether folder, tag or property best expresses membership in this view.

**Rattle check · mechanical**  Check membership for known matching and excluded notes and population of the expected computed cells on valid input. A filter-only view can have zero computed cells. Inspect formulas, expected columns and YAML separately.

- **Workflow** · `partial` · Check membership for the seeded notes and the expected valid cells. Inspect the YAML, view order, selected columns and formula definitions.
- **Completion** · `partial` · Require the expected membership and populated values in this sample. Verify the expected set externally, especially when it contains no computed cells.
- **Failure** · `partial` · An expected missing value fails. A formula omitted from the expected set can still escape detection.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L116) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L116) · `./sema --library agent-skills coverage ObsidianBaseView`

[obsidianmd/obsidian-skills / obsidian-bases](https://github.com/obsidianmd/obsidian-skills/blob/b110b2f8e9eb1f287892f937050dfd40af862cbb/plugins/obsidian/skills/obsidian-bases/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L116)

### ObsidianCanvasGraph

`ObsidianCanvasGraph#7f76` · Lay out a navigable concept map in JSON Canvas. [json-canvas]

Parse the existing canvas or start with node and edge lists. Assign unique IDs, positions and dimensions to nodes, then connect their IDs with directed edges. Parse the final file and check for duplicate IDs, overlapping nodes and missing endpoints.

**Completion**  Each edge connects two existing nodes and the diagram opens with its labels visible.

**Common failure**  Reusing a node ID can attach a line to the wrong idea even when the JSON parses.

**Try this**  Count distinct IDs against the node count before trusting the picture. A map with twelve boxes and eleven IDs parses fine while one edge quietly belongs elsewhere.

**Caller judgment**  What an arrow's direction means, such as cause or sequence, is yours to define.

**Rattle check · assisted**  Checks unique node IDs, resolved edge endpoints, nonoverlapping nodes and an opened diagram. A viewer must judge label visibility and the meaning of each arrow.

- **Workflow** · `partial` · Checks node uniqueness, endpoint existence, overlaps and opening. Review edge IDs, direction, sizes and labels separately.
- **Completion** · `partial` · Every edge needs both endpoints and the diagram must open. No input establishes readable labels.
- **Failure** · `checked` · Distinct node IDs must equal the node count, excluding a reused ID when each node has one identifier.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L117) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L117) · `./sema --library agent-skills coverage ObsidianCanvasGraph`

[obsidianmd/obsidian-skills / json-canvas](https://github.com/obsidianmd/obsidian-skills/blob/b110b2f8e9eb1f287892f937050dfd40af862cbb/plugins/obsidian/skills/json-canvas/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L117)

### ObsidianNote

`ObsidianNote#c2cc` · Create a vault note with working properties, links and embeds. [obsidian-markdown]

Add the properties that the vault uses, then structure the note with headings. Link internal notes by name or heading and use an embed when the referenced content should appear directly. Open the reading view and follow each new target.

**Completion**  The properties parse, internal targets resolve and embedded content appears in reading view.

**Common failure**  An unescaped alias separator inside a Markdown table splits a cell.

**Try this**  A link can look healthy in the editor while pointing at a heading renamed last week. In reading view, click through and confirm you land on the section.

**Caller judgment**  Whether referenced content deserves an embed or a link the reader may follow is an editorial call.

**Rattle check · mechanical**  Checks that properties parse, every internal link reaches an existing note or heading, every embed renders and no table cell is split by an alias. It cannot judge whether a reference deserved an embed or a link.

- **Workflow** · `partial` · Parsing, targets, embeds and alias separators are checked. Heading organization and the vault's property conventions need review.
- **Completion** · `checked` · Properties must parse, every internal target must resolve and every requested embed must render in the observed view.
- **Failure** · `checked` · Even one table cell split by an alias blocks acceptance.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L118) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L118) · `./sema --library agent-skills coverage ObsidianNote`

[obsidianmd/obsidian-skills / obsidian-markdown](https://github.com/obsidianmd/obsidian-skills/blob/b110b2f8e9eb1f287892f937050dfd40af862cbb/plugins/obsidian/skills/obsidian-markdown/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L118)

### ObsidianVaultOperations

`ObsidianVaultOperations#a7b8` · Read or edit a live Obsidian vault through its desktop CLI. [obsidian-cli]

Confirm that the desktop app and its CLI can communicate, then select the intended vault and note. Inspect the command output for errors. After an edit, read the addressed note again to confirm the content at its vault path.

**Completion**  The named vault returns the expected note and the resulting content can be read back.

**Common failure**  A zero exit status masks an error reported in the CLI's output.

**Try this**  Two vaults each hold a note called Inbox. A good result shows the edit at the intended vault path when read back, while the twin stays untouched.

**Caller judgment**  Naming the intended vault and note is yours to settle when titles collide.

**Rattle check · mechanical**  Require the requested note at the named vault path, no output errors and no changes elsewhere. A read leaves the note unchanged and has no edit match. After an edit require matching content on reread. Verify the intended target and test isolation separately.

- **Workflow** · `partial` · Require the note at the intended vault and path, error checks, isolation and matching readback after an edit. Check the command trace and connection independently.
- **Completion** · `checked` · The expected note must be retrieved at the named vault and path. A requested edit also needs matching readback.
- **Failure** · `checked` · An output error line prevents acceptance regardless of exit code.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L119) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L119) · `./sema --library agent-skills coverage ObsidianVaultOperations`

[obsidianmd/obsidian-skills / obsidian-cli](https://github.com/obsidianmd/obsidian-skills/blob/b110b2f8e9eb1f287892f937050dfd40af862cbb/plugins/obsidian/skills/obsidian-cli/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L119)

### WebArticleExtraction

`WebArticleExtraction#d674` · Extract a readable Markdown article from a web page. [defuddle]

Check that the Defuddle CLI is available. Parse the supplied URL with Markdown output and capture the title or source domain if the reader needs attribution. Inspect the beginning and end of the result for article content before saving it.

**Completion**  The result contains the requested article and keeps its headings without navigation or unrelated page furniture.

**Common failure**  A login page or empty extraction gets saved as though it were the requested article.

**Try this**  Compare the last paragraph of the output with the article's real ending. Clean headings above a truncated body or a sign-in notice still mean a failed capture.

**Caller judgment**  Consider whether the reader needs the title and source domain kept for attribution.

**Rattle check · assisted**  Checks a nonempty article with matching endpoints, retained source headings and no detected navigation or access notice replacing content. A reviewer checks the intervening text for omissions and unrelated material.

- **Workflow** · `partial` · Nonempty text, article endpoints, headings, navigation and access notices are checked. Command, formatting and attribution choices need review.
- **Completion** · `partial` · Matching endpoints and retained headings leave the intervening text and other page furniture open to inspection.
- **Failure** · `checked` · A completely empty extraction or an identified access notice in place of the article fails.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L180) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L180) · `./sema --library agent-skills coverage WebArticleExtraction`

[obsidianmd/obsidian-skills / defuddle](https://github.com/obsidianmd/obsidian-skills/blob/b110b2f8e9eb1f287892f937050dfd40af862cbb/plugins/obsidian/skills/defuddle/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L180)

## Learning

[CourseExerciseScaffold](#courseexercisescaffold) · [MissionBasedLessons](#missionbasedlessons)

### CourseExerciseScaffold

`CourseExerciseScaffold#d81c` · Turn a course plan into a consistent set of problem, solution and explanation folders for AI Hero exercises. [scaffold-exercises]

Extract the section order and exercise variants from the course plan. Create the numbered structure with a titled readme for each variant. Validate it with the AI Hero exercise linter and correct numbering, names or missing entry files.

**Completion**  The generated exercise tree matches the plan and passes the project's exercise-structure validation.

**Common failure**  Renumbering a section without updating its contained exercise identifiers can leave learners navigating the wrong sequence.

**Try this**  Walk the tree in numeric order and read only the readme titles aloud. A sound scaffold retells the course plan in sequence, with no variant skipped or doubled.

**Caller judgment**  An ambiguous plan entry needs your ruling on how it splits into variants.

**Rattle check · mechanical**  Checks every numbered entry and title against the planned variant at that position, with equal totals and a passing exercise linter. A reviewer resolves ambiguous plan entries.

- **Workflow** · `partial` · Planned positions and titles and the linter result constrain the output. Inspect how ambiguous sections were split and fixes made.
- **Completion** · `checked` · The created count must match and every numbered entry and title must agree at its planned position, with a passing linter.
- **Failure** · `checked` · An exercise left at a mismatched numbered position cannot count as a match to the plan.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L39) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L39) · `./sema --library agent-skills coverage CourseExerciseScaffold`

[mattpocock/skills / scaffold-exercises](https://github.com/mattpocock/skills/blob/6f7f7831a625f040a8e06a0e7954826b87ce775a/skills/misc/scaffold-exercises/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L39)

### MissionBasedLessons

`MissionBasedLessons#dfef` · Build a course of short lessons around what the learner wants to be able to do. [teach]

Establish the learner's practical goal and current understanding. Choose one reachable next capability and build a small interactive lesson around it. Ask the learner to retrieve or apply the idea and use their performance to select the next challenge.

**Completion**  The learner independently demonstrates the targeted capability and the next lesson follows from the observed gap.

**Common failure**  An explanation that feels familiar during reading can mask an inability to recall or apply it later.

**Try this**  Close the lesson and ask the learner to do the task cold a little later. Nodding along while reading and performing without the page are different evidence.

**Caller judgment**  The next capability is your pick, sized to be reachable from what the learner just showed.

**Rattle check · judgment**  Checks a goal and one target capability were recorded, the learner attempted the task unaided with the lesson closed, and the next challenge cites that outcome. A reviewer judges whether the attempt showed the capability.

- **Workflow** · `partial` · A goal, a single target, an independent attempt and an outcome citation are required. Check the starting assessment and lesson design.
- **Completion** · `partial` · An attempt need not demonstrate mastery and citing the result does not ensure the next task addresses the gap.
- **Failure** · `partial` · A closed-lesson attempt goes beyond passive reading. Success and later recall are unmeasured.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L110) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L110) · `./sema --library agent-skills coverage MissionBasedLessons`

[mattpocock/skills / teach](https://github.com/mattpocock/skills/blob/6f7f7831a625f040a8e06a0e7954826b87ce775a/skills/productivity/teach/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L110)

## Marketing

[ActivationJourney](#activationjourney) · [AdCreativeTestBrief](#adcreativetestbrief) · [AppStoreListingAudit](#appstorelistingaudit) · [BuyerSpecificSalesMaterials](#buyerspecificsalesmaterials) · [ConversionExperiment](#conversionexperiment) · [CopyEditingPasses](#copyeditingpasses) · [CustomerEvidenceSynthesis](#customerevidencesynthesis) · [EditorialTopicPortfolio](#editorialtopicportfolio) · [EventMeasurementPlan](#eventmeasurementplan) · [InProductUpgradePrompt](#inproductupgradeprompt) · [OfferDesignDiagnosis](#offerdesigndiagnosis) · [PageCopyDraft](#pagecopydraft) · [PricingDesign](#pricingdesign) · [ProductPositioningBrief](#productpositioningbrief) · [ResourceBoundMarketingPlan](#resourceboundmarketingplan) · [RevenueAttributionReadout](#revenueattributionreadout) · [SearchIndexAudit](#searchindexaudit) · [SubscriptionRetention](#subscriptionretention) · [WebsiteNavigationMap](#websitenavigationmap)

### ActivationJourney

`ActivationJourney#a952` · Design the first-use experience around an early action associated with later retention. [onboarding]

Choose an early observation window and a later retention window that fits the product cadence. Compare candidate activation actions across signup cohorts with complete follow-up. Design the first session so a new user can perform the chosen action and measure time to first value as well as later retention. The upstream skill also refers to [ConversionExperiment](#conversionexperiment).

**Completion**  The activation event precedes the retention measurement and all eligible signups with full follow-up appear in the denominator.

**Common failure**  Including a week-four return as both the activation signal and week-four outcome makes the relationship circular.

**Try this**  Exclude last week’s signups from the week-four retention denominator. They have yet to reach the point where you can observe the outcome.

**Caller judgment**  Pick a retention window that matches how often a healthy user would naturally return.

**Rattle check · mechanical**  Checks distinct signup counts and their intersection for complete follow-up, with activation ending before retention begins on a common clock. A reviewer selects windows that match product use.

- **Workflow** · `partial` · Cohort overlap and timing constrain the comparison. The first session and time to value need separate study.
- **Completion** · `checked` · Equal cohort, denominator and intersection sizes establish inclusion. The last activation must precede the first outcome.
- **Failure** · `checked` · Reusing the same return would put the two windows in contact or make them overlap.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L2) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L2) · `./sema --library agent-skills coverage ActivationJourney`

[coreyhaines31/marketingskills / onboarding](https://github.com/coreyhaines31/marketingskills/blob/8fd2fcade2fd6629026e9dfe6d133b55b36968b9/skills/onboarding/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L2)

### AdCreativeTestBrief

`AdCreativeTestBrief#a5cc` · Develop ad variations whose claims and differences can be tested. [ad-creative]

Identify the audience, offer, placement and available evidence. Build distinct angles from customer language or observed performance, label what changes in each variant, and check the format's constraints. Define the metric, comparison and expected direction before proposing which angle to run. The upstream skill also refers to [ConversionExperiment](#conversionexperiment), [CopyEditingPasses](#copyeditingpasses), [PageCopyDraft](#pagecopydraft), [CustomerEvidenceSynthesis](#customerevidencesynthesis).

**Completion**  Each candidate fits the placement and has a falsifiable hypothesis plus traceable support for its material claims.

**Common failure**  Running several rewrites of the same hook and calling them different angles teaches little about the audience.

**Try this**  Ask what result would make the team drop each angle. A hypothesis that survives every possible outcome was a preference dressed as a prediction.

**Caller judgment**  You pick the metric that defines winning, since clicks and purchases can crown different angles.

**Rattle check · assisted**  Checks that every angle states a result that would drop it, fits the placement limits and has sourced material claims, with the metric fixed first. A reviewer judges whether the angles truly differ and which metric defines winning.

- **Workflow** · `partial` · Placement, drop conditions, sourcing and metric timing are covered. Review audience, distinct angles and comparison design.
- **Completion** · `partial` · Each angle needs a stopping condition and acceptable format and each claim a source. Test whether a real outcome could refute the claim.
- **Failure** · `unchecked` · No input compares the meaning of hooks across variants.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L3) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L3) · `./sema --library agent-skills coverage AdCreativeTestBrief`

[coreyhaines31/marketingskills / ad-creative](https://github.com/coreyhaines31/marketingskills/blob/8fd2fcade2fd6629026e9dfe6d133b55b36968b9/skills/ad-creative/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L3)

### AppStoreListingAudit

`AppStoreListingAudit#dc4c` · Find where a mobile store listing loses relevant searches or fails to convert interest into installs. [aso]

Identify the store, audience and listing funnel. Compare the current metadata, search terms, screenshots and reviews with competing listings in the same category. Propose platform-appropriate changes and measure discovery separately from installation conversion. The upstream skill also refers to [EventMeasurementPlan](#eventmeasurementplan), [CustomerEvidenceSynthesis](#customerevidencesynthesis).

**Completion**  The audit names which store field or asset to change, the hypothesis behind it and the metric that will test it.

**Common failure**  Treating Apple and Google listing fields as interchangeable can waste keyword space and obscure the reason performance changed.

**Try this**  For each proposed change, name the funnel step it should affect and the metric that would reveal the effect.

**Caller judgment**  Which competing listings form the fair comparison set for this audience remains your call.

**Rattle check · assisted**  Checks each change names a store field or asset, hypothesis and metric for a funnel step, with competitor comparisons and separate discovery and conversion measures. A reviewer judges the comparison set.

- **Workflow** · `partial` · Proposed edits, competitor comparisons and separate metrics are recorded. Product fit, category and asset review need judgment.
- **Completion** · `checked` · Every proposed change names the store and target, hypothesis, funnel step and metric. Testing power remains external.
- **Failure** · `partial` · Naming a store is required. No input checks whether a field behaves differently there.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L10) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L10) · `./sema --library agent-skills coverage AppStoreListingAudit`

[coreyhaines31/marketingskills / aso](https://github.com/coreyhaines31/marketingskills/blob/8fd2fcade2fd6629026e9dfe6d133b55b36968b9/skills/aso/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L10)

### BuyerSpecificSalesMaterials

`BuyerSpecificSalesMaterials#09dd` · Turn buyer questions and evidence from real deals into material a sales team can defend. [sales-enablement]

Identify the buyer, deal stage and decision the material should support. Compare wins and losses in a relevant segment and check claims against attributable evidence. Draft the proposal or battle card with fit criteria, proof and next steps, including cases where another option fits better. The upstream skill also refers to [CustomerEvidenceSynthesis](#customerevidencesynthesis), [PricingDesign](#pricingdesign), [ProductPositioningBrief](#productpositioningbrief).

**Completion**  A seller can support each material claim and a buyer can locate the proposed deliverables, responsibilities and decision path.

**Common failure**  A one-word CRM loss reason can become a sweeping competitive assertion when its small sample and context disappear.

**Try this**  Look for the paragraph saying when another option fits better. A battle card without one reads as confident and collapses the moment a buyer raises that exact case.

**Caller judgment**  You pick which segment's wins and losses are relevant enough to compare for this buyer.

**Rattle check · assisted**  Checks that every material claim cites attributable evidence, the material says when another option fits better and lists deliverables, responsibilities and decision path. A reviewer judges whether the evidence is strong enough and the compared segment is relevant.

- **Workflow** · `partial` · Claims need attribution, alternatives and a decision path. The choice of buyer segment and fit criteria stays open.
- **Completion** · `partial` · Attribution and listed sections are observable. Read the sources for support and test whether a buyer can find the terms.
- **Failure** · `partial` · A quoted loss code can meet the attribution test without supporting the generalization.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L29) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L29) · `./sema --library agent-skills coverage BuyerSpecificSalesMaterials`

**Related skills**  [DatedCompetitorProfiles](#datedcompetitorprofiles)

[coreyhaines31/marketingskills / sales-enablement](https://github.com/coreyhaines31/marketingskills/blob/8fd2fcade2fd6629026e9dfe6d133b55b36968b9/skills/sales-enablement/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L29)

### ConversionExperiment

`ConversionExperiment#0669` · Predefine a conversion experiment with a decision it can resolve. [ab-testing]

Use a specific observation to predict how one change affects a named audience. Define the primary and guardrail metrics, baseline rate, smallest worthwhile effect and required sample before launch. Verify assignment and tracking, run to the planned stopping rule, and report the estimate with uncertainty.

**Completion**  The result states the effect on the prespecified metric and whether the planned sample supports a decision.

**Common failure**  Stopping the experiment on the first promising daily result makes the reported win unreliable.

**Try this**  Before reading any outcome, compare the visitor counts in each arm against the planned split. A lopsided assignment makes even a significant lift untrustworthy.

**Caller judgment**  The smallest effect worth acting on is a business judgment that no formula derives from the data.

**Rattle check · assisted**  Checks a prespecified comparison, allocation review, adherence to the stopping rule and reporting of uncertainty and sample adequacy. A reviewer judges whether imbalance or insufficient evidence prevents a decision.

- **Workflow** · `partial` · Planning, allocation review, stopping and uncertainty are represented. Guardrails, tracking quality and the business threshold need review.
- **Completion** · `partial` · Reporting an estimate and assessing the sample do not bind that estimate to the original primary metric or state a decision.
- **Failure** · `partial` · A stop contrary to plan fails. A poor plan might itself authorize stopping on the first apparent win.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L35) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L35) · `./sema --library agent-skills coverage ConversionExperiment`

**Related skills**  [EventMeasurementPlan](#eventmeasurementplan) · [PageCopyDraft](#pagecopydraft)

[coreyhaines31/marketingskills / ab-testing](https://github.com/coreyhaines31/marketingskills/blob/8fd2fcade2fd6629026e9dfe6d133b55b36968b9/skills/ab-testing/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L35)

### CopyEditingPasses

`CopyEditingPasses#59fd` · Improve existing marketing copy while preserving the author's voice and scope. [copy-editing]

Mark unclear passages first, then review tone, customer benefit, evidence, specificity and hesitation near the call to action. Change only the passage or scope requested. Read the revision aloud and compare it with the source to check what meaning or character was lost.

**Completion**  The edit resolves the named issue and retains the original promise, voice and any qualifications the evidence requires.

**Common failure**  A full rewrite in response to a one-line edit can erase authentic customer language elsewhere on the page.

**Try this**  Lay the source and revision side by side and hunt for vanished qualifiers. An edit that shortened 'most customers' to 'customers' reads smoother and promises more than the evidence allows.

**Caller judgment**  How far the requested scope extends when fixing one line exposes its neighbor is yours to rule on.

**Rattle check · judgment**  Checks the requested scope was edited, the revision was compared with the source and required qualifications remain. A reviewer identifies those qualifications and judges whether the revision resolves the issue while preserving voice.

- **Workflow** · `partial` · The revision must touch requested text, stay in scope and retain required qualifications. The sequence of editing passes and read-aloud test remain open.
- **Completion** · `partial` · Comparison and qualifier retention leave the original promise, voice and resolution to an editor.
- **Failure** · `checked` · Rewriting an unrequested passage violates the scope bound even if its tone survives.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L38) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L38) · `./sema --library agent-skills coverage CopyEditingPasses`

**Related skills**  [PageCopyDraft](#pagecopydraft)

[coreyhaines31/marketingskills / copy-editing](https://github.com/coreyhaines31/marketingskills/blob/8fd2fcade2fd6629026e9dfe6d133b55b36968b9/skills/copy-editing/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L38)

### CustomerEvidenceSynthesis

`CustomerEvidenceSynthesis#b0c6` · Turn interviews, reviews and support records into traceable customer insights. [customer-research]

Choose the decision the research should inform and collect relevant material by source and customer segment. Extract the triggering event, desired outcome, alternatives and exact language from each account. Cluster recurring themes, retain contradictory examples, and identify a follow-up question where evidence is thin. The upstream skill also refers to [SubscriptionRetention](#subscriptionretention), [EditorialTopicPortfolio](#editorialtopicportfolio), [PageCopyDraft](#pagecopydraft).

**Completion**  Each important theme points back to its supporting accounts and states which customers the evidence covers.

**Common failure**  Several quotes from one customer can create a false impression that a theme is common across the market.

**Try this**  Trace a theme back to distinct customers. Look for accounts that contradict it and preserve the conditions under which they differ.

**Caller judgment**  You name the decision the research serves, which determines what counts as relevant material.

**Rattle check · assisted**  Checks source links and stated customer coverage for each theme and retention of identified contradictory accounts. A reviewer judges relevance, whether customers are distinct and whether the evidence supports the themes.

- **Workflow** · `partial` · All themes need account and segment records and known contradictions must survive. Inspect the clustering and any gaps in research.
- **Completion** · `partial` · Account links and customer coverage are required for every theme. Read the links to check actual support.
- **Failure** · `partial` · The records may expose a single source. No test counts distinct customers or measures how common a theme is.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L40) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L40) · `./sema --library agent-skills coverage CustomerEvidenceSynthesis`

[coreyhaines31/marketingskills / customer-research](https://github.com/coreyhaines31/marketingskills/blob/8fd2fcade2fd6629026e9dfe6d133b55b36968b9/skills/customer-research/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L40)

### EditorialTopicPortfolio

`EditorialTopicPortfolio#6318` · Choose a sequence of topics that meets customer needs and supports the business. [content-strategy]

Collect recurring questions from customer conversations, support, search and sales. Group the questions into topics and align each with a buyer stage. Prioritize by customer impact, fit with the product, discoverability and effort, then assign a format and distribution route to the strongest ideas.

**Completion**  Each scheduled item has an identifiable audience question, a reason for its position in the calendar and a distribution plan.

**Common failure**  A calendar ranked solely by keyword volume can send readers to topics unrelated to the product.

**Try this**  Swap two scheduled items and ask whether anything is lost. If the calendar survives any shuffle, its ordering carries no reasoning about buyer stage or dependency.

**Caller judgment**  The caller sets how customer impact trades against effort when a high-value topic is expensive to produce.

**Rattle check · assisted**  Checks that every scheduled item records an audience question, a reason for its calendar position and a distribution route. A reviewer judges whether those reasons are sound and how impact was weighed against effort.

- **Workflow** · `partial` · Audience, justification and route are checked for scheduled items. Source diversity, buyer stage and prioritization need review.
- **Completion** · `partial` · Each item requires a question, reason and route. A route alone may leave the distribution plan incomplete.
- **Failure** · `partial` · A reason must be present. Keyword volume alone can fill that field without demonstrating relevance.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L53) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L53) · `./sema --library agent-skills coverage EditorialTopicPortfolio`

**Related skills**  [PageCopyDraft](#pagecopydraft) · [SearchIndexAudit](#searchindexaudit) · [WebsiteNavigationMap](#websitenavigationmap)

[coreyhaines31/marketingskills / content-strategy](https://github.com/coreyhaines31/marketingskills/blob/8fd2fcade2fd6629026e9dfe6d133b55b36968b9/skills/content-strategy/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L53)

### EventMeasurementPlan

`EventMeasurementPlan#0cba` · Define and validate events that support a real product or marketing decision. [analytics]

Write down the decision and the observable user actions it depends on. Specify an event name, trigger, required properties and denominator for each metric. Exercise the user path in a debugging view, check for missing or duplicate events, and compute rates over matching completed windows.

**Completion**  One controlled action produces the expected event exactly once and the reported rate can be reproduced from its stated numerator and denominator.

**Common failure**  Combining full-month spend with partial-month conversions can make acquisition costs appear to surge.

**Try this**  Simulate a purchase in a test environment and reload the confirmation page. Check for a second purchase event with the same transaction ID.

**Caller judgment**  The denominator is yours to choose, whether per visitor, per session or per eligible account.

**Rattle check · mechanical**  Checks one expected event per controlled action and compares the reported rate with an independent calculation using the stated counts, scale and rounding over matching completed windows. A reviewer judges denominator choice.

- **Workflow** · `partial` · One event per action, compatible windows and two rates are checked. Inspect event properties, triggers and the decision they serve.
- **Completion** · `partial` · The reported rate must agree with a supplied recomputation and the denominator must be positive. The rule lacks the numerator to repeat the division.
- **Failure** · `checked` · Periods of different lengths or an unfinished period violate the completed-window requirement.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L54) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L54) · `./sema --library agent-skills coverage EventMeasurementPlan`

**Related skills**  [ConversionExperiment](#conversionexperiment) · [SearchIndexAudit](#searchindexaudit)

[coreyhaines31/marketingskills / analytics](https://github.com/coreyhaines31/marketingskills/blob/8fd2fcade2fd6629026e9dfe6d133b55b36968b9/skills/analytics/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L54)

### InProductUpgradePrompt

`InProductUpgradePrompt#7a11` · Present a paid upgrade at the point where a user encounters a meaningful product limit. [paywalls]

Identify the triggering action and value the user has already experienced. Explain the limit, relevant paid benefit and price, with a clear path to continue or decline. Track prompt exposure through payment and confirm the purchased capability unlocks correctly. The upstream skill also refers to [ConversionExperiment](#conversionexperiment), [SubscriptionRetention](#subscriptionretention), [ActivationJourney](#activationjourney).

**Completion**  The user understands the trigger and available choices, and a completed purchase returns them to the capability they wanted.

**Common failure**  Repeatedly interrupting users before they experience value can lift clicks while reducing trust and retention.

**Try this**  In a test checkout, trigger the limit during an export. Complete the upgrade and confirm the same export can finish. Repeat and decline to check that work can resume.

**Caller judgment**  Someone has to judge which limit signals earned value and merits an interruption.

**Rattle check · assisted**  Checks that price and decline path are shown, exposure is tracked through payment, test purchases let the blocked action finish and test declines let work resume. A reviewer judges whether users understand the prompt and the interruption is earned.

- **Workflow** · `partial` · Price, tracking and both test paths are covered. Check the original trigger, paid benefit and prior experience separately.
- **Completion** · `partial` · Tested buyers finish and tested decliners resume. Visible choices alone do not demonstrate comprehension.
- **Failure** · `unchecked` · No input measures interruptions before value, loss of trust or later retention.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L84) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L84) · `./sema --library agent-skills coverage InProductUpgradePrompt`

[coreyhaines31/marketingskills / paywalls](https://github.com/coreyhaines31/marketingskills/blob/8fd2fcade2fd6629026e9dfe6d133b55b36968b9/skills/paywalls/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L84)

### OfferDesignDiagnosis

`OfferDesignDiagnosis#9048` · Identify which part of a commercial offer prevents customers from seeing or realizing its value. [offers]

Write the current promise, price, deliverables and conditions in plain language. Examine the desired outcome, confidence in delivery, time to value and effort required. Revise the weakest element and test the change with a genuine offer and accurate terms. The upstream skill also refers to [ConversionExperiment](#conversionexperiment), [InProductUpgradePrompt](#inproductupgradeprompt), [PricingDesign](#pricingdesign), [BuyerSpecificSalesMaterials](#buyerspecificsalesmaterials).

**Completion**  The proposed change addresses an identified obstacle and its effect can be distinguished from the original offer.

**Common failure**  An invented deadline or guarantee can create pressure without changing the actual value or risk of the purchase.

**Try this**  Strip the urgency language and read the terms again. If price, deliverables and risk are unchanged from the original, the revision added pressure and left the obstacle standing.

**Caller judgment**  You must name the weakest element when buyers doubt both the outcome and the effort.

**Rattle check · assisted**  Checks that an obstacle is named, price, deliverables or risk actually changed, no deadline or guarantee was invented and both offers have recorded results. A reviewer judges whether the change answers that obstacle.

- **Workflow** · `partial` · Obstacle, changed terms, invented commitments and paired results are checked. Inspect how the weakest element was chosen and tested.
- **Completion** · `partial` · A term changed and both offers have results. That does not identify a causal effect or show the obstacle was addressed.
- **Failure** · `checked` · A reported invented deadline or guarantee blocks acceptance even alongside real changes.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L120) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L120) · `./sema --library agent-skills coverage OfferDesignDiagnosis`

[coreyhaines31/marketingskills / offers](https://github.com/coreyhaines31/marketingskills/blob/8fd2fcade2fd6629026e9dfe6d133b55b36968b9/skills/offers/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L120)

### PageCopyDraft

`PageCopyDraft#96b4` · Write page copy for a specific reader, action and supportable promise. [copywriting]

Identify the reader, action and evidence for the offer. Determine whether the input calls for a draft, a revision using existing customer language or one localized edit. Write one main claim per section, pair it with available proof and flag what would be needed to support a stronger claim.

**Completion**  The reader can identify the offer and next action, and each material claim has identifiable support.

**Common failure**  A vivid but unverified performance number can make otherwise precise copy misleading.

**Try this**  Pick the strongest claim on the page and trace it to its supporting evidence. If the evidence covers only a narrower result, revise the claim to match.

**Caller judgment**  Publishing the modest supported claim now or waiting for evidence behind the stronger one is your call.

**Rattle check · assisted**  Checks one main claim per section, evidence links, verified figures, a stated next action and a reader response. Reviewers judge comprehension and whether each claim follows from its source.

- **Workflow** · `partial` · Claim counts, evidence links, verified figures, next action and reader response are checked. Inspect the requested editing scope and missing proof for stronger wording.
- **Completion** · `partial` · The reader reports the offer and action and claims have evidence links. Read those sources to validate support.
- **Failure** · `checked` · An identified unverified number blocks acceptance regardless of other citations.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L121) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L121) · `./sema --library agent-skills coverage PageCopyDraft`

**Related skills**  [ConversionExperiment](#conversionexperiment) · [CopyEditingPasses](#copyeditingpasses)

[coreyhaines31/marketingskills / copywriting](https://github.com/coreyhaines31/marketingskills/blob/8fd2fcade2fd6629026e9dfe6d133b55b36968b9/skills/copywriting/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L121)

### PricingDesign

`PricingDesign#8c5b` · Design a pricing proposal around how customers receive value. [pricing]

Separate which capabilities a tier includes, which unit determines the bill and the amount charged. Compare customer outcomes and alternatives across segments, then test willingness to pay or feature tradeoffs with representative buyers. Record the proposed tiers and the observation that would prompt a change.

**Completion**  A buyer can calculate how the bill changes with use, and the team can explain why the chosen unit tracks value.

**Common failure**  Copying a competitor's monthly price leaves the team unable to explain its own package boundaries or expansion model.

**Try this**  Find a customer whose bill would rise while their outcome stays flat, such as adding read-only seats. That case shows whether the unit tracks value.

**Caller judgment**  You set the observation that would prompt a change before attachment to the first tiers sets in.

**Rattle check · assisted**  Checks that every tier states capabilities, billing unit and amount, buyers were tested, at least one worked out their bill change and a change trigger is recorded. A reviewer judges whether the unit tracks value.

- **Workflow** · `partial` · Tier contents, a buyer exercise and a change trigger are required. The rule leaves segment selection, alternatives and willingness to pay open.
- **Completion** · `partial` · At least one tested buyer computed a change. Check the calculation and ask the team why the unit tracks value.
- **Failure** · `partial` · Complete tiers require more than an amount. The team may still have copied the price without being able to explain expansion.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L127) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L127) · `./sema --library agent-skills coverage PricingDesign`

[coreyhaines31/marketingskills / pricing](https://github.com/coreyhaines31/marketingskills/blob/8fd2fcade2fd6629026e9dfe6d133b55b36968b9/skills/pricing/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L127)

### ProductPositioningBrief

`ProductPositioningBrief#0b22` · Maintain a shared account of the product, audience, alternatives and proof. [product-marketing]

Check for an existing positioning document and compare it with the product and current customer-facing material. Draft audience, problems, alternatives, differentiators, objections, customer language and proof, marking gaps for the owner to resolve. Confirm substantive changes and record them in the document's history.

**Completion**  The agreed brief gives a writer the intended audience, concrete reason to choose the product and evidence they can use.

**Common failure**  Presenting an inference from repository copy as a verified customer quote corrupts later campaigns.

**Try this**  Replace the product name with a rival's and reread the differentiators. If the brief still sounds true, it describes the category and gives a writer nothing to choose.

**Caller judgment**  The owner resolves each marked gap by deciding whether to find proof or drop the claim.

**Rattle check · judgment**  Checks coverage, source attribution for quotes and owner decisions for each marked section gap. Reviewers judge whether the brief gives a writer a credible reason to choose the product.

- **Workflow** · `partial` · Checks section coverage, quote attribution and owner decisions. The comparison with current materials and history need separate review.
- **Completion** · `partial` · A confirmed brief may have resolved gaps by dropping claims. Read it for a specific advantage and usable evidence.
- **Failure** · `partial` · A missing source fails. A citation to repository copy may still masquerade as customer testimony.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L135) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L135) · `./sema --library agent-skills coverage ProductPositioningBrief`

[coreyhaines31/marketingskills / product-marketing](https://github.com/coreyhaines31/marketingskills/blob/8fd2fcade2fd6629026e9dfe6d133b55b36968b9/skills/product-marketing/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L135)

### ResourceBoundMarketingPlan

`ResourceBoundMarketingPlan#9166` · Translate a growth objective into a plan the organization has the budget and people to execute. [marketing-plan]

Gather positioning, customer evidence, current funnel performance and resource constraints. Work through acquisition, activation, retention, referral and revenue with the decision maker. Connect selected initiatives to ownership, budget and expected results, then verify the assembled plan against those inputs. The upstream skill also refers to [CustomerEvidenceSynthesis](#customerevidencesynthesis), [ActivationJourney](#activationjourney), [PricingDesign](#pricingdesign), [ProductPositioningBrief](#productpositioningbrief).

**Completion**  A team can identify what it will do first, who will do it and how progress will be measured within its actual resources.

**Common failure**  A long list of channel ideas can appear complete while assuming people or funding the organization does not have.

**Try this**  Add up the hours each initiative assigns to named people. A plan that asks one marketer for sixty hours a week only looks complete.

**Caller judgment**  The decision maker chooses which funnel stage receives the scarce first effort.

**Rattle check · assisted**  Checks that every initiative has an owner, budget and measure, one is named first, no owner exceeds their available hours and total budget fits. Whether these are the right initiatives is for the decision maker.

- **Workflow** · `partial` · Initiative records, a first choice, reported overloads and budget are checked. Review the funnel analysis and the basis of the estimates.
- **Completion** · `partial` · First action, owners and measures are present and reported totals fit. Check that they reflect real capacity and team understanding.
- **Failure** · `partial` · Missing ownership, reported overloads or total overspend fail. No individual assignments are summed independently.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L157) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L157) · `./sema --library agent-skills coverage ResourceBoundMarketingPlan`

[coreyhaines31/marketingskills / marketing-plan](https://github.com/coreyhaines31/marketingskills/blob/8fd2fcade2fd6629026e9dfe6d133b55b36968b9/skills/marketing-plan/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L157)

### RevenueAttributionReadout

`RevenueAttributionReadout#93bd` · Reconcile competing claims about which channels contributed to a sale. [attribution]

Start with a specific budget decision and a verified conversion total from the backend or CRM. Compare each platform's window, credit model and claimed conversions. Investigate discrepancies using customer-reported discovery or a suitable holdout, then state what the combined evidence supports. The upstream skill also refers to [EventMeasurementPlan](#eventmeasurementplan).

**Completion**  The readout reconciles channel claims to the verified total and gives a confidence level and remaining gap for the budget decision.

**Common failure**  Adding all platforms' reported sales double-counts purchases for which several channels took credit.

**Try this**  Two platforms claim 160 conversions for 100 confirmed orders. Check attribution windows and overlapping order IDs before deciding how much credit they share.

**Caller judgment**  Set the maximum unexplained gap that the budget decision can tolerate.

**Rattle check · assisted**  Checks platform comparisons, an overlap review, distinct credited verified conversions bounded by the backend total and disclosure of confidence and remaining gap. A reviewer judges reconciliation and whether the gap permits the budget decision.

- **Workflow** · `partial` · The comparison, overlap review, distinct credits and stated gap are checked. Follow the actual order IDs and investigate discrepancies separately.
- **Completion** · `partial` · Credits cannot exceed the verified total and confidence and a gap must be stated. No arithmetic reconciles the claimed gap to channel data.
- **Failure** · `partial` · Excess distinct credits fail. Duplicate channel claims below the total require an independent review of the order identities.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L158) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L158) · `./sema --library agent-skills coverage RevenueAttributionReadout`

[coreyhaines31/marketingskills / attribution](https://github.com/coreyhaines31/marketingskills/blob/8fd2fcade2fd6629026e9dfe6d133b55b36968b9/skills/attribution/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L158)

### SearchIndexAudit

`SearchIndexAudit#f9e6` · Prioritize search visibility problems from discovery through on-page content. [seo-audit]

Define the affected URLs, dates and traffic symptoms. Check crawling, indexing directives, canonicals and redirects before evaluating speed, titles and content. Inspect the rendered page or a suitable structured-data tool for script-injected markup. Rank findings by impact and give an affected URL and validation step for each.

**Completion**  The report distinguishes observed indexing blockers from lower-priority improvements and shows evidence at the affected URL.

**Common failure**  A text-only fetch can discard JSON-LD scripts and make valid structured data appear missing.

**Try this**  Test the report against a page with flawless titles and a stray noindex directive. A sound audit puts that directive first and treats the titles as an afterthought.

**Caller judgment**  You choose which URLs and dates define the symptom, and that boundary decides what counts as impact.

**Rattle check · assisted**  Checks URL inspection, a rendered page or structured data check, evidence and validation steps for each finding and blocker priority. A reviewer judges whether the URLs and ranking reflect the symptom.

- **Workflow** · `partial` · URL evidence, validation steps, a rendering check and blocker precedence are required. Dates, symptom mapping and the actual crawl review remain open.
- **Completion** · `partial` · Findings have URL evidence and improvements cannot outrank blockers. Inspect classifications, ties and the evidence itself.
- **Failure** · `partial` · A text-only review is insufficient overall. No input ties the rendered check to each page with injected data.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L163) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L163) · `./sema --library agent-skills coverage SearchIndexAudit`

**Related skills**  [EventMeasurementPlan](#eventmeasurementplan) · [WebsiteNavigationMap](#websitenavigationmap)

[coreyhaines31/marketingskills / seo-audit](https://github.com/coreyhaines31/marketingskills/blob/8fd2fcade2fd6629026e9dfe6d133b55b36968b9/skills/seo-audit/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L163)

### SubscriptionRetention

`SubscriptionRetention#6e75` · Choose a retention intervention that matches the cause of subscription loss. [churn-prevention]

Separate customer-initiated cancellations from payment failures. For a cancellation, use its stated reason to offer relevant options and keep a clear confirmation path. For a payment failure, use recovery notices and retries. Measure voluntary and involuntary outcomes separately by cohort. The upstream skill also refers to [ConversionExperiment](#conversionexperiment), [EventMeasurementPlan](#eventmeasurementplan), [ActivationJourney](#activationjourney), [PricingDesign](#pricingdesign).

**Completion**  A customer can finish cancellation and see the effective date, while recovery reporting distinguishes retained subscriptions from recovered payments.

**Common failure**  Classifying successful payment retries as saves from a cancellation offer makes the offer appear more effective than it was.

**Try this**  Decline each offer in a test account and confirm the cancellation date. Count abandoned attempts separately from customers who explicitly accepted an offer.

**Caller judgment**  Matching each offer to a stated reason, and knowing when to show none, stays with the caller.

**Rattle check · mechanical**  Checks cancellation completion and date display after declining any offers, separate cohort reporting and exclusion of payment recoveries and abandonments from accepted offers. A reviewer determines whether offers fit stated reasons.

- **Workflow** · `partial` · Declined offers, dated completions and reporting categories are checked. Reason matching, notices and retry behavior need review.
- **Completion** · `checked` · Every tested decline must allow dated cancellation and cohort reports must separate recovery and abandonment from offer acceptance.
- **Failure** · `checked` · Counting even one payment recovery as an offer save prevents a pass.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L173) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L173) · `./sema --library agent-skills coverage SubscriptionRetention`

[coreyhaines31/marketingskills / churn-prevention](https://github.com/coreyhaines31/marketingskills/blob/8fd2fcade2fd6629026e9dfe6d133b55b36968b9/skills/churn-prevention/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L173)

### WebsiteNavigationMap

`WebsiteNavigationMap#a8a3` · Map a site's pages, navigation and internal links to audience tasks. [site-architecture]

Inventory existing and planned pages, group them by purpose and draw the hierarchy. Assign a readable URL and navigation location to each page, identify contextual links back to relevant hubs and reconcile breadcrumbs with the route structure. For a restructure, map old routes to the proposed destinations.

**Completion**  Every important page is reachable from the proposed navigation or an explicit internal link and has a unique intended route.

**Common failure**  A tidy hierarchy diagram can still leave a valuable detail page with no incoming links.

**Try this**  Follow two old routes that now share a destination. Can each audience still find the information or action it came for?

**Caller judgment**  You judge which pages are important enough to earn a navigation slot over a contextual link.

**Rattle check · mechanical**  Checks each important page is reachable, every page has a unique intended route and old routes map to existing destinations. A reviewer judges page importance and whether destinations preserve user intent.

- **Workflow** · `partial` · Reachability, unique routes and old destinations are checked. Hierarchy, breadcrumb agreement and the usefulness of each route need review.
- **Completion** · `checked` · Every declared important page must be reachable and every listed page must have a unique intended route.
- **Failure** · `partial` · An unreachable important detail page fails. A valuable page omitted from that set has no reachability obligation.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L181) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L181) · `./sema --library agent-skills coverage WebsiteNavigationMap`

**Related skills**  [EditorialTopicPortfolio](#editorialtopicportfolio) · [SearchIndexAudit](#searchindexaudit)

[coreyhaines31/marketingskills / site-architecture](https://github.com/coreyhaines31/marketingskills/blob/8fd2fcade2fd6629026e9dfe6d133b55b36968b9/skills/site-architecture/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L181)

## Media

[HyperFramesComposition](#hyperframescomposition) · [HyperFramesLiveDeck](#hyperframeslivedeck) · [HyperFramesMediaAssets](#hyperframesmediaassets) · [HyperFramesMigration](#hyperframesmigration) · [HyperFramesRegistryBlock](#hyperframesregistryblock) · [HyperFramesRenderCheck](#hyperframesrendercheck) · [RemotionEditableLayers](#remotioneditablelayers) · [RemotionExport](#remotionexport) · [RemotionFrameDrivenMarkup](#remotionframedrivenmarkup) · [RemotionMapShot](#remotionmapshot) · [RemotionProduction](#remotionproduction) · [RemotionScaffold](#remotionscaffold) · [RemotionTimedCaptions](#remotiontimedcaptions)

### HyperFramesComposition

`HyperFramesComposition#cd2a` · Build a video from editable HTML scenes on a shared clock. [hyperframes]

Lay out one file per scene, place the media in local assets, and give each clip a start time and duration. Register a paused timeline for each composition so seeking to a time reproduces the image. Inspect snapshots across the film and review the preview before the final export.

**Completion**  A direct seek to the middle of each scene shows its intended state, and the declared duration covers the final action.

**Common failure**  A wall-clock timer makes the scene look right in real time but wrong when the renderer samples frames independently.

**Try this**  Seek directly to the midpoint of a scene, then play to the same timestamp from the start. Compare the counter and other animated elements in both frames.

**Caller judgment**  Scene boundaries are yours to draw, and each file becomes a unit someone edits later.

**Rattle check · assisted**  Checks sampled scene midpoints agree between direct seek and playback and the duration covers the final action's exclusive end frame. A reviewer determines whether those frames show the intended images.

- **Workflow** · `partial` · Midpoint comparisons and end frames constrain replay. They leave asset layout, timeline setup and preview review open.
- **Completion** · `partial` · Duration must reach the exclusive end. Two identical midpoint images can both be wrong.
- **Failure** · `partial` · Different midpoint images fail. A wall-clock effect confined to the opening can escape the sample.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L77) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L77) · `./sema --library agent-skills coverage HyperFramesComposition`

**Related skills**  [HyperFramesMediaAssets](#hyperframesmediaassets) · [HyperFramesRegistryBlock](#hyperframesregistryblock) · [HyperFramesRenderCheck](#hyperframesrendercheck)

[heygen-com/hyperframes / hyperframes](https://github.com/heygen-com/hyperframes/blob/7359dc95e4dd495b06a601e7d98db21078b8e811/skills/hyperframes/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L77)

### HyperFramesLiveDeck

`HyperFramesLiveDeck#5ef6` · Author a live deck with seekable reveals and presenter-controlled branches. [slideshow]

Assign each slide its own scene ID and interval. Declare the main route, absolute fragment times, branch sequences and speaker notes in the deck's static slideshow metadata. Run the slideshow check and exercise the main route and any branches in presenter mode. The upstream skill also refers to [HyperFramesComposition](#hyperframescomposition).

**Completion**  Every reveal lands in its owning slide, every branch has a return path, and the audience view hides presenter notes.

**Common failure**  Relative fragment offsets on a later slide can seek the audience back to an earlier scene.

**Try this**  Jump to a reveal on a later slide. If the audience sees an earlier slide, check that the fragment time includes the owning slide’s start time.

**Caller judgment**  You decide which digressions deserve a branch and where each one rejoins the main route.

**Rattle check · mechanical**  Checks presenter playback coverage, reveal timing, tested branch returns and absence of visible notes in the audience view. A reviewer decides where each branch should rejoin.

- **Workflow** · `partial` · Slide exercise, ownership of reveals, branch returns and note visibility are checked. Static metadata and the slideshow validation run need review.
- **Completion** · `checked` · Every fragment must lie inside its own slide, each branch must have a tested return and no note may be visible to the audience.
- **Failure** · `checked` · A reveal pointing into an earlier slide cannot qualify as inside its own interval.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L78) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L78) · `./sema --library agent-skills coverage HyperFramesLiveDeck`

[heygen-com/hyperframes / slideshow](https://github.com/heygen-com/hyperframes/blob/7359dc95e4dd495b06a601e7d98db21078b8e811/skills/slideshow/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L78)

### HyperFramesMediaAssets

`HyperFramesMediaAssets#ff1f` · Collect video assets into a local, attributable media inventory. [media-use]

Describe each required asset by type and intended use. Inspect existing candidates first, then ingest supplied files or use the selected provider for missing assets within the agreed budget. Store the resolved files under the project assets and retain their ledger records and required credits.

**Completion**  Every media reference resolves to a local file with the expected content and provenance when rendering offline.

**Common failure**  A remote preview URL can work on the editing machine and disappear during a later render.

**Try this**  Render a preview offline. Match each clip to its local file and check the ledger for the source and required credits.

**Caller judgment**  A missing asset forces a choice between spending budget and accepting a near match already on hand.

**Rattle check · assisted**  Checks media references resolve offline, used assets have ledger entries and required credits are present. A reviewer confirms content, source accuracy and any acceptable substitutions.

- **Workflow** · `partial` · Offline references, asset records and required credits are counted. Inspect acquisition order, placement and spend separately.
- **Completion** · `partial` · Offline resolution and ledger presence leave content and accuracy of source information to inspection.
- **Failure** · `partial` · A reference that fails offline is detected. A cached URL can resolve in one environment without a project file.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L79) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L79) · `./sema --library agent-skills coverage HyperFramesMediaAssets`

**Related skills**  [HyperFramesComposition](#hyperframescomposition)

[heygen-com/hyperframes / media-use](https://github.com/heygen-com/hyperframes/blob/7359dc95e4dd495b06a601e7d98db21078b8e811/skills/media-use/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L79)

### HyperFramesMigration

`HyperFramesMigration#af56` · Port a video into HyperFrames while preserving timing and editability. [remotion-to-hyperframes]

Inspect each source scene and decide whether its elements can be translated, hosted with a seekable clock, or retained as rendered footage. Preserve reusable parameters, convert frame timing using the source FPS, and compare both sides of every cut before comparing the whole export. Record visible differences and which elements remain editable. The upstream skill also refers to [HyperFramesComposition](#hyperframescomposition).

**Completion**  A comparison sheet identifies the worst matching frames, and the handoff names the editability level of each imported part.

**Common failure**  Rebuilding stateful or asynchronous source code as a simple tween can shift a cut or silently change an interaction.

**Try this**  A cut at source frame 90 lands at three seconds only when the source ran at thirty frames per second. A wrong FPS shifts every cut in the film.

**Caller judgment**  Each element asks you to trade fidelity against editability, since retained footage gives up later edits.

**Rattle check · assisted**  Checks source frame rate use, comparisons around each cut, a list of the worst matching frames and editability recorded per part. A reviewer judges whether visible differences are acceptable.

- **Workflow** · `partial` · Frame rate, cut comparisons, worst frames and editability are represented. Check source classification, parameters and full export review separately.
- **Completion** · `partial` · Each part needs an editability label and worst frames must be listed. Verify the sheet and handoff actually contain and justify them.
- **Failure** · `partial` · Cut comparisons and frame rate can expose timing errors. No input rules out a lost interaction or unresolved difference.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L80) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L80) · `./sema --library agent-skills coverage HyperFramesMigration`

[heygen-com/hyperframes / remotion-to-hyperframes](https://github.com/heygen-com/hyperframes/blob/7359dc95e4dd495b06a601e7d98db21078b8e811/skills/remotion-to-hyperframes/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L80)

### HyperFramesRegistryBlock

`HyperFramesRegistryBlock#85ff` · Fit a reusable HyperFrames block or component into a scene. [hyperframes-registry]

Search the registry for the visual action and inspect the matching items. Mount a block as its own timed composition, or integrate a component's markup, styles and timeline into the scene. Customize the exposed variables and preserve the item's ID prefixes.

**Completion**  The installed visual appears at the intended time with project typography and colors, including when mounted beside another instance.

**Common failure**  Treating a component as a self-contained scene can leave its timing detached from the host timeline.

**Try this**  Mount the same item twice in one scene. If the second copy animates the first copy's elements, the ID prefixes were probably lost during integration.

**Caller judgment**  Several registry items may match the search, and you judge which one truly performs the needed action.

**Rattle check · assisted**  Checks two or more mounted instances animate only their own elements and each starts at its planned frame. A reviewer judges the timing choice, typography and color match.

- **Workflow** · `partial` · Multiple instances must animate independently and on time. Registry choice, integration method and ID preservation need review.
- **Completion** · `partial` · Each starts on its expected frame and touches only its own elements. Typography and colors require a visual check.
- **Failure** · `partial` · A missed start fails. A detached timeline might start correctly and drift later.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L81) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L81) · `./sema --library agent-skills coverage HyperFramesRegistryBlock`

**Related skills**  [HyperFramesComposition](#hyperframescomposition)

[heygen-com/hyperframes / hyperframes-registry](https://github.com/heygen-com/hyperframes/blob/7359dc95e4dd495b06a601e7d98db21078b8e811/skills/hyperframes-registry/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L81)

### HyperFramesRenderCheck

`HyperFramesRenderCheck#1314` · Check what the HyperFrames renderer will actually deliver. [hyperframes-cli]

Inspect the timeline and use the structured check report to fix errors. Sample the middle of every scene as an image. When an export is requested, render the composition, probe its duration and dimensions, and decode a sample of the output.

**Completion**  The media file opens, matches the project dimensions and duration, and contains the scene imagery visible in the reviewed samples.

**Common failure**  A lint failure suppresses later layout checks. A report with zero samples can hide a completely unmounted scene.

**Try this**  A clean report over zero samples proves nothing, so count the mid-scene images against the scene list and look for any scene that rendered as blank background.

**Caller judgment**  How many decoded samples are enough for a film of this length is left to you.

**Rattle check · assisted**  Checks the report passed and each scene has a reviewed midpoint. For exports it checks dimensions, duration and decoded sample comparisons, leaving visual fidelity and sample sufficiency to the reviewer.

- **Workflow** · `partial` · The report, midpoint coverage and conditional export tests are required. Inspect the timeline and fixes separately.
- **Completion** · `partial` · Requested exports need matching size, duration and decoded imagery. Samples leave the rest of the file open and no export is required for a preview.
- **Failure** · `partial` · A failed report or missing midpoint blocks acceptance. A reviewed image might itself be blank.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L82) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L82) · `./sema --library agent-skills coverage HyperFramesRenderCheck`

**Related skills**  [HyperFramesComposition](#hyperframescomposition) · [HyperFramesMediaAssets](#hyperframesmediaassets) · [HyperFramesRegistryBlock](#hyperframesregistryblock)

[heygen-com/hyperframes / hyperframes-cli](https://github.com/heygen-com/hyperframes/blob/7359dc95e4dd495b06a601e7d98db21078b8e811/skills/hyperframes-cli/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L82)

### RemotionEditableLayers

`RemotionEditableLayers#8dcc` · Expose the meaningful layers of a Remotion composition to its editor. [remotion-interactivity]

Identify the things a person will want to select, move or trim independently. Give each its own editable JSX instance with a descriptive name and inline values, and expose editable props in the schema. For a reusable group with a child timeline, inspect the group alone and inside its parent.

**Completion**  A person can select the intended layer in Studio and edit its timing or style without changing unrelated instances.

**Common failure**  Burying authored text and styling in computed values can produce the right pixels while leaving no editable control.

**Try this**  Ask an editor to change one headline's colour without opening code. If the only route is editing a formula that also feeds three other headlines, the layer is hidden.

**Caller judgment**  You judge which things a person will want to move alone, since every extra layer adds clutter.

**Rattle check · assisted**  Checks each intended layer was selected and edited in Studio without changing unrelated instances. A reviewer decides which layers need separate controls and which changes should propagate.

- **Workflow** · `partial` · Selection, independent editing and unrelated effects are measured. Inspect JSX, exposed props and nested group controls separately.
- **Completion** · `checked` · Every intended layer must be selectable and independently editable in Studio without changing unrelated instances.
- **Failure** · `partial` · An uneditable layer fails the demonstration. An edit of timing alone might conceal inaccessible text or style controls.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L147) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L147) · `./sema --library agent-skills coverage RemotionEditableLayers`

**Related skills**  [RemotionFrameDrivenMarkup](#remotionframedrivenmarkup)

[remotion-dev/skills / remotion-interactivity](https://github.com/remotion-dev/skills/blob/a3f4098a2afd0e13f6a6f8c8760e275f75457ea9/skills/remotion-interactivity/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L147)

### RemotionExport

`RemotionExport#ccde` · Export a known Remotion composition with explicit render inputs. [remotion-render]

List the registered composition IDs, choose the requested one, and pass its input props explicitly. Use Remotion's bundled browser to render the chosen format. For transparent delivery, choose a combination of container, codec and pixel format that preserves alpha.

**Completion**  The export opens without an interactive composition prompt, uses the requested props and retains transparency where requested.

**Common failure**  A render that omits the ID can wait for a picker in a job that has no terminal.

**Try this**  Supply a distinctive test headline and inspect a frame where it should appear. If the default headline appears, trace the props from the render command to that layer.

**Caller judgment**  For transparent delivery, you choose a format the receiving editor or player can actually open.

**Rattle check · mechanical**  Checks composition identity, prompt-free selection, a readable export, requested values on inspected frames and alpha when requested. A reviewer chooses revealing frames and verifies compatibility with the receiving editor.

- **Workflow** · `partial` · ID, prompts, playback, sampled properties and requested alpha are covered. The render command and format choices need inspection.
- **Completion** · `partial` · The export opens without a picker and requested alpha must survive. A frame sample cannot establish props everywhere.
- **Failure** · `partial` · A recorded prompt fails. A stalled job may never produce a report and successful selection need not show how the ID was supplied.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L148) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L148) · `./sema --library agent-skills coverage RemotionExport`

[remotion-dev/skills / remotion-render](https://github.com/remotion-dev/skills/blob/a3f4098a2afd0e13f6a6f8c8760e275f75457ea9/skills/remotion-render/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L148)

### RemotionFrameDrivenMarkup

`RemotionFrameDrivenMarkup#d2ef` · Animate editable video layers at the frame requested by the Remotion renderer. [remotion-markup]

Identify the elements that need independent timing and editing. Read the current frame inside the smallest component that changes with time, use the composition FPS to convert seconds to frames, and place interpolated values on the editable layer. Compare a seek in Studio with a rendered still at the same frame, including a frame near a scene cut. The upstream skill also refers to [RemotionMapShot](#remotionmapshot), [RemotionExport](#remotionexport).

**Completion**  Seeking directly to a frame reproduces the expected state of each layer, and the timing still represents the intended number of seconds after a change of FPS.

**Common failure**  A browser-driven CSS transition can look correct during playback yet produce different pixels when a renderer requests frames out of order.

**Try this**  Switch from 30 to 60 frames per second. A two-second fade should take 60 frames at the first rate and 120 at the second.

**Caller judgment**  You decide which elements deserve independent timing and which may move together as one layer.

**Rattle check · assisted**  Checks seek and still agreement and compares durations at two frame rates using common time units. A reviewer confirms expected layer states and accounts for frame rounding.

- **Workflow** · `partial` · Seek comparisons and durations on two clocks are required. Inspect interpolation placement, editability and cut sampling separately.
- **Completion** · `partial` · Both durations need the expected number of common ticks. Matching stills can share an incorrect layer state.
- **Failure** · `partial` · A sampled disagreement fails. Some browser timing effects surface only on other frames or after a different seek order.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L149) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L149) · `./sema --library agent-skills coverage RemotionFrameDrivenMarkup`

**Related skills**  [RemotionEditableLayers](#remotioneditablelayers) · [RemotionProduction](#remotionproduction) · [RemotionTimedCaptions](#remotiontimedcaptions)

[remotion-dev/skills / remotion-markup](https://github.com/remotion-dev/skills/blob/a3f4098a2afd0e13f6a6f8c8760e275f75457ea9/skills/remotion-markup/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L149)

### RemotionMapShot

`RemotionMapShot#34f0` · Choose a map rendering technique to fit a particular shot. [remotion-maps]

Specify whether the shot needs a static base with overlays, an interactive map style, labeled geographic features, buildings or a terrain flythrough. Choose a provider or image workflow with those capabilities and the available credentials. Implement that technique and inspect the framing at the start and end of the shot.

**Completion**  The map shows the needed features at both scales using a provider the project can access.

**Common failure**  Assuming a keyless map style supplies a particular 3D landmark can make the intended establishing shot impossible.

**Try this**  Look at the last frame of the zoom as closely as the first. A style that reads well at city scale may show a bare block where the landmark belongs.

**Caller judgment**  Whether the shot truly needs live 3D or a still image with overlays is your creative call.

**Rattle check · assisted**  Checks access to the selected map source and visibility of each required feature at both endpoints. A reviewer assesses legibility at each scale and suitability of the map technique.

- **Workflow** · `partial` · Source access and endpoint visibility are checked. Inspect provider choice, framing and the middle of the move.
- **Completion** · `checked` · Count only required features seen at each endpoint. Each count must cover the whole requested set with an accessible source.
- **Failure** · `partial` · A required landmark missing at either end fails. Its three-dimensional appearance depends on how the requirement was defined.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L150) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L150) · `./sema --library agent-skills coverage RemotionMapShot`

[remotion-dev/skills / remotion-maps](https://github.com/remotion-dev/skills/blob/a3f4098a2afd0e13f6a6f8c8760e275f75457ea9/skills/remotion-maps/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L150)

### RemotionProduction

`RemotionProduction#73a6` · Choose the Remotion workflow for the current stage of a video project. [remotion-best-practices]

Determine whether the request starts a composition, changes its markup or media, or exports an existing timeline. Use the matching Remotion guide for that stage, then select the composition in Studio for a preview. For a requested export, hand the chosen composition and inputs to the rendering workflow. The upstream skill also refers to [RemotionMapShot](#remotionmapshot), [RemotionExport](#remotionexport).

**Completion**  The preview shows the requested composition and the handoff identifies which composition and inputs should be rendered.

**Common failure**  Starting a second project for a render request disconnects the export from the existing scenes.

**Try this**  A request to export last week's intro belongs to the existing timeline. If your first step creates a project, the stage was misread and the scenes are orphaned.

**Caller judgment**  When a request mixes edits and an export, you choose which stage to treat first.

**Rattle check · mechanical**  Checks preview identity and, for an export, matching composition and required input values in the handoff. A reviewer identifies the intended stage and required inputs.

- **Workflow** · `partial` · The requested preview and conditional export inputs are checked. Inspect project history, stage selection and guide use separately.
- **Completion** · `checked` · A requested export needs the previewed composition and values for all required inputs. A preview alone needs no handoff.
- **Failure** · `partial` · Different preview and handoff identities fail. Neither input identifies the project where the scenes originated.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L151) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L151) · `./sema --library agent-skills coverage RemotionProduction`

**Related skills**  [RemotionEditableLayers](#remotioneditablelayers) · [RemotionScaffold](#remotionscaffold) · [RemotionTimedCaptions](#remotiontimedcaptions)

[remotion-dev/skills / remotion-best-practices](https://github.com/remotion-dev/skills/blob/a3f4098a2afd0e13f6a6f8c8760e275f75457ea9/skills/remotion-best-practices/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L151)

### RemotionScaffold

`RemotionScaffold#8a88` · Create a Remotion project without displacing existing work. [remotion-create]

Inspect the folder, including hidden files, and reuse an existing Remotion project when available. Scaffold a fresh project in an empty destination, using a subdirectory when unrelated work is present. Open Studio, register the requested composition and structure its scenes for later editing.

**Completion**  The new composition is selectable in Studio and the files that predated the project are still present.

**Common failure**  Treating a folder containing only a Git directory or environment file as empty risks damaging an existing project.

**Try this**  Compare a listing of the folder, hidden files included, from before and after. A working Studio says the new project runs and nothing about what it replaced.

**Caller judgment**  You decide whether the video belongs inside the existing project or in its own subdirectory.

**Rattle check · mechanical**  Checks from a listing with hidden files that every earlier file remains, the scaffold avoided occupied space and the composition is selectable. It cannot tell whether earlier files kept their contents, which a reviewer should confirm.

- **Workflow** · `partial` · The initial listing, retained paths, location choice and Studio selection are covered. Review project structure and overwritten contents.
- **Completion** · `checked` · The requested composition must be selectable and every prior file present. This says nothing about content equality.
- **Failure** · `partial` · Hidden files must be counted and occupied space requires reuse or a subdirectory. Empty hidden directories and changed contents remain possible.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L152) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L152) · `./sema --library agent-skills coverage RemotionScaffold`

**Related skills**  [RemotionEditableLayers](#remotioneditablelayers) · [RemotionProduction](#remotionproduction)

[remotion-dev/skills / remotion-create](https://github.com/remotion-dev/skills/blob/a3f4098a2afd0e13f6a6f8c8760e275f75457ea9/skills/remotion-create/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L152)

### RemotionTimedCaptions

`RemotionTimedCaptions#b22f` · Convert speech or subtitle files into editable caption timing. [remotion-captions]

Transcribe the source audio or import the supplied subtitles. Store the words or segments as JSON with text and millisecond start and end values, preserving any available timestamp and confidence data. Use those times to display captions and review the result in Studio.

**Completion**  The text near a scene boundary appears and clears at the source's corresponding moment.

**Common failure**  Interpreting caption milliseconds as composition frames shifts or stretches the subtitles.

**Try this**  Check a caption late in the video as well as the first. A unit mix-up between milliseconds and frames can look fine at zero and drift further with every minute.

**Caller judgment**  Word-by-word captions or readable phrases is a pacing choice the timing data leaves to you.

**Rattle check · mechanical**  Checks timestamped text segments and matching source onsets and clear times for sampled captions, including one near a scene boundary. A reviewer judges wording and pacing.

- **Workflow** · `partial` · Timed text, ordered bounds and boundary samples are checked. Inspect transcription, JSON structure and retained confidence separately.
- **Completion** · `checked` · At least one sampled caption near a boundary must appear and clear at the source times, as must all other samples.
- **Failure** · `partial` · Wrong units can cause sampled timing failures. No test inspects the conversion code or every displayed caption.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L153) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L153) · `./sema --library agent-skills coverage RemotionTimedCaptions`

**Related skills**  [RemotionProduction](#remotionproduction)

[remotion-dev/skills / remotion-captions](https://github.com/remotion-dev/skills/blob/a3f4098a2afd0e13f6a6f8c8760e275f75457ea9/skills/remotion-captions/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L153)

## Research

[DatedCompetitorProfiles](#datedcompetitorprofiles) · [DecisionQuestionnaire](#decisionquestionnaire) · [DocumentedResearchReproduction](#documentedresearchreproduction) · [FacilitatedIdeaGeneration](#facilitatedideageneration) · [IndependentDraftCritique](#independentdraftcritique) · [MarketplaceProductViability](#marketplaceproductviability) · [PaperImplementationEvidence](#paperimplementationevidence) · [PressureTestAnIdea](#pressuretestanidea) · [PrimarySourceBrief](#primarysourcebrief) · [RecentCommunityResearch](#recentcommunityresearch) · [ResearchEnvironmentPreparation](#researchenvironmentpreparation) · [ResearchRepositoryIntake](#researchrepositoryintake) · [ResearchRunEvidence](#researchrunevidence) · [UserInterviewGuide](#userinterviewguide) · [VersionMatchedSources](#versionmatchedsources)

### DatedCompetitorProfiles

`DatedCompetitorProfiles#ea69` · Build comparable competitor profiles with a clear boundary between observations and interpretation. [competitor-profiling]

Choose competitors and a consistent list of questions. Collect dated pricing, product claims and relevant customer feedback from identifiable sources. Compare the profiles using like-for-like measures and label inferences about positioning or weaknesses.

**Completion**  Every comparison can be traced to a dated source or is clearly identified as a hypothesis.

**Common failure**  A missing feature on a marketing page can be reported as a proven product limitation.

**Try this**  Check the dates on a price comparison. One figure from this quarter beside another from two years ago looks like a gap and may only show time passing.

**Caller judgment**  You write the question list, and it should be one every chosen competitor can be asked.

**Rattle check · assisted**  Checks that every comparison has a dated source or a hypothesis label, no missing feature is reported as a proven limit and each question covers every competitor. A reviewer judges whether measures are like for like.

- **Workflow** · `partial` · Questions, sources and inference labels are required. Reviewer checks the time periods, competitors and comparable units.
- **Completion** · `checked` · Every comparison needs a recorded dated source or an explicit hypothesis label. A label does not validate an inference.
- **Failure** · `checked` · An unmarked inference from a missing feature blocks acceptance even if the page itself has a date.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L41) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L41) · `./sema --library agent-skills coverage DatedCompetitorProfiles`

**Related skills**  [BuyerSpecificSalesMaterials](#buyerspecificsalesmaterials)

[coreyhaines31/marketingskills / competitor-profiling](https://github.com/coreyhaines31/marketingskills/blob/8fd2fcade2fd6629026e9dfe6d133b55b36968b9/skills/competitor-profiling/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L41)

### DecisionQuestionnaire

`DecisionQuestionnaire#a828` · Draft a questionnaire for someone whose knowledge is needed to resolve a specific decision. [to-questionnaire]

Identify the intended respondent and the information only they can provide. List what the requester must be able to decide after receiving the answers. Write enough context for that reader, group the questions by topic and check each decision against the draft.

**Completion**  Every named information gap maps to an answerable question, and the recipient can respond without needing the original conversation.

**Common failure**  A broad questionnaire can collect interesting background while omitting the one constraint that changes the decision.

**Try this**  For each question, imagine two answers that would send the decision different ways. A question where every answer leads to the same choice is background.

**Caller judgment**  You judge how much context the respondent needs and how many questions they will tolerate.

**Rattle check · assisted**  Checks respondent identification and links between questions, decisions and information gaps. A reviewer judges whether answers could change a decision and whether the respondent has sufficient context.

- **Workflow** · `partial` · Requires a respondent and coverage of decisions, gaps and questions. Topic grouping and context still need review.
- **Completion** · `partial` · A mapping is required for every gap. Inspect whether a respondent can answer unaided.
- **Failure** · `partial` · A missing link to a named constraint fails. A question may still be too broad to elicit the decisive answer.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L42) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L42) · `./sema --library agent-skills coverage DecisionQuestionnaire`

[mattpocock/skills / to-questionnaire](https://github.com/mattpocock/skills/blob/6f7f7831a625f040a8e06a0e7954826b87ce775a/skills/productivity/to-questionnaire/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L42)

### DocumentedResearchReproduction

`DocumentedResearchReproduction#8593` · Reproduce the smallest deep-learning result described by a repository and report what the run actually establishes. [ai-research-reproduction]

Read the README and select a documented inference or evaluation target with its stated conditions. Review the candidate command, side effects and plan fingerprint before running it. Verify the resulting evidence bundle and compare outputs with a documented expected metric and tolerance when available. Record every deviation that affects comparability. The upstream skill also refers to [PaperImplementationEvidence](#paperimplementationevidence).

**Completion**  The report identifies the exact command and outcome, and claims a result match only if the evidence meets an explicit reference and tolerance.

**Common failure**  A command that exits successfully can use the wrong checkpoint or data split and produce a scientifically incomparable result.

**Try this**  Suppose the run reports 71.9 against a documented 72.4. Without a stated tolerance fixed beforehand, calling that a match is a judgment made after seeing the number.

**Caller judgment**  You decide which recorded deviations are tolerable for your purpose and which end the comparison.

**Rattle check · assisted**  Checks bundle verification, full plan fingerprint agreement, command and outcome and any match against a prior reference and tolerance in common units. A reviewer decides whether deviations permit comparison.

- **Workflow** · `partial` · Plan and bundle checks constrain a claimed match. Check the README, side effects and any omitted deviations independently.
- **Completion** · `checked` · The recorded run needs a verified bundle. Claiming a match also needs a prior reference and a supplied absolute error within tolerance.
- **Failure** · `partial` · Matching plan fingerprints and bundle verification help detect drift. Both plans may specify the wrong data split.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L50) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L50) · `./sema --library agent-skills coverage DocumentedResearchReproduction`

**Related skills**  [ResearchRunEvidence](#researchrunevidence)

[lllllllama/rigorpilot-skills / ai-research-reproduction](https://github.com/lllllllama/rigorpilot-skills/blob/47036640f38e06095a97fa35ffefb699df76288b/skills/ai-research-reproduction/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L50)

### FacilitatedIdeaGeneration

`FacilitatedIdeaGeneration#ca41` · Lead an ideation session that gives participants room to generate before narrowing their options. [bmad-brainstorming]

Agree on the topic and whether the user wants facilitation, collaboration or autonomous generation. Choose a small batch of techniques and record the ideas each produces. Switch technique when it stops yielding ideas, then prioritize only when the participant is ready. The upstream skill also refers to [IndependentDraftCritique](#independentdraftcritique).

**Completion**  The record preserves the ideas generated and, if the group chose to converge, its selected directions.

**Common failure**  Ranking ideas while participants are still generating them can suppress an unconventional direction before it is explored.

**Try this**  Compare the initial notes with the shortlist. Did anyone discard ideas for cost or feasibility before the participants agreed to narrow the field?

**Caller judgment**  Only the participant can say when generating has run its course and narrowing may begin.

**Rattle check · assisted**  Checks all generated ideas were recorded, with prior agreement and recorded selections if the group narrowed them. Participants judge readiness and the value of the directions.

- **Workflow** · `partial` · Mode, recorded ideas and consent to narrow are checked. Technique diversity, timing of switches and topic choice remain open.
- **Completion** · `checked` · Every generated idea must be retained and all chosen directions recorded when the group converges.
- **Failure** · `partial` · Agreement must precede narrowing. Subtle early ranking may suppress ideas before it is recognized as narrowing.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L57) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L57) · `./sema --library agent-skills coverage FacilitatedIdeaGeneration`

[bmad-code-org/bmad-method / bmad-brainstorming](https://github.com/bmad-code-org/bmad-method/blob/e435a22574fe55722841086e5566420178b98df3/skills/core-tools/bmad-brainstorming/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L57)

### IndependentDraftCritique

`IndependentDraftCritique#55e3` · Challenge a particular draft from distinct angles and turn the evidence into a proposed revision. [bmad-advanced-elicitation]

Bound the target to a particular passage, decision or document. Give independent readers the target, purpose, audience, settled constraints and a distinct critique method. Reconcile their concrete findings into one proposed revision and let the author choose what to keep.

**Completion**  The author can inspect how each proposed material change addresses a specific weakness in the submitted draft.

**Common failure**  Giving every reader the author's entire discussion can anchor all critiques to the same assumptions.

**Try this**  Compare the readers' findings side by side. Three critiques that all praise the framing and quibble over wording suggest they shared the author's assumptions through a common briefing.

**Caller judgment**  The author declares which constraints are settled and therefore off limits to the readers.

**Rattle check · judgment**  Check reader isolation and a distinct assigned method per reader, finding links on proposals and an author decision. Inspect the briefing, criticisms and quality of the resulting revision.

- **Workflow** · `partial` · Require a distinct method used by each reader. Verify the assignments, briefing, evidence of isolation and actual reconciliation.
- **Completion** · `partial` · Each proposal must cite a finding. Read the finding to see whether it describes a specific weakness and the change addresses it.
- **Failure** · `checked` · No reader may receive the author's discussion. This excludes that route to anchoring alone.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L87) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L87) · `./sema --library agent-skills coverage IndependentDraftCritique`

[bmad-code-org/bmad-method / bmad-advanced-elicitation](https://github.com/bmad-code-org/bmad-method/blob/e435a22574fe55722841086e5566420178b98df3/skills/core-tools/bmad-advanced-elicitation/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L87)

### MarketplaceProductViability

`MarketplaceProductViability#f315` · Investigate whether a proposed Amazon product has sufficient demand and a plausible margin to justify further work. [amazon-product-research]

Compare demand and seasonality signals with current competing listings and their price ranges. Look for repeated buyer complaints that support a meaningful product difference. Estimate landed, fulfillment, marketplace and marketing costs, then flag sourcing constraints and assumptions for validation.

**Completion**  The opportunity report shows the observed competition, estimated unit economics and the uncertain inputs that could reverse the decision.

**Common failure**  A bestseller price paired with an incomplete supplier cost can suggest a margin that disappears after fulfillment and fees.

**Try this**  Increase advertising cost per sale by 50% and recompute the margin. If it turns negative, check the break-even point against observed acquisition costs.

**Caller judgment**  How thin an estimated margin still justifies further work is a risk appetite only you hold.

**Rattle check · judgment**  Check competing listings, estimates for the four named categories and any other required costs, uncertainties and a margin check under higher advertising cost. A documented zero cost counts as an estimate. Verify amounts and the business decision separately.

- **Workflow** · `partial` · Require the four named estimates, reported competition, identified uncertainties and a changed advertising-cost calculation. Inspect demand, complaints and sourcing separately.
- **Completion** · `partial` · Check the declared estimates and stress calculation. Review the arithmetic, quality of inputs and whether flagged uncertainty can reverse the decision.
- **Failure** · `partial` · Omission of a named category fails. Inspect which charges each estimate includes and whether any overlap.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L108) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L108) · `./sema --library agent-skills coverage MarketplaceProductViability`

[nexscope-ai/amazon-skills / amazon-product-research](https://github.com/nexscope-ai/amazon-skills/blob/2bcb8cb019cfac6a1e420b11f86209df5ea47686/amazon-product-research/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L108)

### PaperImplementationEvidence

`PaperImplementationEvidence#6a12` · Resolve a specific implementation gap by comparing a research paper and its repository. [paper-context-resolver]

State the missing fact, such as a data split, evaluation protocol or checkpoint mapping. Collect what the repository says, then inspect the paper or supplement for that precise question. Record the location of the evidence, any conflict and the assumption still required.

**Completion**  A reader can trace the answer to a source passage and see which implementation detail remains unresolved.

**Common failure**  Using a paper's headline result to fill an undocumented implementation choice gives unwarranted certainty.

**Try this**  Hand the recorded location to someone who has seen neither source. If the passage they find never mentions the data split in question, the answer was inferred.

**Caller judgment**  When paper and repository disagree, you choose which one the implementation follows and say so.

**Rattle check · assisted**  For each answer require a source location and at least one located passage naming that fact. Require each discovered conflict and any remaining gap to be recorded. Review whether the cited text actually resolves the question.

- **Workflow** · `partial` · Check answer-level source coverage, stated gaps and known conflicts. Inspect the question, repository and paper search.
- **Completion** · `partial` · Count answers with a located passage naming their own fact. A direct mention can still leave the detail unresolved.
- **Failure** · `partial` · Counting per answer prevents repeated material for one fact from covering a different question. Check that the passage says what the reader inferred.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L122) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L122) · `./sema --library agent-skills coverage PaperImplementationEvidence`

[lllllllama/rigorpilot-skills / paper-context-resolver](https://github.com/lllllllama/rigorpilot-skills/blob/47036640f38e06095a97fa35ffefb699df76288b/skills/paper-context-resolver/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L122)

### PressureTestAnIdea

`PressureTestAnIdea#b789` · Decide whether an early idea deserves further work by probing its unanswered assumptions. [bmad-forge-idea]

Establish what the proposer wants to learn and how they would recognize a useful answer. Ask one pointed question at a time, changing perspective when the same assumption keeps surviving untested. Capture what changed and conclude with the decision to explore, act, revise or abandon. The upstream skill also refers to [IndependentDraftCritique](#independentdraftcritique).

**Completion**  The proposer can explain which assumption changed their view and why the chosen next step follows.

**Common failure**  Producing a polished concept brief too early can make a weak premise feel like a commitment to build.

**Try this**  Ask which new finding would reverse the recommendation. If every possible answer leaves it intact, identify the assumption the discussion has yet to test.

**Caller judgment**  The proposer decides whether a surviving uncertainty calls for another trial or a change of plan.

**Rattle check · judgment**  Checks that a learning goal, a challenged assumption, a recorded change of view, one closing decision and a finding that would reverse it are written down. Whether the proposer's reasoning holds is for a person to judge.

- **Workflow** · `partial` · A goal, challenge, changed view, reversal condition and decision are required. Inspect question order and changes in perspective separately.
- **Completion** · `partial` · The record contains decisions and changed views. Ask the proposer to connect the assumption to the chosen step.
- **Failure** · `unchecked` · No input records when a polished brief was created or whether it induced premature commitment.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L126) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L126) · `./sema --library agent-skills coverage PressureTestAnIdea`

[bmad-code-org/bmad-method / bmad-forge-idea](https://github.com/bmad-code-org/bmad-method/blob/e435a22574fe55722841086e5566420178b98df3/skills/core-tools/bmad-forge-idea/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L126)

### PrimarySourceBrief

`PrimarySourceBrief#1e28` · Investigate one question in a fresh context and leave a reusable, cited research note. [research]

Give the research agent a bounded question. Trace each substantive finding to the documentation, specification, source code or API responsible for it. Assemble the findings with their citations in one Markdown note following the project's convention.

**Completion**  A reader can follow each consequential claim to the primary material that supports it.

**Common failure**  Citing a secondary summary where an upstream spec exists can preserve an inaccurate interpretation.

**Try this**  Follow one consequential citation. If it lands on a blog post paraphrasing a specification, the note inherits that author's reading and the claim remains unsupported.

**Caller judgment**  You set the question's boundary, which decides what the research agent may leave unexplored.

**Rattle check · assisted**  Checks every consequential claim has a recorded primary citation, all citations open and none leads to a secondary summary. A reviewer validates source provenance and whether the passage supports the claim.

- **Workflow** · `partial` · Checks citation coverage, accessibility and reported source class. Question boundaries and note format require inspection.
- **Completion** · `partial` · Every claim needs a primary link and all citations must resolve. An accessible specification may address another question.
- **Failure** · `checked` · A known secondary summary is barred even alongside a primary citation.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L128) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L128) · `./sema --library agent-skills coverage PrimarySourceBrief`

[mattpocock/skills / research](https://github.com/mattpocock/skills/blob/6f7f7831a625f040a8e06a0e7954826b87ce775a/skills/engineering/research/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L128)

### RecentCommunityResearch

`RecentCommunityResearch#3869` · Summarize what people have recently said about a topic using dated, traceable discussion sources. [last30days]

Define the question and run the installed research engine on the selected sources and time window. Inspect the returned discussions, distinguish repeated stories from independent observations and verify which sources actually returned evidence. Present the findings with direct citations and explicit gaps.

**Completion**  The reader can inspect the dated evidence behind each major point and see which sources or parts of the requested window were thin.

**Common failure**  An engagement spike around one widely reposted item can look like independent agreement across several communities.

**Try this**  Trace ten enthusiastic posts back to their origin. If all ten quote the same screenshot, you hold one observation with nine echoes and should report it that way.

**Caller judgment**  Set how far back recent reaches for this question and which sources belong.

**Rattle check · assisted**  Checks dated citations, coverage notes for each requested source and time window, and distinct origins for observations counted as independent. A reviewer checks provenance, independence and whether citations support the findings.

- **Workflow** · `partial` · Dated links, coverage notes and origin counts are required. Inspect the search, provenance and directness of each link.
- **Completion** · `partial` · A date and coverage note need not reveal actual blind spots or support the main point. Open the sources.
- **Failure** · `partial` · An origin shortfall fails. Different sources can still echo a common source concealed by their attributions.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L144) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L144) · `./sema --library agent-skills coverage RecentCommunityResearch`

[mvanhorn/last30days-skill / last30days](https://github.com/mvanhorn/last30days-skill/blob/7c2e1c2b099b13abd4397910168c4f53e638bb21/skills/last30days/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L144)

### ResearchEnvironmentPreparation

`ResearchEnvironmentPreparation#036c` · Prepare the environment and assets for one documented research run. [env-and-assets-bootstrap]

Start from the chosen command and list its interpreter, dependencies, datasets and checkpoints. Map each resource to the path or cache location expected by the repository and check what is already available. Record missing or inaccessible inputs before an expensive run. The upstream skill also refers to [DocumentedResearchReproduction](#documentedresearchreproduction).

**Completion**  The setup inventory identifies the environment and exact asset locations and leaves unresolved prerequisites visible.

**Common failure**  Silently substituting a different checkpoint or dataset split invalidates the later comparison.

**Try this**  For each checkpoint in the inventory, ask where the repository will look for it. A file that exists somewhere on disk under a similar name answers a different question.

**Caller judgment**  Decide whether to wait for the missing checkpoint or run a separate experiment that explicitly identifies the substitute.

**Rattle check · assisted**  Checks the interpreter is recorded, each listed resource was checked at its expected location, unavailable inputs are marked open and substitutes are labeled. A reviewer verifies the inventory covers the command's needs.

- **Workflow** · `partial` · Interpreter, resource checks, open gaps and substitute labels are covered. Confirm that all command dependencies were inventoried before launch.
- **Completion** · `partial` · Checks at expected paths and marked gaps are reported. Verify the actual locations are recorded for another reader.
- **Failure** · `checked` · Every identified substitution must be labeled. The observer still needs to compare asset identities.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L154) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L154) · `./sema --library agent-skills coverage ResearchEnvironmentPreparation`

[lllllllama/rigorpilot-skills / env-and-assets-bootstrap](https://github.com/lllllllama/rigorpilot-skills/blob/47036640f38e06095a97fa35ffefb699df76288b/skills/env-and-assets-bootstrap/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L154)

### ResearchRepositoryIntake

`ResearchRepositoryIntake#3a40` · Map a research repository into a feasible first run. [repo-intake-and-plan]

Read the README and locate the documented inference, evaluation and training entry points. Identify input assets and prerequisites for each candidate. Choose a small documented target and distinguish supported instructions from gaps that need investigation.

**Completion**  The plan names an entry point, inputs, expected artifact and open blockers for the first run.

**Common failure**  Selecting a training command as a smoke test can consume substantial compute before basic compatibility is known.

**Try this**  Ask what output would demonstrate that the first run worked. Look for a documented single-example inference command that tests the same prerequisite as an expensive training run.

**Caller judgment**  You must weigh a tiny documented demo against a slower evaluation that speaks to your actual question.

**Rattle check · assisted**  Checks the documented entry point, prerequisite review, coverage of required inputs and blockers and a named expected artifact. A reviewer confirms which inputs are needed and whether the first run addresses the question.

- **Workflow** · `partial` · Documentation, named inputs, artifact, blockers and prerequisites are checked. Inspect target selection, scale and coverage of alternatives.
- **Completion** · `checked` · A documented entry, every declared input, an expected artifact and all identified blockers are required.
- **Failure** · `unchecked` · No input distinguishes an expensive training command from a small compatibility check.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L155) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L155) · `./sema --library agent-skills coverage ResearchRepositoryIntake`

[lllllllama/rigorpilot-skills / repo-intake-and-plan](https://github.com/lllllllama/rigorpilot-skills/blob/47036640f38e06095a97fa35ffefb699df76288b/skills/repo-intake-and-plan/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L155)

### ResearchRunEvidence

`ResearchRunEvidence#51ec` · Record what a minimal research-code run actually demonstrates. [minimal-run-and-audit]

Use the agreed target, environment and input assets. Run the smallest documented inference or evaluation case that addresses the question, capture its invocation, exit status and outputs, then compare the output with the expected artifact. Record where the attempt stopped if it failed.

**Completion**  A second reader can identify the exact attempt, its result and the claim supported by that result.

**Common failure**  A process exiting successfully is reported as reproduction of the paper's headline result.

**Try this**  Could a reader distinguish a run with the intended checkpoint from one with random weights? Record the checkpoint identifier and compare a representative output with its expected result.

**Caller judgment**  How narrowly to word the claim one small run supports remains your call.

**Rattle check · assisted**  Checks the invocation, inputs and exit status, with a comparison or stopping point. Success claims require a successful exit and matching outputs, while a reviewer assesses whether those outputs support the claim.

- **Workflow** · `partial` · Command, exit status, comparisons, stopping point and success conditions are checked. Inspect environment choice, minimality and failure explanation.
- **Completion** · `partial` · Records identify an attempt and constrain success. Ask the reader whether its outputs support the stated claim.
- **Failure** · `partial` · Exit status alone cannot justify success. Matching an easy artifact may still be misreported as a headline result.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L156) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L156) · `./sema --library agent-skills coverage ResearchRunEvidence`

**Related skills**  [DocumentedResearchReproduction](#documentedresearchreproduction)

[lllllllama/rigorpilot-skills / minimal-run-and-audit](https://github.com/lllllllama/rigorpilot-skills/blob/47036640f38e06095a97fa35ffefb699df76288b/skills/minimal-run-and-audit/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L156)

### UserInterviewGuide

`UserInterviewGuide#6d58` · Write an interview guide around a product decision and its competing explanations. [user-interview-guide]

Clarify what the team needs to learn and how it will use the answer. Reuse existing research to identify uncertainties, then formulate neutral questions about a participant's actual experiences. Add probes that can distinguish plausible explanations and order them into a usable session.

**Completion**  A moderator can conduct the session from the guide and connect its questions to the decision under study.

**Common failure**  Leading questions invite agreement with the proposed feature while leaving the underlying need unexplored.

**Try this**  Take a question about a proposed feature and ask what answer would weaken the case for building it. If the wording assumes a need, ask about the last time the participant faced the problem.

**Caller judgment**  Session time is finite, so you choose which uncertainties the guide leaves out.

**Rattle check · judgment**  Checks that the decision is stated, every question traces to it, probes exist and a neutrality review left no question flagged as leading. Whether a moderator could run a useful session from the guide is a human judgment.

- **Workflow** · `partial` · The stated decision, question links, probes and neutrality review are checked. Inspect experience focus, order and use of previous research separately.
- **Completion** · `partial` · Questions and probes have a stated purpose. The moderator still has to assess flow and usability.
- **Failure** · `partial` · Leading questions flagged by review fail. Wording that escaped that review can still invite agreement.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L176) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L176) · `./sema --library agent-skills coverage UserInterviewGuide`

[uxpilot-ai/user-interview-skill / user-interview-guide](https://github.com/uxpilot-ai/user-interview-skill/blob/7f550e1019bf35375cfa7ff704e35481d4e0268e/skills/user-interview-guide/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L176)

### VersionMatchedSources

`VersionMatchedSources#0293` · Ground a library integration in documentation for the versions the project actually uses. [source-driven-development]

Read the dependency declarations and determine the installed versions. Check official documentation or source for the specific interfaces and migration notes. Implement the supported behavior, cite the relevant sections and flag conflicts the sources leave unresolved.

**Completion**  A reviewer can follow each consequential API choice to a first-party reference that applies to the project's version.

**Common failure**  A valid example from the latest release can silently rely on an option missing in the pinned dependency.

**Try this**  Take one option from your implementation and look for it in the pinned version's reference. A citation to the latest docs page proves nothing about the installed release.

**Caller judgment**  You rule on whether an unresolved conflict between sources blocks the work or ships flagged.

**Rattle check · assisted**  Checks installed versions were read, each consequential API choice cites an applicable first-party reference and unresolved conflicts were flagged. A reviewer identifies consequential choices and confirms the references support the implementation.

- **Workflow** · `partial` · Installed versions, first-party coverage and conflict flags are required. Inspect migration notes and the actual implementation separately.
- **Completion** · `partial` · Each choice has a reported version-specific citation. Test whether a reader can reach a passage supporting that particular choice.
- **Failure** · `partial` · A latest-only reference fails the version criterion. Misapplied examples within a matching reference still need inspection.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L177) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L177) · `./sema --library agent-skills coverage VersionMatchedSources`

[addyosmani/agent-skills / source-driven-development](https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/source-driven-development/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L177)

## Testing

[AccessibleInterfaceAudit](#accessibleinterfaceaudit) · [BehaviorTestSlices](#behaviortestslices) · [CompletionEvidence](#completionevidence) · [GoogleAgentEvaluation](#googleagentevaluation) · [RedGreenRefactor](#redgreenrefactor) · [RegressionFeedbackLoop](#regressionfeedbackloop) · [RootCauseComparison](#rootcausecomparison)

### AccessibleInterfaceAudit

`AccessibleInterfaceAudit#4534` · Test an existing interface with automated checks and the ways people actually navigate it. [accessibility-engineering]

Run an automated audit over the relevant states. Walk the same flows by keyboard and with a named browser and screen-reader pairing, including focus changes and dynamic messaging. Fix the underlying markup or interaction and repeat the affected checks.

**Completion**  The audit records the tested states and assistive technology, and the corrected flow works through the affected interaction.

**Common failure**  A clean automated scan can coexist with a dialog that traps focus or fails to announce a change.

**Try this**  Open the dialog by keyboard, close it and note where focus lands. Focus dropped at the page top can pass a scan yet strand a keyboard user.

**Caller judgment**  Naming the browser and screen-reader pairing that represents real users is your call.

**Rattle check · assisted**  Count distinct audited states also walked by keyboard and by screen reader. Require a recorded pairing and no open failure after recheck. Review interaction depth, target choice and user experience.

- **Workflow** · `partial` · Both walks must include the audited states. Check the original flows, test methods, repairs and depth of rechecking.
- **Completion** · `partial` · Require the pairing, both reported walks and zero recorded open failures. Independently confirm the state identifiers and corrected behavior.
- **Failure** · `partial` · A reported focus or announcement failure must be resolved. A superficial walk can miss it entirely.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L1) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L1) · `./sema --library agent-skills coverage AccessibleInterfaceAudit`

[addyosmani/agent-skills / accessibility-engineering](https://github.com/addyosmani/agent-skills/blob/e997ac5b9a74eab332d5e9793bb38a38c8cfdd74/skills/accessibility-engineering/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L1)

### BehaviorTestSlices

`BehaviorTestSlices#2255` · Grow a feature one observable behavior at a time through agreed public interfaces. [tdd]

Agree on the interfaces worth testing and what they can observe. Choose an expected result from a worked example or requirement. Observe one test fail for the missing behavior, add just enough code to pass it, and repeat with the next slice. The upstream skill also refers to [TwoAxisCodeReview](#twoaxiscodereview), [DeepModuleDesign](#deepmoduledesign).

**Completion**  The new test fails with the feature absent, passes with it present, and continues to work when internals move.

**Common failure**  Computing the expected answer with the production algorithm lets the same defect appear on both sides of the assertion.

**Try this**  Rename a private helper. If the test breaks, check whether it relied on implementation details. Trace its expected value back to an independent example.

**Caller judgment**  Choose a small observable behavior that makes the next test meaningful.

**Rattle check · assisted**  Checks each slice has an expectation from an example or requirement and a test that failed then passed. A reviewer assesses independence from internals, especially where no internal change was tried.

- **Workflow** · `partial` · Outcome pairs, expectation sources and reported breakages constrain the test. Check the failure reason, interface choice and change size.
- **Completion** · `partial` · Every slice had a failing then passing test and no reported internal breakage. Check why it failed and whether internals ever moved.
- **Failure** · `partial` · An example or requirement is required. That example may itself have been computed by the production algorithm.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L25) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L25) · `./sema --library agent-skills coverage BehaviorTestSlices`

[mattpocock/skills / tdd](https://github.com/mattpocock/skills/blob/6f7f7831a625f040a8e06a0e7954826b87ce775a/skills/engineering/tdd/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L25)

### CompletionEvidence

`CompletionEvidence#2564` · Tie each success claim to a current observation that would detect the relevant failure. [verification-before-completion]

State the claim and choose a check that directly demonstrates it. Run the complete check on the current state. Read its exit status and results, then report the outcome using only the evidence obtained.

**Completion**  The reported claim identifies a current check whose result covers the claimed behavior.

**Common failure**  A green linter can be cited as proof of a successful build even though it never executed the build.

**Try this**  Ask what the check would print if the claim were false. Test results from before your last edit would look the same, so they describe an earlier state.

**Caller judgment**  Limit the claim to what the current check demonstrates and state what remains untested.

**Rattle check · assisted**  For each claim require a completed check on the current state, the observed result and a match between the claimed target and the target actually tested. A reviewer must establish that the check can discriminate the claimed behavior.

- **Workflow** · `partial` · Check cited current runs, observed results and coverage of the stated targets. Inspect relevance, exit status, completeness and adverse cases.
- **Completion** · `partial` · Each claimed target needs a corresponding current run. Check whether the observed outcome warrants the actual statement.
- **Failure** · `partial` · A lint-only run cannot cover a build target. Reconstruct the correspondence from the commands, outputs and claim rather than trusting their labels.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L33) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L33) · `./sema --library agent-skills coverage CompletionEvidence`

[obra/superpowers / verification-before-completion](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/verification-before-completion/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L33)

### GoogleAgentEvaluation

`GoogleAgentEvaluation#ebb7` · Evaluate an agent on repeatable examples and use failures to guide changes. [google-agents-cli-eval]

Start with a dataset of representative requests and metrics aligned to the task. Run the evaluation to generate responses and grade them. Inspect individual failed cases, change one relevant behavior and compare results against the same dataset.

**Completion**  The report identifies the dataset, metric and concrete cases that improved or regressed.

**Common failure**  A rising overall score can hide regressions on a small but important class of requests.

**Try this**  Split the score by request type. An average that rose from eighty to eighty-five can conceal refund requests falling from five passes out of five to two.

**Caller judgment**  You choose which small class of requests matters enough to block a change on its own.

**Rattle check · assisted**  Checks the same named dataset and metric were used for both runs and changed cases are identified with their direction. A reviewer judges representativeness and which regressions matter.

- **Workflow** · `partial` · Comparable runs and named changes are required. No test establishes representativeness, failure analysis or a single implementation change.
- **Completion** · `checked` · The dataset and metric are named and each changed case needs identification and direction.
- **Failure** · `partial` · A regression in a reported case needs a direction. The aggregate for a particular request class may still be hidden.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L70) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L70) · `./sema --library agent-skills coverage GoogleAgentEvaluation`

**Related skills**  [GoogleAgentDevelopment](#googleagentdevelopment) · [GoogleAgentScaffolding](#googleagentscaffolding) · [GoogleAgentTelemetry](#googleagenttelemetry)

[google/agents-cli / google-agents-cli-eval](https://github.com/google/agents-cli/blob/ea7a3c9003d11514c5ba5a46a7ceaffb333e5b76/skills/google-agents-cli-eval/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L70)

### RedGreenRefactor

`RedGreenRefactor#f135` · Build a behavior from a failing test, then simplify the implementation while preserving the result. [test-driven-development]

Write a small test for the next behavior and observe the expected missing-behavior failure. Implement the smallest change that satisfies it, rerun the checks and refactor with the tests passing. Repeat for the next behavior.

**Completion**  Each added behavior has a check seen failing for the intended reason before the implementation made it pass.

**Common failure**  A test added after implementation may pass from its first run even when it never exercised the intended branch.

**Try this**  Read the red failure message before writing code. A missing import and a missing behavior both turn the test red, and only the second tells you anything.

**Caller judgment**  How small the next behavior should be is your choice, and it sets the size of every step.

**Rattle check · assisted**  Checks each added behavior had a check that failed for the missing behavior before implementation and passed afterward, with passing final checks. A reviewer verifies the failure reason and test coverage.

- **Workflow** · `partial` · Before and after outcomes are required per behavior. Test size, change minimality and refactoring steps still need review.
- **Completion** · `checked` · Every added behavior needs the intended failure before implementation and success of the same check afterward.
- **Failure** · `partial` · A behavior covered only by a late passing test fails. An extra late test can coexist with a proper failing witness.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L145) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L145) · `./sema --library agent-skills coverage RedGreenRefactor`

[obra/superpowers / test-driven-development](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/test-driven-development/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L145)

### RegressionFeedbackLoop

`RegressionFeedbackLoop#8eef` · Reduce a functional defect to a fast, repeatable observation before changing code. [diagnosing-bugs]

Create a small test, replay or fixture that exposes the reported behavior. Minimize the case and predict what evidence would distinguish the likely causes. Inspect one discriminating boundary, fix the supported cause and retain a regression check.

**Completion**  The original compact case fails on the old code and passes after the fix, with temporary instrumentation removed.

**Common failure**  Changing multiple variables between runs can make an intermittent failure disappear without explaining it.

**Try this**  Run the same case on the original revision and the fixed revision in separate clean checkouts. If both pass, check whether the failure is intermittent or the setup differs.

**Caller judgment**  Which boundary to inspect first is your bet about what best separates the likely causes.

**Rattle check · mechanical**  Checks the same retained case reproduced the failure on the old revision and passed every run on the fixed one, with temporary probes removed. A reviewer judges whether the fix addresses the cause.

- **Workflow** · `partial` · The same case must fail before, pass after and survive cleanup. Inspect hypotheses and the cause of the improvement separately.
- **Completion** · `checked` · A recorded original failure, all corrected runs passing on the same case and no leftover probes satisfy the replay requirement.
- **Failure** · `partial` · Holding the case constant removes one source of drift. Other changes and intermittent behavior remain unmeasured.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L146) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L146) · `./sema --library agent-skills coverage RegressionFeedbackLoop`

[mattpocock/skills / diagnosing-bugs](https://github.com/mattpocock/skills/blob/6f7f7831a625f040a8e06a0e7954826b87ce775a/skills/engineering/diagnosing-bugs/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L146)

### RootCauseComparison

`RootCauseComparison#6d35` · Locate the cause of an ordinary software failure by comparing evidence from failing and working paths. [systematic-debugging]

Reproduce the symptom and inspect the data crossing component boundaries. Compare the failing path with a working example, name one causal hypothesis and change one variable to test it. Protect the supported fix with a regression check. The upstream skill also refers to [RedGreenRefactor](#redgreenrefactor), [CompletionEvidence](#completionevidence).

**Completion**  The hypothesis explains the observed difference, and the corrected path passes the previously failing check.

**Common failure**  Stacking fixes after each failed guess destroys the ability to attribute the result to one change.

**Try this**  Ask whether the hypothesis also explains why the working path works. A cause that would break both paths equally cannot account for only one of them failing.

**Caller judgment**  You choose which working example is close enough to the failure for a fair comparison.

**Rattle check · assisted**  Confirms the check failed before the change and passes after it, with a working example compared, one hypothesis named and one variable changed. A reviewer judges whether that hypothesis explains the difference.

- **Workflow** · `partial` · A before and after check brackets one variable and one hypothesis with a working comparison. Boundary data and regression protection need review.
- **Completion** · `partial` · A check recovers and a hypothesis is present. The explanation still has to distinguish the failing and working paths.
- **Failure** · `partial` · Several variables fail the count. Repeated edits to the same variable or earlier guesses outside the window may be hidden.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L162) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L162) · `./sema --library agent-skills coverage RootCauseComparison`

[obra/superpowers / systematic-debugging](https://github.com/obra/superpowers/blob/22f0b463e7a5e579904dd6211a520321035526f7/skills/systematic-debugging/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L162)

## Web development

[BrowserPerformanceAudit](#browserperformanceaudit) · [CloudflareWorkerReview](#cloudflareworkerreview) · [ConvexComponentBoundary](#convexcomponentboundary) · [ConvexLocalPrototype](#convexlocalprototype) · [DurableObjectCoordination](#durableobjectcoordination) · [ExpoNativeDevelopmentBuild](#exponativedevelopmentbuild) · [FirebaseAuthentication](#firebaseauthentication) · [FirebaseCrashReporting](#firebasecrashreporting) · [FirebaseRemoteConfiguration](#firebaseremoteconfiguration) · [ReactComponentComposition](#reactcomponentcomposition) · [ReactNativeListPerformance](#reactnativelistperformance) · [ReactPerformanceReview](#reactperformancereview) · [ReactViewContinuity](#reactviewcontinuity) · [StripeIntegrationSelection](#stripeintegrationselection)

### BrowserPerformanceAudit

`BrowserPerformanceAudit#80ce` · Trace a slow web page to a measured bottleneck. [web-perf]

Capture a representative page-load trace and inspect its largest visible element, layout shifts and critical requests. Relate the slow interval to a resource or code path. Make one targeted change and compare a second trace under the same conditions.

**Completion**  The report identifies the measurement conditions, the affected metric and the evidence for the proposed fix.

**Common failure**  Comparing traces with different cache or network conditions can reverse the apparent effect.

**Try this**  Repeat the same load before and after the change. If ordinary variation could explain the improvement, collect more samples before claiming a speedup.

**Caller judgment**  You define a representative load, including the device, the network and whether the cache starts warm.

**Rattle check · assisted**  For one change compare recorded conditions, including device, network and initial cache state. Require before and after traces and a named metric. Review the actual profiles, workload and variability independently.

- **Workflow** · `partial` · Check traces, the device, network and initial cache state, one change and a named metric. Review workload and attribution separately.
- **Completion** · `partial` · Recorded conditions and traces supply context. No test links the proposed fix to the measured interval.
- **Failure** · `partial` · Require explicit evidence for these three conditions. Verify the actual trace metadata and inspect other sources of variation.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L27) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L27) · `./sema --library agent-skills coverage BrowserPerformanceAudit`

[cloudflare/skills / web-perf](https://github.com/cloudflare/skills/blob/ff191de7d903788eceaf516a514ae7d3b56b924a/skills/web-perf/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L27)

### CloudflareWorkerReview

`CloudflareWorkerReview#61e7` · Review a Worker using its configured runtime and bindings. [workers-best-practices]

Read the compatibility date, dependencies and generated binding types. Trace each request through I/O, response streaming and background promises. Verify uncertain API behavior against the matching platform documentation and test inside a Workers-compatible runtime.

**Completion**  The reviewed handler has correct binding types and its response and background work complete under the configured runtime.

**Common failure**  A test that runs only in Node can pass with APIs or lifecycle behavior absent from Workers.

**Try this**  Find a handler that starts a log write and returns without anything holding that promise. The response looks correct while the background work may never complete.

**Caller judgment**  Which API behaviors are uncertain enough to check against the matching documentation is a reviewer's judgment.

**Rattle check · assisted**  Checks expected responses and background completions during runtime tests, binding types and documentation lookups for flagged APIs. A reviewer checks the configured runtime and whether work can be lost on other paths.

- **Workflow** · `partial` · Runtime tests, binding comparison, background completions and flagged documentation checks are represented. Inspect dates, dependencies and request paths.
- **Completion** · `partial` · Confirm runtime settings and actual lifetimes. With zero observed background promises, the test says nothing about an unvisited handler that starts a write.
- **Failure** · `checked` · A Node-only run supplies no Workers runtime tests.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L31) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L31) · `./sema --library agent-skills coverage CloudflareWorkerReview`

[cloudflare/skills / workers-best-practices](https://github.com/cloudflare/skills/blob/ff191de7d903788eceaf516a514ae7d3b56b924a/skills/workers-best-practices/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L31)

### ConvexComponentBoundary

`ConvexComponentBoundary#a375` · Extract reusable Convex functionality behind a small application-facing API. [convex-create-component]

Decide which tables and operations the component should own. Put the schema and functions inside that boundary, expose a narrow client interface and pass application-specific identity or configuration explicitly. Integrate it once from a host app and test across the boundary.

**Completion**  The host can use the feature through its public functions without depending on the component's private tables.

**Common failure**  Leaking internal table IDs into application code couples every consumer to the component's storage layout.

**Try this**  Imagine renaming a table inside the component. If any host file would need editing, the boundary is a folder convention and the API is wider than it looks.

**Caller judgment**  Ownership is the open question, namely which tables move into the component and which stay with the host.

**Rattle check · assisted**  Checks that the host calls the component's public functions, touches none of its private tables and passes tests that cross the boundary. Which tables the component should own is a design decision for the reviewer.

- **Workflow** · `partial` · Public calls, private references and boundary tests are counted. The ownership choice, interface width and explicit configuration need review.
- **Completion** · `partial` · A host uses public functions and passes observed boundary tests. Check whether those tests exercise the entire intended feature.
- **Failure** · `partial` · Direct private references fail. A public response may still expose opaque storage IDs that the host depends on.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L36) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L36) · `./sema --library agent-skills coverage ConvexComponentBoundary`

[convex/agent-skills / convex-create-component](https://github.com/convex/agent-skills/blob/603f4920e15334e26614dcdca44816a4007ee255/skills/convex-create-component/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L36)

### ConvexLocalPrototype

`ConvexLocalPrototype#e818` · Start a minimal local Next.js application backed by a Convex development deployment. [convex-quickstart]

Select the upstream quickstart template for the idea. Run its setup recipe once and capture the backend and web development URLs. Open the generated app, check the basic flow and agree on the first feature to add.

**Completion**  The app loads locally, reaches its development backend and the initial scaffold runs without duplicate setup.

**Common failure**  Repeating a successful setup recipe creates an extra project or deployment.

**Try this**  Write a distinctive test value through the local app and verify it directly in the intended development backend. A reload could serve cached data.

**Caller judgment**  You name the first feature to add, ideally the smallest one that would test the idea.

**Rattle check · mechanical**  Checks one setup run with no duplicate deployments, local loading and distinct test values written through the app and found in the intended development backend. A reviewer chooses the first feature.

- **Workflow** · `partial` · Checks setup, deployment count, local load and backend values. Template choice, URL capture and feature agreement need review.
- **Completion** · `checked` · One setup run loads the app locally and each distinct app test value must be found in the target backend.
- **Failure** · `checked` · A repeat run or duplicate deployment blocks acceptance even when data reaches the right backend.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L37) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L37) · `./sema --library agent-skills coverage ConvexLocalPrototype`

[convex/agent-skills / convex-quickstart](https://github.com/convex/agent-skills/blob/603f4920e15334e26614dcdca44816a4007ee255/skills/convex-quickstart/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L37)

### DurableObjectCoordination

`DurableObjectCoordination#ccbd` · Coordinate related operations through one persistent Cloudflare object. [durable-objects]

Choose the unit of coordination and give each instance a stable identity. Bind the object class, configure its migration and keep persistent state in object storage. Exercise repeated requests to the same identity and independent requests to different identities.

**Completion**  Requests for the same unit observe its persisted state and another unit has independent state.

**Common failure**  A single global object for unrelated users serializes the entire application.

**Try this**  A counter held in an instance field passes every repeated request until the object is evicted. Check that the value read back comes from object storage.

**Caller judgment**  You choose the unit of coordination, trading stricter ordering within it against throughput across it.

**Rattle check · mechanical**  Checks a changed numeric value survives eviction on repeated requests while a second identity with a distinct value stays unchanged. A reviewer chooses the unit of coordination and assesses untested interleavings.

- **Workflow** · `partial` · The eviction and second-identity experiment tests persistence and isolation. Inspect bindings, migrations and storage use separately.
- **Completion** · `partial` · The changed value survives eviction and another value stays fixed. Two samples cannot establish independence under other interleavings.
- **Failure** · `partial` · A cross-identity overwrite fails. A single serialized object can still keep two values separate.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L52) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L52) · `./sema --library agent-skills coverage DurableObjectCoordination`

[cloudflare/skills / durable-objects](https://github.com/cloudflare/skills/blob/ff191de7d903788eceaf516a514ae7d3b56b924a/skills/durable-objects/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L52)

### ExpoNativeDevelopmentBuild

`ExpoNativeDevelopmentBuild#f2a1` · Test native changes in an Expo development client on the target platform. [expo-dev-client]

Identify native modules or configuration absent from Expo Go. Set up the development build profile, produce a client for the intended device or simulator and connect it to the running development server. Rebuild after changing native dependencies.

**Completion**  The installed development client loads the project and exercises the native capability on the target platform.

**Common failure**  Reloading JavaScript cannot add a missing native module to an already-built client.

**Try this**  If a native module is missing after a JavaScript reload, check whether the installed client includes it. Rebuild with the dependency and exercise the feature again.

**Caller judgment**  You weigh whether a simulator suffices or the capability demands a physical device.

**Rattle check · mechanical**  Checks that the installed client loads the project, contains required native modules and ran the capability on target after the latest native dependency change. A reviewer decides whether a simulator suffices.

- **Workflow** · `partial` · The installed client, modules and dependency freshness are checked. Inspect configuration choices, build profile and server connection separately.
- **Completion** · `checked` · Project loading and a native capability run on the intended target are both required.
- **Failure** · `checked` · Missing required modules or dependencies changed since the build cannot be rescued by a JavaScript reload.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L55) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L55) · `./sema --library agent-skills coverage ExpoNativeDevelopmentBuild`

[expo/skills / expo-dev-client](https://github.com/expo/skills/blob/c5e536273b6b4a7a3ad5dd9d74b6098c15138b21/plugins/expo/skills/expo-dev-client/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L55)

### FirebaseAuthentication

`FirebaseAuthentication#c06c` · Connect a Firebase client to its enabled identity provider. [firebase-auth-basics]

Select the project's registered app and enable the intended sign-in provider. Configure the client SDK and observe authentication-state changes. Connect rules to the authenticated UID and exercise sign-in, sign-out and access to another user's data. The upstream skill also refers to [FirebaseProjectSetup](#firebaseprojectsetup).

**Completion**  The client observes the expected identity and protected records are accessible only to the intended user.

**Common failure**  A successful sign-in screen can mask rules that expose another user's records.

**Try this**  Use two test accounts and synthetic records. Confirm the owner can read a protected record and that fresh requests from the other account and a signed-out client fail.

**Caller judgment**  You define which records belong to which user, since rules can only enforce an ownership model you chose.

**Rattle check · mechanical**  Checks the expected identity and fresh reads of the same protected test record, requiring owner access and explicit permission denials for other and signed-out clients. A reviewer chooses records representative of ownership policy.

- **Workflow** · `partial` · Identity and three sets of read outcomes are checked. SDK setup, provider selection and rules wiring need inspection.
- **Completion** · `partial` · The test identity and observed owner, non-owner and signed-out outcomes must agree. Coverage is confined to the sampled protected record.
- **Failure** · `partial` · A successful read by another account fails in the sample. Exposure of a different record could still be missed.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L59) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L59) · `./sema --library agent-skills coverage FirebaseAuthentication`

[firebase/agent-skills / firebase-auth-basics](https://github.com/firebase/agent-skills/blob/99954a30898bb5ddc8152ee10e124dc3b4106bf7/skills/firebase-auth-basics/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L59)

### FirebaseCrashReporting

`FirebaseCrashReporting#5b93` · Verify crash collection for a registered application. [firebase-crashlytics]

Select the platform-specific Crashlytics setup for the registered app and configure its SDK and build integration. Generate a deliberate test event in a development build and check that Crashlytics reports it for the expected app version. Inspect its stack and any contextual keys. The upstream skill also refers to [FirebaseProjectSetup](#firebaseprojectsetup).

**Completion**  A test event is visible for the correct version with a usable stack trace.

**Common failure**  A build without usable symbols reports a crash that is difficult to locate in source.

**Try this**  A test crash can appear promptly yet sit under last month's version number. Confirm the event's version matches the build you just made before trusting the pipeline.

**Caller judgment**  Which contextual keys earn a place is your call, weighing diagnostic value against what users would want recorded.

**Rattle check · assisted**  Checks the event appears for the tested application and build with identifiable application frames. A reviewer judges whether the trace and contextual information suffice for diagnosis.

- **Workflow** · `partial` · Event visibility, build identity and application frames are checked. Inspect SDK integration, event origin and contextual keys independently.
- **Completion** · `partial` · The correct build must show at least one identifiable application frame. Decide whether it locates the fault.
- **Failure** · `partial` · A completely unidentifiable application stack fails. Partial symbols can still omit the failing function.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L60) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L60) · `./sema --library agent-skills coverage FirebaseCrashReporting`

[firebase/agent-skills / firebase-crashlytics](https://github.com/firebase/agent-skills/blob/99954a30898bb5ddc8152ee10e124dc3b4106bf7/skills/firebase-crashlytics/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L60)

### FirebaseRemoteConfiguration

`FirebaseRemoteConfiguration#ae97` · Roll out a client setting via Firebase Remote Config. [firebase-remote-config-basics]

Set an in-app default and choose the parameter type and targeting condition. Integrate fetching and activation at a point that avoids surprising the user. Publish a reviewed template version and verify both a matching client and a client that receives the default. The upstream skill also refers to [FirebaseProjectSetup](#firebaseprojectsetup).

**Completion**  The intended cohort sees the new value and a fresh or offline client keeps a usable default.

**Common failure**  Fetching a value without activating it makes a successful request look like a failed rollout.

**Try this**  Start a fresh install offline and inspect the parameter before any fetch. Confirm the screen uses the intended in-app default.

**Caller judgment**  The moment of activation is your choice, weighing fresher values against a screen that changes under the user.

**Rattle check · mechanical**  Checks reviewed and published template versions agree, tested cohort clients receive the new value and clients tested before the first fetch retain the default. A reviewer judges default usability and activation timing.

- **Workflow** · `partial` · Template version, cohort outcome and prefetch default are covered. Review type selection, targeting and when activation occurs.
- **Completion** · `partial` · Test clients must show the expected values. Check that the default is usable and that the sample represents the cohort.
- **Failure** · `partial` · The cohort must have the new value. The report does not separate a fetch from activation or show the screen state.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L64) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L64) · `./sema --library agent-skills coverage FirebaseRemoteConfiguration`

[firebase/agent-skills / firebase-remote-config-basics](https://github.com/firebase/agent-skills/blob/99954a30898bb5ddc8152ee10e124dc3b4106bf7/skills/firebase-remote-config-basics/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L64)

### ReactComponentComposition

`ReactComponentComposition#e2b1` · Replace a tangle of React component flags with composable parts. [vercel-composition-patterns]

List the supported variants and identify the state they actually share. Lift shared behavior into a provider or parent, then expose explicit variants and composable child parts. Migrate representative call sites and compare their rendered behavior.

**Completion**  Each supported variant is expressible through the public API without contradictory flag combinations.

**Common failure**  A new layer of abstraction can hide the same branching logic while making every call site harder to understand.

**Try this**  Try to write the old nonsense combination, such as a compact layout that is also expanded. In a good redesign that sentence cannot be typed through the public API.

**Caller judgment**  You must declare which variants are truly supported and which flag combinations were accidents.

**Rattle check · mechanical**  Checks that every declared variant can be written through the public API, no contradictory combination is accepted and migrated call sites render as before. It cannot say which variants deserve support or whether call sites read more easily.

- **Workflow** · `partial` · Public variants, contradictory cases and migrated render behavior are checked. Inspect state ownership and child composition separately.
- **Completion** · `partial` · Every declared variant must be expressible and tested contradictions must fail. Unexamined combinations remain possible.
- **Failure** · `unchecked` · No input measures branching complexity or the work required to understand each call.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L138) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L138) · `./sema --library agent-skills coverage ReactComponentComposition`

[vercel-labs/agent-skills / vercel-composition-patterns](https://github.com/vercel-labs/agent-skills/blob/5a37a6329fbad3666c3207392a6a7c0110e92efb/skills/composition-patterns/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L138)

### ReactNativeListPerformance

`ReactNativeListPerformance#3d86` · Diagnose scrolling and rendering costs in a React Native screen. [vercel-react-native-skills]

Start with a representative long list and profile scrolling on a target device. Check virtualization, row identity, changing props and image sizing. Apply the most relevant list or animation rule and compare the same interaction again.

**Completion**  Scroll behavior improves on the measured device without missing, stale or incorrectly recycled items.

**Common failure**  Testing with a short list on a desktop simulator hides device-side memory and rendering costs.

**Try this**  Scroll fast to the bottom and back, then check that row 500 shows its own image. Smooth scrolling with a neighbour's avatar in the wrong row is a regression.

**Caller judgment**  You choose which device stands for your users, since a fast phone can hide the problem.

**Rattle check · assisted**  Checks a lower scroll cost, such as dropped frames, on the same device and sequence with each sampled row present and current. A reviewer judges the metric and device and checks for unsampled regressions.

- **Workflow** · `partial` · Comparable scrolling, lower measured cost and sampled row correctness are checked. Inspect list length, virtualization and cause separately.
- **Completion** · `partial` · Cost must fall and every sampled row retain its own current content. Other rows may still be recycled incorrectly.
- **Failure** · `partial` · A run outside the chosen device fails. No field distinguishes a short list or an unrepresentative target.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L139) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L139) · `./sema --library agent-skills coverage ReactNativeListPerformance`

[vercel-labs/agent-skills / vercel-react-native-skills](https://github.com/vercel-labs/agent-skills/blob/5a37a6329fbad3666c3207392a6a7c0110e92efb/skills/react-native-skills/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L139)

### ReactPerformanceReview

`ReactPerformanceReview#45a6` · Prioritize React performance work by its effect on the user-visible path. [vercel-react-best-practices]

Trace the route's data dependencies and start independent requests concurrently. Inspect large client imports and unnecessary server-to-client payloads before tuning component renders. Compare the request waterfall and bundle measurements after the change.

**Completion**  The intended content appears with fewer avoidable waits or less transferred code under comparable conditions.

**Common failure**  Memoizing tiny components can leave the sequential requests that dominate load time untouched.

**Try this**  Trace three independent requests. If each starts only after the previous one finishes, try starting them together and compare when the page becomes usable.

**Caller judgment**  You decide which route and which user-visible moment the measurements should protect.

**Rattle check · assisted**  Checks intended content appears with fewer identified avoidable waits or fewer transferred code bytes under comparable conditions. A reviewer determines which dependencies can safely run concurrently and what visible outcome needs protecting.

- **Workflow** · `partial` · Content, waits and transferred bytes are compared under fixed conditions. Trace inspection, concurrency safety and optimization order require review.
- **Completion** · `checked` · With intended content under comparable conditions, either fewer avoidable waits or fewer transferred code bytes suffices. The other metric may worsen.
- **Failure** · `partial` · Unchanged waits are visible. A byte reduction can still pass with every sequential request intact.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L140) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L140) · `./sema --library agent-skills coverage ReactPerformanceReview`

[vercel-labs/agent-skills / vercel-react-best-practices](https://github.com/vercel-labs/agent-skills/blob/5a37a6329fbad3666c3207392a6a7c0110e92efb/skills/react-best-practices/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L140)

### ReactViewContinuity

`ReactViewContinuity#a31d` · Use a view transition to communicate continuity between React states. [vercel-react-view-transitions]

Identify the object or relationship the animation should explain. Mark the relevant boundary or shared element, use a stable identity on both sides and trigger the change through a supported transition. Verify the destination state with transitions enabled and disabled.

**Completion**  The same visual object is identifiable across the transition and navigation still works without the effect.

**Common failure**  Reusing one transition name for multiple visible elements makes the browser unable to pair them reliably.

**Try this**  Show the transition to someone who has never seen the app. If they cannot say which list item became the detail view, the motion is decoration.

**Caller judgment**  The caller picks the single object or relationship worth explaining and lets everything else change without ceremony.

**Rattle check · assisted**  Checks each tracked identity appears on exactly one visible element on each side and navigation reaches the destination with and without transitions. A viewer judges whether the motion communicates continuity.

- **Workflow** · `partial` · Visibility, uniqueness and both navigation paths are checked. Which object matters and how the transition is triggered need review.
- **Completion** · `partial` · One visible element per identity on each side supports continuity. Only a viewer can judge whether it reads as the same object.
- **Failure** · `checked` · A tracked transition name reused across visible elements fails the uniqueness requirement.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L141) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L141) · `./sema --library agent-skills coverage ReactViewContinuity`

[vercel-labs/agent-skills / vercel-react-view-transitions](https://github.com/vercel-labs/agent-skills/blob/5a37a6329fbad3666c3207392a6a7c0110e92efb/skills/react-view-transitions/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L141)

### StripeIntegrationSelection

`StripeIntegrationSelection#2590` · Choose and test a Stripe integration for a concrete payment flow. [stripe-best-practices]

Identify whether the flow is a one-time checkout, saved payment method, subscription or marketplace. Read the matching reference for the selected integration and establish SDK and API versions. Implement a representative customer journey in an isolated Stripe sandbox and verify the resulting Stripe objects.

**Completion**  The objects and payment state in the sandbox match the selected customer journey.

**Common failure**  A successful initial payment can hide an integration that does not support later renewals or off-session collection.

**Try this**  For a subscription test, compare the sandbox payment and subscription states with the intended first charge and renewal schedule.

**Caller judgment**  You classify the flow honestly, since a future subscription treated as a one-time checkout selects the wrong reference.

**Rattle check · mechanical**  Checks sandbox objects and payment state against the selected journey, including expected schedules or later outcomes. A reviewer confirms the journey represents the integration needed.

- **Workflow** · `partial` · Sandbox states, objects and expected later events are checked. Inspect journey choice, version and reference selection separately.
- **Completion** · `checked` · In the isolated run all expected objects must be in their requested states and the payment must match the selected journey.
- **Failure** · `partial` · Expected later events need matching schedules or results. A schedule alone cannot show successful collection and omitted renewals go untested.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L171) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L171) · `./sema --library agent-skills coverage StripeIntegrationSelection`

[stripe/ai / stripe-best-practices](https://github.com/stripe/ai/blob/d4b19a989bf12bdbd4d42de1f9bfd3aec56fd9da/skills/stripe-best-practices/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L171)

## Writing

[CollectWritingFragments](#collectwritingfragments) · [DevelopAnArticle](#developanarticle) · [FacilitatedDocumentDraft](#facilitateddocumentdraft)

### CollectWritingFragments

`CollectWritingFragments#9141` · Gather usable raw material with the author while the shape of an article is still undecided. [writing-fragments]

Listen for concrete scenes, examples, phrases or names in the author's account. Preserve promising fragments in one working file as the discussion develops. Reread it before appending so the author's intervening edits survive.

**Completion**  The author recognizes the material and can select from distinct examples or phrases in a later drafting session.

**Common failure**  Forcing an outline early can discard a vivid example because its place in the eventual argument is still unclear.

**Try this**  Read three saved fragments back to the author. If each could illustrate the same point interchangeably, the file holds one example in three wordings.

**Caller judgment**  Verify the wording against the source. Decide which details to preserve in the author’s own words.

**Rattle check · judgment**  Checks saved fragments against the source, a reread before each append and survival of intervening edits. The author judges whether the fragments are distinct and recognizable.

- **Workflow** · `partial` · Every saved item gets a source check, every append a reread and every intervening edit must survive. Inspect source selection and file organization.
- **Completion** · `partial` · A checked fragment may still be unrecognizable to the author or repeat another example.
- **Failure** · `unchecked` · No input records discarded material or when an outline was imposed.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L32) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L32) · `./sema --library agent-skills coverage CollectWritingFragments`

[mattpocock/skills / writing-fragments](https://github.com/mattpocock/skills/blob/6f7f7831a625f040a8e06a0e7954826b87ce775a/skills/in-progress/writing-fragments/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L32)

### DevelopAnArticle

`DevelopAnArticle#6216` · Turn collected source material into an article whose opening and paragraph order serve a chosen reader. [writing-shape]

Agree on what the audience knows, then show different openings with genuinely different theses. Select one with the author and use the raw material to answer the reader's next question. Add each agreed block in place, introducing any idea that later paragraphs need.

**Completion**  A reader with the agreed starting knowledge can follow the argument from opening to conclusion without missing a concept.

**Common failure**  Choosing an opening for its wording alone can leave the remaining material committed to a different thesis.

**Try this**  Ask a reader to state the thesis supported by the body. If it differs from the opening’s promise, identify where the argument changes direction.

**Caller judgment**  You still choose whether a strong fragment serving a rejected thesis gets cut or reshaped.

**Rattle check · judgment**  Checks audience agreement, distinct opening theses, the author's selection and inclusion of the agreed blocks. A reader must judge whether the body supports that thesis and introduces necessary concepts in time.

- **Workflow** · `partial` · Agreed audience, different theses, author selection and block inclusion are required. No test follows the reader's questions or concept order.
- **Completion** · `partial` · Starting knowledge is agreed. A reader must still try to follow the argument and identify missing steps.
- **Failure** · `partial` · Different theses are offered for a choice. The author's reason and the body's actual thesis are outside the inputs.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L48) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L48) · `./sema --library agent-skills coverage DevelopAnArticle`

[mattpocock/skills / writing-shape](https://github.com/mattpocock/skills/blob/6f7f7831a625f040a8e06a0e7954826b87ce775a/skills/in-progress/writing-shape/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L48)

### FacilitatedDocumentDraft

`FacilitatedDocumentDraft#314a` · Coach a subject-matter expert through a document that another person must use to make a decision. [bmad-facilitate]

Read the available material and choose a template that matches the document's purpose. Confirm the intended reader and stakes with the expert. Work through the required sections, preserving decisions and explicitly marking unsettled assumptions. Review the assembled document for gaps and settle anything that would block its reader.

**Completion**  Required sections contain grounded material or an explicit open question, and the reader can identify their next action.

**Common failure**  Filling a silent gap with plausible prose can turn an unmade decision into apparent policy.

**Try this**  Trace a sentence that sounds like a settled decision to the expert’s confirmation or a source. Mark it as open if neither supports it.

**Caller judgment**  The expert rules on which open questions must close before the reader can act.

**Rattle check · assisted**  Checks section coverage, sources for settled statements, a named next action and no outstanding blockers. The expert identifies blockers and a reader judges whether the action is clear.

- **Workflow** · `partial` · Audience, section coverage, traced statements, blockers and next action are represented. Review template choice and the quality of the grounding.
- **Completion** · `partial` · Sections and statements must be accounted for and the action named. A reader may still be unable to act.
- **Failure** · `partial` · A statement reported as settled needs a trace. The cited material could still be conjecture.

[Rule and specification](../../verification/rattle/skills/variants.jsonl#L56) · [Clause inputs](../../verification/rattle/skills/coverage.jsonl#L56) · `./sema --library agent-skills coverage FacilitatedDocumentDraft`

[bmad-code-org/bmad-method / bmad-facilitate](https://github.com/bmad-code-org/bmad-method/blob/e435a22574fe55722841086e5566420178b98df3/skills/core-tools/bmad-facilitate/SKILL.md) · [Full card and identity](../../libraries/agent-skills/cards.jsonl#L56)
