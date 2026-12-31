"""Pair the native Rust agent with the Rattle agent and require them to interoperate.

From the repository root, run

    python3 -B rattle/tests/peers.py /absolute/path/sema /absolute/path/sema-rattle

with Python 3.12, cryptography>=40 and assertions enabled. Both executables serve MCP
over stdio from an empty directory. rust/tests/interop.py and rust/tests/evidence.py
test one agent at a time. Every check here needs both.

Identities, rules, reviews and verdicts must be the same on both agents. The wording
of a refusal and other advisory text belong to each runtime and are not compared.
"""

import hashlib
import json
import os
import re
import secrets
import subprocess
import sys
import tempfile
import time
from collections import Counter
from contextlib import ExitStack, contextmanager
from copy import deepcopy
from itertools import permutations, product
from pathlib import Path
from unittest.mock import patch

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / name) for name in ("rust/tests", "examples", "src")]

from interop import RATTLE, compact_json, peer
from sign_reading import policy_digest, sign_reading

from sema.core.hashing import CATALOG_ROOT_SCHEME, SEMANTIC_ROOT_SCHEME

VARIANT_SCHEME = "sema-rattle-context-v1"
DIGEST = re.compile(r"[0-9a-f]{64}")
ABSENT = "<absent>"
# A verified proposal must repeat these. Advisory text may differ between runtimes.
AGREED = (
    "context_hash catalog_root root_scheme canonicalization count patterns "
    "variant_scheme variant_hash bindings"
).split()


def canonical(value):
    """Serialize with sorted keys. Field order is free, but true is not 1 and 3 is not 3.0."""
    return json.dumps(value, sort_keys=True, ensure_ascii=False)


def difference(a, b):
    """Narrow a mismatch to the fields that differ instead of printing two whole records."""
    if isinstance(a, dict) and isinstance(b, dict):
        return {
            key: difference(a.get(key, ABSENT), b.get(key, ABSENT))
            for key in sorted(a.keys() | b.keys())
            if canonical(a.get(key, ABSENT)) != canonical(b.get(key, ABSENT))
        }
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        first = next(
            i for i, (x, y) in enumerate(zip(a, b, strict=True)) if canonical(x) != canonical(y)
        )
        return {first: difference(a[first], b[first])}
    return repr(a)[:160], repr(b)[:160]


def exactly(actual, wanted, where):
    """Require a whole reply. A failure lists (actual, expected) values."""
    assert canonical(actual) == canonical(wanted), (where, difference(actual, wanted))


def expect(reply, where, /, **facts):
    """Require the named fields of one reply. A failure lists (actual, expected) values."""
    for key, wanted in facts.items():
        actual = reply.get(key, ABSENT)
        assert canonical(actual) == canonical(wanted), (
            where,
            key,
            difference(actual, wanted),
            str(reply)[:200],
        )
    return reply


def same(agents, tool, /, **args):
    """Ask both agents and require one answer. A failure lists (Rust, Rattle) values."""
    rust, rattle = (call(tool, **args) for call in agents.values())
    assert canonical(rust) == canonical(rattle), (
        tool,
        str(args)[:160],
        difference(rust, rattle),
    )
    return rust


def refused(agents, tool, /, **args):
    """Both agents must refuse. Each may word its refusal in its own way."""
    for call in agents.values():
        call(tool, error=True, **args)


def altered(digest):
    """Change the last digit, which a comparison of prefixes would miss."""
    return digest[:-1] + ("1" if digest.endswith("0") else "0")


def variant_hash(pairs):
    """Bind sorted [full ID, rule digest] pairs the way a context proposal does."""
    return hashlib.sha256(VARIANT_SCHEME.encode() + b"\0" + compact_json(pairs)).hexdigest()


@contextmanager
def blame(name):
    """Say which agent a startup, transport or tool failure came from."""
    try:
        yield
    except Exception as failure:
        failure.add_note(f"Agent: {name}")
        raise


def named(name, tool):
    def call(*args, **kwargs):
        with blame(name):
            return tool(*args, **kwargs)

    return call


@contextmanager
def session(binaries, cwd, library=None, policies=None):
    """Start the Rust and the Rattle server. Each sees only its own operator's policy."""
    with ExitStack() as stack:
        agents = {}
        for name, binary in binaries.items():
            policy = {"SEMA_EVIDENCE_POLICY": policies[name]} if policies else {}
            with blame(name), patch.dict(os.environ, policy):
                tool = stack.enter_context(peer(binary, cwd, library=library))
            agents[name] = named(name, tool)
        yield agents


