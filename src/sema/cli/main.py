import argparse
import gc
import json
import os
import shlex
import sqlite3
import sys
import time
import traceback
from contextlib import AbstractContextManager, closing, nullcontext, suppress
from itertools import islice, product
from pathlib import Path

from ..core.dependencies import get_dependencies_handles, topological_sort
from ..core.registry import (
    RegistryManager,
    definition_links,
    get_bundled_db_path,
    get_default_db_path,
    get_registered_db,
    get_registered_db_by_path,
    is_bundled_db,
    is_managed_db,
    is_read_only_db,
    list_dbs,
    register_db,
    set_active_db,
    validate_registry_db,
)
from ..core.utils import compact_dict
from ..core.validator import clean_handle, validate_pattern

# Initialize Registry (Lazy Load)
_registry_manager = None


def get_registry():
    global _registry_manager
    if _registry_manager is None:
        _registry_manager = RegistryManager()
    return _registry_manager


def _exact_ref(handle: str, digest: str | None) -> str | None:
    return f"sema:{handle}#mh:SHA-256:{digest}" if digest else None


def _reidentified_hashes(
    patterns: dict[str, dict], current_hashes: dict[str, str], canonicalization: int
) -> dict[str, str]:
    """Each local definition's identity under ``canonicalization``, content unchanged.

    An exact `extends` pin to a parent's current identity follows the parent to
    its recomputed one. A definition that cannot be hashed gets no entry.
    """
    from ..core.hashing import generate_sema_hash

    try:
        order = topological_sort(patterns)
    except ValueError:
        return {}
    digests: dict[str, str] = {}
    for handle in order:
        candidate = dict(patterns[handle])
        pin = candidate.get("extends")
        if isinstance(pin, str):
            parent = clean_handle(pin)
            if parent in digests and pin == _exact_ref(parent, current_hashes.get(parent)):
                candidate["extends"] = _exact_ref(parent, digests[parent])
        try:
            digests[handle] = generate_sema_hash(
                candidate, digests.get, canonicalization=canonicalization
            )["hash"]
        except ValueError:
            continue
    return digests


def _specialization_projection_errors(
    store,
    staged_patterns: dict[str, dict],
    *,
    remove_handles: set[str] | None = None,
    retarget_extends: bool = False,
    migration_retargets: dict[str, str] | None = None,
) -> tuple[list[str], list[str], set[str]]:
    """Validate exact `extends` targets against a projected post-write corpus.

    Returns the errors, the order of the projected corpus and the stored handles
    that would get a new ID.

    The current GraphStore keeps one active version per handle. Recompute the
    projected ordinary Merkle cascade in memory so a parent update cannot make an
    existing exact specialization target disappear. Legacy `derived_from` remains
    opaque and deliberately does not participate.

    ``migration_retargets``, given when the store is moving to another
    canonicalization, receives each exact pin that may follow its parent to the
    parent's new identity, as ``{child: new extends reference}``.
    """
    from ..core.hashing import generate_sema_hash, resolve_ref_to_sema_id
    from ..taxonomy_graph.graph_store import NodeType

    removed = remove_handles or set()
    local_patterns: dict[str, dict] = {}
    for _nid, node in store.get_nodes_by_type(NodeType.PATTERN):
        handle = node.get("text")
        if not handle or handle in removed:
            continue
        current = dict(((node.get("metadata") or {}).get("pattern")) or {})
        dependencies = store.get_dependencies_from_edges(handle)
        if dependencies:
            current["dependencies"] = dependencies
        local_patterns[handle] = current
    existing_handles = set(local_patterns)
    projected_patterns = {**local_patterns, **staged_patterns}

    try:
        validation_order = topological_sort(projected_patterns)
    except ValueError as exc:
        return [f"Dependency error: {exc}"], [], set()

    current_hashes = store.get_all_pattern_hashes()
    reidentified: dict[str, str] = {}
    if migration_retargets is not None:
        reidentified = _reidentified_hashes(local_patterns, current_hashes, store.canonicalization)
    expected_hashes: dict[str, str] = {}
    normalized_projection: dict[str, dict] = {}
    errors: list[str] = []
    for handle in validation_order:
        candidate = dict(projected_patterns[handle])
        specialization = candidate.get("extends")
        if specialization and handle in staged_patterns and retarget_extends:
            candidate["extends"] = resolve_ref_to_sema_id(specialization, expected_hashes.get)
        elif migration_retargets is not None and isinstance(specialization, str):
            # A move to another canonicalization re-identifies definitions without
            # changing them. A pin to the parent the workspace holds follows it only
            # when the projected parent is that same definition re-identified, so a
            # pin never moves onto changed content.
            parent = clean_handle(specialization)
            follows = (
                specialization == _exact_ref(parent, current_hashes.get(parent))
                and parent in expected_hashes
                and reidentified.get(parent) == expected_hashes[parent]
                and specialization != _exact_ref(parent, expected_hashes[parent])
            )
            if follows:
                candidate["extends"] = _exact_ref(parent, expected_hashes[parent])
                migration_retargets[handle] = candidate["extends"]
        normalized_projection[handle] = candidate
        try:
            expected_hashes[handle] = generate_sema_hash(
                candidate, expected_hashes.get, canonicalization=store.canonicalization
            )["hash"]
        except ValueError as exc:
            errors.append(f"Cannot hash projected pattern {handle}: {exc}")

    if errors:
        return errors, validation_order, set()

    moved = {
        handle
        for handle in existing_handles
        if current_hashes.get(handle) != expected_hashes.get(handle)
    }
    for child_handle, candidate in normalized_projection.items():
        specialization = candidate.get("extends")
        if not specialization:
            continue
        parent = clean_handle(specialization)
        parent_hash = expected_hashes.get(parent)
        expected_ref = f"sema:{parent}#mh:SHA-256:{parent_hash}" if parent_hash else None
        if specialization == expected_ref:
            continue
        if parent in moved:
            errors.append(
                f"Parent update would strand {child_handle}'s `extends` pin at "
                f"{specialization}. Include a reviewed {child_handle} definition "
                "retargeted to the projected parent; this workspace does not retain "
                "the old parent definition."
            )
        else:
            errors.append(
                f"Unresolvable specialization target in {child_handle}: "
                f"{specialization!r} is not the active definition of {parent!r}. "
                "The current workspace has no historical store for that exact parent "
                "version."
            )
    return errors, validation_order, moved


class _NotApplied(Exception):
    """One step of `sema apply` was refused, so none of its steps may stay."""


def _add_staged_cards(store, staged: list[tuple], retarget_extends: bool) -> None:
    """Mint the staged cards in their order and bring every reference in them up to date."""
    from ..core.hashing import resolve_dependencies_to_sema_ids, resolve_ref_to_sema_id
    from ..core.mint import mint_pattern

    # Children explicitly retargeted by this invocation. Merely staging a card
    # does not authorize changing which immutable parent definition it extends.
    extends_retargeted: list[str] = []
    for _file_path, data in staged:
        # `extends` names an exact immutable parent definition. Preserve that
        # authored identifier unless the caller explicitly opts into retargeting.
        # The batch is topo-sorted, so an explicitly selected parent has its final
        # hash before the child is minted.
        if retarget_extends and data.get("extends"):
            _before = data["extends"]
            data["extends"] = resolve_ref_to_sema_id(_before, store.get_pattern_hash)
            if data["extends"] != _before:
                extends_retargeted.append(data["handle"])
        mint_result = mint_pattern(data, store, validated_extends_batch=True)
        if not mint_result.success:
            raise _NotApplied(f"Failed to add {data['handle']}: {'; '.join(mint_result.errors)}")
        print(f"  ✓ Added {mint_result.sema_ref}")
        # The batch is topo-sorted, so every dependency already has its final hash.
        # `extends` is the authored exact ID, or was explicitly retargeted above.
        if isinstance(data.get("dependencies"), dict):
            data["dependencies"] = resolve_dependencies_to_sema_ids(
                data["dependencies"], store.get_pattern_hash
            )

    if extends_retargeted:
        print(
            f"\n  ↻ Retargeted {len(extends_retargeted)} staged `extends` claim(s) "
            "by explicit request."
        )

    # Topological sort orders by hard dependencies; _meta.related is a
    # soft link and doesn't participate. A pattern whose related target
    # is minted AFTER it silently gets no RELATED_TO edge at apply time.
    # Sweep once the full batch is loaded to catch those.
    swept = store.sweep_related_edges() if staged else 0
    if swept:
        print(f"  ↔ Swept {swept} RELATED_TO edge(s) that the per-pattern apply couldn't create")


def _check_changes(
    store, remove_handles: list[str], add_files: list[str], retarget_extends: bool
) -> tuple[list[tuple[str, str]], list[tuple[Path, dict]]] | None:
    """Check removals and new cards against the library before anything changes.

    Return the words that leave with their nodes, and the cards in the order to add
    them. If anything is wrong, print it and return None.
    """
    from ..taxonomy_graph.graph_store import NodeType

    # Banner: fingerprint the DB before mutating it, so the audit trail is
    # clear about which vocabulary state this apply ran against.
    try:
        from ..core.hashing import format_load_line, vocabulary_info

        print(format_load_line(vocabulary_info(store.db_path)))
    except Exception:
        pass

    print("Validating...")
    errors = []
    projected_order: list[str] = []

    # 1. Validate removals exist
    remove_node_ids = {}
    for handle in remove_handles:
        found = False
        for nid, data in store.get_nodes_by_type(NodeType.PATTERN):
            if data["text"] == handle:
                remove_node_ids[handle] = nid
                found = True
                break
        if not found:
            errors.append(f"Pattern to remove not found: '{handle}'")

    if remove_handles and not errors:
        print(f"  ✓ {len(remove_handles)} patterns to remove: {', '.join(remove_handles)}")

    # 2. Validate additions
    add_patterns = []  # List of (file_path, data)
    add_handles = set()

    for file_str in add_files:
        file_path = Path(file_str)

        # Handle directories
        if file_path.is_dir():
            json_files = sorted(file_path.glob("*.json"))
            for jf in json_files:
                result = _validate_pattern_file(jf)
                if result["error"]:
                    errors.append(result["error"])
                else:
                    add_patterns.append((jf, result["data"]))
                    add_handles.add(result["data"]["handle"])
        elif file_path.exists():
            result = _validate_pattern_file(file_path)
            if result["error"]:
                errors.append(result["error"])
            else:
                add_patterns.append((file_path, result["data"]))
                add_handles.add(result["data"]["handle"])
        else:
            errors.append(f"File not found: {file_path}")

    if add_patterns and not errors:
        handles_str = ", ".join(p[1]["handle"] for p in add_patterns)
        print(f"  ✓ {len(add_patterns)} patterns to add: {handles_str}")

    # A word named in both lists is replaced. Its new card takes the old one's place
    # and keeps the links that other patterns have to it, so every check below must
    # see an ordinary change. Only these words really leave:
    leaving = [handle for handle in remove_handles if handle not in add_handles]

    # Validate every staged relation target against the projected handle set so
    # --check catches a missing target before any mutation. A target staged in
    # the same batch is valid and will be minted first by the topological sort.
    # `extends` is top-level; ordinary dependencies live in four named buckets.
    if add_patterns and not errors:
        committed_handles = {
            data["text"] for _nid, data in store.get_nodes_by_type(NodeType.PATTERN)
        }
        available_handles = (committed_handles - set(leaving)) | add_handles
        for file_path, pattern in add_patterns:
            parent = clean_handle(pattern.get("extends"))
            if parent and parent not in available_handles:
                errors.append(
                    f"Missing `extends` target in {file_path}: '{parent}' does not exist "
                    "in the committed vocabulary or staged batch."
                )
            dependencies = pattern.get("dependencies") or {}
            for dependency_type in ("accepts", "yields", "composes_with", "references"):
                for alias, dependency_ref in (dependencies.get(dependency_type) or {}).items():
                    dependency = clean_handle(dependency_ref)
                    if dependency and dependency not in available_handles:
                        errors.append(
                            f"Missing dependency target in {file_path}: "
                            f"'{alias}' refers to '{dependency}', which does not exist "
                            "in the committed vocabulary or staged batch."
                        )

        # Ordinary links move to the version in this vocabulary. Name each link
        # that states another one, since the meaning may differ.
        for _file_path, pattern in add_patterns if not errors else []:
            moved = set()
            for links in (pattern.get("dependencies") or {}).values():
                for ref in links.values():
                    dependency = clean_handle(ref)
                    stated = ref.partition("#")[2].rpartition(":")[2].lower()
                    current = store.get_pattern_hash(dependency) or ""
                    if dependency not in add_handles and not current.startswith(stated):
                        moved.add(dependency)
            if moved:
                print(
                    f"  ↻ {pattern['handle']} names another version of {', '.join(sorted(moved))}. "
                    "Its links move to the version here. Read that version first."
                )

    # 3. Dependency graph check
    # Patterns being removed must not be referenced by patterns staying
    # (unless those references are also being re-added)
    if leaving and not errors:
        # Build map of what depends on what from edges (edge-only storage model)
        dependents = {}  # handle -> list of handles that depend on it
        for _nid, data in store.get_nodes_by_type(NodeType.PATTERN):
            h = data["text"]
            # Get dependencies from graph edges (not from stored pattern)
            edge_deps = store.get_dependencies_from_edges(h)
            # Check all dependency types
            for dep_type in ["references", "composes_with", "accepts", "yields"]:
                for _dep_key, dep_ref in edge_deps.get(dep_type, {}).items():
                    # Extract handle from full sema_id format: sema:Handle#mh:SHA-256:...
                    # Or legacy stub format: Handle#stub
                    if dep_ref.startswith("sema:"):
                        # Full format: sema:Handle#mh:SHA-256:hash
                        dep_handle = dep_ref[5:].split("#")[0]  # Remove "sema:" prefix
                    else:
                        # Legacy format: Handle#stub
                        dep_handle = dep_ref.split("#")[0]
                    if dep_handle not in dependents:
                        dependents[dep_handle] = []
                    dependents[dep_handle].append(h)
            pattern = ((data.get("metadata") or {}).get("pattern")) or {}
            parent = clean_handle(pattern.get("extends"))
            if parent:
                dependents.setdefault(parent, []).append(h)

        # Check each pattern being removed
        for handle in leaving:
            # Find patterns that depend on this one
            users = dependents.get(handle, [])
            for user in users:
                if user in leaving:
                    continue  # Also being removed, ok
                if user in add_handles:
                    continue  # Being re-added (presumably with updated deps), ok
                # Dangling reference!
                errors.append(
                    f"Cannot remove '{handle}': pattern '{user}' depends on it. "
                    f"Include '{user}' in --remove or supply updated version in --add."
                )

    # 4. Acyclic check across the batch AND the committed corpus. A sort of the batch
    # alone misses a mutual reference between a staged pattern and a committed one.
    if add_patterns and not errors:
        from ..core.dependencies import validate_acyclic

        # Dependencies live on edges, not on the node, so read them from edges.
        # Patterns being removed are excluded: a cycle through one of them is
        # about to stop existing.
        committed = {}
        for _nid, data in store.get_nodes_by_type(NodeType.PATTERN):
            h = data.get("text")
            if not h or h in leaving:
                continue
            committed[h] = {"dependencies": store.get_dependencies_from_edges(h)}

        try:
            validate_acyclic({p[1]["handle"]: p[1] for p in add_patterns}, committed)
        except ValueError as e:
            errors.append(f"Dependency error: {e}")

    # 5. Enforce the bootstrap vocabulary's layer policy across the projected
    # corpus before --check can return or execution can mutate the database.
    # Besides staged dependency sources, a target that changes layer can make
    # an unstaged committed consumer invalid. Recheck exactly those consumers,
    # using graph edges because ordinary dependencies are not stored on nodes.
    # Removed-only patterns are not part of the projected corpus.
    if add_patterns and not errors:
        from ..core.dependencies import get_layer, validate_layer_direction

        staged_patterns = {pattern["handle"]: pattern for _path, pattern in add_patterns}
        committed_patterns = {}
        committed_dependencies = {}
        for _nid, data in store.get_nodes_by_type(NodeType.PATTERN):
            handle = data.get("text")
            if not handle or handle in leaving:
                continue
            pattern = dict(((data.get("metadata") or {}).get("pattern")) or {})
            committed_patterns[handle] = pattern
            committed_dependencies[handle] = store.get_dependencies_from_edges(handle)

        changed_layer_targets = {
            handle
            for handle, pattern in staged_patterns.items()
            if handle in committed_patterns
            and get_layer(pattern) != get_layer(committed_patterns[handle])
        }
        patterns_to_check = dict(staged_patterns)
        for handle, dependencies in committed_dependencies.items():
            if handle in staged_patterns:
                continue
            hard_targets = {
                clean_handle(dependency_ref)
                for dependency_type in ("accepts", "composes_with")
                for dependency_ref in (dependencies.get(dependency_type) or {}).values()
            }
            if hard_targets & changed_layer_targets:
                consumer = dict(committed_patterns[handle])
                consumer["dependencies"] = dependencies
                patterns_to_check[handle] = consumer

        try:
            validate_layer_direction(patterns_to_check, committed_patterns)
        except ValueError as e:
            errors.append(str(e))

    # 6. Project the full post-apply graph before any mutation. A handle match
    # is not enough for a content-addressed specialization claim, and an
    # unstaged parent can move through the ordinary dependency cascade.
    if add_patterns and not errors:
        staged_patterns = {pattern["handle"]: pattern for _path, pattern in add_patterns}
        projection_errors, projected_order, _moved = _specialization_projection_errors(
            store,
            staged_patterns,
            remove_handles=set(leaving),
            retarget_extends=retarget_extends,
        )
        errors.extend(projection_errors)

    if errors:
        print("\n❌ Validation failed:")
        for e in errors:
            print(f"  {e}")
        return None
    print("  ✓ Validation passed")

    # Filter the full projected order rather than sorting the staged batch in
    # isolation. An unstaged parent can move through an ordinary cascade; the
    # full order keeps its staged descendants after the edit that moves it.
    staged = {pattern["handle"]: (file_path, pattern) for file_path, pattern in add_patterns}
    return (
        [(handle, remove_node_ids[handle]) for handle in leaving],
        [staged[handle] for handle in projected_order if handle in staged],
    )


