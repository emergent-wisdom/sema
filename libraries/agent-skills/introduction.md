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
| [SkillEvaluationLoop](#skillevaluationloop) | [SelectiveAidEvaluation](vocabulary-design.md#selectiveaidevaluation3794) | A tool or checklist can help when used and still activate on the wrong tasks. Compare paired outcomes separately from missed and unwanted activations. |
| [DesignDecisionInterview](#designdecisioninterview) | [DependencyOrderedInterview](vocabulary-design.md#dependencyorderedinterview6920) | In a design review or a service intake, an earlier choice can remove a later option. Set the dependent answer aside when its premise changes. |
| [AnalyticsEventDiscovery](#analyticseventdiscovery), [AnalyticsInstrumentationPlan](#analyticsinstrumentationplan), [EventMeasurementPlan](#eventmeasurementplan) | [AttemptOutcomeAccounting](vocabulary-design.md#attemptoutcomeaccounting53a4) | Two success records refer to one request. A second request still needs an outcome. |
| [AnimationFrameBudget](#animationframebudget), [BrowserPerformanceAudit](#browserperformanceaudit), [ReactNativeListPerformance](#reactnativelistperformance), [ReactPerformanceReview](#reactperformancereview), [MeasuredPerformanceChange](#measuredperformancechange) | [CostBreakdownTest](vocabulary-design.md#costbreakdownteste817) | Faster packing saves no delivery time if a parallel approval still takes longer. Measure both the part and the whole. |
| [ArchitectureOpportunityReview](#architectureopportunityreview), [DeepModuleDesign](#deepmoduledesign) | [DecisionRedistributionTest](vocabulary-design.md#decisionredistributiontest6124) | After removing a central desk, who now decides whether each exception qualifies? Count new decisions at every affected team. |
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
