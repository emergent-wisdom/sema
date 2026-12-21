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
        check(Counter(paths) == Counter(p for p, _ in expected_clauses(cards[ref])),
              f"Missing, duplicate or stale clause path in {ref} / {rule}")
        if "variant_sha256" in link:
            row = reviews[ref]
            check(link["variant_sha256"] == row["variant_sha256"], f"Wrong verifier for {rule}")
            check(row["scope"] == claims[rule]["scope"] and row["kind"] == claims[rule]["kind"],
                  f"Stale verifier scope {rule}")
            for status in STATUSES:
                want = [c["path"] for c in row["clauses"] if c["status"] == status]
                check(link[status] == want, f"Review mismatch {rule} {status}")
            check(ref not in equivalents, f"Two canonical verifier translations of {ref}")
            equivalents[ref] = rule
    return counts, equivalents


def verify(refresh=False):
    sys.path.insert(0, str(REPO))
    sys.path.insert(0, str(REPO / "src"))
    from sema.core.hashing import generate_sema_hash
    from verification.rattle.clause_coverage import read_cards

    manifest_path = HERE / "manifest.json"
    manifest = json.loads(manifest_path.read_bytes(), object_pairs_hook=unique)
    check(manifest["schema"] == "sema-claims-v1" and manifest["canonicalization"] == 3,
          "Unknown edition")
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
    # This edition promises a translation for each existing verifier. The library
    # itself also accepts independent claims, empty mappings and multiple links.
    check(equivalents.keys() == cards.keys(), "Incomplete Bootstrap translation for this edition")
    for key, file in [("claims_sha256", "claims.jsonl"), ("mapping_sha256", "bootstrap.jsonl")]:
        actual = digest((HERE / file).read_bytes())
        check(refresh or manifest[key] == actual, f"{file} differs from manifest")
        manifest[key] = actual
    if refresh:
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"{len(claims)} claims, {len(links)} links, {len(counts)} words, "
          f"{sum(x > 1 for x in counts.values())} words with multiple claims.")
    return equivalents


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--id", action="store_true", help="Print identity for one rule on stdin")
    ap.add_argument("--refresh", action="store_true", help="Write only the two manifest digests")
    args = ap.parse_args()
    if args.id:
        print(claim_id(json.load(sys.stdin, object_pairs_hook=unique)))
    else:
        verify(args.refresh)
