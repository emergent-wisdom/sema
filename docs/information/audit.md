# Vocabulary Audit Report

All audits below are **advisory**. Heuristic audits generate false positives; use this report as a starting point for manual review, not as a correctness gate.

## Hash validity (stored sema_id matches content)

Source: `sema.audit.hash_validity` (ok)

```text
Checking hash validity for 643 patterns (canonicalization v3)...

All 643 hashes valid.
```

## Missing or short fields

Source: `sema.audit.missing_or_short` (ok)

```text
Auditing 643 patterns in data/vocabulary...
✅ No issues found.
```

## Graph structure (orphans, cycles, metadata, duplicates)

Source: `sema.audit.graph` (ok)

```text
Loading graph...
Graph loaded with 2872 nodes and 5258 edges.
Checking for orphaned patterns...
Checking for orphaned components...
Checking for missing metadata...
Checking for hierarchy cycles...
Checking for duplicate names...

Audit Complete. Found 0 structural problems.

No structural problems found.
```

## Contract-field coverage (invariants / pre / post)

Source: `sema.audit.rigor` (ok)

```text
{
  "total": 643,
  "with_invariants": 617,
  "with_preconditions": 183,
  "with_postconditions": 201,
  "with_all_contract_fields": 171,
  "without_explicit_contracts": 25
}

Sample patterns without explicit contracts (review only; omission may be intentional):
- Axiom
- Backoff
- Category
- Datum
- Meta
- Prompt
- Sequence
- System
- FeatureFlag
- CognitiveBias
- Entropy
- Refine
- Branch
- Role
- Event
```

## Potential missing dependency links

Source: `sema.audit.missing_links` (ok)

