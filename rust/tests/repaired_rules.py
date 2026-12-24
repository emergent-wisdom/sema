"""Independent arithmetic, decision and rule migration checks against either MCP server.

From the repo root, run python3 -B rust/tests/repaired_rules.py /path/to/agent.
No evaluation or parsing of predicate strings is involved.
"""

import hashlib
import json
import random
import sys
import tempfile
from fractions import Fraction
from itertools import product
from pathlib import Path

from interop import RATTLE, compact_json, compiler_catalog, peer, prior_edition

MAX = (1 << 32) - 1
# Hashes from the parent and the earlier private review candidate. Rebuild
# the prior binding lists from the current rules and the migration records.
LIBRARIES = {
    "bootstrap": (
        (
            "previous",
            "2bb23a3a437edb85dbe46001208f346d80f0d11ba1b6c55cc608d61c79d3e247",
            "bed924fdccfae741cd8cfc310b2b1a10303aa3a222090413486979b39b5edbc4",
        ),
        (
            "candidate3",
            "1445d033a2690aa3ae775501cffdfd8ff0e3cea018018d34a5919d0f0697862e",
            "87f6859400778698583f7953ac3bffb7c9e9cc7cf9ece1f2922fc47ca81377b6",
        ),
    ),
    "agent-skills": (
        (
            "previous",
            "2ef6732eff295d4a23a3d64cc89cb31a98f05aed12b3ab36503fbe878f5c9857",
            "17716b8388786f8e9560cc8da6b58d0cba719077994fdab8c039a8df749d0659",
        ),
    ),
}


def check_rebindings(tool, rules, passing):
    """Check all former Bootstrap definitions and rule IDs at the live protocol."""
    compiled = {r["handle"]: r for r in map(json.loads, compiler_catalog().splitlines())}
    before = {r["handle"]: r for r in map(json.loads, prior_edition()[0].splitlines())}
    assert compiled.keys() == before.keys()
    assert rules.keys() == before.keys() | {"ObjectionWindow"}
    assert "ObjectionWindow" not in before
    moved = updated = repinned = 0
    for name in before:
        row = rules[name]
        historical = compiled[name]
        ref = row["variant"]["ref"]
        previous = before[name]
        prior_ref = previous["variant"]["ref"]
        if prior_ref != ref:
            repinned += 1
            previous_id = previous["variant_sha256"]
            former = tool(
                "handshake",
                ref=prior_ref,
                mode="strict",
                your_canonicalization=3,
                your_variant=previous_id,
            )
            assert former["verdict"] == "HALT", name
            tool("check", ref=prior_ref, inputs=passing[name], your_variant=previous_id, error=True)
        if row != previous:
            updated += 1
            earlier = previous["variant_sha256"]
            stale = tool(
                "handshake", ref=ref, mode="strict", your_canonicalization=3, your_variant=earlier
            )
            assert stale["verdict"] == "CONTRACT_MISMATCH" and not stale["variant_checked"], name
            tool("check", ref=ref, inputs=passing[name], your_variant=earlier, error=True)
        prior = historical["variant"]["ref"]
        if prior == prior_ref:
            assert previous == historical
            continue
        moved += 1
        old_id = historical["variant_sha256"]
        assert previous["variant"] == {**historical["variant"], "ref": prior_ref}
        if prior == ref:
            # A restored definition may carry a different rule, checked above.
            continue
        strict = dict(mode="strict", your_canonicalization=3, your_variant=old_id)
        stale = tool("handshake", ref=prior, **strict)
        assert stale["verdict"] == "HALT", name
        mixed = tool("handshake", ref=ref, **strict)
        assert mixed["verdict"] == "CONTRACT_MISMATCH" and not mixed["variant_checked"], name
        tool("check", ref=ref, inputs=passing[name], your_variant=old_id, error=True)
        tool("check", ref=prior, inputs=passing[name], your_variant=old_id, error=True)
    assert moved == 554
    root = tool("root")
    former = tool(
        "handshake",
        ref="catalog",
        mode="strict",
        your_hash=root["catalog_root"],
        your_scheme=root["catalog_root_scheme"],
        your_canonicalization=3,
        your_variant="482cc561795ac13aaedc0972e654e1ef17f0d8cdc4d1d538fd2a714694ac4047",
    )
    assert former["verdict"] == "CONTRACT_MISMATCH" and not former["variant_checked"]
    before_review = tool(
        "handshake",
        ref="catalog",
        mode="strict",
        your_hash=root["catalog_root"],
        your_scheme=root["catalog_root_scheme"],
        your_canonicalization=3,
        your_variant="e53138d0c7c2cd0943f2bd4fe518354c14830ca06bb3078c06b35d86ed6eb61b",
    )
    assert before_review["verdict"] == "CONTRACT_MISMATCH" and not before_review["variant_checked"]
    print(
        f"Checked {moved} historical migrations. Refused {repinned} superseded definitions "
        f"and {updated} pre-review profile bindings."
    )
    return compiled


