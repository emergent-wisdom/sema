#!/usr/bin/env python3
"""Check claim identities, exact word links and review coverage without writing cards."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
VERIFICATION = REPO / "verification" / "rattle"
STATUSES = ("checked", "partial", "unchecked")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def unique(fields):
    result = dict(fields)
    check(len(result) == len(fields), "Duplicate JSON key")
    return result


def records(path):
    data = path.read_bytes()
    check(b"\r" not in data and (not data or data.endswith(b"\n")), f"Expected LF in {path}")
    return [json.loads(line, object_pairs_hook=unique) for line in data.splitlines()]


def claim_id(rule):
    body = bytearray(b"sema-claim-v1\0")
    for field in ("kind", "scope", "program"):
        item = rule[field].encode("utf-8")
        body.extend(len(item).to_bytes(8, "big"))
        body.extend(item)
    return f"claim:{rule['name']}#mh:SHA-256:{digest(body)}"


def input_types(rule):
    return dict(re.findall(r"^input (\w+) (u32|bool)$", rule["program"], re.M))


def validate_observations(rule, args, label):
    schema = input_types(rule)
    ref = rule["id"]
    check(isinstance(args, dict) and args.keys() == schema.keys(), f"Invalid {label} inputs {ref}")
    for name, value in args.items():
        valid = (
            type(value) is bool
            if schema[name] == "bool"
            else (type(value) is int and 0 <= value < 2**32)
        )
        check(valid, f"Invalid {label} observation {name} for {ref}")


def validate_input_pairs(claims, records):
    """Check completeness and types here. The interop test executes the three requests."""
    seen = set()
    for row in records:
        ref = row["claim"]
        check(ref in claims and ref not in seen, f"Stale or duplicate input pairs {ref}")
        seen.add(ref)
        fields = list(input_types(claims[ref]))
        check(
            set(row) == {"claim", "pairs"} and list(row["pairs"]) == fields,
            f"Missing or reordered input pairs {ref}",
        )
        for field, (positive, other) in row["pairs"].items():
            check(
                isinstance(positive, list) and len(positive) == len(fields),
                f"Invalid vector for {ref}",
            )
            args = dict(zip(fields, positive, strict=True))
            validate_observations(claims[ref], args, "positive")
            check(args[field] != other, f"Unchanged input {field} for {ref}")
            args[field] = other
            validate_observations(claims[ref], args, "alternative")
    check(seen == claims.keys(), "Every claim needs input pairs")


def validate_claims(rows, examples):
    claims = {}
    names = set()
    for r in rows:
        check(set(r) == {"name", "id", "kind", "scope", "program"}, "Unexpected rule fields")
        name, ref = r["name"], r["id"]
        check(name not in names and re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]{0,79}", name), name)
        check(ref == claim_id(r), f"Claim changed. Review {name} and its bindings.")
        check(r["scope"].strip() and r["kind"] in {"mechanical", "assisted", "judgment"}, name)
        names.add(name)
        claims[ref] = r
    signs = {key: set() for key in claims}
    for row in examples:
        key = row["claim"]
        check(set(row) == {"claim", "inputs", "expected"} and key in claims, f"Bad case {key}")
        check(type(row["expected"]) is bool, "Expected a Boolean verdict")
        validate_observations(claims[key], row["inputs"], "example")
        signs[key].add(row["expected"])
    check(all(len(x) == 2 for x in signs.values()), "Every claim needs both outcomes")
    return claims


def validate_links(claims, links, cards, reviews):
    # The profiles have a recorded Rattle counterpart. Other claims need none.
    # No handle or supersession chain can silently bind a new version.
    from verification.rattle.clause_coverage import expected_clauses

    pairs = set()
    counts = Counter()
    equivalents = {}
    for link in links:
        ref, rule = link["definition"], link["claim"]
        check(rule in claims and ref in cards, f"Stale mapping {ref} / {rule}")
        check((ref, rule) not in pairs, f"Duplicate mapping {ref} / {rule}")
        pairs.add((ref, rule))
        counts[ref] += 1
        check(link["boundary"].strip(), f"Missing coverage limit {rule}")
        fields = {"definition", "claim", "boundary", *STATUSES}
        check(set(link) in (fields, fields | {"variant_sha256"}), f"Unknown fields in {rule}")
        paths = [path for status in STATUSES for path in link[status]]
        check(link["checked"] or link["partial"], f"No reviewed aspect for {rule}")
        check(
            Counter(paths) == Counter(p for p, _ in expected_clauses(cards[ref])),
            f"Missing, duplicate or stale clause path in {ref} / {rule}",
        )
        if "variant_sha256" in link:
            row = reviews[ref]
            check(link["variant_sha256"] == row["variant_sha256"], f"Wrong verifier for {rule}")
            check(
                row["scope"] == claims[rule]["scope"] and row["kind"] == claims[rule]["kind"],
                f"Stale verifier scope {rule}",
            )
            for status in STATUSES:
                want = [c["path"] for c in row["clauses"] if c["status"] == status]
                check(link[status] == want, f"Review mismatch {rule} {status}")
            check(ref not in equivalents, f"Two canonical verifier translations of {ref}")
            equivalents[ref] = rule
    return counts, equivalents


def validate_reviews(claims, raw_links, reviews):
    """Check all five answers against exact rule and link identities.

    The native and cross-agent tests run both cases. Editorial judgments
    about evidence and scope still need readers.
    """
    bindings = {ref: {} for ref in claims}
    for line in raw_links:
        link = json.loads(line, object_pairs_hook=unique)
        word = link["definition"].split("#", 1)[0].removeprefix("sema:")
        bindings[link["claim"]][word] = "link:sha256:" + digest(b"sema-link-v1\0" + line)

    def prose(text):
        return isinstance(text, str) and bool(text.strip())

    seen = set()
    notes = ("misleading_acceptance", "inappropriate_rejection", "evidence")
    for item in reviews:
        ref = item["claim"]
        check(ref in claims and ref not in seen, f"Stale or duplicate review {ref}")
        seen.add(ref)
        check(set(item) == {"claim", "accept", "reject", *notes, "links"}, f"Review fields {ref}")
        check(all(prose(item[k]) for k in notes), f"Missing review answer {ref}")
        for key in ("accept", "reject"):
            case = item[key]
            check(set(case) == {"inputs", "why"} and prose(case["why"]), f"Invalid {key} {ref}")
            validate_observations(claims[ref], case["inputs"], key)
        check(item["accept"]["inputs"] != item["reject"]["inputs"], f"Identical cases {ref}")
        check(item["links"].keys() == bindings[ref].keys(), f"Review all links for {ref}")
        for word, note in item["links"].items():
            check(
                set(note) == {"binding", "remaining"} and prose(note["remaining"]),
                f"Missing limit for {word} / {ref}",
            )
            check(note["binding"] == bindings[ref][word], f"Stale review for {word} / {ref}")
    check(seen == claims.keys(), "Every claim needs a review")


def validate_revisions(claims, answers, revisions):
    """Reconstruct both sets of 0.1.0 identities without accepting old pins on the wire."""
    ids = {c["name"]: ref for ref, c in claims.items()}
    pins = {
        (word, claims[row["claim"]]["name"]): item["binding"]
        for row in answers
        for word, item in row["links"].items()
    }
    updated = set()
    for row in revisions:
        check(
            set(row) == {"current", "previous", "changed", "bindings", "reason"},
            "Unexpected revision fields",
        )
        ref = row["current"]
        check(ref in claims and ref not in updated, f"Duplicate or stale revision {ref}")
        updated.add(ref)
        name = claims[ref]["name"]
        check(row["reason"].strip() and row["changed"], f"Missing change note for {name}")
        if row["previous"] is None:
            # A new claim has no entry in the earlier edition.
            del ids[name]
        else:
            ids[name] = row["previous"]
        changes = set(row["changed"])
        check(len(changes) == len(row["changed"]), f"Duplicate change for {name}")
        check(
            changes <= {"scope", "program", "kind", "coverage", "links", "examples"},
            f"Unknown change for {name}",
        )
        check(
            bool(changes & {"scope", "program", "kind"}) == (row["previous"] != ref),
            f"Unexplained identity change for {name}",
        )
        check(bool(row["bindings"]) == ("links" in changes), f"Invalid link change for {name}")
        for word, change in row["bindings"].items():
            check(set(change) == {"previous", "current"}, f"Unexpected pin fields for {name}")
            check(
                pins.get((word, name)) == change["current"] != change["previous"],
                f"Incorrect binding revision for {word} / {name}",
            )
            if change["previous"] is None:
                del pins[word, name]
            else:
                pins[word, name] = change["previous"]

    def fingerprint(rows):
        return digest(b"".join(json.dumps(t, separators=(",", ":")).encode() + b"\n" for t in rows))

    check(
        fingerprint(sorted(ids.items()))
        == "c59e499baef44937b7cbb72be89dda2a9d109cf4ed72dae99bcc2275d65786f7",
        "Incomplete 0.1.0 claim history",
    )
    check(
        fingerprint((w, n, v) for (w, n), v in sorted(pins.items()))
        == "9c2e657178e4088c1410225f40f4c3e56c50591aee76340919d651f18483c855",
        "Incomplete 0.1.0 link history",
    )


def verify(refresh=False, review=None):
    sys.path.insert(0, str(REPO))
    sys.path.insert(0, str(REPO / "src"))
    from sema.core.hashing import generate_sema_hash
    from verification.rattle.clause_coverage import read_cards

    manifest_path = HERE / "manifest.json"
    manifest = json.loads(manifest_path.read_bytes(), object_pairs_hook=unique)
    check(
        manifest["schema"] == "sema-claims-v1" and manifest["canonicalization"] == 3,
        "Unknown edition",
    )
    for key in ("version", "mapping_version"):
        check(re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", manifest[key]), f"Invalid {key}")
    claims = validate_claims(records(HERE / "claims.jsonl"), records(HERE / "tests/examples.jsonl"))
    links = records(HERE / "bootstrap.jsonl")
    exports = read_cards(REPO / "data/vocabulary")
    cards = {}
    for name, card in exports.items():
        ref = generate_sema_hash(card, canonicalization=3)["full_id"]
        check(card["sema_id"] == ref and card["handle"] == name, f"Invalid Bootstrap ID {name}")
        cards[ref] = card
    reviews = {r["ref"]: r for r in records(VERIFICATION / "coverage.jsonl")}
    counts, equivalents = validate_links(claims, links, cards, reviews)
    answers = records(HERE / "reviews.jsonl")
    validate_reviews(claims, (HERE / "bootstrap.jsonl").read_bytes().splitlines(), answers)
    validate_revisions(claims, answers, records(HERE / "revisions.jsonl"))
    validate_input_pairs(claims, records(HERE / "tests/input-pairs.jsonl"))
    # This edition promises a translation for each existing verifier. The library
    # itself also accepts independent claims, empty mappings and multiple links.
    check(equivalents.keys() == cards.keys(), "Incomplete Bootstrap translation for this edition")
    for key, file in [("claims_sha256", "claims.jsonl"), ("mapping_sha256", "bootstrap.jsonl")]:
        actual = digest((HERE / file).read_bytes())
        check(refresh or manifest[key] == actual, f"{file} differs from manifest")
        manifest[key] = actual
    if refresh:
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    if review is not None:
        for item in answers:
            if review in (item["claim"], claims[item["claim"]]["name"]):
                print(
                    json.dumps(
                        {"scope": claims[item["claim"]]["scope"], **item},
                        indent=2,
                        ensure_ascii=False,
                    )
                )
                return equivalents
        raise SystemExit(f"No review for {review}")
    print(
        f"{len(claims)} claims, {len(links)} links, {len(counts)} words, "
        f"{sum(x > 1 for x in counts.values())} words with multiple claims."
    )
    return equivalents


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--id", action="store_true", help="Print identity for one rule on stdin")
    mode.add_argument("--refresh", action="store_true", help="Write only the two manifest digests")
    mode.add_argument(
        "--review", metavar="CLAIM", help="Show the five tests and limits by name or ID"
    )
    args = ap.parse_args()
    if args.id:
        print(claim_id(json.load(sys.stdin, object_pairs_hook=unique)))
    else:
        verify(args.refresh, args.review)
