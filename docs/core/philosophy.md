# Core Philosophy

## 1. The Central Dogma: Identity is Definition

Sema is a content-addressed vocabulary designed for autonomous safety. In traditional systems, a word like "Safety" points to a mutable definition that can drift over time. In Sema, the word **IS** the definition.

### How two agents agree on a definition

We apply the Git principle to semantics. To create a pattern, you define its logic, invariants, and dependencies, and then compute a Merkle Root hash of those fields.

* **Identity.** A change to the canonical contract changes its digest.
  Formatting and navigation metadata can change while the digest stays the same.
* **Coordination.** Agents can share a handle and resolve different definitions.
  A strict handshake compares full digests under the same canonicalization.
  The caller must enforce the verdict and hold the dependent action until the
  comparison succeeds.
* **Evidence.** A shared definition leaves the facts of a case open. The
  [Claims manual](../manuals/claims.md) shows how to check individual
  observations against that definition. Reviewing an additional claim
  leaves the definition and its dependents unchanged.

## 2. The "Text is Code" Paradigm

The `mechanism` field is part of the definition. Its placeholders identify
the roles played by other words. A reader still has to interpret the prose.

When you write:

> *"Performs the {{act}} of..."*

The vocabulary tools perform three steps.

1. Find `act` in the definition's `dependencies` block.
2. Resolve the full SHA-256 digest of `Act`.
3. Include the resolved dependency in the new pattern's identity.

If you adopt a revised `Act`, dependent definitions acquire new identities.
Keep earlier definitions for agents that need to replay an old message.

## 3. The Civilization Stack (Layers)

The vocabulary is organized into four layers. A pattern can consume inputs
or invoke procedures in its own layer or a lower one. Outputs and citations
can also refer to higher layers.

| Layer | Domain | Function | The "Hardware" Analogy |
| --- | --- | --- | --- |
| **Infrastructure** (Layer 0) | **Constraints** | Safety rails, resource limits, and operational boundaries. Most fundamental. | **The Kernel.** (Budget, Sandbox, Gate) |
| **Physics** (Layer 1) | **Immutable Laws** | The substrate of consistency, state, and time. These patterns cannot be "wished away." | **The Hardware.** (Entropy, Measurement, Causation) |
| **Mind** (Layer 2) | **Cognition** | Reasoning, planning, and self-correction. Decomposable processes for transforming information. | **The Software.** (Think, Reason, Interpret) |
| **Society** (Layer 3) | **Interaction** | Multi-agent coordination, economics, and trust. Patterns that emerge between agents. Most abstract. | **The Network.** (Vote, Consensus, StateLock) |

The layer rule applies to `accepts` and `composes_with`. Citations
(`references`) and outputs (`yields`) are exempt.

### 3.1 Tight Layer Definitions (the mechanism-sufficiency test)

The four-layer table names the layers; these definitions give the *test* that decides where a pattern belongs. The axis is **what the pattern's mechanism structurally requires to execute** — not what it is typically used for, not what it conceptually operates on, and not how foundational it feels.

| Layer | Tight definition | Test question |
|---|---|---|
| **Physics** | Substrate primitives that *obtain regardless of any author*. Inviolable environmental realities — you can reconfigure Infrastructure, but you cannot negotiate with Physics. | *Does this exist whether or not anyone thinks about it or designs it?* |
| **Infrastructure** | Authored structures and operations that *do not require cognition to execute*. Data types, composite topologies, authored foundational primitives (gates, throttles, heartbeats, control-flow shapes), mechanical Verbs (validate, sort, trace). | *Can a program execute this without making any judgment? Was this designed?* |
| **Mind** | Mechanisms that *require cognition* — judgment, reasoning, inference, strategy. Single party is sufficient; cognition alone executes the mechanism. | *Does this require a knower to make a call that cannot be reduced to schema-matching? Can a single isolated agent execute it?* |
| **Society** | Mechanisms that *structurally require ≥2 independent parties* — parties with separate state and potentially divergent interests. Cognition alone is insufficient; external parties are part of the mechanism. | *Does the mechanism structurally require another party whose state is outside this agent's control?* |