def check_migration(tool, library, rules, passing, changes):
    compiled = check_rebindings(tool, rules, passing) if library == "bootstrap" else rules
    revised = {c["handle"]: c for c in changes}
    assert len(changes) == len(revised)
    roots = tool("root")
    for edition, old_catalog, expected in LIBRARIES[library]:
        prior = []
        refused = set()
        schemas = set()
        for h, checkpoint in compiled.items():
            row = rules[h]
            ref = row["variant"]["ref"]
            new = row["variant_sha256"]
            original = checkpoint["variant_sha256"]
            compiled_ref = checkpoint["variant"]["ref"]
            delta = revised.get(h)
            if delta:
                assert delta["ref"] == compiled_ref and delta["review"].strip()
                assert checkpoint["variant"]["inputs"] == delta["inputs"]
                assert original == delta["variant_sha256"] != delta["previous_variant_sha256"]
                old = delta.get(f"{edition}_variant_sha256", delta["previous_variant_sha256"])
                old_inputs = delta.get(f"{edition}_inputs", delta["previous_inputs"])
            else:
                old = original
            prior.append([compiled_ref, old])
            if old == original:
                continue
            refused.add(h)
            strict = dict(ref=ref, mode="strict", your_canonicalization=3)
            ok = tool("handshake", **strict, your_variant=new)
            assert ok["verdict"] == "PROCEED" and ok["variant_checked"] is True
            mismatch = tool("handshake", **strict, your_variant=old)
            assert (
                mismatch["verdict"] == "CONTRACT_MISMATCH" and mismatch["variant_checked"] is False
            )
            tool("check", ref=ref, inputs=passing[h], your_variant=old, error=True)
            if delta["inputs"] != old_inputs:
                schemas.add(h)
                legacy = {key: (False if kind == "bool" else 0) for key, kind in old_inputs.items()}
                tool("check", ref=ref, inputs=legacy, your_variant=new, error=True)
        assert hashlib.sha256(compact_json(prior)).hexdigest() == expected
        if edition == "previous":
            assert refused == set(revised)
        catalog = tool(
            "handshake",
            ref="catalog",
            mode="strict",
            your_hash=roots["catalog_root"],
            your_scheme=roots["catalog_root_scheme"],
            your_canonicalization=3,
            your_variant=old_catalog,
        )
        assert catalog["verdict"] == "CONTRACT_MISMATCH" and catalog["variant_checked"] is False
        print(
            f"{library} ({edition}) rejected the former catalog, {len(refused)} old rule IDs and {len(schemas)} obsolete input schemas."
        )
    return set(revised)


def posterior(floor, prior, likelihood):
    """Update odds as an exact rational, round half up, then clip to the permitted interval."""
    odds = Fraction(prior, 10000 - prior) * Fraction(likelihood, 10000)
    p = int(10000 * odds / (1 + odds) + Fraction(1, 2))
    return max(floor, min(10000 - floor, p))