def examples(directory, count):
    """Read the shipped accepting and rejecting observations, one of each for every rule."""
    path = directory / "fixtures/predicates.jsonl"
    batches = {True: {}, False: {}}
    for line in path.read_text(encoding="utf-8").splitlines():
        vector = json.loads(line)
        batch = batches[vector["expected"]]
        assert vector["ref"] not in batch, (path, vector["ref"])
        batch[vector["ref"]] = vector["inputs"]
    assert len(batches[True]) == count and batches[True].keys() == batches[False].keys(), path
    return batches


def check_handshake(agents, identity, digest, /, **offer):
    """A strict offer with the peer's rule digest proceeds. One changed digit does not."""
    assert DIGEST.fullmatch(digest or ""), (identity, digest)
    offer.update(mode="strict", your_canonicalization=3)
    bound = dict(full_sema_id=identity, variant_sha256=digest)
    agreed = same(agents, "handshake", **offer, your_variant=digest)
    proceed = dict(verdict="PROCEED", assurance="full_hash", variant_checked=True)
    expect(agreed, identity, **proceed, **bound)
    drift = same(agents, "handshake", **offer, your_variant=altered(digest))
    expect(drift, identity, verdict="CONTRACT_MISMATCH", variant_checked=False, **bound)


def check_rules(agents, names, title):
    """Both agents must hold the same roots and the same rule for every card."""
    roots = same(agents, "root")
    expect(
        roots,
        title,
        pattern_count=len(names),
        canonicalization=3,
        semantic_root_scheme=SEMANTIC_ROOT_SCHEME,
        catalog_root_scheme=CATALOG_ROOT_SCHEME,
    )
    for scope, key in (("vocab", "semantic_root"), ("catalog", "catalog_root")):
        check_handshake(
            agents,
            f"sema:{scope}#mh:SHA-256:{roots[key]}",
            roots["variant_catalog_sha256"],
            ref=scope,
            your_hash=roots[key],
            your_scheme=roots[key + "_scheme"],
        )
    rules = {}
    for name in names:
        rule = same(agents, "variant", ref=name)
        ref = rule["variant"]["ref"]
        assert re.fullmatch(rf"sema:{re.escape(name)}#mh:SHA-256:[0-9a-f]{{64}}", ref), ref
        short = f"{name}#{ref.rsplit(':', 1)[1][:4]}"
        for query, kind in ((short, "short"), (ref, "full")):
            (match,) = same(agents, "search", query=query)
            expect(match, ref, sema_id=ref, reference_match=kind)
        refused(agents, "search", query=ref[:-1] + ("0" if ref[-1] != "0" else "1"))
        assert rule["variant"]["inputs"] and rule["variant"]["scope"].strip(), name
        check_handshake(agents, ref, rule["variant_sha256"], ref=ref)
        rules[name] = rule
    kinds = Counter(rule["variant"]["kind"] for rule in rules.values())
    tally = ", ".join(f"{count} {kind}" for kind, count in sorted(kinds.items()))
    print(f"{title}: both agents hold the same roots and {len(rules)} rules ({tally}).")
    print(f"{title}: each accepted every rule digest and rejected an altered one.")
    print(f"{title}: both matched short and full searches and refused same-prefix changes.")
    return roots, rules


def check_reviews(agents, rules, title):
    """Clause reviews and the links they follow must be the same on both agents."""
    records = {}
    for name, rule in rules.items():
        report = same(agents, "coverage", ref=rule["variant"]["ref"])
        record = report["records"][name]
        exactly(report, {"root": name, "depth": 0, "count": 1, "records": {name: record}}, name)
        bound = {key: rule["variant"][key] for key in ("ref", "kind", "scope", "predicate")}
        expect(
            record,
            name,
            handle=name,
            variant_sha256=rule["variant_sha256"],
            definition_verification="incomplete",
            **bound,
        )
        records[name] = record

    def linked(name, depth):
        found = {name}
        for _ in range(depth):
            found |= {edge["handle"] for h in found for edge in records[h]["dependencies"]}
        return found

    # Depth one adds each linked review once. Follow the three most linked rules further.
    hubs = sorted(records, key=lambda name: -len(records[name]["dependencies"]))[:3]
    for name, depth in [(name, 1) for name in records] + [(hub, 3) for hub in hubs]:
        reviews = {handle: records[handle] for handle in linked(name, depth)}
        expected = {"root": name, "depth": depth, "count": len(reviews), "records": reviews}
        exactly(same(agents, "coverage", ref=name, depth=depth), expected, (name, depth))

    statuses = ("checked", "partial", "unchecked")
    clauses = {
        name: Counter(clause["status"] for clause in record["clauses"])
        for name, record in records.items()
    }
    total = sum(clauses.values(), Counter())
    assert total.keys() <= set(statuses), total
    links = sum(len(record["dependencies"]) for record in records.values())
    print(
        f"{title}: matched {len(records)} clause reviews and {links} dependency links "
        f"({', '.join(f'{total[status]} {status}' for status in statuses)} clauses)."
    )
    # A check repeats these counts and points to the full review.
    return {
        name: {
            "tool": "sema_coverage",
            "definition_verification": "incomplete",
            "open_on_pass": [
                c["path"] for c in records[name]["clauses"] if c["status"] != "checked"
            ],
            **{status: counts[status] for status in statuses},
        }
        for name, counts in clauses.items()
    }