def apply_changes(
    remove_handles: list[str] = None,
    add_files: list[str] = None,
    check_only: bool = False,
    retarget_extends: bool = False,
    stored_state: int | None = None,
):
    """Atomic apply operation: validate everything, then execute all changes.

    Safe for AI autonomous use - validates before any modifications.

    Args:
        remove_handles: List of pattern handles to remove
        add_files: List of files/directories to add
        check_only: If True, only validate without applying changes
        retarget_extends: If True, rewrite `extends` on staged cards to the
            current parent Sema ID. The default preserves the exact authored
            parent version.
        stored_state: What the library held when a staged card was made from it. If
            another program has written since, nothing is applied.
    """
    from ..taxonomy_graph.graph_store import GraphStore

    remove_handles = remove_handles or []
    add_files = add_files or []

    if not remove_handles and not add_files:
        print("❌ Nothing to do. Specify --remove and/or --add")
        return False

    db_path = get_default_db_path()
    if is_read_only_db(db_path):
        label = "installed library" if is_managed_db(db_path) else "bundled vocabulary"
        print(f"❌ Cannot modify the {label} — it is a read-only snapshot.")
        print("   Run `sema build my.db --preset full` then `sema use my.db` first.")
        return False
    store = GraphStore(db_path)

    if check_only:
        if _check_changes(store, remove_handles, add_files, retarget_extends) is None:
            return False
        print("\n✓ Check passed - no changes made")
        return True

    try:
        # Another program can write until the transaction begins. Its change could make
        # one of these wrong, so the checks belong inside.
        with store.transaction():
            if stored_state not in (None, store.stored_state):
                raise _NotApplied("Another program changed this library meanwhile. Try again.")
            plan = _check_changes(store, remove_handles, add_files, retarget_extends)
            if plan is None:
                return False
            leaving, staged = plan
            print("\nApplying...")
            for handle, node_id in leaving:
                result = store.delete_node_cascade(node_id)
                if not result.get("success"):
                    raise _NotApplied(f"Failed to remove {handle}: {result.get('error')}")
                print(f"  ✓ Removed {handle}")
            _add_staged_cards(store, staged, retarget_extends)
    except (_NotApplied, sqlite3.Error) as exc:
        print(f"  ❌ {exc}\n\nNothing was changed.")
        return False

    # The cards get their IDs, and the current IDs of the words they use, only
    # after the database has them. Without the IDs a file can't be verified alone.
    for file_path, data in staged:
        try:
            with open(file_path, "w") as f:
                json.dump(data, f, indent=2)
        except OSError as e:
            print(f"  ⚠️  Could not update file {file_path}: {e}")

    print(f"\nDone. {len(remove_handles)} removed, {len(staged)} added.")
    return True


def _validate_pattern_file(file_path: Path) -> dict:
    """Validate a single pattern file. Returns {error, data, hash}."""
    try:
        from ..core.hashing import strict_json_loads

        data = strict_json_loads(file_path.read_bytes(), label=str(file_path))
        if not isinstance(data, dict):
            raise ValueError(f"{file_path} must contain one JSON object")
    except ValueError as e:
        return {"error": f"Invalid JSON in {file_path}: {e}", "data": None}
    except Exception as e:
        return {"error": f"Cannot read {file_path}: {e}", "data": None}

    # Validate required fields
    is_valid, val_errors, val_warnings = validate_pattern(data)
    if not is_valid:
        return {
            "error": f"Validation failed for {file_path}: {'; '.join(val_errors)}",
            "data": None,
        }
    try:
        definition_links(data, data["handle"])
    except ValueError as exc:
        return {"error": f"Validation failed for {file_path}: {exc}", "data": None}

    return {"error": None, "data": data}


def search_patterns(
    query, use_semantic=False, verbose=False, as_json=False, layer=None, category=None
):
    # Banner goes to stderr under --json so stdout stays parseable
    # (`sema search --json | jq` must work).
    mode = "Semantic" if use_semantic else "Keyword"
    print(f"🔍 {mode} search for '{query}'...", file=sys.stderr if as_json else sys.stdout)
    manager = get_registry()
    try:
        results = manager.search(query, use_semantic=use_semantic, layer=layer, category=category)
    except ValueError as exc:
        print(f"❌ {exc}", file=sys.stderr)
        sys.exit(1)

    if as_json:
        full_results = []
        for i, r in enumerate(results):
            raw_handle = r["handle"].split("#")[0]
            pattern = manager.get_pattern(raw_handle)
            if pattern:
                pattern["_search_score"] = r.get("score")
                pattern["_search_source"] = r.get("source")
                for field in (
                    "matched_terms",
                    "matched_fields",
                    "search_hint",
                    "see_also",
                    "reference_match",
                ):
                    if field in r:
                        pattern[f"_{field}"] = r[field]
                # Enrich top 3 with neighbors (same as MCP)
                if i < 3:
                    context = manager.get_context(raw_handle)
                    if context["dependencies"] or context["used_by"]:
                        pattern["graph_context"] = context
                # Compact to remove empty fields
                full_results.append(compact_dict(pattern))
        print(json.dumps(full_results, indent=2))
        return

    if results:
        print(f"  Found {len(results)} matches:")
        print("  Check whether the mechanism fits. You may need to use plain language.")
        for r in results:
            score = r.get("score", 0)
            score_str = f" [Score: {score:.2f}]" if score > 0 else ""
            source = r.get("source", "unknown")
            source_str = f" ({source})" if source != "keyword" else ""
            print(f"  - {r['handle']}{score_str}{source_str}")
            if r.get("reference_match"):
                print(f"    {r['reference_match'].capitalize()} reference match · {r['sema_id']}")
            print(f"    Gloss: {r['gloss']}")
            if r.get("search_hint"):
                print(f"    Search hint: {r['search_hint']}")
            for link in r.get("see_also", []):
                print(f"    See {link['handle']} — {link['question']}")
            if verbose:
                if r.get("matched_terms"):
                    print(f"    Matched words: {', '.join(r['matched_terms'])}")
                if r.get("matched_fields"):
                    print(f"    Matched fields: {', '.join(r['matched_fields'])}")
                print(f"    Mechanism: {r['mechanism']}")
                print(f"    Layer: {r['layer']}")
                print(f"    Category: {r['category']}")
                print(f"    Sema ID: {r['sema_ref']}")
                print("")
    else:
        print("  No matches found.")


def resolve_graph(handle):
    from ..core.workspace import GraphWorkspace

    result = GraphWorkspace(registry_manager=get_registry()).resolve(handle, depth=1)
    if "error" in result:
        print(f"❌ {result['error']}", file=sys.stderr)
        sys.exit(1)
    print(f"🕸️  Resolving Subgraph for: '{result['root']}'...")
    subgraph = result["patterns"]
    print(f"✅ Resolved Context ({len(subgraph)} patterns):")
    for k in subgraph.keys():
        print(f"  - {k}")
    return subgraph


def show_pattern(handle, *, as_json=False):
    """Print a pattern's full body: mechanism, invariants, pre/post conditions,
    failure modes, parameters, and dependencies. This is the primary read-path
    for literate-semantics use: 'give me the definition behind this inline ref'."""
    from ..core.workspace import GraphWorkspace

    workspace = GraphWorkspace(registry_manager=get_registry())
    pattern = workspace.lookup(handle, raw=as_json)
    if "error" in pattern:
        print(f"❌ {pattern['error']}", file=sys.stderr)
        stored = workspace.registry.get(handle)
        if as_json and stored:
            # The word is here, but its text and its ID don't belong together. Its owner
            # needs the text to correct it, and nobody may take it for the word of that ID.
            print("   This is the stored text without its ID.", file=sys.stderr)
            card = {
                k: v for k, v in stored.items() if k not in ("sema_id", "sema_ref", "sema_stub")
            }
            print(json.dumps(card, ensure_ascii=False, indent=2))
        sys.exit(1)
    if as_json:
        print(json.dumps(pattern, ensure_ascii=False, indent=2, allow_nan=False))
        return
    try:
        from rich.console import Console
        from rich.panel import Panel
        from rich.text import Text

        _rich = True
        console = Console()
    except ImportError:
        _rich = False
        console = None

    # Title with sema_ref if available
    ref = pattern.get("sema_ref") or handle
    title = f"{ref}"

    def _print_field(label, value):
        if value is None or value == "" or value == [] or value == {}:
            return
        if _rich:
            console.print(f"[bold cyan]{label}[/bold cyan]")
            if isinstance(value, list):
                for item in value:
                    console.print(f"  • {item}")
            elif isinstance(value, dict):
                for k, v in value.items():
                    console.print(f"  [dim]{k}[/dim]: {v}")
            else:
                console.print(f"  {value}")
            console.print()
        else:
            print(f"{label}:")
            if isinstance(value, list):
                for item in value:
                    print(f"  • {item}")
            elif isinstance(value, dict):
                for k, v in value.items():
                    print(f"  {k}: {v}")
            else:
                print(f"  {value}")
            print()

    if _rich:
        console.print(Panel(Text(title, style="bold green"), expand=False))
        meta = pattern.get("_meta", {})
        if meta:
            layer = pattern.get("sema_layer") or meta.get("layer", "—")
            category = pattern.get("sema_category") or meta.get("category", "—")
            tier = meta.get("tier", "—")
            console.print(
                f"[dim]Layer:[/dim] {layer}  "
                f"[dim]Category:[/dim] {category}  "
                f"[dim]Tier:[/dim] {tier}"
            )
            console.print()
    else:
        print(f"=== {title} ===")
        print()

    if pattern.get("sema_id"):
        print(pattern["sema_id"])
        print()
    _print_field("Gloss", pattern.get("gloss"))
    _print_field("Mechanism", pattern.get("mechanism"))
    _print_field("Signature", pattern.get("signature"))
    _print_field("Invariants", pattern.get("invariants"))
    _print_field("Preconditions", pattern.get("preconditions"))
    _print_field("Postconditions", pattern.get("postconditions"))
    _print_field("Failure modes", pattern.get("failure_modes"))
    _print_field("Parameters", pattern.get("parameters"))

    deps = pattern.get("dependencies") or {}
    if deps:
        if _rich:
            console.print("[bold cyan]Dependencies[/bold cyan]")
        else:
            print("Dependencies:")
        for section in ("references", "composes_with", "accepts", "yields"):
            section_deps = deps.get(section) or {}
            if not section_deps:
                continue
            if _rich:
                console.print(f"  [dim]{section}[/dim]")
            else:
                print(f"  {section}")
            for key, ref_str in section_deps.items():
                # Shorten sema:Handle#mh:SHA-256:hash to Handle#stub
                short = ref_str
                if short.startswith("sema:"):
                    short = short[5:]
                if "#mh:SHA-256:" in short:
                    name, _, hashpart = short.partition("#mh:SHA-256:")
                    short = f"{name}#{hashpart[:4]}"
                if _rich:
                    console.print(f"    {key} → [green]{short}[/green]")
                else:
                    print(f"    {key} → {short}")
        if _rich:
            console.print()

    if _rich:
        console.print(f"[dim]ID: {pattern.get('sema_id', '—')}[/dim]")
    else:
        print(f"ID: {pattern.get('sema_id', '—')}")

    return pattern


def check_refs_stdin(db, as_json):
    from ..core.check import EXIT_STALE, check_text, load_registry

    text = sys.stdin.read()
    try:
        registry = load_registry(db)
    except Exception as e:
        print(f"sema check: registry unavailable ({e})", file=sys.stderr)
        sys.exit(1)

    doc = check_text(text, registry)

    if as_json:
        print(json.dumps(doc))
    elif doc["refs"]:
        for r in doc["refs"]:
            ref = r["ref"]
            if r["verdict"] == "STALE":
                print(f"STALE  {ref} -> canonical #{r['canonical']}")
            elif r["verdict"] == "KNOWN":
                print(f"KNOWN  {ref}")
            else:
                print(f"UNKNOWN  {ref}")
        if doc["stale"]:
            print()
            print(doc["repair"])

    if doc["stale"]:
        sys.exit(EXIT_STALE)


