"""Reproduce the exact catalog that accompanied the Bootstrap compiler run.

Definition revisions change a variant's reference and hence its digest. Only
this two-field transformation is reversible here. The original source, proof,
fixtures and complete catalog are still checked against the compiler receipt.
This file is for offline review. It does not negotiate old IDs with peers.
"""

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
HISTORY_SHA256 = "33cc87d254194c1acb91b8830556bcdd793b3c6f4efca62d700bdaa73ab64e8d"
CURRENT_SHA256 = "967947258b172ce0fe9e805b5a7c58db5786073e65e0d43a810559c5bb698795"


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
            if (
                variant["ref"] != change["ref"]
                or row["variant_sha256"] != change["variant_sha256"]
            ):
                raise ValueError(f"{name}: different current binding")
            variant["ref"] = change["compiled_ref"]
            row["variant_sha256"] = digest(compact(variant))
            if row["variant_sha256"] != change["compiled_variant_sha256"]:
                raise ValueError(f"{name}: change beyond a definition reference")
        original.extend(compact(row) + b"\n")
    if changes or digest(original) != expected_digest:
        raise ValueError("Catalog cannot reproduce the pinned compiler edition")
    return bytes(original)


def compiler_catalog():
    """Return historical bindings, never a fallback for a runtime lookup."""
    current = (HERE / "variants.jsonl").read_bytes()
    history = (HERE / "definition-revisions.jsonl").read_bytes()
    record = json.loads((HERE / "verified.json").read_bytes())
    if digest(current) != CURRENT_SHA256 or digest(history) != HISTORY_SHA256:
        raise ValueError("Bootstrap binding or reviewed migration file changed")
    return restore(current, history, record["bootstrap"]["variants_sha256"])