def check_examples(agents, rules, summaries, batches):
    """Both agents evaluate both shipped examples of every rule under the agreed digest."""
    singles = {True: {}, False: {}}
    for expected, observations in batches.items():
        for name, inputs in observations.items():
            rule, digest = rules[name]["variant"], rules[name]["variant_sha256"]
            assert inputs.keys() == rule["inputs"].keys(), (name, sorted(inputs))
            # Name the rule as a peer would: by full ID and digest, never by handle alone.
            named_rule = dict(ref=rule["ref"], inputs=inputs)
            reply = same(agents, "check", **named_rule, your_variant=digest)
            expect(
                reply,
                (name, expected),
                handle=name,
                predicate_result=expected,
                ref=rule["ref"],
                definition_verification="incomplete",
                kind=rule["kind"],
                scope=rule["scope"],
                result_scope="predicate_only",
                coverage=summaries.get(name),
                variant_sha256=digest,
            )
            assert reply["direct_dependencies"]["included"] == [], (name, reply)
            if expected:  # Evidence that would pass must not be judged by a different rule.
                refused(agents, "check", **named_rule, your_variant=altered(digest))
            singles[expected][name] = reply
    return singles


def batched(check, chosen):
    """A batch reports which direct dependencies ran in it too, each as its own check."""
    targets = check["direct_dependencies"]["separate"]
    split = {
        "included": [target for target in targets if target in chosen],
        "separate": [target for target in targets if target not in chosen],
    }
    return {**check, "direct_dependencies": split}


def check_exchange(agents, rules, roots, singles, batches, selection):
    """Each agent verifies the other's proposal and evaluates shipped evidence under it."""
    names = sorted(selection)
    chosen = set(names)
    pairs = [[rules[name]["variant"]["ref"], rules[name]["variant_sha256"]] for name in names]
    accepting = {name: batches[True][name] for name in names}
    odd = len(names) // 2
    # A peer with one different rule sends the same definitions and a different digest.
    forged = deepcopy(pairs)
    forged[odd][1] = altered(forged[odd][1])
    for sender, receiver in permutations(agents, 2):
        route = f"{sender} -> {receiver}, {len(names)} rules"
        verifier = agents[receiver]
        offer = agents[sender]("propose_context", refs=selection)
        expect(
            offer,
            route,
            count=len(names),
            canonicalization=3,
            root_scheme=CATALOG_ROOT_SCHEME,
            variant_scheme=VARIANT_SCHEME,
            bindings=pairs,
            variant_hash=variant_hash(pairs),
        )
        assert offer["context_hash"] == offer["catalog_root"][:8], (route, offer["context_hash"])
        if len(names) == roots["pattern_count"]:  # The whole library is the catalog itself.
            expect(offer, route, catalog_root=roots["catalog_root"])
        expect(
            verifier("verify_context", context=offer),
            route,
            verdict="PROCEED",
            assurance="full_hash",
            variant_checked=True,
            **{key: offer[key] for key in AGREED},
        )
        # PASS needs every check. One rejecting example among accepting ones must fail.
        for failing in (set(), {names[odd]}, chosen):
            observations = {name: batches[name not in failing][name] for name in names}
            expect(
                verifier("coordinate", context=offer, observations=observations),
                (route, f"{len(failing)} rejecting"),
                result="FAIL" if failing else "PASS",
                result_scope="predicate_only",
                definition_verification="incomplete",
                variant_hash=offer["variant_hash"],
                checks=[batched(singles[name not in failing][name], chosen) for name in names],
            )
        # Python's three-argument check compares a 32-bit prefix and never sees the rules.
        legacy = dict(
            handles=selection,
            remote_hash=offer["context_hash"],
            remote_scheme=offer["root_scheme"],
        )
        expect(
            verifier("verify_context", **legacy),
            route,
            verdict="PROCEED",
            assurance="prefix",
            variant_checked=False,
            **{key: offer[key] for key in ("context_hash", "root_scheme", "count", "patterns")},
        )
        for change in (
            {"remote_hash": altered(offer["context_hash"])},
            {"remote_scheme": SEMANTIC_ROOT_SCHEME},
        ):
            halted = verifier("verify_context", **{**legacy, **change})
            expect(halted, route, verdict="HALT", variant_checked=False)
        # An altered rule keeps that prefix. Neither copy, not even the one with a
        # consistent variant hash, may be verified or used to evaluate passing evidence.
        consistent = {"bindings": forged, "variant_hash": variant_hash(forged)}
        for changes in ({"bindings": forged}, consistent):
            stale = {**offer, **changes}
            halted = verifier("verify_context", context=stale)
            expect(halted, route, verdict="HALT", variant_checked=False)
            verifier("coordinate", context=stale, observations=accepting, error=True)