def show_skeleton():
    manager = get_registry()
    print("🕸️  Graph Skeleton:")
    print(manager.get_graph_skeleton())


def _compute_active_vocabulary_root(db_path: str) -> tuple[str, int]:
    """Return (semantic_root, pattern_count) for the given DB path."""
    from ..core.hashing import vocabulary_info

    info = vocabulary_info(db_path)
    return info["semantic_root"], info["pattern_count"]


def vocab_root(short: bool = False) -> bool:
    """Compute and print both aggregate roots for the active DB."""
    from ..core.hashing import HASH_ALGO, vocabulary_info

    db = get_default_db_path()
    if not db:
        print("❌ No active database.")
        return False
    if not Path(db).exists():
        print(f"❌ Database does not exist: {db}")
        return False

    try:
        info = vocabulary_info(db)
    except Exception as e:
        print(f"❌ Failed to compute vocabulary root: {e}")
        return False

    if short:
        print(f"{info['semantic_root_scheme']}:{info['semantic_root'][:16]}")
    else:
        print(f"sema:vocab#mh:{HASH_ALGO}:{info['semantic_root']}")
        print(f"scheme: {info['semantic_root_scheme']}")
        print(f"sema:catalog#mh:{HASH_ALGO}:{info['catalog_root']}")
        print(f"catalog scheme: {info['catalog_root_scheme']}")
        print(f"patterns: {info['pattern_count']}")
        print(f"definitions: {info['definition_count']}")
        print(f"db: {db}")
    return True


def _copy_database(source: str | sqlite3.Connection, target: str | sqlite3.Connection) -> None:
    """Copy a database with SQLite's backup API, which is safe in WAL mode.

    SQLite alone waits for a lock without end. This gives up after 30 seconds.
    """
    deadline = time.monotonic() + 30

    def opened(database: str | sqlite3.Connection) -> AbstractContextManager[sqlite3.Connection]:
        if isinstance(database, sqlite3.Connection):
            return nullcontext(database)
        return closing(sqlite3.connect(database))

    def progress(status: int, _remaining: int, _total: int) -> None:
        # 5 and 6 are SQLITE_BUSY and SQLITE_LOCKED.
        if status in (5, 6) and time.monotonic() > deadline:
            raise sqlite3.OperationalError("database is locked")

    with opened(source) as src_conn, opened(target) as dst_conn:
        # An unfinished copy has no tables. It must not replace a database.
        src_conn.execute("SELECT 1 FROM nodes LIMIT 1").fetchall()
        src_conn.backup(dst_conn, progress=progress)


def _is_whole_database(path: str) -> bool:
    """Tell a database from a fragment or another file. A locked one counts as whole."""
    if not os.path.isfile(path):
        return False  # SQLite would create it.
    try:
        with closing(sqlite3.connect(path)) as conn:
            conn.execute("SELECT 1 FROM nodes LIMIT 1").fetchall()
            return conn.execute("PRAGMA quick_check(1)").fetchone() == ("ok",)
    except sqlite3.Error as error:
        return "locked" in str(error)


def _hold(database: str, timeout: float = 0, keep: bool = False) -> sqlite3.Connection:
    """Take the write lock of a database. The system drops it when the process ends.

    With `keep`, every other program stays out until this connection is closed, also
    between two transactions.
    """
    uri = f"{Path(database).absolute().as_uri()}?mode=rw"  # Never create the file.
    conn = sqlite3.connect(uri, uri=True, timeout=timeout)
    try:
        conn.execute("BEGIN IMMEDIATE")
        if keep:
            # In this mode a lock stays when its transaction ends. SQLite then also keeps
            # its read lock while it waits, and a program that writes could not finish. So
            # the write lock comes first.
            conn.execute("PRAGMA locking_mode = EXCLUSIVE")
            conn.rollback()
            conn.execute("BEGIN EXCLUSIVE")
            conn.rollback()
    except sqlite3.Error:
        conn.close()
        raise
    return conn


def _is_in_use(database: str) -> bool:
    """Say whether another program holds the write lock of this database.

    A pull and an undo hold that of their snapshot as long as they run.
    """
    try:
        _hold(database).close()
    except sqlite3.Error as error:
        return "locked" in str(error)
    return False


def _pull_or_undo_runs(database: str) -> bool:
    """Say whether another pull or undo of this database still runs."""
    snapshots = (database + ".pull_bak", database + ".pull_previous")
    return any(os.path.isfile(path) and _is_in_use(path) for path in snapshots)


def _same_content(database: str, other: str) -> bool:
    with closing(sqlite3.connect(database)) as conn, suppress(sqlite3.Error):
        conn.execute("ATTACH DATABASE ? AS other", (other,))
        tables, others = (
            {name for (name,) in conn.execute(f"SELECT name FROM {it} WHERE type = 'table'")}
            for it in ("main.sqlite_master", "other.sqlite_master")
        )
        return tables == others and not any(
            conn.execute(f"SELECT * FROM {a}.[{name}] EXCEPT SELECT * FROM {b}.[{name}]").fetchone()
            for name in tables
            for a, b in (("main", "other"), ("other", "main"))
        )
    return False


def undo_pull() -> bool:
    """Restore the active DB from the pre-pull snapshot.

    A pull that was killed leaves its own snapshot behind. That one comes first,
    unless it is a fragment. The database can hold words that were added since, so
    its present state is kept in any case.

    Uses `sqlite3.Connection.backup()` to safely overwrite the live DB
    regardless of WAL state — a plain `cp` would leave an orphaned -wal
    file that SQLite would replay over the restored content and corrupt
    the Merkle DAG.
    """
    target_db = get_default_db_path()
    if not target_db:
        print("❌ No active database.")
        return False
    if is_bundled_db(target_db) or is_read_only_db(target_db):
        label = "installed library" if is_managed_db(target_db) else "bundled vocabulary"
        print(f"❌ Cannot restore over the {label} — it is a read-only snapshot.")
        return False

    if _pull_or_undo_runs(target_db):
        print("❌ A pull or another undo is running. Try again when it has finished.")
        return False
    snapshots = [target_db + ".pull_bak", target_db + ".pull_previous"]
    previous_path = next(filter(_is_whole_database, snapshots), None)
    if previous_path is None:
        print(f"❌ No previous pull snapshot at {snapshots[-1]}.")
        print("   (Snapshots are created after each successful pull that changed something.)")
        return False

    print(f"Restoring {target_db} from {previous_path}...")
    undone_path = target_db + ".undone"
    damaged_path = target_db + ".damaged"
    try:
        with closing(_hold(previous_path)):
            # A pull that began meanwhile has not seen this lock. It holds its own two.
            others = (target_db, *(path for path in snapshots if path != previous_path))
            if any(os.path.isfile(path) and _is_in_use(path) for path in others):
                print("❌ Another program is writing to this database. Try again when it is done.")
                return False
            readable = _is_whole_database(target_db)
            damaged = []
            # An undo can stop after its restore. The next one must not replace the copy
            # of the newest words with what is already restored.
            restored = readable and _same_content(target_db, previous_path)
            if restored:
                pass
            elif readable:
                # A word that another program adds after the copy would be in neither file.
                with closing(_hold(target_db, timeout=30, keep=True)) as conn:
                    _copy_database(conn, undone_path)
                    _copy_database(previous_path, conn)
            else:
                # Nothing can read this file, so a new one takes its place. A log can be
                # left without its database. SQLite would replay it over the new file.
                restored_path = target_db + ".restored"
                _copy_database(previous_path, restored_path)
                for suffix in ("", "-wal", "-journal"):
                    left = target_db + suffix
                    if os.path.isfile(left):
                        if os.path.getsize(left) > 0:
                            damaged.append(damaged_path + suffix)
                        os.replace(left, damaged_path + suffix)
                os.replace(restored_path, target_db)
    except (sqlite3.Error, OSError) as e:
        # Locked DB / permission issue: preserve the snapshot for retry.
        print(f"❌ Failed to restore database (is it locked by another agent?): {e}")
        return False
    # Snapshot consumed only on successful restore. Tolerate Windows
    # PermissionError (file indexer holding the snapshot) — the restore
    # itself already succeeded, so this is just a cleanup hiccup.
    try:
        os.remove(previous_path)
    except OSError as e:
        print(f"⚠️  Database restored, but could not delete snapshot file: {e}")
    print("✅ Restored database to pre-pull state.")
    if restored:
        print("   It already had that state.")
        if os.path.isfile(undone_path):
            print(f"   What an earlier undo replaced is at {undone_path}.")
        if previous_path != snapshots[-1] and os.path.isfile(snapshots[-1]):
            print("   To take back the last successful pull, run `sema pull --undo` again.")
    elif readable:
        print(f"   What was there until now, with every word added since, is at {undone_path}.")
        print("   The next `sema pull --undo` replaces that copy.")
    elif damaged:
        print(f"   The database could not be read. What was left is now at {damaged[0]}.")
        for more in damaged[1:]:
            print(f"   Its log is at {more}.")
    return True


def _load_exclusions() -> set[str]:
    """Read user's pull exclusion list.

    Location: $XDG_CONFIG_HOME/sema/excluded if XDG_CONFIG_HOME is set,
    else ~/.config/sema/excluded.

    Format: one handle per line. Blank lines and lines starting with '#'
    are ignored. Excluded handles are skipped during sema pull, so a user
    can permanently opt out of an upstream pattern they previously deleted
    (or pin a local-only version — see version-pinning behavior in pull).
    """
    xdg = os.environ.get("XDG_CONFIG_HOME")
    config_dir = Path(xdg) / "sema" if xdg else Path.home() / ".config" / "sema"
    excluded_file = config_dir / "excluded"
    if not excluded_file.is_file():
        return set()
    handles = set()
    for line in excluded_file.read_text().splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            handles.add(line)
    return handles


def _pull_metadata(pattern: dict, local: dict) -> dict:
    """Keep local annotations while respecting upstream dependency roles."""
    merged = dict(pattern.get("_meta") or {})
    if "caution" in local:
        merged["caution"] = local["caution"]
    if not isinstance(local.get("related"), list):
        return merged

    # A previous soft link can become a dependency. Compare the handle,
    # since a local annotation may carry an older stub or full ID.
    upstream = merged.get("related") or []
    if not isinstance(upstream, list):
        return merged
    occupied = get_dependencies_handles({"dependencies": pattern.get("dependencies") or {}})
    occupied.update(clean_handle(ref) for ref in upstream)
    inherited = [ref for ref in local["related"] if clean_handle(ref) not in occupied]
    if inherited:
        merged["related"] = list(dict.fromkeys([*upstream, *inherited]))
    return merged


def _words_with_own_text(store, published: dict[str, set[str]], pinned: set[str]) -> set[str]:
    """Pick the local words whose text was in no edition of the source.

    An edit gives every word that uses the edited one another ID as well. Those cards
    keep their published text: with published versions of their links they get a
    published ID again. ``published`` lists the digests of every edition by word, and
    ``pinned`` the words that the user holds at a version of their choice.
    """
    from ..core.hashing import generate_sema_hash

    current = store.get_all_pattern_hashes()
    unknown = {
        handle: store._get_pattern_content(handle, include_deps=True)
        for handle, digest in current.items()
        if handle in published and digest not in published[handle]
    }
    own: set[str] = set()
    versions = {handle: sorted(published[handle]) for handle in pinned & published.keys()}
    for handle in topological_sort(unknown):
        card = unknown[handle]
        links = sorted(get_dependencies_handles(card) & versions.keys())
        parent = clean_handle(card.get("extends"))
        original = None
        # Few links have more than one candidate. The limit only bounds odd cases.
        for choice in islice(product(*(versions[link] for link in links)), 1000):
            digests = {**current, **dict(zip(links, choice, strict=True))}
            if parent in links:
                card = {**card, "extends": _exact_ref(parent, digests[parent])}
            with suppress(ValueError):
                digest = generate_sema_hash(
                    card, digests.get, canonicalization=store.canonicalization
                )["hash"]
                if digest in published[handle]:
                    original = digest
                    break
        if original is None:
            own.add(handle)
        versions[handle] = [original] if original else sorted(published[handle])
    return own


def _fits_its_id(store, handle: str) -> bool:
    """Say whether the stored text and links of a word give the ID that it has."""
    with suppress(ValueError):
        computed = store.compute_pattern_hash(store._get_pattern_content(handle))
        return computed["hash"] == store.get_pattern_hash(handle)
    return False