**Distinguishing axes**:
- *Physics vs. Infrastructure*: substrate (given) vs. authored (designed). Thermodynamics vs. plumbing. You cannot redesign Entropy; you can redesign a Gate. This is the sharpest line in the spec — resist the temptation to call authored foundational primitives "Physics" just because they feel low-level. `Infrastructure/Primitives` is the right home for authored foundational building blocks.
- *Infrastructure vs. Mind*: mechanical (no cognition) vs. cognitive (requires judgment).
- *Mind vs. Society*: single-party (cognition sufficient) vs. multi-party (external parties required by the mechanism).

**The mechanism-vs-deployment distinction** (critical for Mind vs. Society):
- A pattern whose mechanism is a single-agent rule but is *vulnerable to* adversarial inputs in multi-agent deployments is still **Mind**. The vulnerability is compositional: wrap it with guards such as ReceptivityGate and signed consultation (Society) or FailureTrace (Infrastructure) to harden.
- A pattern whose mechanism *structurally assumes* ≥2 parties with divergent interests is **Society**. Consensus, Vote, StateLock, ConfusedDeputy: these are incoherent with a single isolated agent.

**The components-vs-substrate trap** (critical for Physics vs. Infrastructure):
"This is a foundational building block" is a *vibe test*, not the layer test. Gate, Branch, Heartbeat, Throttle, Cooldown, Hysteresis, Route *feel* like physics because they sit at the bottom of the compose-with stack — but they are engineered. Somebody designed them. Substrate is what obtains regardless of design. Placing authored primitives in Physics conflates two categories that should stay distinct: the given (Physics) and the designed (Infrastructure). `Infrastructure/Primitives` is a large, respected category precisely because it holds the authored-but-foundational.

**Worked examples**:
- `Entropy`, `Decay`, `Dampen`, `Noise`, `Causation`: substrate properties that obtain regardless of any author. → **Physics**.
- `Lock`: an authored mechanism that grants exclusive access. Without contention it needs neither judgment nor another party. → **Infrastructure/Primitives**.
- `Reversibility`: whether an action can be undone. Someone has to assess which losses matter and what a restoration would cost. → **Mind/Inference**.
- `Gate`: filter-component, but engineered. You designed the condition; it didn't exist before you wrote it. → **Infrastructure/Primitives**.
- `Heartbeat`: engineered liveness-signal protocol. The concept of periodic signal is an authored pattern. → **Infrastructure/Primitives**.
- `Sign`: the *Verb* of attaching a signature. Operation using Identity + Artifact. → **Infrastructure/Primitives**.
- `Tree` / `Chain` / `DAG`: topology shapes — authored Nouns, not substrate. → **Infrastructure/Data Structures**.
- `MarginalValueRule`: cognitive ratio test. → **Mind**.
- `ChainOfThought`: sequential cognitive derivation. → **Mind**.
- `Consensus`: "multiple parties agree on a value" — incoherent with one party. → **Society**.
- `Validate`: matches an artifact against a schema — no judgment. → **Infrastructure/Verification**.
- `Judge`: produces a quality rating — cognitive judgment required. → **Infrastructure/Primitives** as a scoring primitive; if the judgment escapes schema-matching it's Mind.
- `ConfusedDeputy`: the threat model *is* a 3-party interaction. → **Society**.

**When to mint a foundational pattern — two valid criteria.** Two separate reasons can justify minting a substrate concept or an authored primitive as a pattern, and either alone is sufficient:

1. **Protocol consistency** — two or more agents must coordinate on the *exact* semantics of the concept. `Lock` must be pinned because distributed mutex protocols break if agents disagree on reentrancy, stealability, or atomicity level. `CausalBarrier` must be pinned because distributed causal ordering depends on shared "dependencies met" semantics. Content-addressed definition earns its cost by being the mechanism of shared meaning.