def check_library(binaries, cwd, title, library, directory, count, pair):
    batches = examples(directory, count)
    names = sorted(batches[True])
    with session(binaries, cwd, library) as agents:
        roots, rules = check_rules(agents, names, title)
        summaries = check_reviews(agents, rules, title)
        outside = "BehaviorTestSlices" if library is None else "Think"
        refused(agents, "coverage", ref=outside)
    # A fresh pair of servers gives the examples their own time limit.
    with session(binaries, cwd, library) as agents:
        singles = check_examples(agents, rules, summaries, batches)
        print(
            f"{title}: matched all {2 * count} shipped examples under the agreed digests. "
            "Neither agent checks under an altered one."
        )
        for selection in (pair, names[::-1]):
            check_exchange(agents, rules, roots, singles, batches, selection)
        print(
            f"{title}: each agent verified the other's contexts for {len(pair)} and {count} "
            "rules, in full and by legacy prefix, ran three batches under each and refused "
            "both altered copies."
        )


def check_polls(binaries, cwd):
    """Every three-voter poll, including abstentions, ties and all quorum sizes."""
    with session(binaries, cwd) as agents:
        refs = ["Quorum", "Vote", "Ballot"]
        context = agents["Rattle"]("propose_context", refs=refs)
        members = ["Ada", "Ben", "Cy"]
        base = dict(context=context, members=members, deadline=10, closed_at=11)
        for choices in product((None, False, True), repeat=len(members)):
            ballots = [
                dict(voter=name, support=vote, at=10)
                for name, vote in zip(members, choices, strict=True)
                if vote is not None
            ]
            yes = choices.count(True)
            for k in range(1, 4):
                response = same(agents, "tally", k=k, ballots=ballots, **base)
                outcome = "APPROVE" if 2 * yes > len(ballots) else "REJECT"
                expect(
                    response,
                    (choices, k),
                    outcome="NO_QUORUM" if len(ballots) < k else outcome,
                    ayes=yes,
                    nays=len(ballots) - yes,
                    ignored=0,
                    roster_authenticated_here=False,
                )
        changed = deepcopy(context)
        entry = changed["bindings"][0]
        entry[1] = altered(entry[1])
        refused(agents, "tally", k=2, ballots=[], **{**base, "context": changed})
    print("Both agents matched 81 three-member polls and refused a changed rule.")


def barrier(required, established, contradicted=0):
    """The six EffectBarrier observations. Only eligible measurements earn credit."""
    return {
        "n_required_effects": required,
        "n_distinct_required_effects_established": established,
        "n_credited_from_acknowledgement": 0,
        "n_credited_from_wrong_run_or_target": 0,
        "n_credited_after_deadline": 0,
        "n_effects_contradicted": contradicted,
    }


def recount(policy, readings):
    """Recount signed readings as the evidence guide describes, independently of both agents."""
    wanted = {effect: row["expected"] for effect, row in policy["required"].items()}
    measured = [r for r in readings if r["kind"] == "reading"]
    agreeing = [r["effect"] for r in measured if r["value"] == wanted[r["effect"]]]
    contradicted = {r["effect"] for r in measured if r["value"] != wanted[r["effect"]]}
    established = sorted(set(agreeing) - contradicted)
    return {
        "established": established,
        "established_count": len(established),
        "missing": sorted(wanted.keys() - set(agreeing) - contradicted),
        "contradicted": sorted(contradicted),
        "duplicates": sorted({effect for effect in agreeing if agreeing.count(effect) > 1}),
        "acknowledgements": len(readings) - len(measured),
        "verified_signatures": len(readings),
        "inputs": barrier(len(wanted), len(established), len(contradicted)),
    }