def update_db(
    source: str = None,
    dry_run: bool = False,
    verify: bool = False,
    exclude: list[str] | None = None,
    preserve_superseded: bool = False,
) -> dict:
    """Pull latest vocabulary: walk upstream DAG in topological order, update each.

    Atomicity: all writes of a pull are one SQLite transaction. If anything fails
    partway, the target DB keeps its state. Other programs read that state until the
    pull ends, and they can't write meanwhile. If one of them wrote while the pull was
    reading, the pull stops before its first write.

    For each upstream pattern (leaves first, roots last):
      - If the handle exists, keep local caution and additional related
        links, unless a link now names an upstream dependency.
      - Skip when both sema_id and merged metadata match the target.
      - If handle is new: add it.
      - skip_cascade=True during the loop avoids O(N^2) write amplification;
        a single cascade sweep runs at the end keyed off changed handles.

    User-only patterns are left untouched. Their hashes cascade automatically
    when their upstream deps change (via the final sweep).

    Returns a structured dict with success flag, counts, full handle lists for
    each category (added/updated/skipped/cascaded_user/superseded_removed/
    superseded_kept_orphan/upstream_removed/replaced_local/earlier_version/
    wrong_ids/layer_conflicts),
    vocabulary_root_before / vocabulary_root_after, and
    vocabulary_root_scheme. Successful previews
    and pulls report annotation_differences by field and handle, without
    copying the contents of local notes.
    """
    from ..core.dependencies import check_layer_direction, topological_sort
    from ..core.hashing import (
        SEMANTIC_ROOT_SCHEME,
        generate_sema_hash,
        vocabulary_info,
    )
    from ..core.libraries import without_repeated_links
    from ..core.mint import mint_pattern
    from ..taxonomy_graph.graph_store import GraphStore, NodeType

    outcome: dict = {
        "success": False,
        "dry_run": dry_run,
        "added": [],
        "updated": [],
        "skipped": [],
        "cascaded_user": [],
        "superseded_removed": [],
        "superseded_kept_orphan": [],
        "upstream_removed": [],
        "replaced_local": [],
        "earlier_version": [],
        "wrong_ids": [],
        "layer_conflicts": [],
        "vocabulary_root_before": None,
        "vocabulary_root_after": None,
        "vocabulary_root_scheme": SEMANTIC_ROOT_SCHEME,
        "canonicalization_before": None,
        "canonicalization_after": None,
    }

    target_db = get_default_db_path()
    if not target_db:
        print("❌ No active database. Run `sema build` or `sema use` first.")
        outcome["error"] = "No active database. Run `sema build` or `sema use` first."
        return outcome

    if is_bundled_db(target_db) or is_read_only_db(target_db):
        label = "installed library" if is_managed_db(target_db) else "bundled vocabulary"
        print(f"❌ Cannot pull into the {label} — it is a read-only snapshot.")
        print("   Run `sema build my.db --preset full` then `sema use my.db` first.")
        outcome["error"] = f"Cannot pull into the {label} — it is read-only."
        return outcome

    source_db = source or get_bundled_db_path()
    if not source_db:
        print("❌ No source database found.")
        outcome["error"] = "No source database found."
        return outcome

    if not os.path.isfile(source_db):
        # SQLite would create an empty database there and find nothing to pull.
        outcome["error"] = f"Source database not found: {source_db}"
        print(f"❌ {outcome['error']}")
        return outcome

    if source_db == target_db:
        print("❌ Source and target are the same database.")
        outcome["error"] = "Source and target are the same database."
        return outcome

    try:
        outcome["vocabulary_root_before"] = vocabulary_info(target_db).get("root")
    except Exception:
        pass

    print(f"Upstream: {source_db}")
    print(f"Active:   {target_db}")
    try:
        from ..core.hashing import format_load_line

        print(format_load_line(vocabulary_info(target_db)))
    except Exception:
        pass

    # Build exclusion set: file + CLI args. Pull will not touch excluded
    # handles — this is the user's "I deleted this and meant it" knob.
    excluded = _load_exclusions() | set(exclude or [])

    source_store = GraphStore(source_db)

    upstream_patterns = {}
    upstream_sema_ids = {}  # handle -> stored sema_id (for fast-path skip)
    # Capture FULL upstream handle set in the same iteration so excluded
    # handles aren't falsely reported as "upstream removed" later.
    upstream_all_handles = set()
    for _nid, data in source_store.get_nodes_by_type(NodeType.PATTERN):
        h = data.get("text")
        if not h:
            continue
        upstream_all_handles.add(h)
        if h in excluded:
            continue
        meta = data.get("metadata", {})
        pattern = meta.get("pattern", {})
        if pattern:
            pattern["handle"] = h
            edge_deps = source_store.get_dependencies_from_edges(h)
            if edge_deps:
                pattern["dependencies"] = edge_deps
            upstream_patterns[h] = pattern
            upstream_sema_ids[h] = pattern.get("sema_id", "")
    upstream_patterns = without_repeated_links(upstream_patterns)

    target_store = GraphStore(target_db)
    stored_state = target_store.stored_state
    target_handles = set()
    target_local_meta = {}  # handle -> user's local _meta (preserved on update)
    target_sema_ids = {}  # handle -> stored sema_id (for fast-path skip)
    for _nid, data in target_store.get_nodes_by_type(NodeType.PATTERN):
        h = data.get("text")
        if not h:
            continue
        target_handles.add(h)
        meta = data.get("metadata", {})
        local_pattern = meta.get("pattern", {}) or {}
        target_local_meta[h] = local_pattern.get("_meta", {})
        target_sema_ids[h] = local_pattern.get("sema_id", "")

    # A workspace holds one canonicalization. An empty workspace adopts the
    # upstream's; a workspace on an older one moves to the upstream's, and every
    # local identity is recomputed inside the atomic pull; a newer workspace
    # refuses an older upstream rather than mixing the two.
    canonicalization_change = None
    outcome["canonicalization_before"] = target_store.canonicalization
    outcome["canonicalization_after"] = target_store.canonicalization
    if target_store.canonicalization != source_store.canonicalization:
        if not target_handles:
            canonicalization_change = source_store.canonicalization
        elif source_store.canonicalization > target_store.canonicalization:
            canonicalization_change = source_store.canonicalization
            print(
                f"Upstream uses canonicalization v{source_store.canonicalization}; this "
                f"workspace uses v{target_store.canonicalization}. The pull moves it to "
                f"v{source_store.canonicalization} and recomputes every local identity."
            )
        else:
            message = (
                f"Upstream uses canonicalization v{source_store.canonicalization}, older "
                f"than this workspace's v{target_store.canonicalization}; a workspace "
                "holds one canonicalization."
            )
            print(f"❌ {message}")
            outcome["error"] = message
            return outcome
    migrating_local_identities = canonicalization_change is not None and bool(target_handles)
    if canonicalization_change is not None:
        # Projected hashes in the preflight below use the version the pull will
        # write; the database records it only inside the atomic section.
        target_store.canonicalization = canonicalization_change

    # Pre-flight transitive pruning: an upstream pattern can't be minted if
    # one of its deps doesn't exist in either the target DB or this batch.
    # Without this, a single excluded foundational pattern (e.g. Task) would
    # cascade-fail every dependent and abort the whole pull — forcing the
    # user to add 150 entries to their exclusion file one at a time.
    #
    # Elegant property: we only prune when the dep is missing from BOTH
    # sides. If the user excludes Foo BUT keeps a local copy in target,
    # dependents resolve against their local Foo — so exclusion + local-keep
    # acts as a "version pin" against upstream changes.
    auto_skipped = set()
    while True:
        round_pruned = set()
        for h, p in list(upstream_patterns.items()):
            # Includes the top-level `extends` parent as well as dependency
            # buckets. An excluded/missing parent makes the child unmintable
            # for the same reason an excluded ordinary dependency does.
            for target_handle in get_dependencies_handles(p):
                # Self-references are implicitly safe: h is still in
                # upstream_patterns at this point, so target_handle == h
                # passes the second check. We also leave the loop running
                # even when `excluded` is empty — it doubles as a
                # protector against malformed upstream graphs that ship
                # with dangling refs.
                if target_handle not in target_handles and target_handle not in upstream_patterns:
                    round_pruned.add(h)
                    break
        if not round_pruned:
            break
        for h in round_pruned:
            auto_skipped.add(h)
            del upstream_patterns[h]
            upstream_sema_ids.pop(h, None)

    # Use one merge and one fast-path decision for preview and execution.
    # Metadata-only edits (e.g. taxonomy moves) also require a write.
    existing = upstream_patterns.keys() & target_handles
    unchanged = set()
    annotation_differences: dict[str, list[str]] = {"caution": [], "related": []}
    for handle in sorted(existing):
        pattern = upstream_patterns[handle]
        local = target_local_meta[handle] or {}
        merged = _pull_metadata(pattern, local)
        # A matching root does not cover local annotations. An unchanged
        # card can still mask an upstream caution or retain an old tip.
        original = pattern.get("_meta") or {}
        for field, names in annotation_differences.items():
            if merged.get(field) != original.get(field):
                names.append(handle)
        upstream_patterns[handle] = {**pattern, "_meta": merged}
        if upstream_sema_ids[handle] == target_sema_ids[handle] and merged == local:
            if _fits_its_id(target_store, handle):
                unchanged.add(handle)

    def report_annotations() -> None:
        outcome["annotation_differences"] = annotation_differences
        for field, names in annotation_differences.items():
            if not names:
                continue
            count = len(names)
            print(
                f"  Review _meta.{field} on {count} {'card' if count == 1 else 'cards'}. "
                "Local values differ from upstream and are outside the definition hash."
            )
            if dry_run or count <= 20:
                print("    " + ", ".join(names))
            else:
                print("    Run with --dry-run for the full list.")

    def _own_text(card: dict) -> str | None:
        """Identify the text of a card, whatever versions its links name."""
        if isinstance(card.get("extends"), str):
            card = {**card, "extends": _exact_ref(clean_handle(card["extends"]), "0" * 64)}
        with suppress(ValueError):
            return generate_sema_hash(card, lambda _handle: "0" * 64)["hash"]
        return None

    # A local word can share only its name with the upstream word. Every edition of a
    # word is on its `supersedes` list. Any other text is the user's own.
    # A source that was not updated yet can hold a version that the local card replaced.
    published: dict[str, set[str]] = {}
    for _nid, data in source_store.get_nodes_by_type(NodeType.PATTERN):
        card = (data.get("metadata") or {}).get("pattern") or {}
        lineage = (card.get("_meta") or {}).get("supersedes") or []
        for ref in [card.get("sema_id"), *lineage]:
            if name := clean_handle(ref):
                published.setdefault(name, set()).add(ref.rpartition(":")[2])
    earlier_version = sorted(
        handle
        for handle in existing - unchanged
        if upstream_sema_ids[handle] in ((target_local_meta[handle] or {}).get("supersedes") or [])
    )
    replaced_local = sorted(
        handle
        for handle in _words_with_own_text(target_store, published, excluded)
        & (existing - unchanged - set(earlier_version))
        if _own_text(target_store._get_pattern_content(handle, include_deps=True))
        != _own_text(upstream_patterns[handle])
    )

    def report_replaced() -> None:
        outcome["replaced_local"] = replaced_local
        outcome["earlier_version"] = earlier_version
        if earlier_version:
            count = len(earlier_version)
            names = ", ".join(earlier_version[:10]) + (", …" if count > 10 else "")
            print(
                f"⚠️  The source is older. It {'takes' if dry_run else 'took'} {count} "
                f"{'word' if count == 1 else 'words'} back to an earlier version: {names}"
            )
        if not replaced_local:
            return
        count = len(replaced_local)
        print(
            f"⚠️  The pull {'replaces' if dry_run else 'replaced'} {count} "
            f"{'word' if count == 1 else 'words'} that you wrote or changed. "
            "Upstream has another text under the same name:"
        )
        for h in replaced_local:
            print(f"    {h}")
        if not dry_run:
            print("    `sema pull --undo` takes the pull back.")
        print(
            "    To keep your text, save it before a pull with `sema show NAME --json > NAME.json` "
            "and add it under another name. With `--exclude NAME` it stays where it is, and "
            "upstream's words link to it."
        )

    # Upstream can move a word above one of yours that uses it.
    own = target_handles - upstream_patterns.keys()
    local_cards = {
        handle: target_store._get_pattern_content(handle, include_deps=True)
        for handle in target_handles
    }
    layers_before, layers_after = (
        check_layer_direction({handle: cards[handle] for handle in own}, cards)
        for cards in (local_cards, {**local_cards, **upstream_patterns})
    )
    layer_conflicts = [entry for entry in layers_after if entry not in layers_before]

    def words_with_wrong_ids() -> set[str]:
        return {handle for handle in own if not _fits_its_id(target_store, handle)}

    # A new ID belongs to the card as it is, so a pull can hide that a link is missing.
    # A move to another canonicalization computes every ID again.
    wrong_before = set() if migrating_local_identities else words_with_wrong_ids()

    def report_own_words(removed: set[str], renewed: set[str]) -> None:
        """Name words of the user that need a correction which a pull can't make."""
        conflicts = sorted(entry for entry in layer_conflicts if entry[0] not in removed)
        outcome["layer_conflicts"] = [[handle, used] for handle, _, used, _ in conflicts]
        if conflicts:
            print(
                "⚠️  Upstream moved words to a higher layer than words of yours that use them. "
                "`sema apply` and `sema package` refuse that:"
            )
            for handle, layer, used, its_layer in conflicts:
                print(f"    {handle} ({layer}) uses {used} ({its_layer})")
            print(
                "    Move your word up with `sema categorize NAME --path LAYER/CATEGORY`, or name the "
                "other word under `references`."
            )
        if names := outcome["wrong_ids"]:
            print(
                f"⚠️  Check {len(names)} of your words: {', '.join(names)}\n"
                f"    The ID {'does' if dry_run else 'did'} not belong to the text. A link can be "
                "missing, because 0.11.0 deleted the links to a word that `sema apply` replaced. "
                f"{'After the pull, save' if dry_run else 'Save'} the card with "
                "`sema show NAME --json > NAME.json`, correct it and run `sema apply --add NAME.json`."
            )
            if left := sorted(set(names) - renewed):
                print(
                    f"    Until then, handshakes on {', '.join(left)} and on the whole library stop. "
                    f"`sema pull --verify` stops too{', so pull without it' if dry_run else ''}."
                )
            if given := sorted(set(names) & renewed):
                print(
                    f"    The pull {'gives' if dry_run else 'gave'} {', '.join(given)} a new ID. "
                    f"It {'does' if dry_run else 'did'} not bring a link back."
                )

    new_count = len(upstream_patterns) - len(existing)
    update_count = len(existing) - len(unchanged)
    # Use the unfiltered upstream set so excluded handles aren't falsely
    # reported as "upstream removed".
    upstream_removed = sorted(target_handles - upstream_all_handles)

    def _supersession_user_dependents(handle: str) -> list[str]:
        """Return user-only patterns that make supersession removal unsafe."""
        return sorted(
            {
                dep
                for dep in (
                    target_store.get_dependents(handle)
                    + target_store.get_specializing_children(handle)
                )
                if dep not in upstream_patterns
            }
        )

    print(f"\nUpstream: {len(upstream_patterns)} patterns")
    print(f"Target:   {len(target_handles)} patterns")
    print(f"  New: {new_count}, Update: {update_count}, Unchanged: {len(unchanged)}")
    if excluded:
        print(f"  Excluded: {len(excluded)} handle(s) skipped per user opt-out")
        dormant = excluded - upstream_all_handles
        if dormant:
            print(
                f"  ℹ️  {len(dormant)} dormant exclusion(s) (no longer present upstream): "
                f"{', '.join(sorted(dormant)[:5])}"
            )
    if auto_skipped:
        print(
            f"⚠️  Auto-skipped {len(auto_skipped)} pattern(s) — their deps are excluded "
            f"or absent locally:"
        )
        for h in sorted(auto_skipped)[:10]:
            print(f"    {h}")

    try:
        sorted_handles = topological_sort(upstream_patterns)
    except ValueError as e:
        print(f"❌ Dependency cycle in upstream: {e}")
        outcome["error"] = f"Dependency cycle in upstream: {e}"
        return outcome

    migration_retargets: dict[str, str] | None = {} if migrating_local_identities else None
    specialization_errors, projected_order, moved = _specialization_projection_errors(
        target_store,
        upstream_patterns,
        migration_retargets=migration_retargets,
    )
    if specialization_errors:
        print("\n❌ Pull preflight failed:")
        for error in specialization_errors:
            print(f"  {error}")
        way_out = (
            "To update and keep such a word, save it with `sema show NAME --json > NAME.json`, "
            "remove it with `sema apply --remove NAME` and pull. Then read its new parent. If the "
            "word still holds, run `sema apply --add NAME.json --retarget-extends`. Do the same "
            "with the words that use it, in the same commands."
        )
        print(f"  {way_out}")
        outcome["error"] = "; ".join([*specialization_errors, way_out])
        return outcome
    if migration_retargets:
        print(
            f"  {len(migration_retargets)} exact `extends` pin(s) follow their unchanged "
            f"parents to the new identities: {', '.join(sorted(migration_retargets)[:10])}"
        )

    if dry_run:
        print(f"\nWould apply {new_count + update_count} patterns in topological order.")

        # Populate dry-run stats: added / updated splits, plus a supersedes
        # preview (pure analysis — no DB writes). This lets MCP callers decide
        # whether to run the real pull without executing it.
        outcome["added"] = sorted(upstream_patterns.keys() - target_handles)
        outcome["updated"] = sorted(existing - unchanged)
        outcome["skipped"] = sorted(unchanged)
        outcome["upstream_removed"] = list(upstream_removed)
        if not preserve_superseded:
            preview: dict[str, list[str]] = {}
            for u_handle, u_pattern in upstream_patterns.items():
                for old_sid in (u_pattern.get("_meta") or {}).get("supersedes") or []:
                    preview.setdefault(old_sid, []).append(u_handle)
            for _nid, data in target_store.get_nodes_by_type(NodeType.PATTERN):
                local_sid = data.get("metadata", {}).get("pattern", {}).get("sema_id", "")
                local_handle = data.get("text")
                if (
                    local_sid
                    and local_sid in preview
                    and local_handle
                    and local_handle not in upstream_patterns
                ):
                    successors = preview[local_sid]
                    user_dependents = _supersession_user_dependents(local_handle)
                    if user_dependents:
                        outcome["superseded_kept_orphan"].append(
                            (local_handle, successors, user_dependents)
                        )
                    else:
                        outcome["superseded_removed"].append((local_handle, successors))
        removed_now = {handle for handle, _successors in outcome["superseded_removed"]}
        outcome["upstream_removed"] = sorted(set(outcome["upstream_removed"]) - removed_now)
        outcome["wrong_ids"] = sorted(wrong_before - removed_now)
        renewed = moved & own
        if not migrating_local_identities:
            renewed &= target_store.get_all_dependents(upstream_patterns.keys() - unchanged)
        outcome["cascaded_user"] = sorted(renewed - removed_now)
        if outcome["cascaded_user"]:
            print("Your words that use a changed word get a new ID:")
            for h in outcome["cascaded_user"]:
                print(f"    {h}")
        if outcome["superseded_removed"]:
            print("Local words that upstream has replaced go away:")
            for old_h, new_handles in outcome["superseded_removed"]:
                print(f"    {old_h:<22} → {', '.join(new_handles)}")
        if outcome["superseded_kept_orphan"]:
            print("Local words that upstream has replaced stay, because your words use them:")
            for old_h, new_handles, deps in outcome["superseded_kept_orphan"]:
                print(f"    {old_h:<22} → {', '.join(new_handles)}  (used by: {', '.join(deps)})")
        if outcome["upstream_removed"]:
            print(f"Local words that are not in upstream stay: {len(outcome['upstream_removed'])}")
        if canonicalization_change is not None:
            outcome["canonicalization_after"] = (
                canonicalization_change  # what the pull would record
            )
        report_replaced()
        report_own_words(removed_now, renewed)
        report_annotations()
        outcome["success"] = True
        return outcome

    if not os.access(target_db, os.W_OK):
        outcome["error"] = f"The database is write-protected: {target_db}"
        print(f"❌ {outcome['error']}")
        return outcome

    backup_path = target_db + ".pull_bak"

    def reason_to_wait(locked: bool = False) -> str | None:
        """Never overwrite the snapshot of another pull. It may be the only copy of the
        state before that pull."""
        if _pull_or_undo_runs(target_db):
            return "Another pull or an undo is running. Try again when it has finished."
        if not os.path.exists(backup_path):
            return None
        if _is_whole_database(backup_path):
            if _same_content(target_db, backup_path):
                # That pull was killed before it changed anything. Without the lock on the
                # library it can also be one that has just begun.
                if locked:
                    os.remove(backup_path)
                return None
            return (
                "An earlier pull was killed, or one of Sema 0.11.0 or older is still "
                "running. Let a running one finish. The snapshot of a killed one is at "
                f"{backup_path}. If Sema 0.11.0 or older made it, half of that pull's "
                "changes can be in the database. `sema pull --undo` then restores the "
                "snapshot and keeps a copy of the present state. Otherwise the pull made "
                "all of its changes or none, so delete that file and pull again."
            )
        return (
            "An earlier pull stopped while it copied the database, before it changed "
            f"anything. The incomplete copy is at {backup_path}. If no other pull is "
            "running, delete it and pull again."
        )

    if message := reason_to_wait():
        print(f"❌ {message}")
        outcome["error"] = message
        return outcome

    added = []
    updated = []
    skipped = []
    failed = []
    cascaded_user = set()
    previous_path = target_db + ".pull_previous"
    snapshot_lock = None
    finished = False

    try:
        with target_store.transaction() as conn:
            if message := reason_to_wait(locked=True):
                raise RuntimeError(message)
            if target_store.stored_state != stored_state:
                raise RuntimeError("Another program changed this library meanwhile. Pull again.")

            # The snapshot serves `sema pull --undo`. It gets its final name only when it is
            # complete. SQLite's backup API copies the database whatever its journal mode.
            partial_path = backup_path + ".partial"
            try:
                Path(partial_path).unlink(missing_ok=True)
                _copy_database(target_db, partial_path)
                os.replace(partial_path, backup_path)
                snapshot_lock = _hold(backup_path, timeout=5)
            except (sqlite3.Error, OSError) as e:
                for path in (partial_path, backup_path):
                    with suppress(OSError):
                        Path(path).unlink(missing_ok=True)
                raise RuntimeError(f"Could not create the snapshot for an undo: {e}") from e

            if canonicalization_change is not None:
                target_store.set_canonicalization(canonicalization_change)

            for handle in sorted_handles:
                if handle in unchanged:
                    skipped.append(handle)
                    continue
                pattern = upstream_patterns[handle]
                existed = handle in target_handles
                result = mint_pattern(
                    pattern,
                    target_store,
                    skip_cascade=True,
                    validated_extends_batch=True,
                )
                if result.success:
                    if existed:
                        updated.append(handle)
                    else:
                        added.append(handle)
                else:
                    failed.append((handle, result.errors))

            if failed:
                raise RuntimeError(f"{len(failed)} pattern(s) failed to mint")

            # ============ SUPERSESSION CLEANUP ============
            # Upstream patterns' `_meta.supersedes` names the sema_ids of older
            # patterns that upstream has explicitly retired. If the target has a
            # pattern at one of those sema_ids, remove it — the replacement is
            # already in place from the mint loop above. `--preserve-superseded`
            # opts out (keeps both coexisting).
            #
            # CRITICAL: this MUST run BEFORE the cascade sweep below. Cascade
            # rewrites user-local patterns' sema_ids when their deps change;
            # once rewritten, the supersedes lookup wouldn't find them anymore.
            #
            # Orphan guard: if a user-only local pattern still depends on the
            # soon-to-be-removed one (via edge), don't remove — report it as
            # `superseded_kept_orphan`. The user must re-point their dependents
            # (or opt in to `--preserve-superseded`) before the cleanup fires.
            superseded_removed = []  # (old_handle, [successor_handles])
            superseded_kept_orphan = []  # (old_handle, [successor_handles], [user_dependents])

            # Snapshot orphan-sub-node count before cleanup so we can report a
            # delta afterwards. Pattern deletion doesn't GC the invariant /
            # precondition / postcondition nodes that become unreachable — we
            # notify but don't auto-remove.
            def _count_isolated_subs():
                return conn.execute(
                    """
                    SELECT COUNT(*) FROM nodes n
                    WHERE n.node_type IN ('INVARIANT', 'PRECONDITION', 'POSTCONDITION')
                      AND NOT EXISTS (
                          SELECT 1 FROM edges e
                          WHERE e.source_id=n.id OR e.target_id=n.id
                      )
                    """
                ).fetchone()[0]

            orphan_subs_before = _count_isolated_subs()
            if not preserve_superseded:
                # Build reverse map: old_sema_id -> list of upstream handles that supersede it
                supersedes_to_successors = {}
                for u_handle, u_pattern in upstream_patterns.items():
                    for old_sid in (u_pattern.get("_meta") or {}).get("supersedes") or []:
                        supersedes_to_successors.setdefault(old_sid, []).append(u_handle)

                # Find local patterns whose sema_id matches a superseded entry.
                # Iterate a snapshot because we'll mutate the DB during removal.
                to_remove = []
                for nid, data in list(target_store.get_nodes_by_type(NodeType.PATTERN)):
                    local_sid = data.get("metadata", {}).get("pattern", {}).get("sema_id", "")
                    if not local_sid or local_sid not in supersedes_to_successors:
                        continue
                    local_handle = data.get("text")
                    if not local_handle:
                        continue
                    # If upstream also carries this handle (not a rename, just a
                    # content edit), we don't remove — mint already updated it
                    # in place. Supersession cleanup targets handles that are
                    # gone from upstream but present locally at an old hash.
                    if local_handle in upstream_patterns:
                        continue
                    successors = supersedes_to_successors[local_sid]
                    to_remove.append((nid, local_handle, successors))

                for nid, old_h, successors in to_remove:
                    # Orphan guard: user-only dependents of this pattern?
                    user_dependents = _supersession_user_dependents(old_h)
                    if user_dependents:
                        superseded_kept_orphan.append((old_h, successors, user_dependents))
                        continue
                    # Safe to remove
                    result = target_store.delete_node_cascade(nid)
                    if result.get("success"):
                        superseded_removed.append((old_h, successors))
                        # Remove from target_handles so it doesn't later show up
                        # as "upstream_removed" — it's already been dealt with.
                        target_handles.discard(old_h)

            # Recompute upstream_removed after supersession cleanup so handles
            # that got cleaned up don't also appear as "user-only retained."
            # (upstream_removed was computed early for the preview print; now
            # it needs to reflect the actual post-cleanup state.)
            if superseded_removed:
                removed_now = {h for h, _ in superseded_removed}
                upstream_removed = sorted(set(upstream_removed) - removed_now)

            # How many new orphan sub-nodes did the cleanup leave behind?
            orphan_subs_new = _count_isolated_subs() - orphan_subs_before

            # Single cascade sweep over actually-changed upstream handles.
            # This catches user-only patterns whose deps just got new hashes.
            for handle in added + updated:
                cascade = target_store._cascade_dependents(handle)
                for dep in cascade.get("updated", []):
                    if dep not in upstream_patterns:
                        cascaded_user.add(dep)

            # After a move to another canonicalization, recompute every remaining
            # local identity, including user patterns no upstream change reached.
            if migrating_local_identities:
                for dep in target_store.rehash_all():
                    if dep not in upstream_patterns:
                        cascaded_user.add(dep)
                if migration_retargets:
                    # Each pin planned in preflight is rewritten after its parent has
                    # its new identity, then every identity is settled once more.
                    for child in (h for h in projected_order if h in migration_retargets):
                        content = target_store._get_pattern_content(child, include_deps=True)
                        content["extends"] = migration_retargets[child]
                        result = mint_pattern(
                            content,
                            target_store,
                            skip_cascade=True,
                            validated_extends_batch=True,
                        )
                        if not result.success:
                            raise RuntimeError(
                                f"Could not move {child}'s `extends` pin: {result.errors}"
                            )
                        if child not in upstream_patterns:
                            cascaded_user.add(child)
                    for dep in target_store.rehash_all():
                        if dep not in upstream_patterns:
                            cascaded_user.add(dep)

            # Check what the pull wrote before anyone else can see it.
            try:
                post_pull_root = _root_of(target_store)
            except Exception as exc:
                raise RuntimeError(f"Post-pull aggregate-root verification failed: {exc}") from exc
            if verify and (invalid := _verify_hashes(target_db, target_store)):
                outcome["invalid_hashes"] = list(invalid)
                names = ", ".join(invalid[:10]) + (", …" if len(invalid) > 10 else "")
                message = f"Hash validity check failed: {len(invalid)} invalid pattern(s): {names}"
                if wrong_before.issuperset(invalid):
                    message += (
                        "\n   It failed before this pull too. Pull without `--verify`, then correct "
                        "what the pull names."
                    )
                raise RuntimeError(message)

            try:
                conn.commit()
            except KeyboardInterrupt:
                finished = not conn.in_transaction  # It arrives when SQLite is done.
                raise
            finished = True

        if verify:
            print("✓ Hash validity verified.")
            outcome["verified"] = True

    except (Exception, KeyboardInterrupt) as e:
        # KeyboardInterrupt inherits from BaseException, not Exception, so
        # we catch it explicitly — otherwise Ctrl+C leaves a stranded
        # `.pull_bak` that the next run refuses to clobber. SQLite has dropped all
        # writes, unless the commit was done by then.
        err_msg = "user interrupted (Ctrl+C)" if isinstance(e, KeyboardInterrupt) else str(e)
        print(f"\n❌ Pull aborted: {err_msg}")
        # An interrupted query leaves its connection open in the traceback, and the
        # connection refers to itself. Its lock would block other programs.
        traceback.clear_frames(e.__traceback__)
        gc.collect()
        if snapshot_lock is not None:
            snapshot_lock.close()
            with suppress(OSError):
                if finished:
                    os.replace(backup_path, previous_path)
                else:
                    os.remove(backup_path)
        if finished:
            print("   All changes were made by then. `sema pull --undo` takes them back.")
        else:
            print("   Nothing was changed.")
        if failed:
            for h, errs in failed[:5]:
                print(f"    {h}: {'; '.join(errs)}")
        outcome["error"] = err_msg
        if failed:
            outcome["failed"] = [(h, errs) for h, errs in failed]
        return outcome

    # Success path — promote the backup to `.pull_previous` if something
    # actually changed, so the user can `sema pull --undo` to recover.
    # On a no-op pull (all fast-path skipped), discard this backup to keep
    # the older, genuinely-useful `.pull_previous` intact.
    # A move to another canonicalization changes the database even when every
    # identity comes out the same, so it keeps its snapshot too.
    has_changes = bool(
        added
        or updated
        or cascaded_user
        or superseded_removed
        or canonicalization_change is not None
    )
    snapshot_lock.close()
    try:
        if has_changes:
            os.replace(backup_path, previous_path)
        else:
            os.remove(backup_path)
    except OSError as e:
        # Another program (DB viewer, indexer) might have the file open on
        # Windows, causing PermissionError. The pull itself succeeded —
        # just warn about the stranded cleanup, don't fail.
        print(f"\n⚠️  Could not finalize backup file: {e}")
        print(f"   If {backup_path} lingers, close any program accessing it and delete manually.")

    # Reporting
    if canonicalization_change is not None:
        print(
            f"  ⇄ canonicalization v{outcome['canonicalization_before']} → "
            f"v{canonicalization_change}"
        )
    if added:
        print(f"  + {len(added)} new")
    if updated:
        print(f"  ~ {len(updated)} updated")
    if skipped:
        print(f"  = {len(skipped)} unchanged (fast-path)")
    # Full lists — primary consumer is an agent that may want to act on
    # every name. A human can still scan. No silent truncation.
    if cascaded_user:
        print(
            f"⚠️  {len(cascaded_user)} user pattern(s) had hashes auto-updated due to upstream changes:"
        )
        for h in sorted(cascaded_user):
            print(f"    {h}")
    if superseded_removed:
        print(f"→ {len(superseded_removed)} pattern(s) superseded by upstream, removed locally:")
        for old_h, new_handles in superseded_removed:
            print(f"    {old_h:<22} → {', '.join(new_handles)}")
    if superseded_kept_orphan:
        print(
            f"⚠️  {len(superseded_kept_orphan)} supersession(s) NOT applied — your patterns "
            "still depend on them:"
        )
        for old_h, new_handles, deps in superseded_kept_orphan:
            print(f"    {old_h:<22} → {', '.join(new_handles)}  (blocked by: {', '.join(deps)})")
        print(
            "    A rename replaces a pattern's *handle* (not just its hash), so cascade "
            "cannot bridge the reference automatically — the old and new patterns are "
            "separate nodes. To apply the supersession:"
        )
        print("      1. Edit your dependent patterns to reference the successor handle, OR")
        print("      2. Pass --preserve-superseded to keep both handles coexisting, OR")
        print("      3. Delete the dependent patterns if they're no longer needed.")
        print("    Then re-run `sema pull`.")
    if upstream_removed:
        print(f"ℹ️  {len(upstream_removed)} local pattern(s) are not in upstream. They stay:")
        for h in upstream_removed:
            print(f"    {h}")
    if orphan_subs_new > 0:
        print(
            f"ℹ️  {orphan_subs_new} orphan sub-node(s) (invariants/pre/postconditions) "
            "left behind by supersession cleanup. They don't affect queries but likely "
            "want cleaning up in a future pass:"
        )
        # Fetch the actual orphan texts so the caller (agent or human) knows
        # what's dangling. Same query as _count_isolated_subs but returning rows.
        with closing(sqlite3.connect(target_db)) as _c:
            orphan_rows = _c.execute(
                """
                SELECT node_type, text FROM nodes n
                WHERE n.node_type IN ('INVARIANT', 'PRECONDITION', 'POSTCONDITION')
                  AND NOT EXISTS (
                      SELECT 1 FROM edges e
                      WHERE e.source_id=n.id OR e.target_id=n.id
                  )
                """
            ).fetchall()
        for nt, text in orphan_rows:
            truncated = (text[:70] + "…") if len(text) > 70 else text
            print(f"    [{nt}] {truncated}")

    # User-owned patterns retained across this pull (i.e. present locally
    # but absent from upstream) are never rewritten by pull. If any of
    # them still carry pre-0.2.0 `_meta.layer` + `_meta.category` instead
    # of `_meta.path`, the next `sema apply` would reject them against
    # the strict path-based schema. Warn, don't fix — the user owns
    # these patterns and the migration is a content decision.
    if upstream_removed:
        with closing(sqlite3.connect(target_db)) as _c:
            stale_meta = []
            for handle in upstream_removed:
                row = _c.execute(
                    """
                    SELECT json_extract(metadata, '$.pattern._meta')
                    FROM nodes WHERE node_type='PATTERN' AND text=?
                    """,
                    (handle,),
                ).fetchone()
                if not row or not row[0]:
                    continue
                try:
                    meta = json.loads(row[0])
                except Exception:
                    continue
                if not isinstance(meta, dict):
                    continue
                # Missing path AND has legacy layer/category — stale.
                if "path" not in meta and ("layer" in meta or "category" in meta):
                    stale_meta.append(handle)
        if stale_meta:
            print(
                f"⚠️  {len(stale_meta)} retained user pattern(s) carry pre-0.2.0 "
                "_meta (layer+category) and will FAIL `sema apply` validation "
                "until migrated to _meta.path:"
            )
            for h in stale_meta:
                print(f"    {h}")
            print(
                "    Run `python3 scripts/migrate_taxonomy_to_path.py` against the "
                "JSONs, or edit each pattern's _meta to use `path: [<layer>, "
                "<category>]`."
            )

    report_replaced()
    removed_now = {handle for handle, _successors in superseded_removed}
    target_store._read()  # Another program can have added a word meanwhile.
    own = {data["text"] for _, data in target_store.get_nodes_by_type(NodeType.PATTERN)}
    own -= upstream_patterns.keys()
    outcome["wrong_ids"] = sorted((words_with_wrong_ids() | wrong_before & own) - removed_now)
    report_own_words(removed_now, cascaded_user)
    print(
        f"\n✅ Pull complete. {len(added)} added, {len(updated)} updated, {len(skipped)} unchanged."
    )
    if has_changes:
        print("ℹ️  Pre-pull snapshot saved. Run `sema pull --undo` to revert.")

    outcome["added"] = list(added)
    outcome["updated"] = list(updated)
    outcome["skipped"] = list(skipped)
    outcome["cascaded_user"] = sorted(cascaded_user)
    outcome["superseded_removed"] = [(h, list(n)) for h, n in superseded_removed]
    outcome["superseded_kept_orphan"] = [
        (h, list(n), list(d)) for h, n, d in superseded_kept_orphan
    ]
    outcome["upstream_removed"] = list(upstream_removed)
    outcome["vocabulary_root_after"] = post_pull_root
    if canonicalization_change is not None:
        # Reported only now: a refused or rolled-back pull leaves the old version.
        outcome["canonicalization_after"] = canonicalization_change

    report_annotations()
    outcome["success"] = True
    return outcome


