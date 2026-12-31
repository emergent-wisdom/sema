"""Tenant-aware graph workspace services.

This module is the first hosted-Sema seam: API, MCP, and future GitHub-backed
workflows can all talk to a workspace object instead of reaching for process-
wide registry globals directly.
"""

from __future__ import annotations

import os
from collections import defaultdict
from collections.abc import Callable, Iterable
from copy import deepcopy
from dataclasses import dataclass, field
from threading import RLock
from typing import Any

from .actions import _compute_context_hash
from .dependencies import get_layer, get_layer_checked_handles, validate_layer_direction
from .handshake import HandshakeMode, HandshakeVerdict, decide_handshake
from .hashing import (
    CANONICALIZATION_V2,
    CATALOG_ROOT_SCHEME,
    HASH_ALGO,
    SUPPORTED_CANONICALIZATIONS,
    database_canonicalization,
    pattern_hash_from_sema_id,
    strict_json_loads,
    vocabulary_info,
    vocabulary_roots,
)
from .registry import (
    RegistryManager,
    definition_links,
    older_version,
    refusal,
    verified_card_id,
)
from .validator import validate_pattern


def _normalize_hash(value: str) -> str:
    """Lower-case a presented hash and drop a leading ``mh:<algo>:`` marker."""
    value = value.strip().lower()
    marker = f"mh:{HASH_ALGO}:".lower()
    return value[len(marker) :] if value.startswith(marker) else value


def split_handshake_ref(ref: str) -> tuple[str, str | None]:
    """Split a handshake reference into its name and the hash it carries.

    Accepts every form Sema writes: ``Handle``, ``Handle#stub`` and the full
    ``sema:Handle#mh:SHA-256:<hex>``, with or without ``sema:``, and the same
    forms for the ``vocab`` and ``catalog`` roots. The hash comes back
    normalized, or None when the reference carries none.
    """
    name, _, presented = ref.strip().partition("#")
    if name[:5].lower() == "sema:":
        name = name[5:]
    presented = _normalize_hash(presented)
    return name, presented or None


@dataclass
class WorkspaceSource:
    """Where a graph workspace comes from.

    For the hosted MVP, ``workspace_id`` can map to a GitHub installation/repo/ref
    while ``db_path`` points at the materialized read model used by Sema.
    """

    workspace_id: str = "local"
    label: str = "Local vocabulary"
    db_path: str | None = None
    vocab_dir: str | None = None
    owner: str | None = None
    repo: str | None = None
    ref: str | None = None
    read_only: bool = True
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class WorkspaceSession:
    """Per-client memory for compact MCP responses.

    Hosted MCP must not share "already seen" state across tenants or clients.
    Local stdio MCP can keep one process-level instance for backwards-compatible
    behavior.
    """

    served_patterns: set[str] = field(default_factory=set)

    def reset(self) -> int:
        count = len(self.served_patterns)
        self.served_patterns.clear()
        return count

    def mark(self, ref: str) -> None:
        if ref:
            self.served_patterns.add(ref)

    def has_seen(self, ref: str) -> bool:
        return bool(ref and ref in self.served_patterns)


