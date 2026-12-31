"""Check the coverage indexes against the cards and their recorded rules.

These are structural checks. Whether the named inputs justify a reviewer's
classification requires reading the corresponding card and predicate together.
"""

import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from sema.core.coverage import COVERAGE_SHA256, SKILL_COVERAGE_SHA256
from sema.core.hashing import (
    canonical_json,
    extract_handle_from_ref,
    generate_sema_hash,
    strict_json_loads,
)

LIST_FIELDS = (
    "preconditions",
    "invariants",
    "postconditions",
    "failure_modes",
    "parameters",
    "signature",
)


def read_cards(directory):
    return {
        p.stem: strict_json_loads(p.read_bytes(), label=p.name) for p in directory.glob("*.json")
    }


def expected_clauses(card):
    """Keep source positions, including repeated text, distinct."""
    yield "/mechanism", card["mechanism"]
    for field in LIST_FIELDS:
        for i, value in enumerate(card.get(field, [])):
            yield f"/{field}/{i}", value
    if "data_schema" in card:
        yield "/data_schema", card["data_schema"]


def expected_dependencies(card, rules_by_handle):
    """Each alias binds one direct edge, even if another alias has the same target."""
    edges = []
    for relation, aliases in card.get("dependencies", {}).items():
        if relation not in {"references", "composes_with", "accepts", "yields"}:
            raise ValueError(f"{card['handle']}: unexpected dependency relation {relation}")
        edges.extend((relation, alias, ref) for alias, ref in aliases.items())
    if "extends" in card:
        edges.append(("extends", None, card["extends"]))

    dependencies = []
    for relation, alias, ref in sorted(edges):
        target = extract_handle_from_ref(ref)
        rule = rules_by_handle.get(target)
        if not rule or rule["variant"]["ref"] != ref:
            raise ValueError(f"{card['handle']}: unresolved {relation} {alias!r} target {ref}")
        dependencies.append(
            {
                "relation": relation,
                "alias": alias,
                "handle": target,
                "ref": ref,
                "variant_sha256": rule["variant_sha256"],
                "kind": rule["variant"]["kind"],
                "status": "separate",
            }
        )
    return dependencies


def check_clause(clause, path, value, inputs, handle):
    where = f"{handle}{path}"
    if not isinstance(clause, dict) or clause.keys() != {
        "path",
        "value",
        "status",
        "inputs",
        "note",
    }:
        raise ValueError(f"{where}: unexpected clause fields")
    # Python equality alone would accept true in place of 1 in a schema.
    if clause["path"] != path or canonical_json(clause["value"]) != canonical_json(value):
        raise ValueError(f"{where}: clause path or value differs from source")
    if not isinstance(clause["note"], str) or not clause["note"].strip():
        raise ValueError(f"{where}: missing review note")
    status, mapped = clause["status"], clause["inputs"]
    if status not in ("checked", "partial", "unchecked"):
        raise ValueError(f"{where}: unknown coverage status")
    if (
        not isinstance(mapped, list)
        or not all(isinstance(name, str) and name in inputs for name in mapped)
        or len(set(mapped)) != len(mapped)
        or bool(mapped) != (status != "unchecked")
    ):
        raise ValueError(f"{where}: invalid inputs for {status} clause")


def check_row(row, card, rules_by_handle):
    name = card["handle"]
    rule = rules_by_handle[name]
    variant = rule["variant"]
    if generate_sema_hash(card, canonicalization=3)["full_id"] != variant["ref"]:
        raise ValueError(f"{name}: current card does not match rule ID")
    expected = {
        "schema": "sema-coverage-v2",
        # No review in this edition establishes the whole definition. Even
        # complete path coverage would still require an adequacy review.
        "definition_verification": "incomplete",
        "handle": name,
        "ref": variant["ref"],
        "variant_sha256": rule["variant_sha256"],
        "kind": variant["kind"],
        "scope": variant["scope"],
        "predicate": variant["predicate"],
    }
    if not isinstance(row, dict) or row.keys() != expected.keys() | {"clauses", "dependencies"}:
        raise ValueError(f"{name}: unexpected coverage fields")
    for key, value in expected.items():
        if row[key] != value:
            raise ValueError(f"{name}: mismatched coverage {key}")
    clauses = list(expected_clauses(card))
    if not isinstance(row["clauses"], list) or len(row["clauses"]) != len(clauses):
        raise ValueError(f"{name}: expected {len(clauses)} clauses")
    for clause, (path, value) in zip(row["clauses"], clauses, strict=True):
        check_clause(clause, path, value, variant["inputs"], name)
    if row["dependencies"] != expected_dependencies(card, rules_by_handle):
        raise ValueError(f"{name}: dependencies differ from direct card and rule bindings")


def verify_coverage(data, cards, rules, *, skills=False):
    """Validate one sorted JSON line per card, using the verifier's pinned rules."""
    by_name = {r["handle"]: r for r in rules}
    lines = data.splitlines()
    if len(lines) != len(cards) or len(rules) != len(cards) or by_name.keys() != cards.keys():
        raise ValueError("Expected one coverage row and one rule per card")
    clauses = dependencies = 0
    for name, line in zip(sorted(cards), lines, strict=True):
        card = cards[name]
        if card["handle"] != name or card["sema_id"] != by_name[name]["variant"]["ref"]:
            raise ValueError(f"{name}: mismatched export identity")
        row = strict_json_loads(line, label=f"coverage for {name}")
        if json.dumps(row, ensure_ascii=False, separators=(",", ":")).encode() != line:
            raise ValueError(f"{name}: expected compact UTF-8 JSON")
        check_row(row, card, by_name)
        clauses += len(row["clauses"])
        dependencies += len(row["dependencies"])
    # A change from partial to checked can preserve every structural constraint.
    # The reviewed bytes have a separate pin, independent of compiler evidence.
    digest = SKILL_COVERAGE_SHA256 if skills else COVERAGE_SHA256
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("coverage digest differs from the reviewed classifications")
    return clauses, dependencies
