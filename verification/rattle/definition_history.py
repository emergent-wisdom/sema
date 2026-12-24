"""Recover two earlier Bootstrap editions for offline compatibility tests.

Reverse the Claims review, then the reference-only migration. The current
compiler receipt must always match the current catalog directly. Neither
historical edition can be selected by a peer.
"""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
HISTORY_SHA256 = "33cc87d254194c1acb91b8830556bcdd793b3c6f4efca62d700bdaa73ab64e8d"
ORIGINAL_SHA256 = "a7141d2f5bea994c2641160716c6a1567a8c036075929bc26a46514af5630b9a"
PRIOR_SHA256 = "967947258b172ce0fe9e805b5a7c58db5786073e65e0d43a810559c5bb698795"
PRIOR_CASES_SHA256 = "72bf22d7ff1cda672785d2df2058e9a0816e3e48328c29a7069829d6152d8266"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def compact(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()


def rows(data):
    for line in data.splitlines(keepends=True):
        row = json.loads(line)
        if compact(row) + b"\n" != line:
            raise ValueError("Expected one compact UTF-8 record per line")
        yield row


def restore(catalog, history, expected_digest):
    """Pin every current/old pair and recover the original bytes in compiler order."""
    changes = {}
    fields = {
        "handle",
        "change",
        "compiled_ref",
        "ref",
        "compiled_variant_sha256",
        "variant_sha256",
    }
    for change in rows(history):
        if set(change) != fields or change["change"] not in {"definition", "dependency"}:
            raise ValueError("Invalid definition revision")
        name = change["handle"]
        if name in changes or change["compiled_ref"] == change["ref"]:
            raise ValueError(f"{name}: duplicate or ineffective revision")
        changes[name] = change
    original = bytearray()
    for row in rows(catalog):
        name = row["handle"]
        variant = row["variant"]
        if digest(compact(variant)) != row["variant_sha256"]:
            raise ValueError(f"{name}: invalid current variant")
        change = changes.pop(name, None)
        if change:
            if variant["ref"] != change["ref"] or row["variant_sha256"] != change["variant_sha256"]:
                raise ValueError(f"{name}: different current binding")
            variant["ref"] = change["compiled_ref"]
            row["variant_sha256"] = digest(compact(variant))
            if row["variant_sha256"] != change["compiled_variant_sha256"]:
                raise ValueError(f"{name}: change beyond a definition reference")
        original.extend(compact(row) + b"\n")
    if changes or digest(original) != expected_digest:
        raise ValueError("Catalog cannot reproduce the pinned compiler edition")
    return bytes(original)


def prior_edition():
    """Recover the exact bindings, rules and examples before this review."""
    return restore_profiles(
        (HERE / "variants.jsonl").read_bytes(),
        (HERE / "fixtures/predicates.jsonl").read_bytes(),
        (HERE / "profile-revisions.jsonl").read_bytes(),
    )


def restore_profiles(current, fixtures, revisions):
    """Only listed rule fields and changed examples may differ from the pinned edition."""
    catalog = {}
    for row in rows(current):
        name = row["handle"]
        if name in catalog or digest(compact(row["variant"])) != row["variant_sha256"]:
            raise ValueError(f"{name}: duplicate or invalid profile")
        catalog[name] = row
    cases = {}
    for case in rows(fixtures):
        key = case["ref"], case["expected"]
        if type(case["expected"]) is not bool or key in cases or key[0] not in catalog:
            raise ValueError(f"{key[0]}: duplicate or invalid example")
        cases[key] = case
    seen = set()
    for edit in rows(revisions):
        name = edit.get("handle")
        if name not in catalog or set(edit) != {
            "handle",
            "variant_sha256",
            "previous_fields",
            "previous_cases",
        }:
            raise ValueError(f"{name}: unknown or malformed profile revision")
        row = catalog[name]
        before = edit["previous_fields"]
        if name in seen or row["variant_sha256"] != edit["variant_sha256"]:
            raise ValueError(f"{name}: duplicate or unbound profile revision")
        # A new profile has no predecessor. Its two outcomes must be present
        # now and absent from the pinned edition reconstructed below.
        if before is None and edit["previous_cases"] is None:
            if (name, True) not in cases or (name, False) not in cases:
                raise ValueError(f"{name}: incomplete new profile examples")
            del catalog[name], cases[name, True], cases[name, False]
            continue
        changed = {"ref", "scope", "inputs", "kind", "predicate", "rattle", "specification"}
        if (
            not isinstance(before, dict)
            or not isinstance(edit["previous_cases"], list)
            or not set(before) <= changed & row["variant"].keys()
            or any(compact(row["variant"][k]) == compact(v) for k, v in before.items())
            or not (before or edit["previous_cases"])
        ):
            raise ValueError(f"{name}: invalid profile revision")
        seen.add(name)
        row["variant"].update(before)
        row["variant_sha256"] = digest(compact(row["variant"]))
        restored = set()
        for old in edit["previous_cases"]:
            key = name, old["expected"]
            if (
                old["ref"] != name
                or type(old["expected"]) is not bool
                or key in restored
                or key not in cases
                or compact(cases[key]) == compact(old)
            ):
                raise ValueError(f"{name}: invalid example revision")
            restored.add(key)
            cases[key] = old
    sources = b"".join(compact(r) + b"\n" for r in catalog.values())
    examples = b"".join(compact(r) + b"\n" for r in cases.values())
    if digest(sources) != PRIOR_SHA256 or digest(examples) != PRIOR_CASES_SHA256:
        raise ValueError("Profile history cannot reproduce the previous edition")
    return sources, examples


def compiler_catalog():
    """Return the original pre-migration catalog for historical tests."""
    prior, _ = prior_edition()
    history = (HERE / "definition-revisions.jsonl").read_bytes()
    if digest(history) != HISTORY_SHA256:
        raise ValueError("Reviewed definition migration file changed")
    return restore(prior, history, ORIGINAL_SHA256)
