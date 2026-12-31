#!/usr/bin/env python3
"""Generate `docs/manuals/vocabulary-design.md` from pattern files + design sidecar.

The Bootstrap manual uses two editable sources:

  - **Pattern definitions** — copy canonical exports from `data/vocabulary/`
    to `data/staging/`, edit there, then apply and export through the authoring
    workflow. The generator prefers staged cards while an edit is in progress.
  - **Design commentary** — `data/design_critique.json` (one entry per
    handle with `motivation`, `usage`, `design` (tensions/tradeoffs/critique),
    and `family_discussion`).

The companion uses the card exports, introduction and design notes in
libraries/agent-skills/ and the reviewed rules and clauses in verification/rattle/skills/.
By default this rewrites both volumes. Use --check to detect drift without writing. Do not hand-edit
the output file or canonical exports — edit the sidecar or staged cards instead.

Usage:
    python scripts/generate_design_manual.py
    python scripts/generate_design_manual.py --check

Writes:
    docs/manuals/vocabulary-design.md
    docs/manuals/agent-skills.md (from libraries/agent-skills/)
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
VOCAB_DIR = REPO_ROOT / "data" / "vocabulary"
STAGING_DIR = REPO_ROOT / "data" / "staging"
SKILL_RULES = REPO_ROOT / "verification" / "rattle" / "skills" / "variants.jsonl"
SIDECAR = REPO_ROOT / "data" / "design_critique.json"
OUTPUT = REPO_ROOT / "docs" / "manuals" / "vocabulary-design.md"

# Layer ordering reflects the civilization stack — substrate up to coordination.
LAYER_ORDER = ["Physics", "Infrastructure", "Mind", "Society"]


GOVERNING_PRINCIPLES = """\
## Governing principles

Use these principles to review a proposed pattern before adding it to
the default library. `sema apply` checks structure and references. Reviewers
use this manual to judge whether the definition works in the situations
it claims to cover. See the [Bootstrap review](../guides/bootstrap-review.md)
for examples and the limits of the available evidence.

### A card is payload, not documentation

Every hashed field on a pattern is loaded into the context of every agent that
resolves it. An agent hydrating a twenty-pattern subgraph pays for all of that
text, so length on a card is a cost charged to every consumer, forever. The design
sidecar is free at runtime because nothing resolves it — it exists to be read by
people and by reviewers.

So the division is: **the card states what must hold, and this manual states why
that is the right thing to require.** An invariant is a claim. If a sentence
explains its own justification — *because*, *which is why*, *this is what makes X
detectable* — it is addressed to a reader rather than to a consumer, and it
belongs in the commentary.

This is easy to get wrong while trying to be helpful. One review pass inflated 78
patterns from 55,586 to 94,790 bytes of hashed text, 1.71x, with the worst card at
9.8x — and the added prose was duplicated, because the same reasoning had already
been written into the sidecar in the same pass. Growth itself is not the problem: a
card that gains its first two invariants should get bigger. Justification on the
card is the problem.

### What the library is for (the seed criterion)

The default library is a **seed**, not a finished ontology. Its purpose is to be the
minimum vocabulary from which agents bootstrap and then mint their own concepts, and
which other authors can extend or fork without consulting the original author. The paper
states the same intent: the initial vocabulary is offered as a seed to be cultivated
rather than a law to be obeyed, and no authority is claimed over which concepts exist.

A good seed is, in priority order:

1. **Usable** — the first question about any pattern, and about the library as a whole, is
   whether someone can do something with it today. A seed that is elegant and unusable has
   failed at the only thing a seed does. This outranks every other property here.
2. **Extensible** — every concept a newcomer is likely to specialize has a reasonable
   parent to derive from, so growth happens by descent rather than by replacement.
3. **Absorbable** — a competent newcomer can read this policy and place a new pattern
   correctly without asking the author.
4. **Forkable** — the editorial reasoning is recorded rather than tacit, so a fork
   inherits the judgment and not merely the artifact.

At the level of a single pattern, usability has a concrete test. A pattern card is a
**cached decomposition**: the mechanism states what the concept does, the invariants and
conditions state its boundary, and the failure modes are a pre-derived account of how it
goes wrong. An agent that resolves the pattern mid-task inherits that decomposition instead
of rederiving it, and the practical value of the pattern is whatever it thereby forces into
consideration that would otherwise have been glossed over. So ask of any pattern: if an
agent resolved this while working, would it address something it would otherwise have
skipped? A pattern whose contract fields would change no behaviour is not usable, whatever
else is true of it. This is also the sharper reading of the structured-thinking criterion
below.

Usability implies **breadth at the canonical level**. The default library should cover
enough conceptual ground that a newcomer arriving with a real problem finds relevant
anchors rather than an empty shelf; specialization of those anchors is other authors' work,
not the canonical library's. Breadth is therefore not bloat, and coverage is not evidence
of over-minting. What breadth does cost is collision control: the wider the library, the
greater the risk that two entries mean nearly the same thing, so near-synonym auditing is a
load-bearing quality process rather than housekeeping. A consumer that wants less than all
of it should be able to pull a subset, but the canonical library is not obliged to be
small.