class GraphWorkspace:
    """Read/validate operations scoped to one graph workspace."""

    def __init__(
        self,
        source: WorkspaceSource | None = None,
        registry_manager: RegistryManager | None = None,
    ):
        self.source = source or WorkspaceSource()
        self.registry_manager = registry_manager or RegistryManager(
            self.source.vocab_dir,
            db_path=self.source.db_path,
        )

    @property
    def registry(self) -> dict[str, dict[str, Any]]:
        return self.registry_manager.registry

    @property
    def db_path(self) -> str | None:
        return getattr(self.registry_manager, "db_path", None) or self.source.db_path

    @property
    def vocab_dir(self) -> str | None:
        return getattr(self.registry_manager, "vocab_dir", None) or self.source.vocab_dir

    def refresh(self) -> None:
        self.registry_manager.refresh()

    def describe(self) -> dict[str, Any]:
        root = self.vocabulary_root()
        return {
            "workspace_id": self.source.workspace_id,
            "label": self.source.label,
            "owner": self.source.owner,
            "repo": self.source.repo,
            "ref": self.source.ref,
            "read_only": self.source.read_only,
            "db_path": self.db_path,
            "vocab_dir": self.vocab_dir,
            "data_source": getattr(self.registry_manager, "source", "unknown"),
            "pattern_count": len(self.registry),
            "vocabulary_root": root["hash"],
            "vocabulary_root_stub": root["stub"],
            "vocabulary_root_scheme": root["root_scheme"],
            "catalog_root": root["catalog_root"],
            "catalog_root_stub": root["catalog_root_stub"],
            "catalog_root_scheme": root["catalog_root_scheme"],
            "definition_count": root["definition_count"],
            "metadata": self.source.metadata,
        }

    def search(
        self,
        query: str,
        *,
        session: WorkspaceSession | None = None,
        use_semantic: bool = True,
        enrich_top_n: int = 3,
        limit: int | None = None,
        layer: str | None = None,
        category: str | None = None,
    ) -> list[dict[str, Any]]:
        self.refresh()
        # Pass a scope only when one is asked for, so registry stand-ins that
        # predate layer and category filtering keep working.
        scope = {key: value for key, value in (("layer", layer), ("category", category)) if value}
        results = self.registry_manager.search(query, use_semantic=use_semantic, **scope)
        if limit is not None:
            results = results[: max(1, min(limit, 20))]
        if session is None or (results and results[0].get("reference_match")):
            return results

        compacted = []
        new_count = 0
        for result in results:
            ref = result.get("sema_ref") or result.get("handle", "")
            seen = session.has_seen(ref)
            if seen or new_count >= enrich_top_n:
                summary = {
                    "handle": result.get("handle"),
                    "sema_ref": ref,
                    "gloss": result.get("gloss"),
                    "score": result.get("score"),
                }
                if "matched_terms" in result:
                    summary["matched_terms"] = result["matched_terms"]
                if not seen:
                    # Where new matches sit shows whether they cluster in one
                    # category worth searching inside.
                    summary["layer"] = result.get("layer")
                    summary["category"] = result.get("category")
                summary["_seen" if seen else "_summary"] = True
                compacted.append(summary)
                if not seen:
                    new_count += 1
                continue

            session.mark(ref)
            handle = result.get("handle")
            clean_handle = handle.split("#")[0] if isinstance(handle, str) else None
            if clean_handle and hasattr(self.registry_manager, "get_context"):
                context = self.registry_manager.get_context(clean_handle)
                if context.get("dependencies") or context.get("used_by"):
                    result["graph_context"] = context
            new_count += 1
            compacted.append(result)

        return compacted

    def _verified_id(self, card: dict[str, Any], handle: str, ref: str = "") -> str:
        """Check the supplied original fields without rebinding dependencies."""
        version, problem = self._recorded_canonicalization()
        if problem:
            raise ValueError(f"Cannot verify '{handle}' under this canonicalization: {problem}")
        return verified_card_id(card, handle, version, ref, self.registry)

    def _refusal(self, ref: str, otherwise: str = "") -> str:
        version, problem = self._recorded_canonicalization()
        handle, digest = split_handshake_ref(ref)
        return otherwise if problem else refusal(handle, digest, otherwise, self.registry, version)

    def _read_reference(self, ref: str, *, raw: bool = False) -> tuple[str, dict[str, Any] | None]:
        """Check a supplied pin before rendering any local definition."""
        handle, _ = split_handshake_ref(ref)
        if "#" not in ref and not raw:
            return handle, None
        card = self.registry.get(handle)
        if not card:
            missing = (
                f"Pattern '{handle}' not found. Ask the sender for the exact card and its full ID."
            )
            raise ValueError(self._refusal(ref, missing))
        self._verified_id(card, handle, ref)
        return handle, card

    def resolve(
        self,
        handle: str,
        *,
        depth: int = 1,
        session: WorkspaceSession | None = None,
    ) -> dict[str, Any]:
        self.refresh()
        try:
            handle, pinned = self._read_reference(handle)
            subgraph = self.registry_manager.resolve(handle, depth=depth)
        except ValueError as exc:
            return {"error": str(exc)}
        if not subgraph:
            return {"error": f"Pattern '{handle}' not found"}
        if pinned is not None and subgraph.get(handle) != pinned:
            return {
                "error": f"Definition of '{handle}' changed during resolution. Retry its exact ID."
            }

        rendered = {}
        for entry_handle in subgraph.keys():
            clean = entry_handle.split("#")[0]
            pattern = (
                deepcopy(subgraph[entry_handle])
                if pinned is not None
                else self.registry_manager.get_pattern(clean) or subgraph[entry_handle]
            )
            # Search examples are available through lookup. Omit them from
            # expanded dependencies without mutating the shared registry.
            meta = pattern.get("_meta")
            if isinstance(meta, dict) and "situations" in meta:
                pattern = {
                    **pattern,
                    "_meta": {k: v for k, v in meta.items() if k != "situations"},
                }
            rendered[entry_handle] = pattern
            if session is not None:
                session.mark(entry_handle)

        return {"root": handle, "depth": depth, "patterns": rendered, "count": len(rendered)}

    def lookup(self, ref: str, *, raw: bool = False) -> dict[str, Any]:
        self.refresh()
        try:
            handle, card = self._read_reference(ref, raw=raw)
        except ValueError as exc:
            return {"error": str(exc)}
        if card is not None:
            # Rendering expands placeholders and shortens dependency IDs. Return
            # the original fields so the recipient can recompute the identity.
            return deepcopy(card)
        pattern = self.registry_manager.get_pattern(handle)
        if not pattern:
            return {
                "error": (
                    f"Pattern '{handle}' not found. Ask the sender for the exact card "
                    "and its full ID."
                )
            }
        return pattern

    def validate_pattern_json(self, pattern_json: str) -> dict[str, Any]:
        try:
            pattern = strict_json_loads(pattern_json, label="Pattern JSON")
        except ValueError as e:
            return {"valid": False, "errors": [f"Invalid JSON: {e}"], "warnings": []}

        if not isinstance(pattern, dict):
            return {"valid": False, "errors": ["Pattern JSON must be an object"], "warnings": []}

        return self.validate_pattern(pattern)

    def validate_pattern(self, pattern: dict[str, Any]) -> dict[str, Any]:
        self.refresh()
        is_valid, errors, warnings = validate_pattern(
            pattern,
            known_handles=set(self.registry.keys()),
        )
        specialization = pattern.get("extends")
        if isinstance(specialization, str) and specialization:
            parent_handle = specialization.removeprefix("sema:").split("#", 1)[0]
            parent = self.registry.get(parent_handle) or {}
            active_parent_ref = parent.get("sema_id")
            if parent_handle in self.registry and specialization != active_parent_ref:
                errors.append(
                    f"❌ UNRESOLVABLE SPECIALIZATION: {specialization!r} is not the active "
                    f"definition of '{parent_handle}' in this workspace. "
                    f"{self._refusal(specialization)}".rstrip()
                )
                is_valid = False
        identity = {}
        try:
            links = dict.fromkeys(definition_links(pattern, pattern.get("handle", "Unknown")))
            # A missing word can live on under another name.
            missing = (ref for ref in links if split_handshake_ref(ref)[0] not in self.registry)
            errors.extend(filter(None, map(self._refusal, missing)))
            if is_valid:
                # The sender's card can be internally consistent while its
                # dependencies refer to another edition of the same words.
                for ref in links:
                    target = ref.removeprefix("sema:").partition("#")[0]
                    pattern_hash_from_sema_id(ref, expected_handle=target)
                    self._verified_id(self.registry.get(target, {}), target, ref)
                handle = pattern["handle"]
                changed = {handle: pattern}
                if handle in self.registry and get_layer(self.registry[handle]) != get_layer(
                    pattern
                ):
                    # The words that use it may now stand below it.
                    for user, card in self.registry.items():
                        if handle in get_layer_checked_handles(card):
                            changed.setdefault(user, card)
                validate_layer_direction(changed, self.registry)
                if "sema_id" in pattern:
                    identity["sema_id"] = self._verified_id(pattern, pattern["handle"])
        except ValueError as exc:
            # The schema has already explained an invalid card.
            if is_valid:
                errors.append(str(exc))
            is_valid = False
        return {
            **identity,
            "valid": is_valid,
            "errors": errors,
            "warnings": warnings,
            "handle": pattern.get("handle", "Unknown"),
        }

    def stats(self) -> dict[str, Any]:
        self.refresh()
        layers: defaultdict[str, int] = defaultdict(int)
        categories: defaultdict[str, int] = defaultdict(int)

        for _handle, data in self.registry.items():
            layers[data.get("sema_layer") or data.get("layer", "Unknown")] += 1
            categories[data.get("sema_category") or data.get("category", "Unknown")] += 1

        return {
            "workspace_id": self.source.workspace_id,
            "total_patterns": len(self.registry),
            "by_layer": dict(layers),
            "by_category": dict(categories),
            "vocab_dir": self.vocab_dir,
            "data_source": getattr(self.registry_manager, "source", "unknown"),
            "db_path": self.db_path,
        }

    def tree(
        self,
        *,
        layer: str | None = None,
        category: str | None = None,
        verbose: bool = False,
    ) -> dict[str, Any]:
        self.refresh()
        patterns = []
        for handle, data in self.registry.items():
            p_layer = data.get("sema_layer") or data.get("layer", "Unknown")
            p_category = data.get("sema_category") or data.get("category", "UNCATEGORIZED")

            if layer and p_layer != layer:
                continue
            if category and p_category != category:
                continue

            if verbose:
                gloss = data.get("gloss", "")
                entry = f"{handle}: {gloss}" if gloss else handle
            else:
                entry = handle

            patterns.append({"entry": entry, "category": p_category, "layer": p_layer})

        tree = defaultdict(lambda: defaultdict(list))
        for pattern in patterns:
            tree[pattern["layer"]][pattern["category"]].append(pattern["entry"])

        result = {
            layer_name: {cat: sorted(entries) for cat, entries in cats.items()}
            for layer_name, cats in tree.items()
        }
        return {
            "tree": result,
            "total_patterns": len(patterns),
            "layers": list(tree.keys()),
            "filter": {"layer": layer, "category": category, "verbose": verbose},
        }

    def graph_skeleton(self) -> str:
        self.refresh()
        return self.registry_manager.get_graph_skeleton()

    def context_snapshot(self, refs: list[str], *, verifying: bool = False) -> dict[str, Any]:
        """Check a context against one registry snapshot, keeping every supplied pin."""
        self.refresh()
        registry = self.registry
        names = [split_handshake_ref(ref)[0] for ref in refs]
        missing = [ref for ref, name in zip(refs, names, strict=True) if name not in registry]
        if missing:
            replaced = " ".join(filter(None, map(self._refusal, missing)))
            return {
                "verdict": "HALT",
                "reason": "Patterns not found locally" if verifying else "Patterns not found",
                "missing": missing,
                **({"action": replaced} if replaced else {}),
            }

        cards = [registry[name] for name in names]
        try:
            # Check the stored bindings, then verify the unrendered definitions
            # and the pins. Never publish a prefix for a partially checked set.
            digest = _compute_context_hash(cards, names)
            version, problem = self._recorded_canonicalization()
            if problem:
                raise ValueError(f"Cannot use the recorded canonicalization. {problem}")
            for name, card, ref in zip(names, cards, refs, strict=True):
                verified_card_id(card, name, version, ref, registry)
        except ValueError as exc:
            return {
                "verdict": "HALT",
                "reason": "Invalid local context identity"
                if verifying
                else "Invalid context identity",
                "error": str(exc),
                "root_scheme": CATALOG_ROOT_SCHEME,
            }
        return {
            "context_hash": digest,
            "digest_kind": "truncated catalog Merkle root, 32 bits",
            "root_scheme": CATALOG_ROOT_SCHEME,
            "patterns": [
                card.get("sema_ref", name) for name, card in zip(names, cards, strict=True)
            ],
            "count": len(cards),
        }

    def vocabulary_root(self) -> dict[str, Any]:
        self.refresh()

        # A RegistryManager dictionary is a convenient read model, not a
        # complete catalog proof: its loader may omit malformed rows and a
        # dict cannot represent duplicate handles. Fingerprint the database
        # rows directly whenever a materialized database is available.
        if self.db_path and os.path.isfile(self.db_path):
            return vocabulary_info(self.db_path)
        if self.db_path and isinstance(self.registry_manager, RegistryManager):
            raise FileNotFoundError(f"workspace database not found: {self.db_path}")

        bindings = []
        for handle, data in self.registry.items():
            sema_id = data.get("sema_id")
            try:
                pattern_hash = pattern_hash_from_sema_id(sema_id, expected_handle=handle)
            except ValueError as exc:
                raise ValueError(f"pattern {handle!r} has an invalid sema_id: {exc}") from exc
            bindings.append((handle, pattern_hash))
        return vocabulary_roots(bindings)

    def _recorded_canonicalization(self) -> tuple[int | None, str | None]:
        """The workspace's canonicalization, and the reason when its record cannot be used.

        ``(None, None)`` means there is nothing to read: the workspace has no
        database and its registry states no version. ``(None, reason)`` means a
        record exists but is unreadable or names an unsupported version.
        """
        if self.db_path and os.path.isfile(self.db_path):
            try:
                return database_canonicalization(self.db_path), None
            except ValueError as exc:
                return None, str(exc)
        return getattr(self.registry_manager, "canonicalization", None), None

    @property
    def canonicalization(self) -> int | None:
        """The canonicalization this workspace's identities were computed under.

        Read from the workspace database. ``None`` when the workspace has no
        database to record it and its registry does not state one, or when the
        record cannot be used; a handshake halts in the second case.
        """
        return self._recorded_canonicalization()[0]

    @staticmethod
    def _canonicalization_mismatch(
        your_canonicalization: Any, mode: HandshakeMode, *, local: int | None, comparing: bool
    ) -> dict[str, Any] | None:
        """Compare a peer's canonicalization with this workspace's.

        A digest says nothing about how its definition was canonicalized, and
        v2 does not bind placeholders to their targets, so two digests computed
        under different versions do not establish the same thing.

        A peer that declares nothing is on a release that predates the
        declaration, and those hash under v2. Strict mode holds a comparison
        (``comparing``: a hash was presented) to that, so a v3 workspace does
        not accept an undeclared digest as proof; cooperative mode, and a
        workspace with no recorded version, leave an undeclared peer alone.

        Returns ``None`` when the versions agree or nothing is to be checked.
        Otherwise it returns the fields that describe the mismatch: in strict
        mode a HALT, decided by the kernel as an identity that is not available
        for comparison, and in cooperative mode a warning to attach to the
        verdict.
        """
        undeclared = your_canonicalization is None
        declared = your_canonicalization
        if undeclared:
            if mode is not HandshakeMode.STRICT or not comparing or local is None:
                return None
            declared = CANONICALIZATION_V2
        declared_ok = type(declared) is int and declared in SUPPORTED_CANONICALIZATIONS
        if declared_ok and declared == local:
            return None
        if undeclared:
            problem = (
                "No canonicalization was declared for the presented hash, and a peer that "
                f"declares none hashes under v{declared}; this workspace uses v{local}."
            )
        elif not declared_ok:
            problem = f"The declared canonicalization {declared!r} is not supported."
        elif local is None:
            problem = "This workspace does not record a canonicalization to compare with."
        else:
            problem = (
                f"The peer hashes under canonicalization v{declared}; this workspace uses v{local}."
            )
        note = (
            f"{problem} Digests computed under different canonicalizations do not establish "
            "the same thing: v2 does not bind placeholders to their targets."
        )
        mismatch: dict[str, Any] = {
            "canonicalization": local,
            "your_canonicalization": your_canonicalization,
        }
        if mode is not HandshakeMode.STRICT:
            mismatch["warning"] = note
            return mismatch
        verdict = decide_handshake(
            available=False,
            presented_hash=None,
            canonical_stub="",
            canonical_full=None,
            mode=mode,
        )
        if undeclared:
            reason = "CANONICALIZATION REQUIRED"
            remedy = (
                "Call again with your_canonicalization set to the `canonicalization` in the "
                "peer's answer. A peer whose answer has none must first move to this "
                "workspace's canonicalization (`sema pull` from an upstream that uses it)."
            )
        else:
            reason = "CANONICALIZATION MISMATCH"
            remedy = (
                "Move the older side to the newer canonicalization (`sema pull` from an "
                "upstream that uses it), then compare again."
            )
        mismatch.update(
            verdict=verdict.value,
            reason=reason,
            mode=mode.value,
            action=f"DO NOT PROCEED. {note} {remedy}",
        )
        return mismatch

    def root_payload(self) -> dict[str, Any]:
        root = self.vocabulary_root()
        canonicalization, unusable = self._recorded_canonicalization()
        if unusable is not None:
            raise ValueError(f"workspace canonicalization cannot be used: {unusable}")
        return {
            "canonicalization": canonicalization,
            "full_sema_id": f"sema:vocab#mh:{HASH_ALGO}:{root['hash']}",
            "stub": root["stub"],
            "hash": root["hash"],
            "root_scheme": root["root_scheme"],
            "semantic_root": root["semantic_root"],
            "semantic_root_scheme": root["semantic_root_scheme"],
            "catalog_full_sema_id": (f"sema:catalog#mh:{HASH_ALGO}:{root['catalog_root']}"),
            "catalog_root": root["catalog_root"],
            "catalog_root_stub": root["catalog_root_stub"],
            "catalog_root_scheme": root["catalog_root_scheme"],
            "pattern_count": root["pattern_count"],
            "definition_count": root["definition_count"],
            "db_path": self.db_path,
        }

    @staticmethod
    def _handshake_digest(handle: str, card: dict, version: int | None) -> str:
        # A legacy, digest-only registry can compare stored IDs. Never treat a
        # row containing a definition as such an index, even without a database.
        if version is None and card.keys() <= {"handle", "sema_id", "sema_stub", "sema_ref"}:
            digest = pattern_hash_from_sema_id(card.get("sema_id"), expected_handle=handle)
            reference = f"{handle}#{digest[:4]}"
            if (
                card.get("handle", handle) != handle
                or card.get("sema_stub", digest[:4]) != digest[:4]
                or card.get("sema_ref", reference) != reference
            ):
                raise ValueError(f"Inconsistent stored identifiers for '{handle}'.")
            return digest
        return verified_card_id(card, handle, version).rsplit(":", 1)[1]

    def handshake(
        self,
        ref: str,
        your_hash: str | None = None,
        *,
        strict: bool = False,
        your_scheme: str | None = None,
        your_canonicalization: int | None = None,
    ) -> dict[str, Any]:
        """Compare a presented identity with this workspace's.

        Every answer about a known identity carries this workspace's
        ``canonicalization``. When the peer's differs, strict mode halts and
        cooperative mode adds a warning to its verdict. Strict mode takes a
        presented hash with no declared version as v2.
        """
        mode = HandshakeMode.STRICT if strict else HandshakeMode.COOPERATIVE
        version, unusable = self._recorded_canonicalization()
        name, ref_hash = split_handshake_ref(ref)
        scope = name.lower()
        named = {"scope": scope} if scope in {"catalog", "vocab"} else {"handle": name}
        if unusable is not None:
            # The workspace cannot say how its own digests were computed, so no
            # comparison against them establishes anything, in either mode.
            verdict = decide_handshake(
                available=False,
                presented_hash=None,
                canonical_stub="",
                canonical_full=None,
                mode=mode,
            )
            return {
                **named,
                "verdict": verdict.value,
                "reason": "CANONICALIZATION UNREADABLE",
                "canonicalization": None,
                "mode": mode.value,
                "action": (
                    "DO NOT PROCEED. This workspace's recorded canonicalization cannot be "
                    f"used ({unusable}). Repair or rebuild the database before comparing."
                ),
            }
        try:
            result = self._handshake(
                name,
                ref_hash,
                your_hash,
                mode=mode,
                your_scheme=your_scheme,
                version=version,
                pinned="#" in ref,
            )
        except (ValueError, FileNotFoundError) as exc:
            return {
                **named,
                "verdict": HandshakeVerdict.HALT.value,
                "reason": "IDENTITY CHECK FAILED",
                "canonicalization": version,
                "mode": mode.value,
                "action": f"Keep this step on hold. {exc} Check the original cards and full IDs.",
            }
        if result.get("reason") == "OLDER VERSION":
            return {**result, "canonicalization": version, "mode": mode.value}
        # Unknown patterns have neither a handle nor a scope in the reply.
        named = {k: result[k] for k in ("scope", "handle", "root_scheme") if k in result}
        if not named:
            return result
        comparing = result["verdict"] != HandshakeVerdict.PROVIDE_HASH.value
        mismatch = self._canonicalization_mismatch(
            your_canonicalization, mode, local=version, comparing=comparing
        )
        if mismatch is None:
            return {**result, "canonicalization": version}
        if "verdict" in mismatch:
            return {**named, **mismatch}
        return {**result, **mismatch}

    def _handshake(
        self,
        name: str,
        ref_hash: str | None,
        your_hash: str | None,
        *,
        mode: HandshakeMode,
        your_scheme: str | None,
        version: int | None,
        pinned: bool,
    ) -> dict[str, Any]:
        # Some clients fill every field that they don't use with empty text.
        your_hash, your_scheme = your_hash or None, your_scheme or None
        explicit = _normalize_hash(your_hash) if your_hash is not None else None

        def presented(stub: str, full: str) -> str | None:
            if pinned and (not ref_hash or explicit == ""):
                raise ValueError("The reference or the supplied digest is empty.")
            if ref_hash and explicit and ref_hash not in (stub, full):
                raise ValueError("The separate digest cannot replace a different pinned ID.")
            return ref_hash if explicit is None else explicit

        aggregate_scope = name.lower()
        if aggregate_scope in {"vocab", "catalog"}:
            root = self.vocabulary_root()
            # The database root fingerprints stored IDs. Verify every body
            # and compare the complete handle binding set before using it.
            checked = vocabulary_roots(
                (handle, self._handshake_digest(handle, card, version))
                for handle, card in self.registry.items()
            )
            if checked["catalog_root"] != root["catalog_root"]:
                raise ValueError("The available definitions differ from the stored catalog.")
            if aggregate_scope == "catalog":
                canonical_hash = root["catalog_root"]
                canonical_stub = root["catalog_root_stub"]
                canonical_scheme = root["catalog_root_scheme"]
                canonical_ref = f"sema:catalog#mh:{HASH_ALGO}:{canonical_hash}"
                count_name = "pattern_count"
                count = root["pattern_count"]
                alignment_name = "Catalog"
            else:
                canonical_hash = root["semantic_root"]
                canonical_stub = root["semantic_root_stub"]
                canonical_scheme = root["semantic_root_scheme"]
                canonical_ref = f"sema:vocab#mh:{HASH_ALGO}:{canonical_hash}"
                count_name = "definition_count"
                count = root["definition_count"]
                alignment_name = "Semantic-set"

            common = {
                "scope": aggregate_scope,
                "root_scheme": canonical_scheme,
                count_name: count,
                "pattern_count": root["pattern_count"],
            }

            presented_hash = presented(canonical_stub, canonical_hash)
            if presented_hash and your_scheme is None:
                return {
                    "verdict": HandshakeVerdict.HALT.value,
                    **common,
                    "reason": "ROOT SCHEME REQUIRED",
                    "canonical_ref": canonical_ref,
                    "action": (
                        "DO NOT PROCEED. Supply the root_scheme that accompanied "
                        "the remote root; a digest alone does not identify the "
                        "aggregate construction."
                    ),
                }

            if presented_hash and your_scheme != canonical_scheme:
                return {
                    "verdict": HandshakeVerdict.HALT.value,
                    **common,
                    "your_scheme": your_scheme,
                    "reason": "ROOT SCHEME MISMATCH",
                    "canonical_ref": canonical_ref,
                    "action": (
                        "DO NOT PROCEED. Upgrade both Sema installations to a version "
                        "that uses the same root scheme; pulling pattern data cannot "
                        "repair an aggregate-algorithm mismatch."
                    ),
                }

            verdict = decide_handshake(
                available=True,
                presented_hash=presented_hash,
                canonical_stub=canonical_stub,
                canonical_full=canonical_hash,
                mode=mode,
            )

            if verdict is HandshakeVerdict.PROVIDE_HASH:
                return {
                    "verdict": verdict.value,
                    **common,
                    "canonical_stub": canonical_stub,
                    "canonical_ref": canonical_ref,
                    "full_sema_id": canonical_ref,
                    "action": (
                        f"Compare this {aggregate_scope} root and root_scheme with yours. "
                        "Call again with your_hash (16-char stub or 64-char full hash) "
                        "and your_scheme to verify."
                    ),
                }

            if verdict is HandshakeVerdict.PROCEED:
                assurance = "full_hash" if presented_hash == canonical_hash else "prefix"
                return {
                    "verdict": verdict.value,
                    **common,
                    "verified_ref": canonical_ref,
                    "assurance": assurance,
                    "mode": mode.value,
                    "message": (
                        f"{alignment_name} root matches. Check the rule and evidence separately."
                        if assurance == "full_hash"
                        else "Only a prefix matches. Require full roots before relying on this result."
                    ),
                }

            if verdict is HandshakeVerdict.REQUIRE_FULL_HASH:
                return {
                    "verdict": verdict.value,
                    **common,
                    "canonical_stub": canonical_stub,
                    "canonical_ref": canonical_ref,
                    "full_sema_id": canonical_ref,
                    "mode": mode.value,
                    "action": (
                        f"The {aggregate_scope} prefix matches, but strict verification requires "
                        "the full 64-character hash. Call again with the full hash."
                    ),
                }

            return {
                "verdict": verdict.value,
                **common,
                "your_hash": your_hash,
                "canonical_stub": canonical_stub,
                "reason": f"{alignment_name.upper()} DRIFT DETECTED",
                "action": (
                    f"DO NOT PROCEED. Your {aggregate_scope} root differs. First verify "
                    f"that both sides use root_scheme={canonical_scheme!r}. If schemes "
                    "match, run `sema pull` to converge pattern data or use "
                    "`sema_propose_context` on a known-shared subset."
                ),
                "canonical_ref": canonical_ref,
            }

        self.refresh()
        registry = self.registry
        handle = name
        ref_stub = ref_hash

        # A replaced word is refused in every mode. Say which version is here,
        # unless a digest is empty or the two supplied digests disagree.
        empty = explicit == "" or (pinned and not ref_hash)
        digests = sorted((digest for digest in (ref_hash, explicit) if digest), key=len)
        if digests and not empty and digests[-1].startswith(digests[0]):
            older = older_version(handle, digests[-1], registry, version)
            if older:
                current, action = older
                return {
                    "verdict": HandshakeVerdict.HALT.value,
                    "handle": handle,
                    "reason": "OLDER VERSION",
                    **({"full_sema_id": current[0]} if len(current) == 1 else {}),
                    "action": action,
                }

        if handle not in registry:
            verdict = decide_handshake(
                available=False,
                presented_hash=your_hash or ref_stub,
                canonical_stub="",
                canonical_full=None,
                mode=mode,
            )
            return {
                "verdict": verdict.value,
                "reason": f"Pattern '{handle}' not found in vocabulary",
                "action": "Cannot coordinate yet. Ask the sender for the exact card and its full ID.",
            }

        if your_scheme is not None and your_scheme != f"mh:{HASH_ALGO}":
            raise ValueError("The declared identity scheme differs from the card's scheme.")
        pattern = registry[handle]
        canonical_full = self._handshake_digest(handle, pattern, version)
        canonical_stub = canonical_full[:4]
        canonical_ref = f"{handle}#{canonical_stub}"
        full_hash = pattern["sema_id"]
        compare_hash = presented(canonical_stub, canonical_full)
        verdict = decide_handshake(
            available=True,
            presented_hash=compare_hash or None,
            canonical_stub=canonical_stub.lower(),
            canonical_full=canonical_full or None,
            mode=mode,
        )
        if verdict is HandshakeVerdict.PROVIDE_HASH:
            return {
                "verdict": verdict.value,
                "handle": handle,
                "canonical_stub": canonical_stub,
                "canonical_ref": canonical_ref,
                "full_sema_id": full_hash,
                "action": (
                    "Compare this hash with your local definition. "
                    "Call again with your_hash to verify."
                ),
            }

        if verdict is HandshakeVerdict.PROCEED:
            assurance = "full_hash" if compare_hash == canonical_full else "prefix"
            return {
                "verdict": verdict.value,
                "handle": handle,
                "verified_ref": canonical_ref,
                "assurance": assurance,
                "mode": mode.value,
                "message": (
                    "Full IDs match. Check the rule and evidence separately."
                    if assurance == "full_hash"
                    else "Only a prefix matches. Require full IDs before relying on this definition."
                ),
                "invariants": deepcopy(pattern.get("invariants", [])),
                "tier": pattern.get("tier", 1),
            }

        if verdict is HandshakeVerdict.REQUIRE_FULL_HASH:
            return {
                "verdict": verdict.value,
                "handle": handle,
                "canonical_stub": canonical_stub,
                "canonical_ref": canonical_ref,
                "full_sema_id": full_hash,
                "mode": mode.value,
                "action": (
                    "The pattern prefix matches, but strict verification requires the full "
                    "64-character hash. Call again with the full hash."
                ),
            }

        return {
            "verdict": verdict.value,
            "handle": handle,
            "your_hash": compare_hash,
            "canonical_hash": canonical_stub,
            "reason": "SEMANTIC DRIFT DETECTED",
            "action": (
                "Keep this step on hold. Ask the sender for the exact card and full ID. "
                "Check the original definition and its dependencies before resuming."
            ),
            "canonical_ref": canonical_ref,
            "full_sema_id": full_hash,
        }