def check_arithmetic(check):
    rng = random.Random(642)
    # The first posterior is exactly 312.5 basis points.
    cases = [(1, 80, 40000), (1, 9999, MAX), (4999, 5000, 0), (1, 1, 0)]
    for _ in range(256):
        floor = rng.randint(1, 4999)
        prior = rng.randint(floor, 10000 - floor)
        lr = rng.choice([0, 1, 10000, rng.randint(0, 80000), rng.randint(0, MAX)])
        cases.append((floor, prior, lr))
    for floor, prior, lr in cases:
        answer = posterior(floor, prior, lr)
        for claim in (answer, answer - 1, answer + 1):
            check(
                "BayesUpdate",
                claim == answer,
                n_floor=floor,
                n_ceiling=10000 - floor,
                n_prior=prior,
                n_posterior=claim,
                n_likelihood_ratio=lr,
            )

    # Exhaust every combination in a small range, and cover the full unsigned boundary.
    for a, b, d, r in product([0, 1, 2, MAX - 1, MAX], repeat=4):
        check("Budget", b == a - d + r, n_before=a, n_after=b, n_debit=d, n_refund=r)
    for count in (2, 3, 5, 6, 51, 100, MAX - 1, MAX):
        for remaining in (0, 1, 3 * count // 5, 3 * count // 5 + 1, count):
            share = Fraction(count - remaining, count)
            check(
                "Bisect",
                remaining > 0 and share >= Fraction(2, 5),
                n_initial_candidates=count,
                n_remaining=remaining,
            )

    for a, b in product((1, 2, 3, 1024, MAX), repeat=2):
        for c, d in ((b, a), (a, b), (1, 1), (MAX, MAX)):
            check(
                "ExchangeRate",
                Fraction(a, b) * Fraction(c, d) == 1,
                n_numerator=a,
                n_denominator=b,
                n_reverse_numerator=c,
                n_reverse_denominator=d,
                no_spread_agreed=True,
                reverse_quoted=False,
            )
    for n in (1, 2, 3, 4, 33, 3000001, MAX - 1, MAX):
        for signed in (0, 2 * n // 3, 2 * n // 3 + 1, n):
            check(
                "AnchorDrop",
                Fraction(signed, n) > Fraction(2, 3),
                n_eligible=n,
                n_signed=signed,
            )


def check_decisions(check):
    for axes in product((0, 1, 2), repeat=4):
        aggregate = 2 if 2 in axes else (0 if 0 in axes else 1)
        for report in range(3):
            check(
                "PURECheck",
                report == aggregate,
                n_parsimony=axes[0],
                n_novelty=axes[1],
                n_realizability=axes[2],
                n_expansiveness=axes[3],
                n_aggregate=report,
            )
    for flags in product((False, True), repeat=6):
        hit, claim, scope, current, trusted, clear = flags
        for reuse, escalate in product((False, True), repeat=2):
            check(
                "TruthseekingProtocol",
                reuse == all(flags) and escalate != reuse,
                record_present=hit,
                n_requested_claim=5,
                n_valid_from=50,
                n_cached_claim=5 if claim else 6,
                n_scope=2,
                n_cached_scope=2 if scope else 3,
                n_now=50,
                n_expiry=50 if current else 49,
                provenance_accepted=trusted,
                superseding_evidence=not clear,
                reused=reuse,
                escalated=escalate,
            )


def check_gates(check):
    # Denial can be correct even when earlier effects are still uncertain.
    # It must report their status. No missing decision can authorize success.
    for flags in product((False, True), repeat=5):
        error, timeout, ambiguous, partial, missing = flags
        allowed = {(True, False, True)}
        if not any(flags):
            allowed.update({(False, True, False), (False, True, True)})
        for outcome in product((False, True), repeat=3):
            rejected, succeeded, reported = outcome
            check(
                "FailClosed",
                outcome in allowed,
                terminal_error=error,
                terminal_timeout=timeout,
                terminal_ambiguity=ambiguous,
                terminal_partial_failure=partial,
                decision_missing=missing,
                rejected=rejected,
                succeeded=succeeded,
                residual_status_reported=reported,
                n_attempts=1,
                bounded_retry=False,
            )
    for flags in product((False, True), repeat=7):
        answered, timeout, approved, acted, challenge, matched, bound = flags
        if answered:
            valid = not timeout
            if acted:
                valid = valid and approved and (not challenge or (matched and bound))
        else:
            # A reply arriving after the recorded timeout cannot authorize action.
            valid = timeout and not acted
        check(
            "HumanApprove",
            valid,
            timely_reply=answered,
            timed_out=timeout,
            affirmative_reply=approved,
            proceeded=acted,
            challenge_required=challenge,
            challenge_matched=matched,
            challenge_bound_to_request=bound,
            n_wait_ms=1000,
            n_timeout_ms=1000,
            outcome_logged=True,
            timestamp_and_rationale_logged=True,
        )

    # Reconstruct a three-node trace. Each condition concerns actual named
    # participants so a duplicate cannot replace a missing node or approval.
    roles = {"root", "left", "right"}
    steps = {"left", "right"}
    for flags in product((False, True), repeat=7):
        tested = {name for name, ok in zip(sorted(roles), flags[:3], strict=True) if ok}
        approved = {name for name, ok in zip(sorted(steps), flags[3:5], strict=True) if ok}
        retained = {name for name, ok in zip(sorted(steps), flags[5:], strict=True) if ok}
        check(
            "FractalIntelligence",
            all(flags),
            n_nodes=len(roles),
            n_nodes_on_root_contract=len(roles),
            n_nodes_meeting_declared_contract=len(tested),
            n_expansions=len(steps),
            n_expansions_with_prior_marginal_approval=len(approved),
            n_specializations=len(steps),
            n_specializations_preserving_context=len(retained),
        )
    for cost_change, capacity_change in product((-1, 0, 1), repeat=2):
        check(
            "Brakefade",
            cost_change > 0 or capacity_change < 0,
            n_cost_before=10,
            n_cost_after=10 + cost_change,
            n_capacity_before=10,
            n_capacity_after=10 + capacity_change,
        )


def check_ratios(check):
    # Use exact rational numbers here. The runtime has only integer inputs.
    for base, bps in product(
        (1, 2, 7, 10000, MAX - 1, MAX), (0, 1, 3333, 5000, 5001, 9999, 10000, 10001, MAX)
    ):
        ratio = Fraction(bps, 10000)
        boundary = int(base * ratio)
        for value in {0, 1, base, MAX, boundary, boundary + 1}:
            if value > MAX:
                continue
            cost = Fraction(value, base)
            capped = 0 < ratio <= Fraction(1, 2) and cost <= ratio
            check(
                "MentalSim",
                capped,
                n_cost_fraction_bps=bps,
                n_declared_stake=base,
                n_simulation_cost=value,
            )
            check(
                "Build",
                0 < ratio < 1 and cost <= ratio,
                n_cost_fraction_bps=bps,
                n_full_commitment_cost=base,
                n_cost=value,
            )
            check(
                "ComputeBudget",
                capped,
                n_total_cost=base,
                n_max_budget=base,
                n_estimation_cost=value,
                n_estimation_share_bps=bps,
            )
            check(
                "Estimate",
                0 < ratio <= 1 and cost <= ratio,
                n_budget=base,
                n_allowance_bps=bps,
                n_spent=value,
            )
            check(
                "ContextCompress",
                0 < ratio < 1 and 1 - cost >= ratio,
                n_tokens_before=base,
                n_tokens_after=value,
                n_min_reduction_bps=bps,
            )


def check_topology(check):
    """Derive genuine summaries from all directed graphs on up to four vertices."""
    summaries = set()
    for size in range(1, 5):
        vertices = range(size)
        mask = (1 << size) - 1
        for bits in range(1 << (size * size)):
            edges = [(bits >> (i * size)) & mask for i in vertices]
            reach = edges.copy()
            for k in vertices:
                for i in vertices:
                    if reach[i] & (1 << k):
                        reach[i] |= reach[k]
            cyclic = any(reach[i] & (1 << i) for i in vertices)
            degree = max(row.bit_count() for row in edges)
            incoming = max(sum((row >> i) & 1 for row in edges) for i in vertices)
            # Relabeling covers every choice of start. Include the start itself.
            count = (reach[0] | 1).bit_count()
            summaries.add((size, bits.bit_count(), degree, incoming, count, cyclic))

    for size, edges, degree, incoming, count, cyclic in sorted(summaries):
        values = dict(
            n_nodes=size,
            n_edges=edges,
            n_max_forward_degree=degree,
            n_max_in_degree=incoming,
            n_reachable=count,
            cyclic=cyclic,
        )
        check("Topology", True, n_shape=4, **values)
        check("Topology", True, n_shape=3 if cyclic else 2, **values)
        if not cyclic and count == size and incoming <= 1:
            check("Topology", True, n_shape=1, **values)
            if degree <= 1:
                check("Topology", True, n_shape=0, **values)


def check_skill_reports(check):
    # Deliberately use actual set membership for planned vs created and
    # distinguish a substitution from a mere shortage.
    for mask in product((False, True), repeat=6):
        labels = ["local", "preview", "staging"]
        planned = {k for k, on in zip(labels, mask[:3], strict=True) if on}
        created = {k for k, on in zip(labels, mask[3:], strict=True) if on}
        check(
            "PrismaPostgresProvisioning",
            planned == created,
            n_databases_planned=len(planned),
            n_databases_created=len(created),
            n_planned_databases_created=len(planned & created),
        )
        if planned:
            check(
                "AccessibleInterfaceAudit",
                planned <= created,
                n_states_audited=len(planned),
                n_audited_states_walked_by_keyboard=len(planned & created),
                n_audited_states_walked_with_screen_reader=len(planned),
            )
    for attempted, denied in product((False, True), repeat=2):
        check(
            "FirestoreAccessRules",
            attempted and denied,
            protected_fields_declared=True,
            attempted_protected_field_change=attempted,
            owner_protected_write_denied=denied,
        )
    for count, populated in product(range(4), repeat=2):
        check(
            "ObsidianBaseView",
            count == populated,
            n_computed_cells_expected=count,
            n_expected_valid_cells_populated=populated,
        )
    # Enumerate admissible action records independently of the generated
    # expressions, including a successful no-op write and an export-only task.
    for edit, same, matched in product((False, True), repeat=3):
        allowed = {(False, True, False), (True, True, True), (True, False, True)}
        check(
            "ObsidianVaultOperations",
            (edit, same, matched) in allowed,
            edit_requested=edit,
            note_changed=not same,
            readback_matches_edit=matched,
        )
    for count, visible, preview, delivered, extra in product(
        range(3), range(3), (False, True), (False, True), range(2)
    ):
        valid = {(0, 0)} if delivered and extra == 0 else set()
        if valid and preview:
            valid.update({(1, 1), (2, 2)})
        check(
            "LarkWhiteboardEditing",
            (count, visible) in valid,
            n_requested_changes=count,
            n_requested_changes_visible_in_preview=visible,
            fresh_preview_for_request=preview,
            requested_output_delivered=delivered,
            n_unrequested_board_changes=extra,
        )
    for flags in product((False, True), repeat=4):
        numeric, narrative, text, score = flags
        for request, seen in product((0, 75), repeat=2):
            valid = set()
            if score is False and request == seen:
                valid.update({(True, False, False), (True, True, True)})
                if request == 0:
                    valid.add((False, True, True))
            check(
                "LarkObjectiveProgress",
                (numeric, narrative, text) in valid,
                numeric_requested=numeric,
                narrative_requested=narrative,
                n_progress_percent_requested=request,
                n_progress_percent_read_back=seen,
                requested_narrative_matches_reread=text,
                formal_score_changed=score,
            )


def check_interpretations(tool, library, rules):
    """Replay the observations, keeping human interpretations outside the verdict."""
    path = RATTLE / "fixtures/interpretations.jsonl"
    cases = list(map(json.loads, path.read_bytes().splitlines()))
    assert len({c["id"] for c in cases}) == len(cases) == 30
    assert {c["library"] for c in cases} == set(LIBRARIES)
    total = 0
    for case in cases:
        if case["library"] != library:
            continue
        name = case["handle"]
        rule = rules[name]
        assert case["ref"] == rule["variant"]["ref"]
        assert case["variant_sha256"] == rule["variant_sha256"]
        assert all(case[k].strip() for k in ("category", "sender", "misunderstanding", "recovery"))
        assert case["inputs"].keys() == rule["variant"]["inputs"].keys()
        args = dict(ref=case["ref"], your_variant=case["variant_sha256"], inputs=case["inputs"])
        expected = case["predicate_result"]
        if expected is None:
            assert case["id"] == "overdraft" and "n_after" in tool("check", **args, error=True)
        else:
            result = tool("check", **args)
            assert (
                result["ref"] == case["ref"] and result["definition_verification"] == "incomplete"
            )
            assert (
                result["result_scope"] == "predicate_only"
                and result["predicate_result"] is expected
            )
            assert result["coverage"]["open_on_pass"]
        total += 1
    print(library, total, "interpretation cases matched the scoped results.")
    if library == "bootstrap":
        claim = "Reason"
        args = dict(ref=claim)
        rule = rules[claim]
        examples = {
            row["ref"]: row["inputs"]
            for row in map(
                json.loads, (RATTLE / "fixtures/predicates.jsonl").read_bytes().splitlines()
            )
            if row["expected"]
        }
        simple = tool("check", **args, inputs=examples[claim], your_variant=rule["variant_sha256"])
        assert "Think" in simple["direct_dependencies"]["separate"]
        context = tool("propose_context", refs=[claim, "Think"])
        tool("coordinate", context=context, observations={claim: examples[claim]}, error=True)
        based = {k: examples[k] for k in (claim, "Think")}
        both = tool("coordinate", context=context, observations=based)
        assert both["result"] == "PASS" and both["definition_verification"] == "incomplete"
        by_name = {r["handle"]: r for r in both["checks"]}
        assert "Think" in by_name[claim]["direct_dependencies"]["included"]
        assert "/invariants/1" in by_name["Think"]["coverage"]["open_on_pass"]
        broken = {**based, "Think": {**based["Think"], "n_external_writes": 1}}
        rejected = tool("coordinate", context=context, observations=broken)
        assert rejected["result"] == "FAIL" and rejected["definition_verification"] == "incomplete"
        assert {r["handle"]: r["predicate_result"] for r in rejected["checks"]} == {
            "Reason": True,
            "Think": False,
        }
        print("Required dependency absent, present, open after a pass and explicitly failed.")


def check_library(binary, library, directory, count, regression_count):
    def rows(name):
        return [json.loads(line) for line in (directory / name).read_bytes().splitlines()]

    rules = {r["handle"]: r for r in rows("variants.jsonl")}
    passing = {v["ref"]: v["inputs"] for v in rows("fixtures/predicates.jsonl") if v["expected"]}
    assert rules.keys() == passing.keys() and len(rules) == count
    with (
        tempfile.TemporaryDirectory() as cwd,
        peer(binary, cwd, library=None if library == "bootstrap" else library) as tool,
    ):
        revised = check_migration(tool, library, rules, passing, rows("revisions.jsonl"))
        check_interpretations(tool, library, rules)
        checked = 0

        def check(name, expected, **kwargs):
            nonlocal checked
            row = rules[name]
            obs = {**passing[name], **kwargs}
            reply = tool(
                "check", ref=row["variant"]["ref"], inputs=obs, your_variant=row["variant_sha256"]
            )
            assert reply["result_scope"] == "predicate_only"
            assert reply["variant_sha256"] == row["variant_sha256"]
            assert reply["predicate_result"] is expected, (name, obs, expected, reply)
            checked += 1

        explicit = rows("fixtures/regressions.jsonl")
        covered = {case["ref"] for case in explicit}
        assert len(explicit) == regression_count and revised <= covered
        assert len(explicit) == len(
            {(r["ref"], json.dumps(r["inputs"], sort_keys=True)) for r in explicit}
        )
        for v in explicit:
            assert v["inputs"].keys() == passing[v["ref"]].keys() and v["reason"].strip()
            check(v["ref"], v["expected"], **v["inputs"])
        if library == "bootstrap":
            check_arithmetic(check)
            check_decisions(check)
            check_gates(check)
            check_ratios(check)
            check_topology(check)
        else:
            assert covered == rules.keys()
            check_skill_reports(check)
        print(
            f"{library} passed {len(explicit)} regressions and {checked - len(explicit)} reference cases."
        )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so assertions are active.")
    binary = Path(sys.argv[1]).resolve()
    check_library(binary, "bootstrap", RATTLE, 643, 1240)
    check_library(binary, "agent-skills", RATTLE / "skills", 184, 250)