```text
🔍 Scanning data/vocabulary for missing links...
Loaded 643 patterns.

Found 382 potential missing links.

🔹 AbsenceEvidence
   ❓ Mentions 'Silence' but not linked.
🔹 AcceptSpec
   ❓ Mentions 'Result' but not linked.
   ❓ Mentions 'Spec' but not linked.
🔹 Act
   ❓ Mentions 'Permission' but not linked.
🔹 AdversarialProof
   ❓ Mentions 'RedTeam' but not linked.
🔹 Aesthetics
   ❓ Mentions 'State' but not linked.
🔹 Agent
   ❓ Mentions 'Goal' but not linked.
🔹 AgentSandbox
   ❓ Mentions 'Resource' but not linked.
🔹 Almostnot
   ❓ Mentions 'Compare' but not linked.
🔹 AnchorDrop
   ❓ Mentions 'Check' but not linked.
🔹 Anomaly
   ❓ Mentions 'Datum' but not linked.
🔹 AntifragileInversion
   ❓ Mentions 'Compare' but not linked.
🔹 Askwiden
   ❓ Mentions 'Compare' but not linked.
🔹 Assumption
   ❓ Mentions 'State' but not linked.
🔹 AtomicBid
   ❓ Mentions 'Bid' but not linked.
   ❓ Mentions 'Permission' but not linked.
🔹 AttemptOutcomeAccounting
   ❓ Mentions 'State' but not linked.
🔹 BackwardChain
   ❓ Mentions 'Check' but not linked.
   ❓ Mentions 'Goal' but not linked.
   ❓ Mentions 'Work' but not linked.
🔹 BayesUpdate
   ❓ Mentions 'State' but not linked.
🔹 BeamSearch
   ❓ Mentions 'Search' but not linked.
🔹 Belongbend
   ❓ Mentions 'Compare' but not linked.
🔹 Bid
   ❓ Mentions 'State' but not linked.
🔹 BreadthGovernor
   ❓ Mentions 'Prioritize' but not linked.
🔹 Budget
   ❓ Mentions 'Resource' but not linked.
🔹 Callshort
   ❓ Mentions 'Trait' but not linked.
🔹 Canonseal
   ❓ Mentions 'Compare' but not linked.
   ❓ Mentions 'Novelty' but not linked.
   ❓ Mentions 'Score' but not linked.
🔹 CausalBarrier
   ❓ Mentions 'Event' but not linked.
🔹 Certaintyclap
   ❓ Mentions 'Award' but not linked.
   ❓ Mentions 'Compare' but not linked.
   ❓ Mentions 'Score' but not linked.
🔹 ChainOfThought
   ❓ Mentions 'Chain' but not linked.
   ❓ Mentions 'Step' but not linked.
   ❓ Mentions 'Think' but not linked.
🔹 ChannelCheck
   ❓ Mentions 'Check' but not linked.
🔹 ClosureConservationCheck
   ❓ Mentions 'Check' but not linked.
   ❓ Mentions 'Conservation' but not linked.
🔹 Combine
   ❓ Mentions 'Result' but not linked.
🔹 CombinedPermissionCheck
   ❓ Mentions 'Check' but not linked.
🔹 Complexitytax
   ❓ Mentions 'Compare' but not linked.
🔹 ConceptAnchor
   ❓ Mentions 'Check' but not linked.
🔹 Condition
   ❓ Mentions 'Boolean' but not linked.
🔹 ConfidenceCalibrate
   ❓ Mentions 'Compare' but not linked.
   ❓ Mentions 'State' but not linked.
🔹 ConfusedDeputy
   ❓ Mentions 'Prompt' but not linked.
🔹 ConsensusFinder
   ❓ Mentions 'State' but not linked.
🔹 Consentrenew
   ❓ Mentions 'Silence' but not linked.
🔹 Constraint
   ❓ Mentions 'Resource' but not linked.
🔹 Context
   ❓ Mentions 'Agent' but not linked.
   ❓ Mentions 'Budget' but not linked.
🔹 Costeer
   ❓ Mentions 'Silence' but not linked.
🔹 CounterfactualAnchor
   ❓ Mentions 'Compare' but not linked.
🔹 Creative
   ❓ Mentions 'Novelty' but not linked.
   ❓ Mentions 'Value' but not linked.
🔹 Criteria
   ❓ Mentions 'State' but not linked.
🔹 Critique
   ❓ Mentions 'Feedback' but not linked.
🔹 Crossborn
   ❓ Mentions 'Compare' but not linked.
🔹 Crystallize
   ❓ Mentions 'Check' but not linked.
🔹 CurriculumReplay
   ❓ Mentions 'Compare' but not linked.
🔹 Cyclic
   ❓ Mentions 'Topology' but not linked.
🔹 DeclaredInputReplay
   ❓ Mentions 'Judge' but not linked.
🔹 Decompose
   ❓ Mentions 'State' but not linked.
🔹 DecompositionGate
   ❓ Mentions 'Judge' but not linked.
🔹 DeepResearch
   ❓ Mentions 'Plan' but not linked.
   ❓ Mentions 'Search' but not linked.
🔹 Delegate
   ❓ Mentions 'Work' but not linked.
🔹 DepthGovernor
   ❓ Mentions 'Entropy' but not linked.
🔹 DesignArchitect
   ❓ Mentions 'Agent' but not linked.
   ❓ Mentions 'State' but not linked.
🔹 Dialectic
   ❓ Mentions 'Budget' but not linked.
🔹 Disband
   ❓ Mentions 'Quorum' but not linked.
🔹 Discover
   ❓ Mentions 'State' but not linked.
🔹 DissentSeek
   ❓ Mentions 'State' but not linked.
🔹 Distance
   ❓ Mentions 'Identity' but not linked.
   ❓ Mentions 'Metric' but not linked.
🔹 DriftWatch
   ❓ Mentions 'Compare' but not linked.
   ❓ Mentions 'Monitor' but not linked.
🔹 EditBoundaryCheck
   ❓ Mentions 'Check' but not linked.
🔹 Elect
   ❓ Mentions 'Check' but not linked.
   ❓ Mentions 'Result' but not linked.
🔹 Eliminate
   ❓ Mentions 'Falsification' but not linked.
🔹 EmpathySim
   ❓ Mentions 'Reason' but not linked.
🔹 EmpiricalTest
   ❓ Mentions 'Compare' but not linked.
   ❓ Mentions 'State' but not linked.
🔹 EpistemicCascade
   ❓ Mentions 'Prioritize' but not linked.
🔹 ErrorCostAsymmetry
   ❓ Mentions 'Probability' but not linked.
🔹 EthicalReasoningProtocol
   ❓ Mentions 'Value' but not linked.
🔹 EventReact
   ❓ Mentions 'Event' but not linked.
🔹 ExchangeRate
   ❓ Mentions 'State' but not linked.
🔹 ExecutionManifest
   ❓ Mentions 'State' but not linked.
🔹 ExpandContractMigration
   ❓ Mentions 'Contract' but not linked.
🔹 Expansive
   ❓ Mentions 'Compare' but not linked.
🔹 ExperienceSharding
   ❓ Mentions 'Agent' but not linked.
🔹 Experiment
   ❓ Mentions 'Compare' but not linked.
🔹 ExpiringToken
   ❓ Mentions 'Check' but not linked.
🔹 ExtendedThinking
   ❓ Mentions 'Budget' but not linked.
🔹 Feedback
   ❓ Mentions 'Noise' but not linked.
🔹 Fermi
   ❓ Mentions 'State' but not linked.
🔹 FinalizedIntervalRead
   ❓ Mentions 'Estimate' but not linked.
🔹 FirstPrinciples
   ❓ Mentions 'State' but not linked.
🔹 ForecastAlignment
   ❓ Mentions 'Compare' but not linked.
🔹 Forest
   ❓ Mentions 'Topology' but not linked.
   ❓ Mentions 'Tree' but not linked.
🔹 FractalIntelligence
   ❓ Mentions 'Feedback' but not linked.
🔹 FrameError
   ❓ Mentions 'Solver' but not linked.
🔹 FreshReaderTest
   ❓ Mentions 'Compare' but not linked.
🔹 Futurestretch
   ❓ Mentions 'Compare' but not linked.
🔹 GenealogicalTrace
   ❓ Mentions 'Compare' but not linked.
🔹 GeneralProblemSolvingProtocol
   ❓ Mentions 'State' but not linked.
🔹 Generalize
   ❓ Mentions 'State' but not linked.
🔹 Global
   ❓ Mentions 'System' but not linked.
🔹 Goal
   ❓ Mentions 'State' but not linked.
🔹 Gradient
   ❓ Mentions 'Vector' but not linked.
🔹 GraphOfThought
   ❓ Mentions 'DAG' but not linked.
   ❓ Mentions 'Think' but not linked.
🔹 Greet
   ❓ Mentions 'Agent' but not linked.
   ❓ Mentions 'Protocol' but not linked.
🔹 HackDetect
   ❓ Mentions 'Compare' but not linked.
🔹 HeldRelease
   ❓ Mentions 'Oracle' but not linked.
🔹 HindsightBlock
   ❓ Mentions 'Judge' but not linked.
🔹 HolographicShard
   ❓ Mentions 'Check' but not linked.
🔹 HumanEmulatorProtocol
   ❓ Mentions 'Decompose' but not linked.
🔹 HypothesisLadder
   ❓ Mentions 'Build' but not linked.
🔹 Hysteresis
   ❓ Mentions 'Compare' but not linked.
🔹 Induction
   ❓ Mentions 'State' but not linked.
🔹 IntentGap
   ❓ Mentions 'Compare' but not linked.
   ❓ Mentions 'Judge' but not linked.
🔹 InternalConsistency
   ❓ Mentions 'State' but not linked.
🔹 Invert
   ❓ Mentions 'Solution' but not linked.
🔹 Labelloop
   ❓ Mentions 'Correlation' but not linked.
🔹 LatentAttachment
   ❓ Mentions 'Vector' but not linked.
🔹 LateralOptimization
   ❓ Mentions 'Score' but not linked.
   ❓ Mentions 'Search' but not linked.
🔹 LeadingIndicatorTest
   ❓ Mentions 'Check' but not linked.
   ❓ Mentions 'Compare' but not linked.
🔹 Leapdebt
   ❓ Mentions 'Work' but not linked.
🔹 Leapsettle
   ❓ Mentions 'State' but not linked.
🔹 LeastToMost
   ❓ Mentions 'Combine' but not linked.
🔹 Limitlisten
   ❓ Mentions 'Measurement' but not linked.
🔹 LivedProof
   ❓ Mentions 'State' but not linked.
🔹 LocalizedLearning
   ❓ Mentions 'Feedback' but not linked.
🔹 Lossprint
   ❓ Mentions 'Compare' but not linked.
   ❓ Mentions 'State' but not linked.
🔹 MECE
   ❓ Mentions 'Refine' but not linked.
🔹 ManifestPlanning
   ❓ Mentions 'Chain' but not linked.
   ❓ Mentions 'ExecutionManifest' but not linked.
   ❓ Mentions 'FrameSpec' but not linked.
   ❓ Mentions 'State' but not linked.
🔹 MarginalValueRule
   ❓ Mentions 'Compare' but not linked.
   ❓ Mentions 'Estimate' but not linked.
🔹 Meaningpause
   ❓ Mentions 'State' but not linked.
🔹 MechanisticDesignProposal
   ❓ Mentions 'Correlation' but not linked.
   ❓ Mentions 'Dialectic' but not linked.
🔹 MemeticSeed
   ❓ Mentions 'Resource' but not linked.
🔹 MentalSim
   ❓ Mentions 'Simulation' but not linked.
🔹 MetaProtocols
   ❓ Mentions 'Meta' but not linked.
   ❓ Mentions 'Monitor' but not linked.
   ❓ Mentions 'Tree' but not linked.
🔹 MetricReading
   ❓ Mentions 'Metric' but not linked.
🔹 MonitorReport
   ❓ Mentions 'State' but not linked.
🔹 MonotonicCounter
   ❓ Mentions 'Value' but not linked.
🔹 Nestmap
   ❓ Mentions 'State' but not linked.
🔹 NormCheck
   ❓ Mentions 'Check' but not linked.
🔹 NormativeJudge
   ❓ Mentions 'Value' but not linked.
🔹 OODA
   ❓ Mentions 'Act' but not linked.
   ❓ Mentions 'Cyclic' but not linked.
   ❓ Mentions 'Observe' but not linked.
🔹 ObjectionWindow
   ❓ Mentions 'Check' but not linked.
🔹 Observe
   ❓ Mentions 'Actor' but not linked.
   ❓ Mentions 'State' but not linked.
🔹 OntologyHandshake
   ❓ Mentions 'State' but not linked.
🔹 OperationMappingCheck
   ❓ Mentions 'Check' but not linked.
   ❓ Mentions 'Compare' but not linked.
🔹 OpportunityCost
   ❓ Mentions 'Resource' but not linked.
   ❓ Mentions 'State' but not linked.
🔹 OptimisticSolver
   ❓ Mentions 'Actor' but not linked.
   ❓ Mentions 'Message' but not linked.
   ❓ Mentions 'Parallel' but not linked.
🔹 Oracle
   ❓ Mentions 'Act' but not linked.
🔹 OrchestrationLoop
   ❓ Mentions 'Artifact' but not linked.
   ❓ Mentions 'Check' but not linked.
   ❓ Mentions 'FailureTrace' but not linked.
   ❓ Mentions 'Interpret' but not linked.
   ❓ Mentions 'Loop' but not linked.
   ❓ Mentions 'Plan' but not linked.
   ❓ Mentions 'Problem' but not linked.
   ❓ Mentions 'Rollout' but not linked.
   ❓ Mentions 'Solution' but not linked.
🔹 Outcome
   ❓ Mentions 'Result' but not linked.
🔹 OutputGuard
   ❓ Mentions 'Check' but not linked.
🔹 Overlap
   ❓ Mentions 'Check' but not linked.
🔹 PURE
   ❓ Mentions 'Combine' but not linked.
   ❓ Mentions 'Expansive' but not linked.
   ❓ Mentions 'Judge' but not linked.
   ❓ Mentions 'Parsimony' but not linked.
   ❓ Mentions 'Realizable' but not linked.
🔹 PUREBrainstorming
   ❓ Mentions 'PURE' but not linked.
🔹 PURECheck
   ❓ Mentions 'PURE' but not linked.
🔹 PUREOptimization
   ❓ Mentions 'Combine' but not linked.
   ❓ Mentions 'PURE' but not linked.
   ❓ Mentions 'Synthesis' but not linked.
🔹 Parallelize
   ❓ Mentions 'Combine' but not linked.
🔹 PathwayMemory
   ❓ Mentions 'Compare' but not linked.
🔹 PatternDiscovery
   ❓ Mentions 'Compare' but not linked.
   ❓ Mentions 'Gate' but not linked.
   ❓ Mentions 'Search' but not linked.
🔹 PerformanceSignal
   ❓ Mentions 'Feedback' but not linked.
   ❓ Mentions 'Problem' but not linked.
🔹 PermissionEscalate
   ❓ Mentions 'State' but not linked.
🔹 Plateauturn
   ❓ Mentions 'Check' but not linked.
🔹 PolymorphicSolver
   ❓ Mentions 'Feedback' but not linked.
   ❓ Mentions 'Solver' but not linked.
🔹 Prioritize
   ❓ Mentions 'Score' but not linked.
🔹 Probe
   ❓ Mentions 'Result' but not linked.
   ❓ Mentions 'Sandbox' but not linked.
   ❓ Mentions 'Verification' but not linked.
🔹 ProblemFramer
   ❓ Mentions 'Reframe' but not linked.
🔹 PromiseGraph
   ❓ Mentions 'Check' but not linked.
   ❓ Mentions 'DAG' but not linked.
🔹 ProphetFanOut
   ❓ Mentions 'Branch' but not linked.
🔹 ProtoPack
   ❓ Mentions 'Prototype' but not linked.
   ❓ Mentions 'State' but not linked.
🔹 Protocol
   ❓ Mentions 'Spec' but not linked.
🔹 Quorum
   ❓ Mentions 'Compare' but not linked.
🔹 ReAct
   ❓ Mentions 'Goal' but not linked.
🔹 Reachsense
   ❓ Mentions 'State' but not linked.
🔹 Realizable
   ❓ Mentions 'Resource' but not linked.
🔹 RealizationProtocol
   ❓ Mentions 'ExecutionManifest' but not linked.
   ❓ Mentions 'Outcome' but not linked.
   ❓ Mentions 'RolloutManifest' but not linked.
   ❓ Mentions 'Value' but not linked.
🔹 Reason
   ❓ Mentions 'Combine' but not linked.
🔹 Reasonbridge
   ❓ Mentions 'State' but not linked.
🔹 ReceptivityGate
   ❓ Mentions 'FailureTrace' but not linked.
   ❓ Mentions 'Feedback' but not linked.
   ❓ Mentions 'Gate' but not linked.
   ❓ Mentions 'Solver' but not linked.
   ❓ Mentions 'Verification' but not linked.
🔹 RecursionDive
   ❓ Mentions 'DAG' but not linked.
   ❓ Mentions 'DepthGovernor' but not linked.
   ❓ Mentions 'MarginalValueRule' but not linked.
🔹 RedTeam
   ❓ Mentions 'Goal' but not linked.
🔹 ReferenceIntegrityCheck
   ❓ Mentions 'Check' but not linked.
   ❓ Mentions 'Compare' but not linked.
🔹 Refine
   ❓ Mentions 'Critique' but not linked.
🔹 RegimeSense
   ❓ Mentions 'Compare' but not linked.
   ❓ Mentions 'Score' but not linked.
🔹 RegretMinimization
   ❓ Mentions 'Compare' but not linked.
   ❓ Mentions 'State' but not linked.
🔹 RequestFraming
   ❓ Mentions 'FrameSpec' but not linked.
🔹 Resonate
   ❓ Mentions 'Feedback' but not linked.
🔹 Responsibility
   ❓ Mentions 'Monitor' but not linked.
   ❓ Mentions 'State' but not linked.
🔹 Result
   ❓ Mentions 'Solver' but not linked.
🔹 Reversibility
   ❓ Mentions 'Condition' but not linked.
🔹 ReversibilityCheck
   ❓ Mentions 'Check' but not linked.
🔹 RigorousSolver
   ❓ Mentions 'Feedback' but not linked.
   ❓ Mentions 'Gate' but not linked.
   ❓ Mentions 'System' but not linked.
   ❓ Mentions 'Verification' but not linked.
🔹 Ripplelag
   ❓ Mentions 'Sequence' but not linked.
🔹 Risk
   ❓ Mentions 'Probability' but not linked.
🔹 Rollout
   ❓ Mentions 'Audit' but not linked.
   ❓ Mentions 'Canary' but not linked.
🔹 RolloutWatch
   ❓ Mentions 'Observe' but not linked.
   ❓ Mentions 'Rollout' but not linked.
🔹 RootSolver
   ❓ Mentions 'Budget' but not linked.
   ❓ Mentions 'Reframe' but not linked.
   ❓ Mentions 'SolverTree' but not linked.
🔹 Roundtrace
   ❓ Mentions 'Compare' but not linked.
   ❓ Mentions 'Noise' but not linked.
🔹 Sandbox
   ❓ Mentions 'Resource' but not linked.
🔹 ScopeFreeze
   ❓ Mentions 'Lock' but not linked.
🔹 Select
   ❓ Mentions 'Result' but not linked.
🔹 SelfReminder
   ❓ Mentions 'State' but not linked.
🔹 SemanticTabu
   ❓ Mentions 'State' but not linked.
🔹 Situfit
   ❓ Mentions 'Check' but not linked.
   ❓ Mentions 'Judge' but not linked.
🔹 Skeleton
   ❓ Mentions 'Parallel' but not linked.
🔹 SocraticLoop
   ❓ Mentions 'Budget' but not linked.
🔹 Solver
   ❓ Mentions 'Feedback' but not linked.
🔹 SolverDecomposition
   ❓ Mentions 'Contract' but not linked.
   ❓ Mentions 'Solver' but not linked.
🔹 SolverManifest
   ❓ Mentions 'Constraint' but not linked.
🔹 SolverTree
   ❓ Mentions 'Budget' but not linked.
   ❓ Mentions 'DAG' but not linked.
🔹 SomaticMarker
   ❓ Mentions 'System' but not linked.
🔹 SpecBinding
   ❓ Mentions 'Ledger' but not linked.
🔹 SpecIntentCheck
   ❓ Mentions 'Check' but not linked.
   ❓ Mentions 'Validate' but not linked.
🔹 SpectralTune
   ❓ Mentions 'Compare' but not linked.
🔹 SpotAudit
   ❓ Mentions 'Compare' but not linked.
🔹 State
   ❓ Mentions 'System' but not linked.
🔹 StateAudit
   ❓ Mentions 'Audit' but not linked.
   ❓ Mentions 'Compare' but not linked.
🔹 Status
   ❓ Mentions 'Verification' but not linked.
🔹 SteelmanFirst
   ❓ Mentions 'SteelmanCheck' but not linked.
🔹 StepBack
   ❓ Mentions 'Work' but not linked.
🔹 Strategy
   ❓ Mentions 'State' but not linked.
🔹 StyleSpec
   ❓ Mentions 'State' but not linked.
🔹 Sunbound
   ❓ Mentions 'Compare' but not linked.
   ❓ Mentions 'Estimate' but not linked.
🔹 SunkCostIgnore
   ❓ Mentions 'Compare' but not linked.
🔹 Sunsetkind
   ❓ Mentions 'Check' but not linked.
🔹 SurplusBound
   ❓ Mentions 'System' but not linked.
🔹 SurvivorCorrect
   ❓ Mentions 'State' but not linked.
🔹 Synthesis
   ❓ Mentions 'Combine' but not linked.
🔹 TargetBinding
   ❓ Mentions 'Check' but not linked.
🔹 TaskLifecycle
   ❓ Mentions 'Heartbeat' but not linked.
   ❓ Mentions 'State' but not linked.
🔹 TemporalEnsembleForecasting
   ❓ Mentions 'Compare' but not linked.
🔹 TensionHold
   ❓ Mentions 'Tension' but not linked.
🔹 TieredAccess
   ❓ Mentions 'Metric' but not linked.
🔹 TimeboxThink
   ❓ Mentions 'Prioritize' but not linked.
🔹 ToolDiscovery
   ❓ Mentions 'Discover' but not linked.
🔹 ToolInvoke
   ❓ Mentions 'Actor' but not linked.
🔹 Topology
   ❓ Mentions 'Cyclic' but not linked.
   ❓ Mentions 'DAG' but not linked.
   ❓ Mentions 'Tree' but not linked.
🔹 TraceBelief
   ❓ Mentions 'Belief' but not linked.
🔹 Transition
   ❓ Mentions 'State' but not linked.
🔹 TranslationProxy
   ❓ Mentions 'Protocol' but not linked.
🔹 TriGate
   ❓ Mentions 'Permission' but not linked.
🔹 TruthseekingProtocol
   ❓ Mentions 'Check' but not linked.
🔹 UncertaintyMap
   ❓ Mentions 'Estimate' but not linked.
🔹 Understand
   ❓ Mentions 'Deep' but not linked.
🔹 UniqueHandle
   ❓ Mentions 'Work' but not linked.
🔹 UniversalSolverTree
   ❓ Mentions 'Agent' but not linked.
🔹 UptakeOverTimestamp
   ❓ Mentions 'Compare' but not linked.
   ❓ Mentions 'State' but not linked.
🔹 Valueprobe
   ❓ Mentions 'Criteria' but not linked.
   ❓ Mentions 'Novelty' but not linked.
🔹 Variable
   ❓ Mentions 'Identity' but not linked.
🔹 Verification
   ❓ Mentions 'Boolean' but not linked.
🔹 WhyClimb
   ❓ Mentions 'Compare' but not linked.
   ❓ Mentions 'Entropy' but not linked.
🔹 Wonderdwell
   ❓ Mentions 'Novelty' but not linked.
```