The tests below serve that purpose and are subordinate to it. Where a placement question
is genuinely balanced and the tests do not decide, prefer the option that keeps the parent
extensible and leaves the newcomer unblocked. A seed's characteristic failure is not an
imperfect pattern; it is a newcomer who cannot find or extend the right concept and mints
a near-duplicate instead, silently forking the vocabulary. For the same reason, collisions
in meaning are more damaging than gaps in coverage: a gap invites a mint, a collision
invites divergence.

Note also that the two minting criteria pull in opposite directions on size. Protocol
consistency argues for a small set, containing only concepts whose exact semantics two
parties must share. Structured thinking argues for breadth, since coverage is what makes
the library a thinking instrument. Both are legitimate, so a pattern should be traceable
to the criterion that earns it, and the protocol-consistency subset should remain
identifiable on its own.

### The stability obligation (generality follows fan-in)

A seed is layered: what many patterns rest on must change least and mean most broadly,
while what nothing rests on may be as specific as its purpose requires. The obligation is
therefore not uniform across the library, and it is not a function of how foundational a
pattern *feels*.

State the obligation in terms of **fan-in**: the number of patterns that transitively
depend on this one. Fan-in is mechanically computable from the dependency graph and spans
three orders of magnitude across the library, which makes it the operative measure.

- **High fan-in.** The hashed definition must admit every legitimate broad-use context of
  every dependent. Tightening such a pattern is a library-wide event, because the cost of
  an over-constrained ancestor is paid by every dependent, while the cost of an
  under-specified leaf is paid once. Prefer adding a descendant, a parameter, or caller
  policy over narrowing a load-bearing ancestor.
- **Zero or low fan-in.** A leaf may and should pin a concrete strategy when that
  specificity is what gives it value. Do not generalize a leaf on principle; nothing rests
  on it.

**Complexity accumulates outward; difficulty concentrates inward.** The two run in
opposite directions, and conflating them misdirects review effort. A pattern far from the
base is *composed*: it invokes several other patterns, so much of its meaning is carried by
parts that were settled elsewhere, and its own contribution is the arrangement. A pattern
at the base has nothing to lean on. Its whole definition is original work, it must be
canonical enough that every dependent can accept it, and it must still have teeth, since a
dependent gains nothing by invoking a concept that constrains nothing. Those two demands
pull against each other, and an error made there is the most expensive kind: it propagates
to every dependent and correcting it rehashes them all.

Review attention should therefore follow fan-in rather than surface area. The high-fan-in
core is where authoring is hardest and where most of this document's machinery — the
identity test, the enumerated broad-use contexts, the requirement of breadth on the
ancestry spine — is actually aimed. Leaves are comparatively cheap to author and cheap to
correct.

Two empirical notes about the present library, to calibrate rather than to prescribe.
Fan-in peaks in **Infrastructure** rather than Physics: the structural nouns are the trunk,
while substrate primitives are bedrock but narrow. And the `extends` hierarchy is
almost flat, so the advice elsewhere in this document to push variance into descendants is
policy with little uptake. Where a specialization would be the honest fix, minting the
descendant is preferable to loosening the ancestor.

### The mechanism-sufficiency test (layer placement)

A pattern's layer is determined by what its mechanism **structurally requires to
execute** — not by what the pattern is typically used for, not by what it
conceptually operates on, and not by how foundational it feels.

| Layer | Tight definition | Test question |
|---|---|---|
| **Physics** | Substrate primitives that obtain regardless of any author. Inviolable environmental realities — you cannot negotiate with Physics. | *Does this exist whether or not anyone thinks about it or designs it?* |
| **Infrastructure** | Authored structures and operations that do not require cognition to execute. Data types, composite topologies, authored foundational primitives. | *Can a program execute this without making any judgment? Was this designed?* |
| **Mind** | Mechanisms that require cognition — judgment, reasoning, inference, strategy. Single party is sufficient; cognition alone executes the mechanism. | *Does this require a knower to make a call that cannot be reduced to schema-matching? Can a single isolated agent execute it?* |
| **Society** | Mechanisms that structurally require ≥2 independent parties — parties with separate state and potentially divergent interests. Cognition alone is insufficient; external parties are part of the mechanism. | *Does the mechanism structurally require another party whose state is outside this agent's control?* |

The sharpest lines are *Physics vs Infrastructure* (substrate-given vs
author-designed) and *Mind vs Society* (single-party-sufficient vs multi-party-required).

### The Dynamics category (a process to recognise, not a procedure to follow)

Within its layer, a pattern that describes how a system behaves (a process with a
characteristic course, or a regularity or limit its states obey) and prescribes no
response is filed under that layer's `Dynamics` category, whatever its topic. Most
patterns about the world an agent models, such as demography, war, economies and
epidemics, are of this kind. A consuming agent applies such a pattern to interpret a
case: it checks whether the invariants hold there, expects what the mechanism predicts,
and treats the failure modes as misreadings of the case. It does not execute it. The
procedure, protocol, guard or review that answers a Dynamics pattern stays in its own
category (`StopDrill` answers `Brakefade`, `PurposeLinkReview` answers `Meaningthin`),
so the description and the response stay separately reusable.

The layer still comes from the mechanism-sufficiency test, read as what the process
needs in order to occur: `WaveOfAdvance` needs only a growing population whose members
move (Physics), `Meaningthin` a purpose valued from some perspective (Mind), and
`Warsift` competing polities (Society).