def _root_of(store) -> str:
    """Compute the root of what the database of an open store holds now.

    Inside a transaction that includes its own writes. A malformed ID raises.
    """
    from ..core.hashing import pattern_hash_from_sema_id, vocabulary_root
    from ..taxonomy_graph.graph_store import NodeType

    store._read()
    return vocabulary_root(
        pattern_hash_from_sema_id(
            data["metadata"].get("pattern", {}).get("sema_id"), expected_handle=data["text"]
        )
        for _, data in store.get_nodes_by_type(NodeType.PATTERN)
    )


def _verify_hashes(db_path: str, store=None) -> list[str]:
    """Verify stored sema_ids match recomputed hashes via bottom-up traversal.

    Computes from leaves up, keeping a cache of *freshly computed* hashes.
    Parents resolve their dep refs against the cache (true hashes), not
    against potentially-corrupted stored values. This catches the case
    where a child's stored hash is stale and a parent self-validates against
    the corruption.

    An open ``store`` is read again. Inside a transaction that includes its own writes.
    """
    from ..core.dependencies import topological_sort
    from ..core.hashing import generate_sema_hash
    from ..taxonomy_graph.graph_store import GraphStore, NodeType

    if store is None:
        store = GraphStore(db_path)
    else:
        store._read()
    patterns = {}
    for _, data in store.get_nodes_by_type(NodeType.PATTERN):
        h = data.get("text")
        if not h:
            continue
        meta = data.get("metadata", {})
        p = meta.get("pattern", {}) or {}
        p["handle"] = h
        deps = store.get_dependencies_from_edges(h)
        if deps:
            p["dependencies"] = deps
        patterns[h] = p

    stored = {}
    for h, p in patterns.items():
        sid = p.get("sema_id", "")
        if "#mh:SHA-256:" in sid:
            stored[h] = sid.split("#mh:SHA-256:")[1]

    # Topo-sort gives us leaves-first ordering; compute hashes in that order
    # so by the time we hash a parent, all its dep hashes are in `fresh`.
    try:
        order = topological_sort(patterns)
    except ValueError:
        # Cycle — fall back to stored-hash lookup (best effort)
        order = list(patterns.keys())

    fresh = {}
    mismatches = []

    def lookup(h):
        # Prefer freshly computed hash (bottom-up correctness); fall back
        # to stored only for handles outside this batch.
        return fresh.get(h, stored.get(h))

    for handle in order:
        p = patterns[handle]
        if handle not in stored:
            continue
        computed = generate_sema_hash(p, lookup, canonicalization=store.canonicalization)["hash"]
        fresh[handle] = computed
        if computed != stored[handle]:
            mismatches.append(handle)
    return mismatches


