# Rule revisions and migration

For the current edition start with the [Bootstrap review](../../docs/guides/bootstrap-review.md)
and [Claims review](../../docs/guides/claims-review.md). The latest
[profile revisions](profile-revisions.jsonl) preserve the earlier fields
needed to recover old bindings and examples. Recheck the new scope before
reusing any evidence. The linked regression files now include later cases.

## Earlier compiler edition

This table compares the
compiler edition with the original rules. At that step the definitions
and their roots stayed fixed. The later [Bootstrap review](../../docs/guides/bootstrap-review.md)
changed the definitions behind 554 bindings. Use
[definition-revisions.jsonl](definition-revisions.jsonl) to follow those
pairs back to the compiler edition. The rule revision rows below retain
their historical IDs.

| Library | Definitions | New rule digests | Of those, new input schemas | Additional cases |
| --- | ---: | ---: | ---: | ---: |
| [Bootstrap](revisions.jsonl) | 642 | 190 | 125 | [668](fixtures/regressions.jsonl) |
| [Agent Skills](skills/revisions.jsonl) | 184 | 19 | 19 | [250](skills/fixtures/regressions.jsonl) |

Each revision record gives the full card ID, old and new digests, input
schemas and reason. Against the previous 64-rule review, 129 Bootstrap
rules change, including 98 input schemas. Three edits revisit earlier
repairs. The previous review's digest is recorded as `candidate3_variant_sha256`
where it differs from the original. The skill revisions are all new.
A missing or incompatible input leaves a case undecided.

Read [the failure guide](../../docs/guides/verification-gaps.md) alongside
each repair. All 826 reviews at that stage marked verification of the full definition as
incomplete. The [30 interpretation cases](fixtures/interpretations.jsonl)
include one input outside the declared domain. Its rejection gives no
arithmetic decision.

## What changes a decision

| Card | Old check | Candidate | Still needed |
| --- | --- | --- | --- |
| BayesUpdate | A posterior could move against the evidence and stay in range. | Recompute one clamped odds update in basis points. A prior of 5000 and likelihood ratio of 30000 give 7500. A claim of 2000 fails. | Evidence for the likelihood ratio and the choice of prior. |
| Budget | Flags could explain the direction of a change without its amount. | Check `before + refund == after + debit` in a common unit. A balance of 1000 with a debit of 100 and refund of 25 must end at 925. | A complete ledger, timestamps, account identity and overdraft policy. |
| Bisect | A supplied share could contradict the counts. | Derive the fraction. Of 100 candidates, 60 survivors pass and 61 fail. | Verify membership and retention of the true answer. |
| Oracle | Different questions or times were treated as contradictions. | Only answers to the same question at the same time must agree. | Two unrelated reports can pass without corroborating each other. Check the source and truth separately. |
| PURECheck | Completed reviews could hide an adverse individual result. | Recompute the aggregate for the four supplied statuses. A falsification dominates. Otherwise any unknown leaves the aggregate unknown. | Check the snapshot, independence and actual judgments. |
| Reasonbridge | One value set could contain two unsupported groups. | Require at least two sets, one explanation per set by count and no more unsupported sets than sets. | Read each explanation in the terms of its audience. |

The regression files above include the decision, inputs and reason. A separate [process test](../../rust/tests/repaired_rules.py)
compares both agents to independent reference calculations and decision
tables. It uses exact rational arithmetic for the Bayesian update, including
the half-basis-point boundary, and exhausts all 81 combinations of the four
three-valued assessments against all three possible aggregate reports.

### Numeric conventions

Each rule declares its own units in `scope`. Read it even when the input
names match the earlier version. In BayesUpdate a probability of 1 is
10000 basis points. A likelihood ratio of 1 is also encoded as 10000.
For prior `p` and ratio `r` in those units, compute

```text
d = p × r + (10000 − p) × 10000
posterior = clamp(round_half_up(10000 × p × r / d), floor, ceiling)
```

The floor is strictly positive, the ceiling is below 10000 and they sum
to 10000. Both probabilities must be in range. A zero ratio clips to the
floor. With floor 1, prior 80 and ratio 40000, the exact result 312.5
rounds to 313. The predicate uses integer comparisons with widened products.
Its domain is discrete. Clipping and rounding can discard information.

Budget uses unsigned amounts. Fermi checks an exactly representable
geometric mean. Entropy checks a necessary bound for a discrete distribution
reported in whole bits. RegressionToMean checks an expected distance under
a stated linear model. An actual repeat can differ. These profiles apply
only when the declared units, representation and assumptions fit the case.

### Three limits worth testing

* **FractalIntelligence** requires the same Solver contract at each node.
  Manifest and Execute are mandatory. The solver declares whether it
  supports Consult, Verify and Feedback and must honor that declaration.
  The expanded-run rule counts nodes meeting their declarations. Inspect
  the probe results and outage records for each node. A matching total
  cannot show that a child received the parent's constraints. Check each
  expansion decision and the context the child actually received.