Two kinds of descriptive pattern stay where they are. Elementary concepts such as
`Equilibrium`, `Attractor`, `PhaseTransition` and `Decay` remain primitives. Some of
them describe change over time; they stay because they are general building blocks
that other patterns, Dynamics patterns among them, are composed from. Patterns that
name a judgment error or a state of the evidence, such as `ConfoundedAttribution`,
`QuestionSubstitution` and `EvidenceDependence`, remain with the inference and
reasoning patterns, because the consuming agent uses them to check inference, its own
or another's. A phenomenon that occurs whether or not anyone misjudges it is a
Dynamics pattern even when its usual risk is a misattribution, as with
`RegressionToMean`.

The rule runs one way. A pattern in `Dynamics` is a model to recognise; a pattern
outside it is not thereby a procedure to follow, since structures, primitives, judgment
errors and states of the evidence stay outside too.

The category is metadata outside the hash, so filing a pattern under `Dynamics`, or
moving it out, changes no identity.

### The Safety category (changing what others depend on)

`Infrastructure/Safety` holds authored procedures for changing a running system without
breaking the parts that depend on it, such as staging a format change so that every
consumer keeps working until none needs the old form (`ExpandContractMigration`). A
pattern belongs here when its product is a safely completed change. Guards that block,
filter or check produce a refusal or evidence instead, so they stay in
`Infrastructure/Verification` and `Infrastructure/Primitives`. Like `Dynamics`, the
category is metadata outside the hash.

### The two-criteria minting rule (whether to mint at all)

A concept earns a pattern only if it meets at least one of:

1. **Protocol consistency** — two or more agents must coordinate on the *exact*
   semantics of the concept. Content-addressed definition is then the mechanism
   of shared meaning (e.g. `Lock` must pin atomicity semantics because
   distributed mutex protocols break if parties disagree on reentrancy or
   stealability).

2. **Structured thinking** — the act of specifying a mechanism (what the word
   actually does, what invariants it implies, what its failure modes are)
   sharpens a concept that English uses loosely. Writing `Noise#<hash>` with an
   invariant-bearing mechanism forces the author and every downstream reader to
   confront what *noise* actually means. The pattern becomes a thinking tool.

Either criterion alone is sufficient. English suffices when neither is met —
pre-emptively minting concepts with no callers and no coordinating protocol
adds library weight without buying either form of value.

### The broad-use test (how general to make a pattern)

For each pattern, enumerate:

- the **intended** use (the canonical scenario the pattern was minted for),
- **future uses** (plausible scenarios it might reach),
- the **broad-use contexts** (the enumerated range of legitimate deployment
  contexts across which it should behave coherently),