def install_remote_library(manifest_source: str, *, registry: str | None = None) -> bool:
    """Install a verified library release without changing the active DB.

    A bare name installs exactly the release that the registry verified, and
    nothing else: see ``registry_client.expected_release``.
    """
    from ..core.libraries import LibraryError, ReleaseMismatchError, install_library
    from .registry_client import is_library_name

    listed: dict | None = None
    expected = None
    origin = ""
    if is_library_name(manifest_source):
        from .registry_client import (
            RegistryError,
            expected_release,
            normalize_registry,
            resolve_library,
        )

        try:
            origin = normalize_registry(registry)
            listed = resolve_library(manifest_source, origin)
            expected = expected_release(listed, registry_url=origin)
        except RegistryError as exc:
            print(f"❌ Library installation failed: {exc}")
            return False
        print(f"Found {listed.get('slug')} v{listed.get('version')} on {origin}")
        manifest_source = str(listed["manifest_url"])

    try:
        record = install_library(manifest_source, expected=expected)
    except ReleaseMismatchError as exc:
        from .registry_client import pinned_install_refusal

        refusal = pinned_install_refusal(listed or {}, origin, exc)
        print(f"❌ Library installation refused: {refusal}")
        return False
    except (LibraryError, OSError, ValueError) as exc:
        print(f"❌ Library installation failed: {exc}")
        return False

    print(
        f"✅ Installed {record['name']} v{record['version']} ({record['pattern_count']} patterns)"
    )
    print(f"   semantic root: {record['semantic_root']}")
    print(f"   catalog root:  {record['catalog_root']}")
    print(f"   runtime DB:    {record['path']} ({record['database_source']})")
    print(f"   Activate with: sema use {record['name']}")
    return True


def package_library_release(
    source_db: str,
    output_dir: str,
    *,
    name: str,
    version: str,
    github_repo: str | None = None,
    update_url: str | None = None,
    artifact_url: str | None = None,
) -> bool:
    """Build and verify an upload-ready library release from a project DB."""
    from ..core.libraries import LibraryError, github_release_urls, package_library

    source = Path(source_db).expanduser().resolve()
    try:
        validate_registry_db(source)
    except ValueError as exc:
        print(f"❌ Library packaging failed: {exc}")
        return False
    source_record = get_registered_db_by_path(source)
    if is_read_only_db(str(source)):
        print("❌ Library packaging requires a writable project database, not a managed snapshot.")
        if source_record and source_record.get("kind") == "installed-library":
            print(
                "   Run `sema build my-library.db --preset full "
                f"--source {source_record['name']}` and package that database."
            )
        else:
            print("   Run `sema build my-library.db --preset full` and package that database.")
        return False

    try:
        if github_repo:
            if update_url or artifact_url:
                raise LibraryError(
                    "Use either --github-repo or the --update-url/--artifact-url pair"
                )
            update_url, artifact_url = github_release_urls(github_repo, name, version)
        elif not update_url or not artifact_url:
            raise LibraryError("Explicit publication requires both --update-url and --artifact-url")

        release = package_library(
            source,
            output_dir,
            name=name,
            version=version,
            update_url=update_url,
            artifact_url=artifact_url,
        )
    except (LibraryError, OSError, ValueError) as exc:
        print(f"❌ Library packaging failed: {exc}")
        return False

    print(
        f"✅ Packaged {name} v{version} ({release.pattern_count} patterns) "
        "and verified a fresh local read model"
    )
    print(f"   Manifest:      {release.manifest_path}")
    print(f"   Pattern ZIP:   {release.archive_path}")
    print(f"   semantic root: {release.semantic_root}")
    print(f"   catalog root:  {release.catalog_root}")
    print("   Upload both files to the declared release without changing their bytes.")
    return True


def update_remote_library(name: str) -> bool:
    """Explicitly update one installed library through its recorded pointer."""
    from ..core.libraries import LibraryError, ReleaseMismatchError, update_library
    from ..core.registry import get_library
    from .registry_client import RegistryError, expected_release, resolve_library

    try:
        existing = get_library(name)
        expected = None
        if existing is not None and "registry_url" in existing:
            origin = existing["registry_url"]
            if not isinstance(origin, str) or not origin.strip():
                raise LibraryError(f"Library {name!r} has an invalid recorded registry URL")
            listed = resolve_library(existing["name"], origin)
            expected = expected_release(listed, registry_url=origin)
        record, changed = update_library(name, expected=expected)
    except ReleaseMismatchError as exc:
        print(
            f"❌ Library update refused: {exc}. Nothing was updated. "
            "The publisher must import this release into the original registry first."
        )
        return False
    except (LibraryError, RegistryError, OSError, ValueError) as exc:
        print(f"❌ Library update failed: {exc}")
        return False

    if not changed:
        print(f"✅ {record['name']} is already at v{record['version']}")
        return True
    print(f"✅ Updated {record['name']} to v{record['version']}")
    print(f"   catalog root: {record['catalog_root']}")
    print(f"   runtime DB:   {record['path']}")
    if os.environ.get("SEMA_DB_PATH"):
        print("⚠️  SEMA_DB_PATH still takes priority; unset it to use the updated managed release.")
    return True


def use_db(path: str = None, default: bool = False):
    """Switch the active DB or reset to default."""
    if default:
        set_active_db(None)
        bundled = get_bundled_db_path()
        print(f"✅ Switched to default vocabulary ({bundled})")
        if os.environ.get("SEMA_DB_PATH"):
            print(f"⚠️  SEMA_DB_PATH is still overriding the default: {os.environ['SEMA_DB_PATH']}")
        return True

    if not path:
        # Show current
        db = get_default_db_path()
        if is_bundled_db(db):
            print(f"Using: default (bundled) — {db}")
        else:
            print(f"Using: {db}")
        return True

    # A registered name wins over a same-named cwd entry. Prefix a path with
    # `./` (or use an absolute path) when selecting a colliding local file.
    selected_record = get_registered_db(path)
    candidate = Path(path).expanduser()
    if selected_record is not None:
        resolved = Path(selected_record["path"]).expanduser().resolve()
    elif candidate.exists():
        resolved = candidate.resolve()
        selected_record = get_registered_db_by_path(resolved)
    else:
        print(f"❌ Database path or installed library not found: {path}")
        return False
    if not resolved.exists():
        print(f"❌ Database not found: {resolved}")
        return False

    try:
        validate_registry_db(resolved)
    except ValueError as exc:
        print(f"❌ Invalid Sema database: {exc}")
        return False

    if is_bundled_db(str(resolved)):
        print("❌ Cannot use the bundled DB as active — it gets overwritten on upgrade.")
        print("   Run `sema build my.db --preset full` to create your own copy.")
        return False

    if selected_record and selected_record.get("kind") == "installed-library":
        from ..core.libraries import LibraryError, verify_installed_library

        try:
            verify_installed_library(selected_record)
        except (LibraryError, OSError, ValueError) as exc:
            print(f"❌ Installed library verification failed: {exc}")
            return False

    set_active_db(str(resolved))
    if selected_record is None:
        register_db(str(resolved))
    count = RegistryManager(db_path=str(resolved)).count()
    label = selected_record.get("name") if selected_record else str(resolved)
    version = (
        f" v{selected_record['version']}"
        if selected_record and selected_record.get("version")
        else ""
    )
    print(f"✅ Switched to {label}{version} ({count} patterns) — {resolved}")

    # Banner: show the vocabulary fingerprint right after the switch, so
    # users can verify at a glance which state they just pointed at.
    try:
        from ..core.hashing import format_load_line, vocabulary_info

        print(format_load_line(vocabulary_info(str(resolved))))
    except Exception:
        pass

    if os.environ.get("SEMA_DB_PATH"):
        print(f"⚠️  SEMA_DB_PATH is set to '{os.environ['SEMA_DB_PATH']}'")
        print(
            "   This env var takes priority. Run `unset SEMA_DB_PATH` for `sema use` to take effect."
        )
    return True