def check_claims(binaries, cwd):
    """Run the Fourth Clamp both ways. One agent packages signed readings, the other recounts."""
    now = time.time_ns() // 1_000_000
    # Only this process plays the sensors. The agents see public keys and signed readings.
    keys = {effect: Ed25519PrivateKey.generate() for effect in "DCBA"}
    policy = {
        "run": "tow-" + secrets.token_hex(8),
        "target": "Saturn.1",
        "start_ms": now - 60_000,
        "deadline_ms": now + 300_000,
        "required": {
            effect: {
                "source": f"jaw-{effect}",
                "key": key.public_key().public_bytes_raw().hex(),
                "expected": "open",
            }
            for effect, key in keys.items()
        },
    }
    # Each operator provisions the same public policy, written in a different key order.
    texts = {"Rust": json.dumps(policy), "Rattle": json.dumps(policy, sort_keys=True)}
    with session(binaries, cwd, policies=texts) as agents:
        rule = same(agents, "variant", ref="EffectBarrier")
        ref, digest = rule["variant"]["ref"], rule["variant_sha256"]
        pin = policy_digest(policy, rule)

        def observe(effect, value="open", **options):
            return sign_reading(keys[effect], policy, rule, effect, value, **options)

        def packaged(claimed, readings):
            return {
                "schema": "sema-effect-claim-v1",
                "ref": ref,
                "variant_sha256": digest,
                "policy_sha256": pin,
                "run": policy["run"],
                "target": policy["target"],
                "claimed_count": claimed,
                "readings": readings,
            }

        a, b, c, d = map(observe, "ABCD")
        ack, closed = observe("D", kind="ack"), observe("D", "closed")
        # Keep C's signature but name D and D's sensor.
        relabeled = {**c, "effect": "D", "source": d["source"]}
        # Together these cover each combination of a matching claim and a passing rule.
        cases = {
            "all four open": (4, [a, b, c, d], "PASS"),
            "C repeated, D silent": (4, [a, b, c, c], "FAIL"),
            "four open, three claimed": (3, [a, b, c, d], "FAIL"),
            "D only acknowledged": (3, [a, b, c, ack], "FAIL"),
            "D open, then closed": (4, [a, b, c, d, closed], "FAIL"),
        }
        for sender, receiver in permutations(agents, 2):
            ship, tug = agents[sender], agents[receiver]
            route = f"{sender} -> {receiver}"
            context = ship("propose_context", refs=["EffectBarrier"])
            expect(
                tug("verify_context", context=context),
                route,
                verdict="PROCEED",
                assurance="full_hash",
                variant_checked=True,
                bindings=[[ref, digest]],
            )
            # The bare count satisfies the rule. Only the readings show what D did.
            counts = {"EffectBarrier": barrier(len(keys), len(keys))}
            counted = tug("coordinate", context=context, observations=counts)
            expect(counted, route, result="PASS", result_scope="predicate_only")
            for label, (claimed, readings, verdict) in cases.items():
                where = (route, label)
                packet = ship("create_claim", claimed_count=claimed, readings=readings)
                exactly(packet, packaged(claimed, readings), where)
                report = tug("verify_claim", packet=packet)
                # Each receiver reads its own clock. It must fall inside the evidence window.
                clock = report.pop("checked_at_ms", None)
                assert type(clock) is int, (where, clock)
                assert policy["start_ms"] <= clock <= policy["deadline_ms"], (where, clock)
                expected = recount(policy, readings)
                matches = claimed == expected["established_count"]
                # The embedded check must equal the sender's own evaluation of the recount.
                check = ship("check", ref=ref, inputs=expected["inputs"], your_variant=digest)
                passes = matches and check["predicate_result"] is True
                assert passes == (verdict == "PASS"), (where, matches, check)
                expected.update(
                    result=verdict,
                    result_scope="signed_observations",
                    definition_verification="incomplete",
                    ref=ref,
                    run=policy["run"],
                    target=policy["target"],
                    policy_sha256=pin,
                    claimed_count=claimed,
                    claim_matches=matches,
                    check=check,
                )
                exactly(report, expected, where)
            # The relabeled reading fails alone and after a set that would have passed.
            for readings in ([a, b, c, relabeled], [a, b, c, d, relabeled]):
                ship("create_claim", claimed_count=4, readings=readings, error=True)
                tug("verify_claim", packet=packaged(4, readings), error=True)
    verdicts = Counter(verdict for _, _, verdict in cases.values())
    print(
        f"Signed evidence: {len(cases)} claims crossed in both directions and matched an "
        f"independent recount field by field ({verdicts['PASS']} PASS, {verdicts['FAIL']} FAIL)."
    )

    # A receiver keeps its own policy. Here the two operators disagree about clamp D.
    other = deepcopy(policy)
    other["required"]["D"]["expected"] = "closed"
    held = {"Rust": policy, "Rattle": other}
    texts = {name: json.dumps(local) for name, local in held.items()}
    with session(binaries, cwd, policies=texts) as agents:
        for sender, receiver in permutations(agents, 2):
            own, theirs = held[sender], held[receiver]
            readings = [
                sign_reading(keys[effect], own, rule, effect, row["expected"])
                for effect, row in sorted(own["required"].items())
            ]
            packet = agents[sender]("create_claim", claimed_count=len(readings), readings=readings)
            # Control: the packet is complete under the policy it was made for.
            accepted = agents[sender]("verify_claim", packet=packet)
            expect(accepted, sender, result="PASS", policy_sha256=policy_digest(own, rule))
            # The receiver refuses it, even with the receiver's own digest substituted.
            for attempt in (packet, {**packet, "policy_sha256": policy_digest(theirs, rule)}):
                agents[receiver]("verify_claim", packet=attempt, error=True)
    print(
        "Signed evidence: both agents refused C relabeled as D and every packet made "
        "under the other operator's policy."
    )


