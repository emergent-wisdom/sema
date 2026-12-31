"""Read Bootstrap and Agent Skills clause reviews for exact definitions in the active vocabulary."""

import hashlib
import json
from collections import deque
from copy import deepcopy
from functools import cache
from pathlib import Path

from .hashing import CANONICALIZATION_V3, generate_sema_hash

# Independent of both the canonical definition and the executable rule.
COVERAGE_SHA256 = "d76fc8d70e8fba19b1a7e7ddb91f749faa03a5ad1b71abc4ea0e4ff5f2680eeb"
SKILL_COVERAGE_SHA256 = "b8780b1a3e02c8d83e453d2b3c9c4934da8fbc4f82d56b75772c68d70e6bbd2b"


@cache
def _reviews(*, skills: bool = False) -> dict[str, dict]:
    """Load the bundled review only when requested, independently of the active DB."""
    package = Path(__file__).resolve().parents[1]
    relative = "skills/coverage.jsonl" if skills else "coverage.jsonl"
    label = "Agent Skills" if skills else "Bootstrap"
    digest = SKILL_COVERAGE_SHA256 if skills else COVERAGE_SHA256
    path = package / "data" / relative
    if not path.is_file() and package.parent.name == "src":
        path = package.parent.parent / "verification" / "rattle" / relative
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise ValueError(f"{label} clause review unavailable") from exc
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"{label} clause review digest mismatch")
    rows = (json.loads(line) for line in data.splitlines())
    return {row["handle"]: row for row in rows}


def coverage_report(
    registry: dict[str, dict], ref: str, depth: int = 0, version: int | None = None
) -> dict:
    """Return reviewed clauses, rejecting mismatched definitions and dependency pins.

    ``version`` is the canonicalization of the registry's own IDs.
    """
    from .registry import older_version
    from .workspace import split_handshake_ref

    if type(depth) is not int or depth < 0:
        raise ValueError("Depth must be a nonnegative integer")
    root, requested = split_handshake_ref(ref)
    older = older_version(root, requested, registry, version)
    if older:
        raise ValueError(older[1])
    if root not in registry:
        raise ValueError(f"Unknown pattern: {root}")
    # Catalogs have disjoint handles. Only a card with the exact ID can use a review.
    reviews = _reviews()
    if root not in reviews:
        reviews = _reviews(skills=True)
    checked: set[str] = set()

    def verified(handle: str) -> dict:
        row = reviews.get(handle)
        if row is None:
            raise ValueError(f"No clause review for {handle}")
        if handle not in checked:
            card = registry.get(handle)
            if (
                not card
                or card.get("handle") != handle
                or card.get("sema_id") != row["ref"]
                or generate_sema_hash(card, canonicalization=CANONICALIZATION_V3)["full_id"]
                != row["ref"]
            ):
                raise ValueError(f"Active definition does not match clause review for {handle}")
            checked.add(handle)
        return row

    digest = verified(root)["ref"].rsplit(":", 1)[1]
    if "#" in ref and requested not in (digest, digest[:4]):
        raise ValueError(f"Reference does not match {root}")

    records = {}
    pending = deque([(root, 0)])
    while pending:
        handle, distance = pending.popleft()
        if handle in records:
            continue
        row = records[handle] = verified(handle)
        # Even at the depth limit, the returned row names its direct dependencies.
        for edge in row["dependencies"]:
            target = edge["handle"]
            if verified(target)["ref"] != edge["ref"]:
                raise ValueError(f"Dependency does not match clause review for {target}")
            if distance < depth:
                pending.append((target, distance + 1))
    # A caller editing its report must not change later reviews in this process.
    return {"root": root, "depth": depth, "count": len(records), "records": deepcopy(records)}