def categorize_pattern(handle: str, path_str: str) -> bool:
    """Re-categorize a pattern by rewriting its `_meta.path`. Uses the
    existing apply-path so edge re-wiring (TAXONOMY_PATH linking, IN_PATH
    edges) happens via the canonical mint logic.

    `path_str` is slash-separated, e.g. 'Physics/Primitives'. Must be in
    VALID_PATHS (enforced by the Pydantic schema).
    """
    from ..core.schema import VALID_PATHS, path_to_string
    from ..taxonomy_graph.graph_store import GraphStore, NodeType

    segments = [s for s in path_str.split("/") if s]
    if not segments:
        print(f"❌ Invalid --path '{path_str}': empty")
        return False
    if tuple(segments) not in VALID_PATHS:
        print(f"❌ Path '{path_to_string(segments)}' is not in VALID_PATHS.")
        print("   Valid paths:")
        for p in sorted(VALID_PATHS):
            print(f"     {path_to_string(list(p))}")
        return False

    db_path = get_default_db_path()
    if is_read_only_db(db_path):
        label = "an installed library" if is_managed_db(db_path) else "the bundled vocabulary"
        print(f"❌ Cannot modify {label}; it is read-only.")
        print("   Run `sema build my.db --preset full` then `sema use my.db` first.")
        return False

    store = GraphStore(db_path)
    target = None
    for _nid, data in store.get_nodes_by_type(NodeType.PATTERN):
        if data.get("text") == handle:
            target = data
            break
    if not target:
        print(f"❌ Pattern '{handle}' not found in {db_path}")
        return False

    pattern = target.get("metadata", {}).get("pattern", {}) or {}
    if not pattern:
        print(f"❌ Pattern '{handle}' has no stored content")
        return False

    # Clone + update path
    pattern = json.loads(json.dumps(pattern))  # deep copy
    pattern["handle"] = handle
    # Reconstruct dependencies from edges (canonical source)
    deps = store.get_dependencies_from_edges(handle)
    if deps:
        pattern["dependencies"] = deps
    meta = pattern.setdefault("_meta", {})
    old_path = meta.get("path") or []
    meta["path"] = segments
    # Drop any stale derived fields so mint re-derives cleanly.
    meta.pop("layer", None)
    meta.pop("category", None)
    pattern.pop("sema_layer", None)
    pattern.pop("sema_category", None)

    # Write to a temporary staging file and apply via the canonical path.
    tmp_dir = Path(db_path).parent / "staging"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    tmp_file = tmp_dir / f"{handle}.json"
    with tmp_file.open("w") as f:
        json.dump(pattern, f, indent=2, ensure_ascii=False)

    print(f"Moving {handle}: {path_to_string(old_path) or '(empty)'} → {path_to_string(segments)}")
    ok = apply_changes(add_files=[str(tmp_file)], stored_state=store.stored_state)
    # Clean up staging file on success
    if ok:
        try:
            tmp_file.unlink()
        except Exception:
            pass
    return ok


def list_databases():
    """List all known vocabulary databases."""
    dbs = list_dbs()
    if not dbs:
        print("No databases found.")
        return

    for db in dbs:
        marker = "→ " if db["active"] else "  "
        status = ""
        if not db["exists"]:
            status = " (missing)"
        elif db.get("read_only"):
            status = " (read-only)"
        version = f" v{db['version']}" if db.get("version") else ""

        if db["exists"]:
            try:
                conn = sqlite3.connect(db["path"])
                count = conn.execute(
                    "SELECT COUNT(*) FROM nodes WHERE node_type='PATTERN'"
                ).fetchone()[0]
                conn.close()
                print(f"{marker}{db['name']}{version}: {db['path']} ({count} patterns){status}")
            except sqlite3.Error:
                print(f"{marker}{db['name']}{version}: {db['path']} (corrupted){status}")
        else:
            print(f"{marker}{db['name']}{version}: {db['path']}{status}")


def _get_presets_dir() -> Path:
    """Find bundled presets directory."""
    pkg = Path(__file__).parent.parent / "data" / "presets"
    if pkg.exists():
        return pkg
    dev = Path(__file__).parent.parent.parent.parent / "data" / "presets"
    if dev.exists():
        return dev
    return pkg


def _read_patterns_file(path: Path) -> list[str]:
    """Read handles from a patterns file (one per line, # comments)."""
    return [
        line.strip()
        for line in path.read_text().splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]


def _create_empty_db(path: Path, canonicalization: int | None = None):
    """Create DB with schema only, no data. Uses GraphStore to avoid schema drift.

    ``canonicalization`` is given when identities computed elsewhere are about
    to be copied in, so the database records the version they were computed
    under instead of the default for new work.
    """
    from ..taxonomy_graph.graph_store import GraphStore

    store = GraphStore(str(path))
    if canonicalization is not None:
        store.set_canonicalization(canonicalization)
    if hasattr(store, "conn"):
        store.conn.close()


def _register_built_db(path: Path) -> bool:
    """Register a new build and explain how to recover from config failure."""
    try:
        register_db(str(path))
    except OSError as exc:
        quoted_path = shlex.quote(str(path))
        print(f"⚠️  Created {path}, but could not register it: {exc}")
        print("   The database was kept.")
        print("   Set XDG_CONFIG_HOME to a writable directory, then run:")
        print(f"   sema use {quoted_path}")
        print(f"   Or launch the MCP server with SEMA_DB_PATH={quoted_path} sema mcp")
        return False
    return True


def build_db(dest: str, preset: str = None, patterns_file: str = None, source_db: str = None):
    """Build a project DB from a preset or patterns file.

    Copies validated nodes and edges directly from the bundled catalog —
    no re-minting, no re-hashing. Transitive dependencies are
    auto-resolved so the project DB is self-contained.
    """
    dest_path = Path(dest).expanduser().resolve()
    if dest_path.exists():
        print(f"❌ {dest_path} already exists. Remove it first to rebuild.")
        return False

    source_record = get_registered_db(source_db) if source_db else None
    if source_db and source_record is None:
        source_path = Path(source_db).expanduser()
        if source_path.exists():
            source_record = get_registered_db_by_path(source_path)
    if source_record and source_record.get("kind") == "installed-library":
        from ..core.libraries import LibraryError, verify_installed_library

        try:
            verify_installed_library(source_record)
        except (LibraryError, OSError, ValueError) as exc:
            print(f"❌ Installed library verification failed: {exc}")
            return False
        source_db_path = source_record["path"]
    else:
        source_db_path = source_db or get_bundled_db_path()
    if not source_db_path or not Path(source_db_path).exists():
        print("❌ Source DB not found. Run `sema pull` first.")
        return False
    try:
        validate_registry_db(source_db_path)
    except ValueError as exc:
        print(f"❌ Invalid source database: {exc}")
        return False

    if preset:
        if preset == "full":
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            # A copy of the file alone would leave the log of a removed database
            # beside it, and SQLite would replay that log. The mode of an installed
            # release, 0444, must not come along either.
            _copy_database(source_db_path, str(dest_path))
            count = RegistryManager(db_path=str(dest_path)).count()
            if not _register_built_db(dest_path):
                return False
            print(f"✅ Built {dest_path} (full: {count} patterns)")
            print(f"\nTo use: sema use {dest_path}")
            return True

        if preset == "empty":
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            _create_empty_db(dest_path)
            if not _register_built_db(dest_path):
                return False
            print(f"✅ Built {dest_path} (empty: 0 patterns)")
            print(f"\nTo use: sema use {dest_path}")
            return True

        preset_file = _get_presets_dir() / f"{preset}.txt"
        if not preset_file.exists():
            available = [f.stem for f in _get_presets_dir().glob("*.txt")]
            print(f"❌ Unknown preset '{preset}'. Available: {', '.join(available)}")
            return False
        requested = _read_patterns_file(preset_file)
    elif patterns_file:
        pf = Path(patterns_file)
        if not pf.exists():
            print(f"❌ File not found: {patterns_file}")
            return False
        requested = _read_patterns_file(pf)
    else:
        print("❌ Specify --preset or --from")
        return False

    if not requested:
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        _create_empty_db(dest_path)
        if not _register_built_db(dest_path):
            return False
        print(f"✅ Built {dest_path} (empty: 0 patterns)")
        print(f"\nTo use: sema use {dest_path}")
        return True

    source = RegistryManager(db_path=source_db_path)

    # Resolve transitive dependencies via BFS
    resolved = set()
    queue = list(requested)
    missing = []

    while queue:
        handle = queue.pop(0)
        if handle in resolved:
            continue
        if handle not in source.registry:
            if handle in requested:
                missing.append(handle)
            continue
        resolved.add(handle)
        for dep_handle in get_dependencies_handles(source.registry[handle]):
            if dep_handle not in resolved:
                queue.append(dep_handle)

    if missing:
        print(f"⚠️  Not found in source: {', '.join(missing[:10])}")
        if len(missing) > 10:
            print(f"   ...and {len(missing) - 10} more")

    if not resolved:
        print("❌ No valid patterns to build")
        return False

    # Copy nodes and edges directly from source DB
    src_conn = sqlite3.connect(source_db_path)
    src_conn.row_factory = sqlite3.Row

    pattern_node_ids = set()
    all_node_ids = set()
    cur = src_conn.cursor()

    cur.execute("SELECT id, text FROM nodes WHERE node_type = 'PATTERN'")
    for row in cur.fetchall():
        if row["text"] in resolved:
            pattern_node_ids.add(row["id"])
            all_node_ids.add(row["id"])

    if not pattern_node_ids:
        src_conn.close()
        print("❌ No matching patterns found in source DB")
        return False

    # Get all edges (filter in Python to avoid SQLite variable limits)
    cur.execute("SELECT * FROM edges")
    all_edges_raw = cur.fetchall()

    # Pull in each pattern's satellite nodes: taxonomy placement (IN_PATH
    # since 0.2.0; IN_LAYER/IN_CATEGORY on legacy DBs) and sub-component
    # nodes (invariants, pre/postconditions, signatures...), matching what
    # `--preset full` keeps.
    _SATELLITE_EDGE_TYPES = (
        "IN_PATH",
        "IN_LAYER",
        "IN_CATEGORY",
        "HAS_INVARIANT",
        "HAS_PRECONDITION",
        "HAS_POSTCONDITION",
        "HAS_SIGNATURE",
        "HAS_PARAMETER",
        "HAS_INPUT",
        "HAS_OUTPUT",
        "HAS_FAILURE_MODE",
    )
    for row in all_edges_raw:
        if row["source_id"] in pattern_node_ids and row["edge_type"] in _SATELLITE_EDGE_TYPES:
            all_node_ids.add(row["target_id"])

    # Taxonomy ancestry: PARENT_PATH (0.2.0) and legacy CATEGORY -> LAYER
    # (IN_LAYER) chains. Iterate to a fixpoint — path hierarchies nest.
    while True:
        added = False
        non_pattern_ids = all_node_ids - pattern_node_ids
        for row in all_edges_raw:
            if (
                row["source_id"] in non_pattern_ids
                and row["edge_type"] in ("PARENT_PATH", "IN_LAYER")
                and row["target_id"] not in all_node_ids
            ):
                all_node_ids.add(row["target_id"])
                added = True
        if not added:
            break

    # Fetch nodes and filter edges in Python (avoids SQLite variable limits)
    cur.execute("SELECT * FROM nodes")
    nodes = [dict(row) for row in cur.fetchall() if row["id"] in all_node_ids]

    edges = [
        dict(row)
        for row in all_edges_raw
        if row["source_id"] in all_node_ids and row["target_id"] in all_node_ids
    ]
    src_conn.close()

    # Nodes are copied with the identities the source computed, so the new
    # database records the source's canonicalization.
    from ..core.libraries import database_canonicalization

    dest_path.parent.mkdir(parents=True, exist_ok=True)
    _create_empty_db(dest_path, database_canonicalization(Path(source_db_path)))
    dst_conn = sqlite3.connect(str(dest_path))

    for node in nodes:
        dst_conn.execute(
            "INSERT INTO nodes (id, node_type, text, metadata, embedding) VALUES (?, ?, ?, ?, ?)",
            (node["id"], node["node_type"], node["text"], node["metadata"], node["embedding"]),
        )
    for edge in edges:
        dst_conn.execute(
            "INSERT INTO edges (id, source_id, target_id, edge_type, alias, metadata) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (
                edge["id"],
                edge["source_id"],
                edge["target_id"],
                edge["edge_type"],
                edge.get("alias"),
                edge["metadata"],
            ),
        )

    dst_conn.commit()
    dst_conn.close()

    dep_count = len(resolved) - len([h for h in requested if h in resolved])
    if not _register_built_db(dest_path):
        return False
    print(
        f"✅ Built {dest_path}: {len(resolved)} patterns "
        f"({len(resolved) - dep_count} requested + {dep_count} dependencies)"
    )
    print(f"\nTo use: sema use {dest_path}")
    return True


def init_registry(path: str):
    """Create an empty taxonomy DB at <path>.

    Calls GraphStore(path), which auto-initializes the schema (nodes, edges,
    indexes) when given a fresh path. Prints the export line so subsequent
    `sema` commands use the new registry.
    """
    from ..taxonomy_graph.graph_store import GraphStore

    target = Path(path).expanduser().resolve()
    if target.exists():
        print(f"❌ Path already exists: {target}")
        print("   Choose a different path, or remove the existing file first.")
        return False

    target.parent.mkdir(parents=True, exist_ok=True)

    # GraphStore auto-creates schema on a fresh path
    GraphStore(str(target))

    register_db(str(target))
    print(f"✅ Created empty registry at {target}")
    print("")
    print("To use this registry:")
    print(f"  sema use {target}")
    print("")
    print("Then add patterns with:")
    print("  sema apply --add path/to/MyPattern.json")
    return True


def run_server(host="127.0.0.1", port=3000, open_browser=False):
    try:
        import uvicorn
    except ImportError:
        print("API server requires extra dependencies. Install with:")
        print('  pip install "semahash[api]"')
        return

    import threading
    import webbrowser
    from pathlib import Path

    from ..core.registry import get_default_db_path, is_bundled_db
    from ..server import has_page

    has_ui = has_page()
    browse_host = "localhost" if host in ("127.0.0.1", "0.0.0.0", "::") else host
    url = f"http://{browse_host}:{port}"
    db_path = get_default_db_path()

    print(f"Starting Sema Server on http://{host}:{port}")
    if db_path and is_bundled_db(db_path):
        print("  Vocabulary: the bundled bootstrap (read-only)")
        print("  To build your own: sema build my.db --preset empty && sema use my.db")
    elif db_path:
        access = "read-only" if is_read_only_db(db_path) else "writable"
        print(f"  Vocabulary: {Path(db_path).stem} ({access}) at {db_path}")
    if has_ui:
        print(f"  Local view: {url}")
        print("  It follows `sema use` and updates while an agent adds patterns.")
    else:
        print("  API only: the web page isn't built here. The package from PyPI includes it.")
        print("  CONTRIBUTING.md shows how to run it from a checkout.")
    if open_browser and has_ui:
        threading.Timer(1.5, webbrowser.open, args=(url,)).start()
    uvicorn.run("sema.server.api:app", host=host, port=port, reload=False)