def check_demo(binaries, cwd):
    """The Rust supervisor pairs itself with the Rattle agent and accepts no stand-in."""

    def demo(partner):
        return subprocess.run(
            [binaries["Rust"], "demo", "fourth-clamp", "--rattle", partner],
            cwd=cwd,
            # The demo provisions its own dock. An ambient policy must reach neither agent.
            env={**os.environ, "SEMA_EVIDENCE_POLICY": "not the demo's dock"},
            capture_output=True,
            encoding="utf-8",
            timeout=120,
        )

    mixed = demo(binaries["Rattle"])
    assert mixed.returncode == 0, (mixed.stdout[-400:], mixed.stderr[-400:])
    held, cleared = (mixed.stdout.find(f"{count}/4 confirmed") for count in (3, 4))
    assert 0 <= held < cleared, mixed.stdout
    # The same command with the Rust executable in the Rattle seat must stop first.
    posed = demo(binaries["Rust"])
    assert posed.returncode != 0, (posed.stdout[-400:], posed.stderr[-400:])
    assert "4/4 confirmed" not in posed.stdout, posed.stdout
    print(
        "Demo: sema demo fourth-clamp --rattle held at 3/4, cleared at 4/4 and refused "
        "the Rust executable posing as Rattle."
    )


def main(rust, rattle):
    binaries = {"Rust": rust, "Rattle": rattle}
    for name, binary in binaries.items():
        assert binary.is_file() and os.access(binary, os.X_OK), f"No {name} executable: {binary}"
    # Two copies of one runtime would agree with each other and show nothing.
    assert rust.read_bytes() != rattle.read_bytes(), "Expected two different executables"
    with tempfile.TemporaryDirectory(prefix="sema-peers-") as directory, patch.dict(os.environ):
        os.environ.pop("SEMA_EVIDENCE_POLICY", None)  # No ambient dock configuration.
        cwd = Path(directory)
        check_library(binaries, cwd, "Bootstrap", None, RATTLE, 643, ["Vote", "Quorum"])
        skills = ["BehaviorTestSlices", "AdCreativeTestBrief"]
        check_library(binaries, cwd, "Agent Skills", "agent-skills", RATTLE / "skills", 184, skills)
        check_polls(binaries, cwd)
        check_claims(binaries, cwd)
        check_demo(binaries, cwd)
    print("Rust and Rattle agents agreed on every mixed check.")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit(
            "Run python3 -B rattle/tests/peers.py /absolute/path/sema /absolute/path/sema-rattle"
            " with assertions enabled"
        )
    main(*(Path(argument).resolve() for argument in sys.argv[1:]))