- **what every context needs** (a review hypothesis about the intersection;
  each candidate must still pass the constraint-placement test before it
  enters the pattern's mechanism or contracts),
- **what varies** (context-specific features that belong in descendants, not
  the parent pattern),
- the **extension shape** (specific `extends` descendants that specialize
  along the varying axes).

The discipline prevents two failure modes simultaneously: a mechanism overfit
to the author's first use case (too specific, breaks legitimate variants) and
a mechanism so generic it has no teeth (too vague, underconstrains the concept).

A familiar name can hide a narrower meaning. State the distinguishing limit
in the gloss. For example, Sema uses `DAG` for a **rooted** dependency graph
and `GracefulDegradation` for recovery of missing definitions. Test the
ordinary reading against the mechanism before borrowing the name.

### Helping another agent find a word

Describe a situation the agent would recognize before it knows the name.
Try a second context and a case that a neighboring word handles better.
Keep the question short, in the language of the person facing the decision.
Use `_meta.situations` for search examples. In `_meta.see_also`, point to
a neighbor with a question from that neighbor’s own situations. Keep a link
only if answering that question changes which word the reader should open.

Try `./sema search "retry without charging twice"` and inspect the match.
Read the candidate and check the boundary against the neighboring case.
Search examples and cross-references sit outside the hash. They create no
dependency, establish no fact and grant no permission.

### The constraint-placement test (what belongs in the hash)

Breadth is required of the reusable ancestry spine, not of every leaf. A
specific leaf pattern can and should pin a concrete strategy when that
specificity is what gives the pattern value. A short, general parent handle has
a different obligation: its hashed definition must admit every legitimate
broad-use context named in its commentary.

Before adding a mechanism clause, invariant, precondition, postcondition, or
failure mode to a parent, ask:

1. **Identity test** — if an implementation omits this requirement, does it
   cease to be the pattern in every broad-use context? If not, the requirement
   is not universal enough for the parent hash.
2. **Placement test** — is this an intrinsic quantitative axis, a qualitatively
   different strategy, deployment policy, or reviewer diagnostic? Put intrinsic
   quantitative axes in parameters, different strategies in descendants,
   deployment policy in callers, and contextual guidance in the sidecar.
3. **Testability test** — can independent agents determine whether the
   requirement holds without importing unstated domain policy? Aspirational or
   context-relative claims belong in commentary until a caller supplies the
   missing standard.

Failure modes belong in the hash when they arise structurally from the named
mechanism. Risks that depend on a particular deployment, threat model, or
quality threshold belong in the sidecar or a specialized descendant.

An absent contract is therefore not automatically a defect. Thin primitives,
abstract nouns, and extension points may intentionally omit contracts that
would merely restate the mechanism or narrow legitimate composition. Audit the
reason for the omission; do not optimize for the number of populated fields.

### When a rule and a word differ

**Use the agreed definition for meaning. Use the agreed check for the
specific claim it tests.** A Rattle proof can establish that a program meets
a specification while the specification captures only one use of a word.
The proof can be sound even when the choice of specification needs revision.

Apply the broad-use test to a proposed rule before relying on it.

1. Find a case that passes while a required part of the task is missing.
   A fast stop can leave a broken rollback undiscovered. A pass for
   `Brakefade` signals a warning on the tested control. A negative result
   on that control leaves the other controls open.
2. Find a legitimate use that this check might exclude. `Budget` permits
   an overdraft policy. Its unsigned ledger check cannot express a negative
   remaining balance. `StopDrill` requires repair before growth resumes.
   A timed live retest is one specific standard of evidence for repair.
   It remains binding in an operation whose parties required that test.
3. Ask the sender to name the exact claim, definition ID, rule digest,
   observations and conditions the next action relies on. Check the
   evidence and each relevant dependency. A required failure, an unresolved
   disagreement or missing evidence holds that action. Continue independent
   work. A clause irrelevant to this claim need not be proved to use the word.
4. Keep a narrower procedure with a declared rule or caller policy. Give a
   reusable specialization a child definition when it needs its own meaning.
   A revision to a review changes its review digest. A new check needs a new
   rule digest and agreement. A changed definition needs a new ID and a review
   of dependents that will adopt it. Preserve the earlier bindings for replay.

**Verification of the full definition is incomplete for every word in this
edition.** Each entry with a matching rule starts its verification notes
with the current interpretation. When the rule's original scope differs,
it follows under *Recorded Rattle scope*. That wording travels with the
rule. It can describe an older definition or a narrower use. Read the
current card and clause review before using the result. A fresh mint or an
edited draft may have no matching review. A missing label gives no assurance.

A narrower check can still settle a useful question. If the task requires
four distinct confirmations, three are insufficient. Once all four arrive,
their existence alone cannot tell you whether the observations were accurate.
See [failure cases and recovery](../guides/verification-gaps.md).

### Reading the design commentary

The sidecar is review evidence, not a normative extension of the pattern. Its
broad-use intersection is a hypothesis to test against the canonical
definition, and its critique identifies questions and risks for reviewers. A
listed diagnostic does not imply that a matching invariant or failure mode
belongs in the parent hash.

An extension shape suggests a possible specialization. Check that the
named card exists and read its exact `extends` field before claiming
inheritance. A family comparison can describe a use or analogy without
introducing a dependency. The dependency table records the actual bindings.
Where a broad-use intersection is absent, use the existing tensions and
tradeoffs and identify the gap. A proposed repair cannot serve as its own
evidence.

Useful commentary names the likely placement of a concern: parent identity,
parameter, descendant strategy, caller policy, or reviewer diagnostic. Counts
such as "only two invariants" are not evidence of a design defect by
themselves; rewrite them around the semantic risk and run the placement test.
"""


# ──────────────────────────────────────────────────────────────────────────
# Loaders
# ──────────────────────────────────────────────────────────────────────────


def load_patterns(vocab_dir: Path, staging_dir: Path | None = None) -> dict[str, dict]:
    """Load pattern specs, preferring staging/<Handle>.json when present.

    Staging contains in-progress edits and new patterns not yet applied to
    taxonomy.db / data/vocabulary/. The manual reflects both kinds of work.
    """
    staged_count = 0
    out: dict[str, dict] = {}
    for fp in sorted(vocab_dir.glob("*.json")):
        try:
            pat = json.loads(fp.read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            print(f"warning: failed to parse {fp.name}: {e}", file=sys.stderr)
            continue
        handle = pat.get("handle") or fp.stem
        # Rendering-only provenance; never written back into a pattern export.
        pat["_manual_source_path"] = Path(os.path.relpath(fp.resolve(), OUTPUT.parent)).as_posix()
        out[handle] = pat

    if staging_dir and staging_dir.exists():
        for staged_fp in sorted(staging_dir.glob("*.json")):
            try:
                staged_pat = json.loads(staged_fp.read_text(encoding="utf-8"))
            except Exception as e:  # noqa: BLE001
                print(f"warning: failed to parse staging {staged_fp.name}: {e}", file=sys.stderr)
                continue

            handle = staged_pat.get("handle") or staged_fp.stem
            existing = out.get(handle, {})
            # An edited staging copy may omit generated identity fields. Keep
            # them for a useful pre-apply heading; new patterns have none yet.
            for key in ("sema_id", "sema_ref", "sema_stub"):
                if key not in staged_pat and key in existing:
                    staged_pat[key] = existing[key]
            staged_pat["_manual_source_path"] = Path(
                os.path.relpath(staged_fp.resolve(), OUTPUT.parent)
            ).as_posix()
            out[handle] = staged_pat
            staged_count += 1

    if staged_count:
        print(f"info: rendering {staged_count} staged pattern(s) (prefer staging over vocabulary)")
    return out


def load_sidecar(path: Path) -> dict[str, dict]:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"error: sidecar unparseable: {e}", file=sys.stderr)
        return {}


# ──────────────────────────────────────────────────────────────────────────
# Rendering
# ──────────────────────────────────────────────────────────────────────────


def _short_ref(pattern: dict) -> str:
    sema_id = pattern.get("sema_id", "")
    stub = pattern.get("sema_stub") or (
        sema_id.split(":SHA-256:")[-1][:4] if ":SHA-256:" in sema_id else ""
    )
    return f"{pattern.get('handle', '?')}#{stub}" if stub else pattern.get("handle", "?")


def _safe_list(xs) -> list[str]:
    if not xs:
        return []
    if isinstance(xs, str):
        return [xs]
    return [str(x) for x in xs]


def _pattern_location(pattern: dict) -> tuple[str, str]:
    meta = pattern.get("_meta") or {}
    path = meta.get("path") or []
    layer = path[0] if path else meta.get("layer") or pattern.get("sema_layer") or "?"
    category = (
        path[1] if len(path) > 1 else meta.get("category") or pattern.get("sema_category") or ""
    )
    return layer, category


def reviewed_bootstrap(patterns: dict[str, dict]) -> dict[str, tuple[int, str, str]]:
    """Only attach a reviewed scope to the same card and rule, even during staging."""
    sys.path.insert(0, str(REPO_ROOT / "src"))
    from sema.core.coverage import _reviews
    from sema.core.hashing import generate_sema_hash

    rules = {
        row["handle"]: row
        for row in map(
            json.loads, (SKILL_RULES.parent.parent / "variants.jsonl").read_bytes().splitlines()
        )
    }
    out = {}
    for number, (name, review) in enumerate(_reviews().items(), 1):
        card = patterns.get(name)
        rule = rules.get(name)
        if not card or not rule or card.get("sema_id") != review["ref"]:
            continue
        if "/staging/" in card.get("_manual_source_path", ""):
            continue
        if generate_sema_hash(card, canonicalization=3)["full_id"] != review["ref"]:
            continue
        if (
            review["definition_verification"] == "incomplete"
            and rule["variant_sha256"] == review["variant_sha256"]
            and rule["variant"]["ref"] == review["ref"]
            and rule["variant"]["scope"] == review["scope"]
        ):
            mechanism = next(c for c in review["clauses"] if c["path"] == "/mechanism")
            out[name] = (number, review["scope"], mechanism["note"])
    return out


def render_pattern_entry(
    pattern: dict, commentary: dict | None, review: tuple[int, str, str] | None = None
) -> str:
    meta = pattern.get("_meta") or {}
    layer, category = _pattern_location(pattern)
    tier = meta.get("tier")
    ring = meta.get("ring")
    gloss = (pattern.get("gloss") or "").strip()
    mechanism = (pattern.get("mechanism") or "").strip()
    invariants = _safe_list(pattern.get("invariants"))
    preconditions = _safe_list(pattern.get("preconditions"))
    postconditions = _safe_list(pattern.get("postconditions"))
    failure_modes = _safe_list(pattern.get("failure_modes"))
    signature = _safe_list(pattern.get("signature"))
    supersedes = _safe_list((pattern.get("_meta") or {}).get("supersedes"))
    extends = pattern.get("extends") or ""
    source_path = pattern.get("_manual_source_path") or (
        f"../../data/vocabulary/{pattern['handle']}.json"
    )

    motivation = (commentary or {}).get("motivation") or {}
    usage = (commentary or {}).get("usage") or {}
    design = (commentary or {}).get("design") or {}
    family = (commentary or {}).get("family_discussion") or ""

    head_bits = [f"`{layer}`"]
    if category:
        head_bits.append(f"`{category}`")
    if ring is not None:
        head_bits.append(f"R{ring}")
    if tier is not None:
        head_bits.append(f"T{tier}")

    lines: list[str] = []
    lines.append(f"### {_short_ref(pattern)}")
    lines.append("")
    lines.append(" · ".join(head_bits))
    lines.append("")
    lines.append(f"[Source card (JSON)]({source_path})")
    lines.append("")
    if gloss:
        lines.append(f"**Gloss.** {gloss}")
        lines.append("")
    if meta.get("caution"):
        lines.append(f"**Caution (guidance).** {meta['caution']}")
        lines.append("")
    if signature:
        lines.append(f"**Signature.** `{', '.join(signature)}`")
        lines.append("")
    if mechanism:
        lines.append("**Mechanism.**")
        lines.append("")
        lines.append("> " + mechanism.replace("\n", "\n> "))
        lines.append("")
    if invariants:
        lines.append("**Invariants.**")
        for inv in invariants:
            lines.append(f"- {inv}")
        lines.append("")
    if preconditions:
        lines.append("**Preconditions.**")
        for pc in preconditions:
            lines.append(f"- {pc}")
        lines.append("")
    if postconditions:
        lines.append("**Postconditions.**")
        for pc in postconditions:
            lines.append(f"- {pc}")
        lines.append("")
    if failure_modes:
        lines.append("**Failure modes.**")
        for fm in failure_modes:
            lines.append(f"- {fm}")
        lines.append("")

    for key, label in (("parameters", "Parameters"), ("data_schema", "Data schema")):
        if key in pattern:
            lines.append(f"**{label}.**")
            lines.append("")
            lines.append("```json")
            lines.append(json.dumps(pattern[key], ensure_ascii=False, indent=2))
            lines.append("```")
            lines.append("")

    if pattern.get("dependencies"):
        lines.append("**Dependency bindings.**")
        lines.append("")
        lines.append("| Category | Placeholder | Exact definition |")
        lines.append("| --- | --- | --- |")
        for category, bindings in pattern["dependencies"].items():
            for placeholder, reference in bindings.items():
                lines.append(f"| `{category}` | `{{{{{placeholder}}}}}` | `{reference}` |")
        lines.append("")

    # Design commentary — everything below comes from the sidecar.
    has_any_commentary = any(
        [
            motivation.get("why_this_layer"),
            motivation.get("why_it_exists"),
            motivation.get("removability"),
            usage.get("intended"),
            usage.get("future"),
            usage.get("broad_contexts"),
            usage.get("every_context_needs"),
            usage.get("varies"),
            usage.get("extensions"),
            design.get("tensions"),
            design.get("tradeoffs"),
            design.get("critique"),
            family,
        ]
    )
    if has_any_commentary:
        lines.append("#### Design")
        lines.append("")

    if motivation.get("why_it_exists"):
        lines.append(f"**Why it exists.** {motivation['why_it_exists']}")
        lines.append("")
    if motivation.get("why_this_layer"):
        lines.append(f"**Why {layer}.** {motivation['why_this_layer']}")
        lines.append("")
    if motivation.get("removability"):
        lines.append(f"**Can it be removed?** {motivation['removability']}")
        lines.append("")

    if usage.get("intended"):
        lines.append(f"**Intended use.** {usage['intended']}")
        lines.append("")
    if usage.get("future"):
        lines.append(f"**Future uses.** {usage['future']}")
        lines.append("")
    if usage.get("broad_contexts"):
        lines.append(f"**Broad-use contexts.** {usage['broad_contexts']}")
        lines.append("")
    if usage.get("every_context_needs"):
        lines.append(
            f"**Broad-use intersection (review hypothesis).** {usage['every_context_needs']}"
        )
        lines.append("")
    if usage.get("varies"):
        lines.append(f"**Varies (descendant territory).** {usage['varies']}")
        lines.append("")
    if usage.get("extensions"):
        lines.append(f"**Extension shape.** {usage['extensions']}")
        lines.append("")
    for n in usage.get("notes") or []:
        lines.append(f"_Note: {n}_")
        lines.append("")

    if design.get("tensions"):
        lines.append("**Design tensions.**")
        for t in design["tensions"]:
            lines.append(f"- {t}")
        lines.append("")
    if design.get("tradeoffs"):
        lines.append("**Tradeoffs.**")
        for t in design["tradeoffs"]:
            lines.append(f"- {t}")
        lines.append("")
    if design.get("critique"):
        lines.append("**Critique (diagnostic, not contract requirements).**")
        for c in design["critique"]:
            lines.append(f"- {c}")
        lines.append("")

    if family:
        lines.append(f"**In the family.** {family}")
        lines.append("")

    if review:
        number, scope, note = review
        lines.extend(
            [
                f"**Current review of the Rattle check**  {note}",
                "",
                *([f"**Recorded Rattle scope**  {scope}", ""] if note != scope else []),
                f"[Clause review](../../verification/rattle/coverage.jsonl#L{number}) · "
                f"`./sema coverage {pattern['handle']}` · "
                f"`./sema claims {pattern['handle']}`",
                "",
            ]
        )
    else:
        lines.extend(["**Verification status unknown.** No matching review for this draft.", ""])

    # Lineage.
    if extends:
        lines.append(f"**Extends (exact parent).** `{extends}`")
        lines.append("")
    if supersedes:
        lines.append("**Supersedes (prior versions).**")
        for s in supersedes:
            old_handle = s.split("sema:")[-1].split("#")[0] if "sema:" in s else s
            short = s.split(":SHA-256:")[-1][:4] if ":SHA-256:" in s else ""
            lines.append(f"- `{old_handle}{'#' + short if short else ''}`")
        lines.append("")

    lines.append("---")
    return "\n".join(lines)


def render_manual(patterns: dict[str, dict], sidecar: dict[str, dict]) -> str:
    header = [
        "# Sema Vocabulary Design Manual",
        "",
        "<!-- AUTOGENERATED — do not hand-edit. Regenerate with:",
        "     `python scripts/generate_design_manual.py`. Copy pattern exports",
        "     from `data/vocabulary/` to `data/staging/`, edit there, then apply",
        "     and export through `docs/guides/authoring.md`. Edit commentary in",
        "     `data/design_critique.json`. Never edit canonical exports directly. -->",
        "",
        f"_Patterns covered: {len(patterns)} (from `data/vocabulary/`)_",
        f"_Commentary entries in sidecar: {len(sidecar)} (from `data/design_critique.json`)_",
        "",
        "This manual is the design reference for the Sema Bootstrap Library. "
        "For each pattern, it shows the definition (mechanism, invariants, "
        "pre/postconditions, failure modes, parameters, data schema, and dependency "
        "bindings) alongside the design "
        "commentary: why it exists, why it sits where it does, whether it could "
        "be removed, how it's used across contexts, its design tensions and "
        "tradeoffs, critique, and where it sits in its family. Machine validation "
        "checks structure, references, and hashes; the meaning and adequacy of "
        "the contracts require review. Source links point to the rendered card, "
        "including its staging copy when present. Cautions come from the card's "
        "metadata. They sit outside the definition hash. A missing caution gives "
        "no assurance that a use is safe.",
        "",
        "The [Claims manual](claims.md) covers the separate rules an agent can "
        "select for one word. Use `./sema claims WORD` to see the reviewed links, "
        "scope and open clauses. The links do not change the word's identity.",
        "",
        "The [Agent Skills companion](agent-skills.md) covers 184 additional workflows "
        "in a separate library. See [the patterns drawn from skills](agent-skills.md#what-entered-bootstrap) "
        "for their review criteria and [Rattle](../../verification/rattle/README.md) "
        "for the limits of the executable checks.",
        "",
        "See also: `docs/core/philosophy.md` for the protocol-level principles, "
        "`docs/guides/lifecycle.md` for pull / refinement / distribution workflows.",
        "",
        "---",
        "",
        GOVERNING_PRINCIPLES,
        "---",
        "",
        "## Patterns",
        "",
    ]

    reviews = reviewed_bootstrap(patterns) if patterns else {}
    body: list[str] = []
    by_layer: dict[str, dict[str, list[str]]] = {layer: {} for layer in LAYER_ORDER}
    unknown: list[str] = []
    for handle, pat in patterns.items():
        layer, category = _pattern_location(pat)
        category = category or "(uncategorized)"
        if layer not in by_layer:
            unknown.append(handle)
            continue
        by_layer[layer].setdefault(category, []).append(handle)

    for layer in LAYER_ORDER:
        categories = by_layer[layer]
        total = sum(len(v) for v in categories.values())
        if total == 0:
            continue
        body.append(f"## {layer} ({total})")
        body.append("")
        for category in sorted(categories):
            handles = sorted(categories[category])
            body.append(f"### {layer}/{category} ({len(handles)})")
            body.append("")
            for handle in handles:
                body.append(
                    render_pattern_entry(patterns[handle], sidecar.get(handle), reviews.get(handle))
                )
                body.append("")

    if unknown:
        body.append("## Uncategorized")
        body.append("")
        for handle in sorted(unknown):
            body.append(f"- `{handle}`")
        body.append("")

    return "\n".join(header) + "\n".join(body) + "\n"


def render_skill_manual(directory: Path) -> str:
    """Bind the commentary to the same skill edition the native runtime uses."""
    rows = (directory / "cards.jsonl").read_text(encoding="utf-8").splitlines()
    cards = [json.loads(row) for row in rows]
    notes = json.loads((directory / "design.json").read_text(encoding="utf-8"))
    rows_by_name = {card["handle"]: i for i, card in enumerate(cards, 1)}
    by_id = {card["sema_id"]: card["handle"] for card in cards}
    if (
        len(by_id) != len(rows)
        or len(notes) != len(rows)
        or set(notes) != {card["handle"] for card in cards}
    ):
        raise ValueError("Skill definitions and design notes must correspond one to one")
    topics: dict[str, list[dict]] = {}
    for card in cards:
        name = card["handle"]
        note = notes[name]
        if note["sema_id"] != card["sema_id"] or not all(
            note[key].strip() for key in ("probe", "judgment")
        ):
            raise ValueError(f"Missing or outdated skill commentary for {name}")
        topics.setdefault(card["_meta"]["skill_category"], []).append(card)

    groups: dict[str, list[str]] = {"mechanical": [], "assisted": [], "judgment": []}
    rules = {}
    records = []
    for i, row in enumerate(SKILL_RULES.read_text(encoding="utf-8").splitlines(), 1):
        record = json.loads(row)
        name, rule = record["handle"], record["variant"]
        if (
            name in rules
            or by_id.get(rule["ref"]) != name
            or rule["kind"] not in groups
            or not rule["scope"].strip()
        ):
            raise ValueError(f"Invalid or stale skill rule for {name}")
        rules[name] = (i, rule)
        records.append(record)
        groups[rule["kind"]].append(name)
    if rules.keys() != rows_by_name.keys():
        raise ValueError("Skill definitions and rules must correspond one to one")

    # Read the same pinned annotations the agents use. Never attach a stale verdict
    # to a new card or a revised check just because the handle still matches.
    sys.path.insert(0, str(REPO_ROOT))
    from verification.rattle.clause_coverage import verify_coverage

    data = SKILL_RULES.with_name("coverage.jsonl").read_bytes()
    verify_coverage(data, {c["handle"]: c for c in cards}, records, skills=True)
    reviews = {
        row["handle"]: (index, row["clauses"])
        for index, row in enumerate(map(json.loads, data.splitlines()), 1)
    }

    def link(handle: str) -> str:
        return f"[{handle}](#{handle.lower()})"

    lines = [
        "<!-- Generated with scripts/generate_design_manual.py from the skills library and Rattle rules. -->",
        "",
        (directory / "introduction.md").read_text(encoding="utf-8").strip(),
        "",
        "| Check type | Skills | What a passing result establishes |",
        "| --- | ---: | --- |",
        f"| Mechanical | {len(groups['mechanical'])} | The supplied measurements meet the stated test. |",
        f"| Assisted | {len(groups['assisted'])} | The measurable conditions hold, subject to review. |",
        f"| Judgment | {len(groups['judgment'])} | There is a record of the process or evidence. |",
        "",
        "## Where judgment is essential",
        "",
        "A passing check for any of the following skills only establishes that the listed "
        "process or evidence conditions hold. A person still has to assess the outcome.",
        "",
    ]
    for topic, group in sorted(topics.items()):
        names = [c["handle"] for c in group if c["handle"] in groups["judgment"]]
        if names:
            lines.append(f"- **{topic}** · " + " · ".join(map(link, sorted(names))))
    lines.extend(["", "## Browse by domain", ""])
    for topic, group in sorted(topics.items()):
        anchor = topic.lower().replace(" ", "-")
        lines.append(f"- [{topic}](#{anchor}) ({len(group)})")
    for topic, group in sorted(topics.items()):
        lines.extend(["", f"## {topic}", "", " · ".join(link(c["handle"]) for c in group)])
        for card in sorted(group, key=lambda row: row["handle"]):
            name = card["handle"]
            note = notes[name]
            line, rule = rules[name]
            coverage_line, clauses = reviews[name]
            meta = card["_meta"]
            source = meta["source"]
            mechanism = card["mechanism"]
            for alias, ref in card.get("dependencies", {}).get("references", {}).items():
                mechanism = mechanism.replace("{{" + alias + "}}", link(by_id[ref]))
            if "{{" in mechanism:
                raise ValueError(f"Unresolved skill dependency for {name}")
            lines.extend(
                [
                    "",
                    f"### {name}",
                    "",
                    f"`{card['sema_ref']}` · {card['gloss']}",
                    "",
                    mechanism,
                    "",
                    "**Completion**  " + " ".join(card["postconditions"]),
                    "",
                    "**Common failure**  " + " ".join(card["failure_modes"]),
                    "",
                    "**Try this**  " + note["probe"],
                    "",
                    "**Caller judgment**  " + note["judgment"],
                    "",
                    f"**Rattle check · {rule['kind']}**  {rule['scope']}",
                    "",
                    *(
                        f"- **{label}** · `{clause['status']}` · {clause['note']}"
                        for label, clause in zip(
                            ("Workflow", "Completion", "Failure"), clauses, strict=True
                        )
                    ),
                    "",
                    f"[Rule and specification](../../verification/rattle/skills/variants.jsonl#L{line}) · "
                    f"[Clause inputs](../../verification/rattle/skills/coverage.jsonl#L{coverage_line}) · "
                    f"`./sema --library agent-skills coverage {name}`",
                    "",
                ]
            )
            if meta.get("related"):
                related = " · ".join(link(by_id[ref]) for ref in meta["related"])
                lines.extend([f"**Related skills**  {related}", ""])
            lines.append(
                f"[{source['repo']} / {source['slug']}]({source['url']}) · "
                f"[Full card and identity](../../libraries/agent-skills/cards.jsonl#L{rows_by_name[name]})"
            )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate the two Sema design manuals.")
    parser.add_argument(
        "--check", action="store_true", help="Compare both volumes without writing."
    )
    check = parser.parse_args(argv).check
    if not VOCAB_DIR.exists():
        print(f"error: {VOCAB_DIR} not found", file=sys.stderr)
        return 1
    patterns = load_patterns(VOCAB_DIR, STAGING_DIR)
    sidecar = load_sidecar(SIDECAR)

    content = render_manual(patterns, sidecar)
    companion = render_skill_manual(REPO_ROOT / "libraries" / "agent-skills")
    if check:
        stale = [
            p.name
            for p, text in ((OUTPUT, content), (OUTPUT.with_name("agent-skills.md"), companion))
            if not p.is_file() or p.read_bytes() != text.encode("utf-8")
        ]
        if stale:
            print("Regenerate " + ", ".join(stale), file=sys.stderr)
            return 1
        print("Both design manuals match their sources.")
        return 0
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(content, encoding="utf-8")
    OUTPUT.with_name("agent-skills.md").write_text(companion, encoding="utf-8")

    def _fill_stat(attr_path: tuple) -> int:
        n = 0
        for entry in sidecar.values():
            cursor = entry
            for key in attr_path:
                cursor = (cursor or {}).get(key) if isinstance(cursor, dict) else None
            if cursor:
                n += 1
        return n

    print(f"✓ Wrote {OUTPUT.relative_to(REPO_ROOT)}")
    print(f"  Patterns: {len(patterns)}")
    print(f"  Sidecar entries: {len(sidecar)}")
    print("  Fill stats:")
    print(f"    motivation.why_this_layer: {_fill_stat(('motivation', 'why_this_layer'))}")
    print(f"    motivation.why_it_exists:  {_fill_stat(('motivation', 'why_it_exists'))}")
    print(f"    motivation.removability:   {_fill_stat(('motivation', 'removability'))}")
    print(f"    usage.intended:            {_fill_stat(('usage', 'intended'))}")
    print(f"    design.tensions:           {_fill_stat(('design', 'tensions'))}")
    print(f"    design.tradeoffs:          {_fill_stat(('design', 'tradeoffs'))}")
    print(f"    design.critique:           {_fill_stat(('design', 'critique'))}")
    print(f"    family_discussion:         {_fill_stat(('family_discussion',))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