def run_mcp():
    # Loud, fast failure if the optional `mcp` dependency is missing.
    # The previous version printed to stdout and returned exit-0, which made
    # `sema mcp` look successful to a parent process (an MCP host like
    # OpenClaw bundle-mcp) while actually never starting the JSON-RPC loop.
    # The host then connects to a process that has already exited and sees
    # "MCP error -32000: Connection closed", which is a useless symptom.
    # Print to stderr, exit with non-zero, so the parent gets a real signal.
    try:
        from ..mcp.server import mcp
    except ImportError as e:
        print(
            "ERROR: sema mcp requires the optional `mcp` dependency.\n"
            "Install with:\n"
            '  pip install "semahash[mcp]"\n'
            "or with uv:\n"
            "  uv tool install 'semahash[mcp]'\n"
            f"underlying ImportError: {e}",
            file=sys.stderr,
        )
        sys.exit(1)

    mcp.run()


def _resolve_version() -> str:
    try:
        from importlib.metadata import PackageNotFoundError, version

        return version("semahash")
    except PackageNotFoundError:
        return "unknown"


def main():
    parser = argparse.ArgumentParser(description="Sema CLI")
    parser.add_argument(
        "--version",
        "-V",
        action="version",
        version=f"sema (semahash) {_resolve_version()}",
    )
    subparsers = parser.add_subparsers(dest="command")

    # Apply - atomic add/remove
    apply_cmd = subparsers.add_parser("apply", help="Atomic add/remove patterns")
    apply_cmd.add_argument(
        "--remove", "-r", action="append", default=[], help="Pattern handle to remove (can repeat)"
    )
    apply_cmd.add_argument(
        "--add", "-a", action="append", default=[], help="File or directory to add (can repeat)"
    )
    apply_cmd.add_argument(
        "--check", "-c", action="store_true", help="Validate only, don't apply changes"
    )
    apply_cmd.add_argument(
        "--retarget-extends",
        action="store_true",
        help="Retarget `extends` on staged cards to each parent's current Sema ID",
    )

    # Search
    search = subparsers.add_parser("search", help="Search the registry")
    search.add_argument("query")
    search.add_argument(
        "--keyword-only",
        "-k",
        action="store_true",
        help="Disable semantic search (keyword/name matching only)",
    )
    search.add_argument("--verbose", "-v", action="store_true", help="Show details")
    search.add_argument("--json", action="store_true", help="JSON output")
    search.add_argument("--layer", help="Only search this layer, e.g. Mind")
    search.add_argument(
        "--category",
        help="Only search this category, e.g. Verification; an unknown name lists the valid ones",
    )

    # Resolve
    resolve = subparsers.add_parser(
        "resolve",
        help="Resolve pattern dependencies by handle, Handle#stub or full Sema ID",
    )
    resolve.add_argument("handle")

    coverage = subparsers.add_parser(
        "coverage", help="Show what a bundled rule checks and what needs review (JSON)"
    )
    coverage.add_argument("ref", help="Handle, Handle#stub, or full Sema ID")
    coverage.add_argument(
        "--depth", type=int, default=0, help="Dependency levels to include (default: 0)"
    )

    # Show
    show = subparsers.add_parser(
        "show",
        help="Print a pattern by handle, Handle#stub or full Sema ID",
    )
    show.add_argument("handle")
    show.add_argument(
        "--json", action="store_true", help="Export the original card after checking its full ID"
    )

    # Check - verdict content-addressed refs in stdin text
    check_cmd = subparsers.add_parser(
        "check",
        help="Verdict content-addressed refs in stdin text against the registry",
    )
    check_cmd.add_argument("--db", help="Registry DB path override")
    check_cmd.add_argument(
        "--json", action="store_true", help="Emit the full verdict document as JSON"
    )

    # Skeleton
    subparsers.add_parser("skeleton", help="Show the graph skeleton")

    # Init - create an empty registry
    init_cmd = subparsers.add_parser(
        "init",
        help="Create an empty taxonomy DB at <path> (for building your own vocabulary)",
    )
    init_cmd.add_argument("path", help="Filesystem path for the new SQLite registry")

    # Root - vocabulary-wide Merkle root
    root_cmd = subparsers.add_parser(
        "root",
        help="Print the Merkle root of the active vocabulary",
    )
    root_cmd.add_argument("--short", "-s", action="store_true", help="Print the 16-char stub only")

    # Pull
    pull_cmd = subparsers.add_parser(
        "pull",
        help="Sync patterns from source DB into active DB (topological DAG walk)",
    )
    pull_cmd.add_argument("--source", help="Source DB path (default: bundled vocabulary)")
    pull_cmd.add_argument(
        "--dry-run", action="store_true", help="Show what would change without applying"
    )
    pull_cmd.add_argument(
        "--verify", action="store_true", help="Run hash validity check after pull"
    )
    pull_cmd.add_argument(
        "--exclude",
        action="append",
        metavar="HANDLE",
        help=(
            "Skip a specific upstream handle (repeatable). Persistent exclusions "
            "go in ~/.config/sema/excluded (one handle per line, # for comments)."
        ),
    )
    pull_cmd.add_argument(
        "--undo",
        action="store_true",
        help="Restore the DB from the snapshot saved by the last successful pull.",
    )
    pull_cmd.add_argument(
        "--preserve-superseded",
        action="store_true",
        help=(
            "Keep locally superseded patterns alongside their upstream replacements. "
            "Default: when upstream declares a pattern supersedes one local pattern "
            "(via _meta.supersedes), the local copy is removed."
        ),
    )

    # Serve
    serve = subparsers.add_parser(
        "serve",
        help="Start the local view and API server [requires: pip install semahash[api]]",
    )
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=3000)
    serve.add_argument(
        "--open",
        dest="open_browser",
        action="store_true",
        help="Open the local view in a browser once the server starts",
    )

    # Build - create project DB from preset or patterns file
    build_cmd = subparsers.add_parser(
        "build",
        help="Build a project DB from a preset (full, standard, empty) or patterns file",
    )
    build_cmd.add_argument("dest", help="Path for the new project DB")
    build_group = build_cmd.add_mutually_exclusive_group(required=True)
    build_group.add_argument(
        "--preset", "-p", choices=["full", "standard", "empty"], help="Built-in preset"
    )
    build_group.add_argument(
        "--from", dest="from_file", help="Path to patterns file (one handle per line)"
    )
    build_cmd.add_argument(
        "--source",
        help="Installed library name or source DB path (default: bundled vocabulary)",
    )

    # Package - export and verify a portable third-party library release
    package_cmd = subparsers.add_parser(
        "package",
        help="Package a project DB as a verified library.json and pattern ZIP",
    )
    package_cmd.add_argument("source", help="Writable project database to package")
    package_cmd.add_argument("--output-dir", required=True, help="New directory for release files")
    package_cmd.add_argument("--name", required=True, help="Lowercase library slug")
    package_cmd.add_argument("--version", required=True, help="Release version (MAJOR.MINOR.PATCH)")
    publication = package_cmd.add_mutually_exclusive_group(required=True)
    publication.add_argument(
        "--github-repo",
        metavar="OWNER/REPOSITORY",
        help="Derive URLs for GitHub tag v<version>",
    )
    publication.add_argument(
        "--update-url",
        help="Stable HTTPS URL from which users fetch future library.json releases",
    )
    package_cmd.add_argument(
        "--artifact-url",
        help="Version-pinned HTTPS URL at which the generated pattern ZIP will be published",
    )

    # Install - verify and register a published library
    install_cmd = subparsers.add_parser(
        "install",
        help="Install a verified library by registry name, file, or HTTPS library.json",
    )
    install_cmd.add_argument(
        "manifest",
        help="Published library name (see `sema registry search`), or a path or HTTPS URL to library.json",
    )
    install_cmd.add_argument(
        "--registry", default=None, help="Registry that resolves a library name"
    )

    # Update - explicitly replace a managed library with a verified release
    update_cmd = subparsers.add_parser(
        "update",
        help="Update an installed library through its recorded update URL",
    )
    update_cmd.add_argument("name", help="Installed library name")

    # Use - switch active DB
    use_cmd = subparsers.add_parser(
        "use",
        help="Switch active vocabulary by installed name or DB path (or show current)",
    )
    use_cmd.add_argument("path", nargs="?", default=None, help="Installed library name or DB path")
    use_cmd.add_argument("--default", "-d", action="store_true", help="Reset to bundled vocabulary")

    # Login / logout / whoami - device authorization against a hosted registry
    login_cmd = subparsers.add_parser(
        "login",
        help="Log in to and remember a hosted Sema registry (first-use default: semahash.org)",
    )
    login_cmd.add_argument(
        "--registry",
        default=None,
        help="Registry origin, e.g. https://semahash.org (or set SEMA_REGISTRY_URL)",
    )
    login_cmd.add_argument(
        "--no-browser",
        action="store_true",
        help="Print the approval link instead of opening a browser",
    )
    login_cmd.add_argument(
        "--key",
        default=None,
        help="Store a key created on the registry's profile page instead ('-' reads it from stdin)",
    )
    logout_cmd = subparsers.add_parser("logout", help="Revoke and forget the stored registry token")
    logout_cmd.add_argument("--registry", default=None, help="Registry origin")
    whoami_cmd = subparsers.add_parser(
        "whoami", help="Show the account behind the stored registry token"
    )
    whoami_cmd.add_argument("--registry", default=None, help="Registry origin")

    # Registry - publish and manage your libraries on a hosted registry
    registry_cmd = subparsers.add_parser(
        "registry", help="Publish and manage your libraries on a hosted registry"
    )
    registry_sub = registry_cmd.add_subparsers(dest="registry_command", required=True)
    registry_import_cmd = registry_sub.add_parser(
        "import", help="Verify and publish a GitHub Release library.json that you own"
    )
    registry_import_cmd.add_argument(
        "manifest_url", help="Stable GitHub Release URL that ends with /library.json"
    )
    registry_import_cmd.add_argument("--registry", default=None, help="Registry origin")
    registry_list_cmd = registry_sub.add_parser("list", help="List the libraries you published")
    registry_list_cmd.add_argument("--registry", default=None, help="Registry origin")
    registry_remove_cmd = registry_sub.add_parser(
        "remove", help="Remove one of your libraries from the registry"
    )
    registry_remove_cmd.add_argument(
        "library_id", help="Library name shown by `sema registry list`"
    )
    registry_remove_cmd.add_argument("--registry", default=None, help="Registry origin")
    registry_search_cmd = registry_sub.add_parser(
        "search", help="Find published libraries (no login needed)"
    )
    registry_search_cmd.add_argument("query", nargs="*", help="Words to match; empty lists all")
    registry_search_cmd.add_argument("--registry", default=None, help="Registry origin")
    registry_show_cmd = registry_sub.add_parser(
        "show", help="Show one published library and how to install it"
    )
    registry_show_cmd.add_argument("name", help="Library name from `sema registry search`")
    registry_show_cmd.add_argument("--registry", default=None, help="Registry origin")

    # Categorize - move a pattern to a different taxonomy path
    cat_cmd = subparsers.add_parser(
        "categorize",
        help="Re-categorize a pattern by updating its _meta.path",
    )
    cat_cmd.add_argument("handle", help="Pattern handle (e.g. 'BeliefTracking')")
    cat_cmd.add_argument(
        "--path",
        required=True,
        help="New taxonomy path, slash-separated (e.g. 'Mind/Memory')",
    )

    # List - show known databases
    subparsers.add_parser(
        "list",
        help="List all known vocabulary databases",
    )

    # MCP
    subparsers.add_parser(
        "mcp",
        help="Start MCP server [requires: pip install semahash[mcp]]",
    )

    args = parser.parse_args()

    # Mutating/stateful subcommands return a bool; propagate False as exit 1
    # so CI pipelines and shell scripts can detect failure. Read-only commands
    # (search, show, resolve, check, skeleton, list, serve, mcp) manage their own
    # exit codes or don't need one.
    ok: bool | None = None
    if args.command == "apply":
        ok = apply_changes(
            remove_handles=args.remove,
            add_files=args.add,
            check_only=args.check,
            retarget_extends=args.retarget_extends,
        )
    elif args.command == "search":
        search_patterns(
            args.query,
            use_semantic=not args.keyword_only,
            verbose=args.verbose,
            as_json=args.json,
            layer=args.layer,
            category=args.category,
        )
    elif args.command == "resolve":
        resolve_graph(args.handle)
    elif args.command == "coverage":
        from ..core.coverage import coverage_report
        from ..core.workspace import GraphWorkspace

        active = GraphWorkspace(registry_manager=get_registry())
        try:
            result = coverage_report(active.registry, args.ref, args.depth, active.canonicalization)
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            ok = False
        else:
            print(json.dumps(result, indent=2, ensure_ascii=False))
    elif args.command == "show":
        show_pattern(args.handle, as_json=args.json)
    elif args.command == "check":
        check_refs_stdin(args.db, args.json)
    elif args.command == "skeleton":
        show_skeleton()
    elif args.command == "init":
        ok = init_registry(args.path)
    elif args.command == "root":
        ok = vocab_root(short=args.short)
    elif args.command == "build":
        ok = build_db(
            args.dest, preset=args.preset, patterns_file=args.from_file, source_db=args.source
        )
    elif args.command == "package":
        ok = package_library_release(
            args.source,
            args.output_dir,
            name=args.name,
            version=args.version,
            github_repo=args.github_repo,
            update_url=args.update_url,
            artifact_url=args.artifact_url,
        )
    elif args.command == "install":
        ok = install_remote_library(args.manifest, registry=args.registry)
    elif args.command == "update":
        ok = update_remote_library(args.name)
    elif args.command == "use":
        ok = use_db(path=args.path, default=args.default)
    elif args.command == "list":
        list_databases()
    elif args.command == "categorize":
        ok = categorize_pattern(handle=args.handle, path_str=args.path)
    elif args.command == "pull":
        if args.undo:
            ok = undo_pull()
        else:
            pull_result = update_db(
                source=args.source,
                dry_run=args.dry_run,
                verify=args.verify,
                exclude=args.exclude,
                preserve_superseded=args.preserve_superseded,
            )
            ok = pull_result.get("success", False)
    elif args.command == "serve":
        run_server(args.host, args.port, open_browser=args.open_browser)
    elif args.command == "mcp":
        run_mcp()
    elif args.command == "login":
        from .registry_client import run_login

        ok = run_login(args.registry, open_browser=not args.no_browser, key=args.key)
    elif args.command == "logout":
        from .registry_client import run_logout

        ok = run_logout(args.registry)
    elif args.command == "whoami":
        from .registry_client import run_whoami

        ok = run_whoami(args.registry)
    elif args.command == "registry":
        from .registry_client import run_registry

        ok = run_registry(args.registry_command, args)
    else:
        parser.print_help()

    if ok is False:
        sys.exit(1)


if __name__ == "__main__":
    main()