* **Brakefade** returns a warning when a control action costs more or
  loses capacity at the same objective while the activity continues.
  A cost increase can trigger it even if capacity also increased. Holding
  the stop time steady says little about a rollback that went untested.
  Inspect both controls, workload, units and operating conditions. One
  clause is checked, three partial and three unchecked.
* **EffectBarrier** accepts a caller's count of four. The signed Fourth
  Clamp demo sends the readings, verifies their bindings and recounts
  distinct required effects. A, B, C, C yields three even when all four
  signatures are valid. A sender can still omit contrary evidence. The
  seven clauses of the count rule are partial.

A passing StateAudit can also describe a failed write. Always inspect
`reported_match`. A check of reporting accuracy and a decision to proceed
answer different questions.

### Which decisions remain with the caller

* **Condition** can complete with an error. **HumanApprove** can complete
  by timing out. Check the returned decision and the authenticated reply
  before acting. A correctly reported refusal can pass a reporting rule.
* **PatternDiscovery** counts each existing candidate that has a material
  difference once, even when it differs twice. Review the search and ask
  whether another card already covers the proposed word. **MintWhenFriction**
  checks the order of evidence and a declared sufficiency policy. It sets
  no universal incident count. A private mint has no compiled check until
  one is authored, agreed and built. Bootstrap additions go through the
  design manual and a separate review.
* **Kairos** treats zero sensitivity as always ready on a fresh sample
  and one as never ready. In the new names, one basis point is 0.0001 and
  the maximum is 10000. **SocraticLoop** also uses basis points.
  **SurprisalUpdate** uses thousandths for probabilities and rates.
  Compare two losses to check order, then recalculate the logarithm to
  test the stronger claim.
* The **Quorum** rule accepts equality for a declared group of 3 through
  100. The word also admits other positive roster sizes. **PropheticQuorum**
  counts agreement on an outcome before
  a separate value judgment. **Jointscape** reads joint participation as
  requiring the entire named group. **ConceptBlend** accepts equality
  with the minimum distance and requires two distinct starting concepts.
  Agree on these readings before using the results.
* **HindsightBlock** sets the evidence cutoff at decision time and requires
  a forecast commitment before the outcome. **Crossripening** allows a
  contribution to open an opportunity in the same step. **Sideinherit**
  requires contact strictly before uptake. Clock resolution can leave
  causal order open. A **StopDrill** in this profile requires a successful
  live retest after repair before resumption.

### What the skill tests can establish

The [skill index](skills/coverage.jsonl) maps every mechanism, completion
criterion and named failure to a check, its partial coverage or a gap.
The 552 clauses include 117 checked on the inputs, 422 partial and 13
unchecked. The 111 direct links stay within this library. Inspect the
evidence for each link separately.

* **AzureStorageSelection** counts required operations supported by the
  service. Three supported operations may have nothing in common with the
  three required operations. Inspect the actual operation list.
* **FirestoreAccessRules** requires a denied owner write to a protected
  field when such fields are declared. A mere attempt supplies no denial.
  Inspect the authenticated test run and the deployed policy.
* **CompletionEvidence** requires a check on the claimed target. A
  successful linter cannot establish that the build succeeded. Read the
  command, target version, output and exit status.
* **PaperImplementationEvidence** checks that each answer has a located
  passage naming the fact. Two sources for one answer cannot stand in for
  a missing source on another. Verify that each passage supports the
  interpretation, and examine unresolved conflicts yourself.

## Migration

1. Keep the existing binary, review index and workspace together. Start
   this candidate in a fresh session or an empty private workspace.
2. Exchange the full definition ID, canonicalization version and rule
   digest. Use strict agreement and require `variant_checked: true`.
   An obsolete full definition ID yields `HALT`. A matching definition
   with a previous rule digest gives `CONTRACT_MISMATCH`.
3. On a mismatch, compare the pinned variants and obtain new observations
   under the intended profile. Never repurpose old flags as amounts or
   infer missing values. If an observation cannot be established, leave
   the decision open.
4. Include every rule the decision relies on in the proposed context.
   The current coverage index names 1,556 direct Bootstrap links.
   Links identify independent checks. Reading a link never executes one.
5. Keep review status separate from execution. The later word review
   classified 456 of 4,436 clause entries as checked, 2,512 as partial and
   1,468 as unchecked. See the [Claims review](../../docs/guides/claims-review.md)
   for current counts. A reviewer can change a classification without
   changing the executable rule or its definition.

## Reproduce

Run from the root after building the Rust executable. The second command
exercises it over MCP.

```sh
python3 -B verification/rattle/verify.py
python3 -B rust/tests/repaired_rules.py rust/target/release/sema
```

The first command checks pinned inputs offline. For a fresh build and
proof failures on altered code, follow the [full compiler instructions](README.md).
The compiler checks agreement with the stated contracts. The function and
specification share a reviewed expression, so a mistaken interpretation
can survive proof checking. Validate important decisions independently.