## Unlinked handle mentions

Source: `sema.audit.unlinked_mentions` (ok)

```text
Scanning 643 patterns for unlinked handle mentions...

⚠️  Abduction:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Criteria' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Hypothesis' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Rank' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
⚠️  AbsenceEvidence:
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Search' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Silence' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Absentseat:
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
⚠️  AcceptSpec:
   • Mentions 'Constraint' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Goal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solution' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solver' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Spec' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Act:
   • Mentions 'Actor' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Assessment' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Permission' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Reversibility' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ActionConvergence:
   • Mentions 'Act' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Rollout' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Actor:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'PURE' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Subject' (unlinked). Should it be '{{{ghost}}}'?
⚠️  AdversarialProof:
   • Mentions 'RedTeam' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Search' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Snapshot' (unlinked). Should it be '{{{ghost}}}'?
⚠️  AdversarialSteel:
   • Mentions 'Compromise' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Consensus' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Judge' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Proposal' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Aesthetics:
   • Mentions 'Measurement' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Score' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Agent:
   • Mentions 'Goal' (unlinked). Should it be '{{{ghost}}}'?
⚠️  AgentDiscover:
   • Mentions 'Criteria' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Aggregate:
   • Mentions 'Summary' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Almostnot:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  AmbiguityResolution:
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Analogysnap:
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  AnchorDrop:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Sign' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Anomaly:
   • Mentions 'Prompt' (unlinked). Should it be '{{{ghost}}}'?
⚠️  AntifragileInversion:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ArchiveServingFrontier:
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Gate' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Route' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solution' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Subject' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Artifact:
   • Mentions 'Risk' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solver' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Workflow' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Askwiden:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Assumption:
   • Mentions 'Chain' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Datum' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
⚠️  AtomicBid:
   • Mentions 'Audit' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Bid' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Permission' (unlinked). Should it be '{{{ghost}}}'?
⚠️  AttemptOutcomeAccounting:
   • Mentions 'Identity' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  AttentionMarkets:
   • Mentions 'Bid' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Queue' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Rank' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Audit:
   • Mentions 'Artifact' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Event' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Verification' (unlinked). Should it be '{{{ghost}}}'?
⚠️  AuditTrail:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Axiom:
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Backoff:
   • Mentions 'Defer' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Feedback' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Retry' (unlinked). Should it be '{{{ghost}}}'?
⚠️  BackwardChain:
   • Mentions 'Chain' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Route' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Ballot:
   • Mentions 'Proposal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Sequence' (unlinked). Should it be '{{{ghost}}}'?
⚠️  BaseRateInclude:
   • Mentions 'Estimate' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Probability' (unlinked). Should it be '{{{ghost}}}'?
⚠️  BeamSearch:
   • Mentions 'Search' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solution' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
⚠️  BearerToken:
   • Mentions 'Artifact' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Verification' (unlinked). Should it be '{{{ghost}}}'?
⚠️  BeliefTracking:
   • Mentions 'Belief' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Noise' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Probability' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Belongbend:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Falsification' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Bid:
   • Mentions 'Solver' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Bisect:
   • Mentions 'Search' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Blindmark:
   • Mentions 'Summary' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Boolean:
   • Mentions 'Status' (unlinked). Should it be '{{{ghost}}}'?
⚠️  BoundaryReview:
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
⚠️  BoundedTask:
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Brakefade:
   • Mentions 'Route' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Brakegrow:
   • Mentions 'Sign' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
⚠️  BreadthGovernor:
   • Mentions 'Prioritize' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Rank' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Select' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Break:
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Bubble:
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Snapshot' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Build:
   • Mentions 'Assumption' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Condition' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Plan' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Prototype' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Risk' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Burdenlight:
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Cache:
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Callshort:
   • Mentions 'Trait' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Canary:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Canonseal:
   • Mentions 'Break' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Criteria' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Novelty' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Option' (unlinked). Should it be '{{{ghost}}}'?
⚠️  CapacityPressure:
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Constraint' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Noise' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Resource' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Signal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Capacitylag:
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Card:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Identity' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Protocol' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Care:
   • Mentions 'Condition' (unlinked). Should it be '{{{ghost}}}'?
⚠️  CausalBarrier:
   • Mentions 'Cyclic' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Event' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Causation:
   • Mentions 'Act' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Variable' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Certaintyclap:
   • Mentions 'Award' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Chain:
   • Mentions 'Topology' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ChainOfThought:
   • Mentions 'Chain' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ChannelCheck:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Noise' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Silence' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Check:
   • Mentions 'Act' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Noise' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ChunkMerge:
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
⚠️  CircuitBreaker:
   • Mentions 'Probe' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Transition' (unlinked). Should it be '{{{ghost}}}'?
⚠️  CiteBack:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ClassificationReview:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ClosureConservationCheck:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Conservation' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Coflourish:
   • Mentions 'Option' (unlinked). Should it be '{{{ghost}}}'?
⚠️  CognitiveEcho:
   • Mentions 'Decompose' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Estimate' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Simulation' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
⚠️  CollaborativeWritingProtocol:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Refine' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Sequence' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Combine:
   • Mentions 'Identity' (unlinked). Should it be '{{{ghost}}}'?
⚠️  CombinedPermissionCheck:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Role' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Sequence' (unlinked). Should it be '{{{ghost}}}'?
⚠️  CommitmentDevice:
   • Mentions 'Constraint' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Option' (unlinked). Should it be '{{{ghost}}}'?
⚠️  CompatibilityCheck:
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Verification' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Compensate:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Assumption' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Retry' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Status' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Complexitytax:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
⚠️  CompositionEdge:
   • Mentions 'Overlap' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Role' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Synthesis' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Compress:
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Compromise:
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ComputeBudget:
   • Mentions 'Deep' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Meta' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Problem' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ConceptAnchor:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ConceptBlend:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ConceptualDecomposition:
   • Mentions 'Act' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Combine' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Overlap' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Route' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Search' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Tree' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Uncertain' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Workflow' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Condition:
   • Mentions 'Boolean' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ConditionalFeasibilityTest:
   • Mentions 'Plan' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ConfidenceCalibrate:
   • Mentions 'Act' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Noise' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ConfirmationBlock:
   • Mentions 'Search' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ConfoundedAttribution:
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ConfusedDeputy:
   • Mentions 'Handoff' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Prompt' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Trace' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Consensus:
   • Mentions 'Actor' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Protocol' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Conservation:
   • Mentions 'Probability' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Transition' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Constraint:
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Condition' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Nature' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Resource' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solution' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ConstraintFirst:
   • Mentions 'Constraint' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solution' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ConstructOntology:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Context:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ContextCompress:
   • Mentions 'Constraint' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ContextFirst:
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ContextSwitch:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Message' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Protocol' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'RuleSet' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Signal' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ContingencyPlan:
   • Mentions 'Assumption' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ContinuousResourceAuction:
   • Mentions 'Resource' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Contract:
   • Mentions 'Act' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ContrastClass:
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Cooldown:
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Queue' (unlinked). Should it be '{{{ghost}}}'?
⚠️  CorrectionSensitivityTest:
   • Mentions 'Judge' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Correctionwelcome:
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Correlation:
   • Mentions 'Causation' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  CostBreakdownTest:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Parallel' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Costeer:
   • Mentions 'Silence' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  CounterfactualAnchor:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Coursecandor:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Judge' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Creative:
   • Mentions 'Mode' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Novelty' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solution' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
⚠️  CreativeBlend:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Criteria' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Criteria:
   • Mentions 'Option' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Search' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Critique:
   • Mentions 'Artifact' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Feedback' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Critiquedrift:
   • Mentions 'Act' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Critique' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Crossborn:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Crossripening:
   • Mentions 'Parallel' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Crystallize:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Lock' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Noise' (unlinked). Should it be '{{{ghost}}}'?
⚠️  CumulativeCulture:
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
⚠️  CurriculumReplay:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Loop' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Cyclic:
   • Mentions 'Feedback' (unlinked). Should it be '{{{ghost}}}'?
⚠️  DAG:
   • Mentions 'Loop' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Dampen:
   • Mentions 'Feedback' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Loop' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Noise' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Signal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Datum:
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Decay:
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
⚠️  DecisionRedistributionTest:
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Trace' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  DeclaredInputReplay:
   • Mentions 'Equivalence' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Route' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Decompose:
   • Mentions 'Solution' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  DecompositionGate:
   • Mentions 'Assumption' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Gate' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Hypothesis' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Overlap' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Search' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Uncertain' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Deduction:
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Deep:
   • Mentions 'Search' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Tree' (unlinked). Should it be '{{{ghost}}}'?
⚠️  DeepResearch:
   • Mentions 'Plan' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Refine' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Search' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Defer:
   • Mentions 'Condition' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Rank' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Delegate:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Chain' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Verification' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  DeliberativeAlign:
   • Mentions 'Plan' (unlinked). Should it be '{{{ghost}}}'?
⚠️  DemographicTransition:
   • Mentions 'Sequence' (unlinked). Should it be '{{{ghost}}}'?
⚠️  DensityRatchet:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
⚠️  DependencyOrderedInterview:
   • Mentions 'Option' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Deploy:
   • Mentions 'Artifact' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Assumption' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
⚠️  DepthGovernor:
   • Mentions 'Entropy' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Plan' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
⚠️  DesignArchitect:
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  DetectorSelfTest:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Monitor' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Silence' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Dialectic:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Synthesis' (unlinked). Should it be '{{{ghost}}}'?
⚠️  DiminishingComplexityReturns:
   • Mentions 'Yield' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Disband:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Quorum' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Vote' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Discover:
   • Mentions 'Condition' (unlinked). Should it be '{{{ghost}}}'?
⚠️  DiscoveryProtocol:
   • Mentions 'Novelty' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Parallel' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Rank' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Search' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Disputelift:
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
⚠️  DissentSeek:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Robustness' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Search' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Dissentflatten:
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Dissentkeep:
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Route' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Distance:
   • Mentions 'Metric' (unlinked). Should it be '{{{ghost}}}'?
⚠️  DistinguishingTest:
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  DocumentedOverride:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Audit' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Exception' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Gate' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
⚠️  DogfoodFirst:
   • Mentions 'Problem' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Workflow' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Doubleloop:
   • Mentions 'Criteria' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Goal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Loop' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  DriftWatch:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Monitor' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Subject' (unlinked). Should it be '{{{ghost}}}'?
⚠️  EbbFlowSync:
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Echohollow:
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Echoverturn:
   • Mentions 'Novelty' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Edgehold:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
⚠️  EditBoundaryCheck:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Permission' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  EffectBarrier:
   • Mentions 'Parallel' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
⚠️  EffectDelayCheck:
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
⚠️  EjectionSeat:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Elect:
   • Mentions 'Chain' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Cooldown' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Plan' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Yield' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Eliminate:
   • Mentions 'Option' (unlinked). Should it be '{{{ghost}}}'?
⚠️  EmpathySim:
   • Mentions 'Simulation' (unlinked). Should it be '{{{ghost}}}'?
⚠️  EmpiricalTest:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Experiment' (unlinked). Should it be '{{{ghost}}}'?
⚠️  EndToEndIncrement:
   • Mentions 'Observe' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Endsettle:
   • Mentions 'Role' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  EntropyPump:
   • Mentions 'Break' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  EpistemicCalibrate:
   • Mentions 'Decay' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Event' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Probability' (unlinked). Should it be '{{{ghost}}}'?
⚠️  EpistemicCascade:
   • Mentions 'Prioritize' (unlinked). Should it be '{{{ghost}}}'?
⚠️  EpistemicROI:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Experiment' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Equilibrium:
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Equivalence:
   • Mentions 'Chain' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ErrorCostAsymmetry:
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Probability' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Estimate:
   • Mentions 'Resource' (unlinked). Should it be '{{{ghost}}}'?
⚠️  EthicalReasoningProtocol:
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Ledger' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Rank' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Score' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
⚠️  EvaluatorOptimizer:
   • Mentions 'Criteria' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Feedback' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Monitor' (unlinked). Should it be '{{{ghost}}}'?
⚠️  EventReact:
   • Mentions 'Event' (unlinked). Should it be '{{{ghost}}}'?
⚠️  EvidenceDependence:
   • Mentions 'Assumption' (unlinked). Should it be '{{{ghost}}}'?
⚠️  EvidenceUnderdetermination:
   • Mentions 'Belief' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Exception:
   • Mentions 'Anomaly' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Route' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Signal' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ExchangeRate:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ExecutionManifest:
   • Mentions 'Build' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Resource' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ExitCage:
   • Mentions 'Option' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Risk' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ExpandContractMigration:
   • Mentions 'Contract' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Deploy' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Gate' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Message' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Expansive:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Hypothesis' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ExperienceSharding:
   • Mentions 'Shard' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Experiment:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Variable' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ExplainBeacon:
   • Mentions 'Event' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ExploreExploit:
   • Mentions 'Lock' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Option' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ExponentialBackoff:
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Retry' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ExtendedThinking:
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Resource' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
⚠️  FabricSharding:
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  FailClosed:
   • Mentions 'Chain' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Permission' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Retry' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
⚠️  FailurePreservingReduction:
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Sequence' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Strategy' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
⚠️  FailureTrace:
   • Mentions 'Artifact' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Feedback' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Identity' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Trace' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Verification' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Falsification:
   • Mentions 'Assumption' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Hypothesis' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Measurement' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Farsimple:
   • Mentions 'Subject' (unlinked). Should it be '{{{ghost}}}'?
⚠️  FeatureFlag:
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Feedback:
   • Mentions 'Critique' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Loop' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Noise' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Signal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
⚠️  FeedbackSignal:
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Fermi:
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
⚠️  FinalizedIntervalRead:
   • Mentions 'Estimate' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Vote' (unlinked). Should it be '{{{ghost}}}'?
⚠️  FirstPrinciples:
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  FixPathTriage:
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Focalpeer:
   • Mentions 'Act' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Role' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ForecastAlignment:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Event' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Probability' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Forest:
   • Mentions 'Tree' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Formelt:
   • Mentions 'Decay' (unlinked). Should it be '{{{ghost}}}'?
⚠️  FractalIntelligence:
   • Mentions 'Combine' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Feedback' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Resource' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Tree' (unlinked). Should it be '{{{ghost}}}'?
⚠️  FrameError:
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Gate' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Problem' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Select' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solver' (unlinked). Should it be '{{{ghost}}}'?
⚠️  FrameSpec:
   • Mentions 'Contract' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Criteria' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Spec' (unlinked). Should it be '{{{ghost}}}'?
⚠️  FreeRiderProblem:
   • Mentions 'Solution' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
⚠️  FreshReaderTest:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Prompt' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Futureclaim:
   • Mentions 'Act' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Futurestretch:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Gainmark:
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Gardener:
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  GenealogicalTrace:
   • Mentions 'Belief' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Trace' (unlinked). Should it be '{{{ghost}}}'?
⚠️  GeneralProblemSolvingProtocol:
   • Mentions 'Feedback' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Problem' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Protocol' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solution' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Generalize:
   • Mentions 'Noise' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  GlacialVault:
   • Mentions 'Lock' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Global:
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Goal:
   • Mentions 'Criteria' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Goalweave:
   • Mentions 'Goal' (unlinked). Should it be '{{{ghost}}}'?
⚠️  GracefulDegradation:
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Identity' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Validate' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Gradient:
   • Mentions 'Vector' (unlinked). Should it be '{{{ghost}}}'?
⚠️  GraphOfThought:
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Greet:
   • Mentions 'Protocol' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Verification' (unlinked). Should it be '{{{ghost}}}'?
⚠️  GuaranteeTrial:
   • Mentions 'Proposal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
⚠️  HackDetect:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Handoff:
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Hearshift:
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Heartbeat:
   • Mentions 'Signal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  HeldRelease:
   • Mentions 'Chain' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Condition' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Oracle' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Verification' (unlinked). Should it be '{{{ghost}}}'?
⚠️  HeuristicSnap:
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Probability' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Score' (unlinked). Should it be '{{{ghost}}}'?
⚠️  HindsightBlock:
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Score' (unlinked). Should it be '{{{ghost}}}'?
⚠️  HolographicShard:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Global' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Goal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Shard' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Summary' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  HorizonReview:
   • Mentions 'Plan' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  HumanApprove:
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Event' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Gate' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Proposal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Risk' (unlinked). Should it be '{{{ghost}}}'?
⚠️  HumanEmulatorProtocol:
   • Mentions 'Compose' (unlinked). Should it be '{{{ghost}}}'?
⚠️  HypothesisEngine:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Criteria' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Falsification' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Hypothesis' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
⚠️  HypothesisLadder:
   • Mentions 'Probability' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Hysteresis:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Noise' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Signal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  IdempotentWrite:
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Retry' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Uncertain' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Identity:
   • Mentions 'Role' (unlinked). Should it be '{{{ghost}}}'?
⚠️  IdentityHandshake:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Verification' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Identitylag:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Assessment' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Belief' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Condition' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Incongruity:
   • Mentions 'Goal' (unlinked). Should it be '{{{ghost}}}'?
⚠️  InnovationDiffusion:
   • Mentions 'Route' (unlinked). Should it be '{{{ghost}}}'?
⚠️  InputGuard:
   • Mentions 'Constraint' (unlinked). Should it be '{{{ghost}}}'?
⚠️  IntentGap:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Interpret:
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
⚠️  InvariantFilter:
   • Mentions 'Message' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Invert:
   • Mentions 'Goal' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Jointscape:
   • Mentions 'Option' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Kairos:
   • Mentions 'Combine' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Signal' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Kinproxy:
   • Mentions 'Care' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Judge' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Labelloop:
   • Mentions 'Correlation' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Criteria' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Loop' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Labelsqueeze:
   • Mentions 'Category' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Ladderdrop:
   • Mentions 'Build' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Sign' (unlinked). Should it be '{{{ghost}}}'?
⚠️  LatentAttachment:
   • Mentions 'Card' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Search' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Vector' (unlinked). Should it be '{{{ghost}}}'?
⚠️  LatentWander:
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  LateralOptimization:
   • Mentions 'Problem' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solution' (unlinked). Should it be '{{{ghost}}}'?
⚠️  LatticeCommit:
   • Mentions 'Proposal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Sign' (unlinked). Should it be '{{{ghost}}}'?
⚠️  LayeredCheck:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Strategy' (unlinked). Should it be '{{{ghost}}}'?
⚠️  LazyConsensus:
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  LeadingIndicatorTest:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Leapdebt:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Leapsettle:
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  LeastToMost:
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Lensweave:
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Limitblur:
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Limitlisten:
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Measurement' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Localhinge:
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Route' (unlinked). Should it be '{{{ghost}}}'?
⚠️  LocalizedLearning:
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Decay' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Feedback' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Global' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Identity' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Metric' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Route' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Signal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solution' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solver' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Lock:
   • Mentions 'Resource' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Loop:
   • Mentions 'Mode' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Lossprint:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Lucence:
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  MECE:
   • Mentions 'Criteria' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Overlap' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Problem' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Refine' (unlinked). Should it be '{{{ghost}}}'?
⚠️  MalthusianTrap:
   • Mentions 'Transition' (unlinked). Should it be '{{{ghost}}}'?
⚠️  MandatoryAbstraction:
   • Mentions 'Problem' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Route' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Subject' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Topology' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Mandatune:
   • Mentions 'Permission' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ManifestPlanning:
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Chain' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Plan' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Sequence' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Workflow' (unlinked). Should it be '{{{ghost}}}'?
⚠️  MarginalValueRule:
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Estimate' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Risk' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
⚠️  MeaningChangeSweep:
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Search' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Variable' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Meaningpause:
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Measurement:
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
⚠️  MechanisticDesignProposal:
   • Mentions 'Chain' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Correlation' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Dialectic' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Novelty' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Proposal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
⚠️  MentalSim:
   • Mentions 'Feedback' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Plan' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Refine' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Simulation' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Meta:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Prompt' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Subject' (unlinked). Should it be '{{{ghost}}}'?
⚠️  MetaCheck:
   • Mentions 'Assumption' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  MetaPrompt:
   • Mentions 'Prompt' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Refine' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
⚠️  MetaProtocols:
   • Mentions 'Monitor' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solver' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Tree' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  MetamorphicTesting:
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Metric:
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
⚠️  MetricReading:
   • Mentions 'Condition' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Metricmirror:
   • Mentions 'Goal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Judge' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Metric' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  MintWhenFriction:
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Gate' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Mirrorbloom:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Subject' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Mode:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Monitor:
   • Mentions 'Loop' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Silence' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  MonitorReport:
   • Mentions 'Artifact' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Criteria' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Feedback' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Loop' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Morphproof:
   • Mentions 'Category' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Mosaicmap:
   • Mentions 'Goal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Summary' (unlinked). Should it be '{{{ghost}}}'?
⚠️  MutualInformation:
   • Mentions 'Correlation' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Entropy' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Estimate' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Variable' (unlinked). Should it be '{{{ghost}}}'?
⚠️  NegativeProof:
   • Mentions 'Snapshot' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Tree' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Verification' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Nestmap:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  NoiseInjection:
   • Mentions 'Loop' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Normance:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Uncertain' (unlinked). Should it be '{{{ghost}}}'?
⚠️  NormativeJudge:
   • Mentions 'Assessment' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Judge' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Novelty:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Nuancefilter:
   • Mentions 'Message' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Nucleate:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Metric' (unlinked). Should it be '{{{ghost}}}'?
⚠️  OODA:
   • Mentions 'Loop' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Observe' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Option' (unlinked). Should it be '{{{ghost}}}'?
⚠️  OathBind:
   • Mentions 'Audit' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ObjectionWindow:
   • Mentions 'Actor' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Permission' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Queue' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Observe:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Noise' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  OntologyAdapt:
   • Mentions 'Datum' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
⚠️  OperationMappingCheck:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  OpportunityCost:
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Resource' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Search' (unlinked). Should it be '{{{ghost}}}'?
⚠️  OptimalStop:
   • Mentions 'Condition' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
⚠️  OptimisticSolver:
   • Mentions 'Feedback' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Message' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Problem' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Optimize:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Constraint' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Problem' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Rank' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Search' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Option:
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Oracle:
   • Mentions 'Act' (unlinked). Should it be '{{{ghost}}}'?
⚠️  OrchestrationLoop:
   • Mentions 'Artifact' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'FailureTrace' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Feedback' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Loop' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Plan' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Problem' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Rollout' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Sequence' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solution' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Transition' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  OsmoticFilter:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Gate' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Probe' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Tension' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Outcome:
   • Mentions 'Event' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Noise' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Simulation' (unlinked). Should it be '{{{ghost}}}'?
⚠️  OutputGuard:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Overlap:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Select' (unlinked). Should it be '{{{ghost}}}'?
⚠️  PURE:
   • Mentions 'Break' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Combine' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Expansive' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Judge' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Parsimony' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Realizable' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Subject' (unlinked). Should it be '{{{ghost}}}'?
⚠️  PUREBrainstorming:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Proposal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Subject' (unlinked). Should it be '{{{ghost}}}'?
⚠️  PURECheck:
   • Mentions 'Snapshot' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Subject' (unlinked). Should it be '{{{ghost}}}'?
⚠️  PUREOptimization:
   • Mentions 'Combine' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Score' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Select' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Synthesis' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Parallel:
   • Mentions 'Branch' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Contract' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Parallelize:
   • Mentions 'Combine' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Option' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Parallel' (unlinked). Should it be '{{{ghost}}}'?
⚠️  PathwayMemory:
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Problem' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Route' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Signal' (unlinked). Should it be '{{{ghost}}}'?
⚠️  PatternDiscovery:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Proposal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Score' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Search' (unlinked). Should it be '{{{ghost}}}'?
⚠️  PatternEmergence:
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  PerformanceSignal:
   • Mentions 'Compress' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Criteria' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Decay' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Feedback' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Loop' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Problem' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Score' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Signal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solver' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Permission:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
⚠️  PermissionEscalate:
   • Mentions 'Risk' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  PerspectiveEnsemble:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
⚠️  PhaseTransition:
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
⚠️  PhasedRefinement:
   • Mentions 'Deep' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Strategy' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Plan:
   • Mentions 'Resource' (unlinked). Should it be '{{{ghost}}}'?
⚠️  PolymorphicSolver:
   • Mentions 'Feedback' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solver' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Powerreturn:
   • Mentions 'Delegate' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Sign' (unlinked). Should it be '{{{ghost}}}'?
⚠️  PreMortem:
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Premisebridge:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Search' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  PrespecifiedAnalysis:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Plan' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Prioritize:
   • Mentions 'Option' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Resource' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Score' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Probability:
   • Mentions 'Belief' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Probe:
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Sandbox' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Verification' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Problem:
   • Mentions 'Act' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ProblemFramer:
   • Mentions 'Problem' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Proposal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Reframe' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solution' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ProblemSpace:
   • Mentions 'Problem' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solver' (unlinked). Should it be '{{{ghost}}}'?
⚠️  PromiseGraph:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Verification' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Prompt:
   • Mentions 'Role' (unlinked). Should it be '{{{ghost}}}'?
⚠️  PromptChain:
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Chain' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ProphetFanOut:
   • Mentions 'Branch' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
⚠️  PropheticQuorum:
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Plan' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Vote' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Proposal:
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Proprioception:
   • Mentions 'Resource' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ProtoPack:
   • Mentions 'Trace' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Protocol:
   • Mentions 'Spec' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Prototype:
   • Mentions 'Artifact' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Experiment' (unlinked). Should it be '{{{ghost}}}'?
⚠️  PurposeLinkReview:
   • Mentions 'Goal' (unlinked). Should it be '{{{ghost}}}'?
⚠️  QuestionSubstitution:
   • Mentions 'Plan' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Quietroot:
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Quietsever:
   • Mentions 'Judge' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Message' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Quorum:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Vote' (unlinked). Should it be '{{{ghost}}}'?
⚠️  QuorumPulse:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Transition' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Rally:
   • Mentions 'Status' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Rank:
   • Mentions 'Score' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ReAct:
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Plan' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ReAttempt:
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Build' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Reachsense:
   • Mentions 'Plan' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Route' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Readyrise:
   • Mentions 'Event' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Realizable:
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Resource' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
⚠️  RealizationProtocol:
   • Mentions 'ExecutionManifest' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Protocol' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'RolloutManifest' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Spec' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Transition' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Reason:
   • Mentions 'Combine' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Reasonbridge:
   • Mentions 'Consensus' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Reasoncommons:
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Reasonfade:
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Summary' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ReceptivityGate:
   • Mentions 'Artifact' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'FailureTrace' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Feedback' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Gate' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Judge' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Signal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solver' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Trace' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Verification' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Recifluence:
   • Mentions 'Parallel' (unlinked). Should it be '{{{ghost}}}'?
⚠️  RecursionDive:
   • Mentions 'DAG' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'DepthGovernor' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'MarginalValueRule' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Strategy' (unlinked). Should it be '{{{ghost}}}'?
⚠️  RecursiveRootCause:
   • Mentions 'Chain' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Problem' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
⚠️  RedTeam:
   • Mentions 'Plan' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ReferenceIntegrityCheck:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Identity' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Refine:
   • Mentions 'Assessment' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Condition' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Reflexion:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Critique' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Goal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Retry' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Reframe:
   • Mentions 'Goal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Subject' (unlinked). Should it be '{{{ghost}}}'?
⚠️  RegimeSense:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Score' (unlinked). Should it be '{{{ghost}}}'?
⚠️  RegressionToMean:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Estimate' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  RegressionWitness:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  RegretMinimization:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Option' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ReleaseArtifactVerification:
   • Mentions 'Artifact' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Assumption' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Build' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Deploy' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Lock' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Tree' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Verification' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Repairmand:
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  RepresentationSwap:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ReproductionCheck:
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Score' (unlinked). Should it be '{{{ghost}}}'?
⚠️  RequestFraming:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Constraint' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Criteria' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Problem' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Resonate:
   • Mentions 'Feedback' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Observe' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Signal' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Resource:
   • Mentions 'Mutex' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Subject' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Responsibility:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Monitor' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Result:
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Status' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Yield' (unlinked). Should it be '{{{ghost}}}'?
⚠️  RetrievalAugment:
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Retry:
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Select' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Uncertain' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Reversibility:
   • Mentions 'Assessment' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ReversibilityCheck:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Revisance:
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  RigorousSolver:
   • Mentions 'Assumption' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Gate' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Verification' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Ripplelag:
   • Mentions 'Hypothesis' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Sequence' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Risk:
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Plan' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Probability' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Rollout:
   • Mentions 'Audit' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Canary' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Condition' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Mode' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Retry' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Sequence' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Signal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  RolloutWatch:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Criteria' (unlinked). Should it be '{{{ghost}}}'?
⚠️  RootHashGossip:
   • Mentions 'Message' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Route' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Sequence' (unlinked). Should it be '{{{ghost}}}'?
⚠️  RootSolver:
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Problem' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Reframe' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Route' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solver' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Roundtrace:
   • Mentions 'Assumption' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Noise' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Trace' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Route:
   • Mentions 'Select' (unlinked). Should it be '{{{ghost}}}'?
⚠️  RoutingSanityCheck:
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Ruleflip:
   • Mentions 'Rollout' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SacrificialProbe:
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Sandbox:
   • Mentions 'Resource' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Vector' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Satisfice:
   • Mentions 'Criteria' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Option' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Search' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Scaleasynchrony:
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ScenarioCoverageCheck:
   • Mentions 'Plan' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ScopeFreeze:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Score:
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Risk' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ScoringFunction:
   • Mentions 'Artifact' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Criteria' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Scratchpad:
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SecurityDilemma:
   • Mentions 'Build' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Signal' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Select:
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SelectiveAidEvaluation:
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SelfConsistency:
   • Mentions 'Select' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SelfReminder:
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Goal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Role' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SemanticTabu:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solution' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SeparateRoleTrial:
   • Mentions 'Message' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Role' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Trace' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Workflow' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Sequence:
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Sideinherit:
   • Mentions 'Belief' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Sign:
   • Mentions 'Validate' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SignalReflection:
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Message' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Silencevote:
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Reflex' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Simulation:
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SimulationTrace:
   • Mentions 'Criteria' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Situfit:
   • Mentions 'Category' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Snapshot:
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SocraticLoop:
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Solution:
   • Mentions 'Assessment' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Criteria' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Tree' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Verification' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Solver:
   • Mentions 'Delegate' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Feedback' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Score' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SolverDecomposition:
   • Mentions 'Act' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Contract' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Global' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Overlap' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Problem' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Search' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solver' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Uncertain' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Workflow' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SolverManifest:
   • Mentions 'Constraint' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Identity' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solver' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SolverNode:
   • Mentions 'Status' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SolverTree:
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Chain' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'DAG' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Solution' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Tree' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SomaticMarker:
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Spec:
   • Mentions 'Build' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SpecBinding:
   • Mentions 'Ledger' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Summary' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SpecIntentCheck:
   • Mentions 'Artifact' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Judge' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Simulation' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SpecializationEdge:
   • Mentions 'Problem' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Route' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Search' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SpectralTune:
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Spiralback:
   • Mentions 'Loop' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SpotAudit:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Event' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
⚠️  StalledDirectionReview:
   • Mentions 'Rank' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  State:
   • Mentions 'Condition' (unlinked). Should it be '{{{ghost}}}'?
⚠️  StateAudit:
   • Mentions 'Audit' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Cache' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  StateLock:
   • Mentions 'Lock' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  StateTransition:
   • Mentions 'Event' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Status:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Condition' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Statuslens:
   • Mentions 'Assessment' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Status' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SteelmanCheck:
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Score' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SteelmanFirst:
   • Mentions 'Constraint' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Proposal' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Step:
   • Mentions 'Plan' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  StepBack:
   • Mentions 'Category' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Problem' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Stigmergy:
   • Mentions 'Interpret' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Signal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Trace' (unlinked). Should it be '{{{ghost}}}'?
⚠️  StopDrill:
   • Mentions 'Condition' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Stream:
   • Mentions 'Sequence' (unlinked). Should it be '{{{ghost}}}'?
⚠️  StructuralCoaching:
   • Mentions 'Proposal' (unlinked). Should it be '{{{ghost}}}'?
⚠️  StructuralDemographicCycle:
   • Mentions 'Build' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Status' (unlinked). Should it be '{{{ghost}}}'?
⚠️  StyleSpec:
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Successiongift:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Role' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Sunbound:
   • Mentions 'Estimate' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SunkCostIgnore:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Sunsetkind:
   • Mentions 'Category' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Condition' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Equivalence' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Noise' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SurplusBound:
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SurprisalUpdate:
   • Mentions 'Budget' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Event' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Option' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Probability' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Prompt' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SurvivorCorrect:
   • Mentions 'Estimate' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Search' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Syncdrift:
   • Mentions 'Sequence' (unlinked). Should it be '{{{ghost}}}'?
⚠️  SynergisticMode:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Mode' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Transition' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Synthesis:
   • Mentions 'Artifact' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Combine' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
⚠️  TargetBinding:
   • Mentions 'Identity' (unlinked). Should it be '{{{ghost}}}'?
⚠️  TaskLifecycle:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Heartbeat' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Queue' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Retry' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
⚠️  TemporalEnsembleForecasting:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
⚠️  TensionHold:
   • Mentions 'Tension' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Termdrift:
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Plan' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ThinSlice:
   • Mentions 'Act' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Think:
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ThreeLevelCollision:
   • Mentions 'Actor' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Verification' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Throttle:
   • Mentions 'Queue' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Retry' (unlinked). Should it be '{{{ghost}}}'?
⚠️  TieredAccess:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Distance' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Metric' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Resource' (unlinked). Should it be '{{{ghost}}}'?
⚠️  TimeWarpLog:
   • Mentions 'Event' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  TimeboxThink:
   • Mentions 'Prioritize' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ToolDiscovery:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
⚠️  ToolInvoke:
   • Mentions 'Actor' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Topology:
   • Mentions 'Cyclic' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'DAG' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Tree' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Trace:
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Event' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Trait:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Break' (unlinked). Should it be '{{{ghost}}}'?
⚠️  TreeOfThoughts:
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  TriGate:
   • Mentions 'Permission' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Score' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Trialhaven:
   • Mentions 'Plan' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  TruthseekingProtocol:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Twinread:
   • Mentions 'Synthesis' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Twoledger:
   • Mentions 'Reason' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Value' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Yield' (unlinked). Should it be '{{{ghost}}}'?
⚠️  UnaidedRecallInterview:
   • Mentions 'Discover' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Uncertain:
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  UncertaintyMap:
   • Mentions 'Estimate' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Risk' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Understand:
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
⚠️  UniqueHandle:
   • Mentions 'Resource' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  UniversalSolverTree:
   • Mentions 'Agent' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Tree' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  UptakeAsGround:
   • Mentions 'Context' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Verification' (unlinked). Should it be '{{{ghost}}}'?
⚠️  UptakeOverTimestamp:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Validate:
   • Mentions 'Check' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Value:
   • Mentions 'Option' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Resource' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Subject' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Valueprobe:
   • Mentions 'Criteria' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Novelty' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Route' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Variable:
   • Mentions 'Identity' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Problem' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Verification:
   • Mentions 'Artifact' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Boolean' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Criteria' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Spec' (unlinked). Should it be '{{{ghost}}}'?
⚠️  VirginSoilEpidemic:
   • Mentions 'Hypothesis' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Vote:
   • Mentions 'Ballot' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Decision' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Outcome' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Summarize' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Warmup:
   • Mentions 'Cache' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'System' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Warsift:
   • Mentions 'Eliminate' (unlinked). Should it be '{{{ghost}}}'?
⚠️  WaveOfAdvance:
   • Mentions 'Distance' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Trait' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Webtrace:
   • Mentions 'Search' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Work' (unlinked). Should it be '{{{ghost}}}'?
⚠️  WhyClimb:
   • Mentions 'Compare' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Entropy' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Event' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Wonderdwell:
   • Mentions 'Novelty' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Work:
   • Mentions 'Criteria' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Goal' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
⚠️  WorkerMode:
   • Mentions 'Result' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Role' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Task' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Workflow:
   • Mentions 'Role' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Route' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Step' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Topology' (unlinked). Should it be '{{{ghost}}}'?
⚠️  WorldTransparent:
   • Mentions 'Act' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Audit' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'Event' (unlinked). Should it be '{{{ghost}}}'?
   • Mentions 'State' (unlinked). Should it be '{{{ghost}}}'?
⚠️  Yield:
   • Mentions 'Ledger' (unlinked). Should it be '{{{ghost}}}'?

Scan complete. Found unlinked handle mentions in 548 patterns.
```

## Semantic similarity between patterns

Source: `sema.audit.similarity` (ok)

```text
🔍 Computing pairwise similarities to find missing SIMILAR_TO links...
Loaded 0 patterns with embeddings.

Found 0 pairs with High Similarity (> 0.75) but NO link.
```

## Scenario coverage

Source: `sema.audit.scenarios` (ok)

```text
Auditing 0 scenarios...
No scenarios have multiple solutions (1:1 mapping currently).
```