class WorkspaceNotFoundError(LookupError):
    """Raised when a tenant workspace ID is not registered."""

    def __init__(self, workspace_id: str):
        self.workspace_id = workspace_id
        super().__init__(f"Workspace '{workspace_id}' not found")


class WorkspaceCatalog:
    """Resolve registered tenant IDs to isolated graph workspaces.

    Sources are cheap catalog records. ``GraphWorkspace`` instances are opened
    lazily and cached per ID so one tenant can never fall through to another
    tenant's process-wide registry. A future Supabase adapter can refresh the
    registered sources without changing the hosted route boundary.
    """

    def __init__(
        self,
        sources: Iterable[WorkspaceSource] = (),
        *,
        workspace_factory: Callable[[WorkspaceSource], GraphWorkspace] = GraphWorkspace,
    ):
        self._sources: dict[str, WorkspaceSource] = {}
        self._workspaces: dict[str, GraphWorkspace] = {}
        self._workspace_factory = workspace_factory
        self._lock = RLock()
        for source in sources:
            self.register_source(source)

    @staticmethod
    def _source_id(source: WorkspaceSource) -> str:
        workspace_id = source.workspace_id.strip()
        if not workspace_id:
            raise ValueError("workspace_id must not be blank")
        if workspace_id != source.workspace_id:
            raise ValueError("workspace_id must not have surrounding whitespace")
        return workspace_id

    def register_source(self, source: WorkspaceSource) -> None:
        """Add or replace a source and invalidate any cached workspace."""

        workspace_id = self._source_id(source)
        with self._lock:
            self._sources[workspace_id] = source
            self._workspaces.pop(workspace_id, None)

    def register_workspace(self, workspace: GraphWorkspace) -> None:
        """Register an already-open workspace, such as the local default."""

        workspace_id = self._source_id(workspace.source)
        with self._lock:
            self._sources[workspace_id] = workspace.source
            self._workspaces[workspace_id] = workspace

    def resolve(self, workspace_id: str) -> GraphWorkspace:
        """Return the isolated workspace for ``workspace_id``, opening it once."""

        with self._lock:
            cached = self._workspaces.get(workspace_id)
            if cached is not None:
                return cached

            source = self._sources.get(workspace_id)
            if source is None:
                raise WorkspaceNotFoundError(workspace_id)

            workspace = self._workspace_factory(source)
            self._workspaces[workspace_id] = workspace
            return workspace