2. **Structured thinking** — the act of specifying a mechanism (what the word actually does, what invariants it implies, what its failure modes are) forces precision about a concept that English uses loosely. Writing "there's noise in the signal" in prose lets every reader import their own vague notion of noise; writing `Noise#<hash>` with an invariant-bearing mechanism forces the author — and every downstream reader — to confront what they mean. The pattern becomes a thinking tool: you cannot invoke the word without having the machinery that gives it teeth. This value accrues even when no cross-agent protocol depends on the definition.

These two criteria are independent. `Lock` qualifies strongly under both. `Decay` / `Noise` / `Dampen` / `Entropy` / `Causation` qualify clearly under (2) — they are semantic anchors that sharpen thinking wherever other patterns invoke them — and more weakly under (1). Both reasons are valid; a pattern earns its place if it passes either test.

**English suffices when neither criterion is met**: no protocol requires shared semantics *and* no downstream mechanism would benefit from the pinning. A pre-emptively minted foundational pattern with no callers and no coordinating protocol is a Ring-0 orphan — it violates `MintWhenFriction` and adds library weight without buying either form of value.

Physics already holds `Gradient`, `Equilibrium`, `Conservation`, `Distance`, `PhaseTransition`, `Attractor`, `MutualInformation` and `Measurement`. Mint another substrate concept when a concrete cross-agent protocol needs it *or* when minting would sharpen thinking about an incoming mechanism that would otherwise use the concept loosely. The decision should rest on evidence from either criterion — actual protocol pressure or a specific mechanism that would benefit from the concept being pinned.

**The Parametric Exception (Smart Infrastructure):**
Fundamental layers (Infrastructure/Physics) may *wrap* High-Level patterns (Mind/Society) **only if** the High-Level pattern is treated as an opaque parameter (e.g., a `Condition` or `Metric`) that resolves to a strict value (Boolean/Scalar).
* *Rationale:* This allows the infrastructure to enforce *decisions* made by higher-order cognition (e.g., "Is this parsimonious?") without needing to understand the cognition itself.

### 3.2 The Dynamics category

Every layer has a `Dynamics` category for patterns that describe how a system behaves (a process, a regularity or a limit) and prescribe no response, such as `WaveOfAdvance` (Physics), `Meaningthin` (Mind) and `Warsift` (Society). An agent applies such a pattern to interpret a case: do its conditions hold here, and what should be observed if they do. The layer still comes from the mechanism-sufficiency test above, read as what the process needs in order to occur.

The rule runs one way. A pattern outside `Dynamics` is not thereby a procedure: structures, primitives, judgment errors and states of the evidence stay outside too. Primitives such as `Decay` and `PhaseTransition` describe change over time but stay where they are as general building blocks, and patterns that name a judgment error, such as `ConfoundedAttribution`, stay with the reasoning patterns they serve. The category is unhashed metadata, so filing a pattern there changes no identity.

## 4. Rings of Stability

To prevent "Cognitive Bloat," we distinguish between timeless laws and evolving tactics.

* **Ring 0: The Kernel (Immutable).** The "BIOS" of agency. Nouns (`Task`), Interfaces (`Trait`), and Physics (`Entropy`). These logic gates do not go out of style. Changes here require a hard fork.
* **Ring 1: The Standard Library (Stable).** The "LibC" of coordination. Established protocols like `Handoff`, `Rollout`, and `AtomicBid`. These evolve slowly over years.
* **Ring 2: Userland (Fluid).** Cognitive tactics and heuristics like `ChainOfThought` or `SteelmanCheck`. These evolve rapidly as model capabilities change.

## 5. The Bicameral Architecture

Sema splits a pattern into two distinct concepts to ensure both safety and discoverability.

### A. The Definition (The Truth)

* **Source:** `dependencies`, `mechanism`, `invariants`.
* **Role:** Defines *how* it works.
* **Behavior:** Hashed into the Identity. Rigid and immutable.

### B. The Type Signature (The Interface)

* **Source:** `signature` field (e.g., `Deep(Discover)`).
* **Role:** Defines *what* it does.
* **Behavior:** Used for polymorphic discovery. Allows an agent to ask for "Any pattern that implements Deep Discovery" without knowing the specific implementation hash.
