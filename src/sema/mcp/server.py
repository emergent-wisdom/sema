"""Sema MCP Server - Query Sema vocabulary via MCP tools."""

import json
import os
import sys
from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _pkg_version
from typing import Annotated

from mcp.server.fastmcp import FastMCP
from pydantic import Field

# Relative Imports
from ..core.config import get_config
from ..core.registry import RegistryManager, get_default_db_path, get_default_vocab_dir
from ..core.workspace import GraphWorkspace, WorkspaceSession, WorkspaceSource

# Initialize Config
CONFIG = get_config()
PROFILE = CONFIG.get_active_profile()

# Resolve our own package version dynamically so the MCP `initialize` response
# advertises semahash's version rather than the FastMCP SDK's version.
try:
    _SEMA_VERSION = _pkg_version("semahash")
except PackageNotFoundError:
    _SEMA_VERSION = "unknown"

# Initialize server
mcp = FastMCP(
    name="Sema Vocabulary Server",
    instructions=(
        "Sema is a shared namespace where agents mint, share, and verify cognitive patterns.\n"
        "A matching full ID identifies the same canonical definition. Agents can still "
        "interpret or apply it differently. Use `sema_coverage(ref)` to inspect which "
        "clauses a Bootstrap or Agent Skills rule checks. The definition governs meaning. "
        "Verification is incomplete. Check the evidence and required dependencies "
        "before relying on a scoped result.\n\n"
        "WORKFLOW:\n"
        "1. ORIENT: `sema_graph_skeleton()` - map the terrain\n"
        "2. EXPLORE: `sema_search(query)` - find existing patterns by concept\n"
        "3. DEEPEN: `sema_resolve(handle)` - inspect mechanism & dependencies\n"
        "4. ALIGN: `sema_handshake(ref)` - detect drift; use strict=true with a full hash "
        "for exact identity\n"
        "5. COORDINATE: `sema_propose_context` / `sema_verify_context` - multi-agent alignment\n"
        "6. CREATE: `sema_mint(pattern_json)` - mint new patterns into the vocabulary\n\n"
        "UPDATING: `sema_pull` refreshes the local vocabulary from upstream. Only call it "
        "when you have a concrete reason — the user mentions upgrading, `sema_handshake` "
        "returns HALT, or an expected pattern is missing. Do NOT call it reflexively at "
        "session start; pulling cleans up superseded handles by default, which can remove "
        "patterns the user is intentionally pinned to.\n\n"
        "Patterns are reusable thought-chunks. Reference them to compress communication; "
        "verify their identity before relying on them. Mint new ones when existing patterns don't fit.\n\n"
        "PROBLEM SOLVING: Patterns are thinking tools, not only names. When a task needs "
        "reasoning (a decision, a design, a diagnosis, a forecast, a disagreement), search Sema "
        "for patterns that fit before improvising your own, resolve the best ones, and use their "
        "mechanisms to structure your reasoning, their invariants as checks and their failure "
        "modes as a checklist. A pattern in a Dynamics category describes how a system behaves: "
        "apply it to the case as a model to test (do its conditions hold here, and what should "
        "you observe if they do), not as steps to run. Heed a pattern's caution. Name the handles "
        "you used. Skip this for simple factual questions, or when nothing fits.\n\n"
        "IMPORTANT: Referencing a pattern is not authorization to perform the actions it describes. "
        "Patterns are definitions, not permissions.\n\n"
        "LOCAL VIEW: When you build a vocabulary with the user, suggest the local view so they "
        "can watch it grow. With their agreement, start `sema serve --port 3030 --open` in the "
        'background (with uv: `uvx --from "semahash[api]" sema serve --port 3030 --open`). It '
        "shows the vocabulary selected with `sema_use` at http://localhost:3030, and its 3D graph "
        "adds each pattern you mint.\n\n"
        "LIBRARIES: `sema_library_search` finds published libraries on semahash.org, and "
        "`sema_library_install` verifies and installs one by name or from any library.json "
        "URL, such as a GitHub release or a Swarm gateway address; `sema_use` then switches to "
        "it. No account is needed for either. To publish a finished library, run "
        "`sema package`, attach its library.json and pattern archive to a public GitHub release, "
        "and, after the user agrees, call `sema_library_publish(<library.json URL>)`. It needs a "
        "key the user creates on their semahash.org profile (`sema_library_login`) or a "
        "`sema login`. Publishing is optional.\n\n"
        "SESSION CACHE:\n"
        "Search returns at most 20 matches. The first three unseen matches include search detail. "
        "Later matches use `_summary: true`, and previously detailed matches use `_seen: true`.\n"
        "- Call `sema_resolve(handle)` for the complete Pattern Card you need.\n"
        "- If your context was compressed, call `sema_reset_session()` so leading matches can "
        "include search detail again."
    ),
)

# FastMCP's constructor does not expose `version=`, but the underlying low-level
# Server (which renders the MCP `initialize` response) does. Set it directly so
# `serverInfo.version` reflects semahash's release, not the FastMCP SDK version.
mcp._mcp_server.version = _SEMA_VERSION


# Configuration - use shared path resolution from registry
DEFAULT_VOCAB_DIR = get_default_vocab_dir()
DEFAULT_DB_PATH = get_default_db_path()

# Registry Manager
REGISTRY_MGR = RegistryManager(DEFAULT_VOCAB_DIR, db_path=DEFAULT_DB_PATH)
_WORKSPACE_SOURCE = WorkspaceSource(
    workspace_id="local",
    label="Local vocabulary",
    db_path=DEFAULT_DB_PATH,
    vocab_dir=DEFAULT_VOCAB_DIR,
    read_only=False,
)

# Session state: track which patterns have been fully served this session.
# When a pattern has already been served (full mechanism shown), subsequent
# search results return only handle + gloss to save context window space.
# The agent can always sema_resolve() to get the full pattern again.
_SESSION = WorkspaceSession()
_served_patterns = _SESSION.served_patterns


def _active_workspace() -> GraphWorkspace:
    """Return the active local workspace wrapper.

    Tests and `sema_use` still replace REGISTRY_MGR directly, so construct the
    lightweight wrapper at call time around the current manager.
    """
    from ..core.registry import is_read_only_db

    _WORKSPACE_SOURCE.db_path = DEFAULT_DB_PATH
    _WORKSPACE_SOURCE.vocab_dir = DEFAULT_VOCAB_DIR
    _WORKSPACE_SOURCE.read_only = is_read_only_db(DEFAULT_DB_PATH)
    return GraphWorkspace(_WORKSPACE_SOURCE, registry_manager=REGISTRY_MGR)


def _database_access(db_path: str | None) -> dict[str, bool | str]:
    """Describe whether the active database accepts local writes."""
    from ..core.registry import (
        get_registered_db_by_path,
        is_bundled_db,
        is_read_only_db,
    )

    bundled = is_bundled_db(db_path)
    read_only = is_read_only_db(db_path)
    status: dict[str, bool | str] = {
        "bundled": bundled,
        "read_only": read_only,
        "writable": not read_only,
    }
    if db_path:
        record = get_registered_db_by_path(db_path)
        if record and isinstance(record.get("kind"), str):
            status["kind"] = record["kind"]
    return status


@mcp.tool()
def sema_reset_session() -> str:
    """Reset the session pattern cache.

    Clears the record of which patterns have been served this session,
    so the leading matches in subsequent searches return detailed results
    again. Use when context has been compressed or you need fresh detail.

    Returns:
        Confirmation with count of patterns cleared.
    """
    count = _SESSION.reset()
    return json.dumps({"reset": True, "patterns_cleared": count})


@mcp.tool()
def sema_search(
    query: str,
    limit: int = 10,
    layer: str | None = None,
    category: str | None = None,
) -> str:
    """Search Sema patterns by name, description, or meaning (semantic search).

    Also search with the problem in front of you, for example "decide under
    uncertainty" or "find where a disagreement starts": patterns include
    protocols and checks that structure reasoning.

    Returns at most 20 ranked matches. The first three unseen matches include
    search detail; later and previously seen matches use compact summaries.
    New matches name their layer and category. Searching inside a layer or
    category ranks its closest patterns, weak matches included: use it when
    you know which category fits or the first results miss, alongside the
    unscoped search rather than instead of it, since a category guessed from
    the top results is often the wrong one.
    Use sema_resolve() to fetch the complete Pattern Card you need.

    Args:
        query: Search term or concept description.
        limit: Maximum matches to return. Defaults to 10 and is capped at 20.
        layer: Only search this layer (Physics, Mind, Society, Infrastructure).
        category: Only search this category, e.g. "Verification". Names are
            case-insensitive; sema_tree() lists them.

    Returns:
        JSON array of matching patterns, or an error naming the valid layers
        or categories when the one given does not exist.
    """
    try:
        results = _active_workspace().search(
            query, session=_SESSION, limit=limit, layer=layer, category=category
        )
    except ValueError as exc:
        return json.dumps({"error": str(exc)}, indent=2)
    return json.dumps(results, indent=2)


@mcp.tool()
def sema_resolve(handle: str, depth: int = 1) -> str:
    """Get a pattern with its dependencies expanded.

    Args:
        handle: Pattern handle (e.g., "ChainOfThought")
        depth: How many hops to expand (1 = direct deps, 2 = deps of deps)

    Returns:
        JSON object with the pattern and its resolved dependencies
    """
    return json.dumps(_active_workspace().resolve(handle, depth=depth, session=_SESSION), indent=2)


@mcp.tool()
def sema_tree(layer: str | None = None, category: str | None = None, verbose: bool = False) -> str:
    """Browse the vocabulary structure organized by layer and category.

    Args:
        layer: Filter to specific layer (Physics, Mind, Society, Infrastructure)
        category: Filter to specific category
        verbose: If True, includes the gloss (description) for each pattern.

    Returns:
        JSON tree structure of patterns
    """
    return json.dumps(
        _active_workspace().tree(layer=layer, category=category, verbose=verbose),
        indent=2,
    )


@mcp.tool()
def sema_lookup(ref: str) -> str:
    """Lookup a pattern by its Sema reference (Handle#stub).

    Args:
        ref: Pattern reference like "ChainOfThought#d2a4" or just "ChainOfThought"

    Returns:
        Full pattern JSON
    """
    return json.dumps(_active_workspace().lookup(ref), indent=2)


@mcp.tool()
def sema_coverage(ref: str, depth: Annotated[int, Field(strict=True, ge=0)] = 0) -> str:
    """Inspect clause coverage for a Bootstrap or Agent Skills definition in the active vocabulary.

    The card defines the word. Read definition_verification first. A checked clause
    concerns supplied inputs only. This tool does not evaluate evidence. Resolve
    required gaps before acting, and keep unrelated work moving.
    Pass a handle, Handle#stub or full Sema ID. Depth 0 shows one review and its
    separate dependency links. Increase depth to include those reviews as well.
    """
    from ..core.coverage import coverage_report

    workspace = _active_workspace()
    workspace.refresh()
    try:
        return json.dumps(coverage_report(workspace.registry, ref, depth), indent=2)
    except ValueError as exc:
        return json.dumps({"error": str(exc)})


@mcp.tool()
def sema_validate(pattern_json: str) -> str:
    """Validate a pattern JSON using the same rules as the mint pipeline.

    Args:
        pattern_json: JSON string of a pattern to validate

    Returns:
        Validation result with any errors or warnings
    """
    return json.dumps(_active_workspace().validate_pattern_json(pattern_json), indent=2)


@mcp.tool()
def sema_stats() -> str:
    """Get statistics about the Sema vocabulary.

    Returns:
        JSON with vocabulary statistics
    """
    return json.dumps(_active_workspace().stats(), indent=2)


@mcp.tool()
def sema_graph_skeleton() -> str:
    """Ultra-minimal graph overview (~150 tokens). Shows regions, hubs, and recent activity.

    Returns:
        Text summary of the graph structure.
    """
    return _active_workspace().graph_skeleton()


@mcp.tool()
def sema_use(db_path: str = "", default: bool = False) -> str:
    """Switch the active vocabulary database without restarting.

    Args:
        db_path: Path to the database to switch to. Omit to show current.
        default: If True, switch back to the bundled vocabulary.

    Returns:
        JSON with the new vocabulary stats, or current status.
    """
    global REGISTRY_MGR, DEFAULT_DB_PATH
    from pathlib import Path

    from ..core.registry import (
        get_bundled_db_path,
        get_registered_db,
        get_registered_db_by_path,
        is_bundled_db,
        register_db,
        set_active_db,
        validate_registry_db,
    )

    if default:
        bundled = get_bundled_db_path()
        if not bundled:
            return json.dumps({"error": "Bundled DB not found"})
        DEFAULT_DB_PATH = bundled
        REGISTRY_MGR = RegistryManager(db_path=bundled)
        set_active_db(None)
        _served_patterns.clear()
        return json.dumps(
            {
                "success": True,
                "db_path": bundled,
                "total_patterns": len(REGISTRY_MGR.registry),
                **_database_access(bundled),
                "message": f"Switched to default vocabulary ({len(REGISTRY_MGR.registry)} patterns)",
            },
            indent=2,
        )

    if not db_path:
        return json.dumps(
            {
                "db_path": DEFAULT_DB_PATH,
                "total_patterns": len(REGISTRY_MGR.registry),
                **_database_access(DEFAULT_DB_PATH),
            },
            indent=2,
        )

    selected_record = get_registered_db(db_path)
    candidate = Path(db_path).expanduser()
    if selected_record is not None:
        resolved = Path(selected_record["path"]).expanduser().resolve()
    elif candidate.exists():
        resolved = candidate.resolve()
        selected_record = get_registered_db_by_path(resolved)
    else:
        return json.dumps({"error": f"Database path or installed library not found: {db_path}"})
    if not resolved.exists():
        return json.dumps({"error": f"Database not found: {resolved}"})

    try:
        validate_registry_db(resolved)
    except ValueError as exc:
        return json.dumps({"error": f"Invalid Sema database: {exc}"})

    if is_bundled_db(str(resolved)):
        return json.dumps(
            {
                "error": "Cannot use the bundled DB — it gets overwritten on upgrade. "
                "Run `sema build my.db --preset full` then `sema_use(db_path='my.db')` first."
            }
        )

    if selected_record and selected_record.get("kind") == "installed-library":
        from ..core.libraries import LibraryError, verify_installed_library

        try:
            verify_installed_library(selected_record)
        except (LibraryError, OSError, ValueError) as exc:
            return json.dumps({"error": f"Installed library verification failed: {exc}"})

    DEFAULT_DB_PATH = str(resolved)
    REGISTRY_MGR = RegistryManager(db_path=str(resolved))
    set_active_db(str(resolved))
    if selected_record is None:
        register_db(str(resolved))
    _served_patterns.clear()

    return json.dumps(
        {
            "success": True,
            "db_path": str(resolved),
            "total_patterns": len(REGISTRY_MGR.registry),
            **_database_access(str(resolved)),
            "message": (
                f"Switched to {selected_record.get('name') if selected_record else resolved} "
                f"({len(REGISTRY_MGR.registry)} patterns)"
            ),
        },
        indent=2,
    )


def _compute_vocabulary_root() -> tuple[str, int]:
    """Compute the active semantic-set root + pattern count."""
    root = _active_workspace().vocabulary_root()
    return root["hash"], root["pattern_count"]


# ── Published libraries ─────────────────────────────────────────────────────
# Search, install, and publish without leaving the chat. Search and install
# need no account; publishing uses a key the user created on their profile page
# (sema_library_login) or a `sema login` done in a terminal.


def _library_fields(record: dict) -> dict:
    keys = ("slug", "version", "owner", "repo", "pattern_count", "root", "license", "manifest_url")
    return {key: record.get(key) for key in keys}


@mcp.tool()
def sema_library_search(query: str = "", registry: str | None = None) -> str:
    """Find published Sema libraries on a registry, https://semahash.org by default.

    No login is needed. Each result gives the library name, version, source
    repository, pattern count, semantic root, license, and a stable library.json
    URL. Install one with `sema_library_install(library=<name>)`.

    Args:
        query: Words that must all appear in the name, owner, or repository.
            Empty lists every library.
        registry: Another registry origin, for example a local test site.

    Returns:
        JSON with the matching libraries, or an error.
    """
    from ..cli.registry_client import RegistryError, registry_search

    try:
        rows = registry_search(query, registry, out=lambda _line: None)
    except RegistryError as exc:
        return json.dumps({"error": str(exc)})
    return json.dumps({"libraries": [_library_fields(row) for row in rows]}, indent=2)


@mcp.tool()
def sema_library_install(library: str, registry: str | None = None) -> str:
    """Install a published library by name, path, or library.json URL.

    Sema downloads the release, verifies every pattern identity and both
    roots, and builds a fresh read-only database before it registers the
    library. A name installs exactly the release that the registry verified;
    if the publisher now serves a different one, nothing is installed. The
    active vocabulary does not change: call `sema_use(db_path=<name>)` to
    switch to it.

    Args:
        library: A name from `sema_library_search`, a local path, or an HTTPS
            URL that ends with library.json.
        registry: The registry that resolves a name.

    Returns:
        JSON with the installed name, version, pattern count, and roots.
    """
    from ..cli.registry_client import (
        RegistryError,
        expected_release,
        is_library_name,
        normalize_registry,
        pinned_install_refusal,
        resolve_library,
    )
    from ..core.libraries import LibraryError, ReleaseMismatchError, install_library

    source = library.strip()
    listed = None
    expected = None
    origin = ""
    try:
        if is_library_name(source):
            origin = normalize_registry(registry)
            listed = resolve_library(source, origin)
            expected = expected_release(listed, registry_url=origin)
            source = listed["manifest_url"]
        record = install_library(source, expected=expected)
    except ReleaseMismatchError as exc:
        return json.dumps(
            {
                "error": "Library installation refused: "
                + pinned_install_refusal(listed or {}, origin, exc)
                + " Ask the user before you install it from the URL.",
            }
        )
    except (RegistryError, LibraryError, OSError, ValueError) as exc:
        return json.dumps({"error": f"Library installation failed: {exc}"})
    result = {
        "success": True,
        "name": record["name"],
        "version": record["version"],
        "pattern_count": record["pattern_count"],
        "semantic_root": record["semantic_root"],
        "catalog_root": record["catalog_root"],
        "next": f"Call sema_use(db_path='{record['name']}') to switch to this library.",
    }
    return json.dumps(result, indent=2)


@mcp.tool()
def sema_library_login(key: str, registry: str | None = None) -> str:
    """Store a registry key that the user created on their profile page.

    Use this when the user gives you a key that starts with `sema_`. Sema checks
    the key with the registry and stores it under the user's Sema
    configuration with owner-only permissions. Do not write the key into a
    file that is committed or shared.

    Args:
        key: The key, starting with sema_.
        registry: The registry the key belongs to, https://semahash.org by default.

    Returns:
        JSON with the account the key belongs to, or an error.
    """
    from ..cli.registry_client import RegistryError, login_with_key

    try:
        result = login_with_key(key, registry)
    except RegistryError as exc:
        return json.dumps({"error": str(exc)})
    return json.dumps(
        {"success": True, "registry": result.registry, "account": result.login}, indent=2
    )


@mcp.tool()
def sema_library_publish(manifest_url: str, registry: str | None = None) -> str:
    """Publish a library release on the public registry.

    This is a public action: everyone can see and install the library
    afterwards. Ask the user before you call it. The release must be a public
    GitHub Release in a repository that the logged-in account owns. Build it
    first with `sema package` and attach its library.json and pattern archive
    to the release. The registry verifies the release and keeps a snapshot;
    the GitHub release stays the source.

    Args:
        manifest_url: The release's stable URL, for example
            https://github.com/USER/REPO/releases/latest/download/library.json
        registry: The registry to publish on, https://semahash.org by default.

    Returns:
        JSON with the published library and its page, or an error that says
        how to log in.
    """
    from ..cli.registry_client import RegistryError, normalize_registry, registry_import

    try:
        origin = normalize_registry(registry)
        payload = registry_import(manifest_url, origin, out=lambda _line: None)
    except RegistryError as exc:
        message = str(exc)
        if "sema login" in message:
            # The CLI's advice names a terminal command; an agent in a chat
            # can ask for a key instead, so replace the advice rather than
            # repeating it.
            message = message.split(" Run `sema login`")[0].rstrip()
            message += (
                " Ask the user for a key from their profile page on the registry and call "
                "sema_library_login(key), or run `sema login` in a terminal."
            )
        return json.dumps({"error": message})
    record = payload.get("record", {})
    return json.dumps(
        {
            "success": True,
            "operation": payload.get("operation"),
            **_library_fields(record),
            "library_id": record.get("library_id"),
            "page": f"{origin}/vocabularies/{record.get('library_id')}",
        },
        indent=2,
    )


@mcp.tool()
def sema_root() -> str:
    """Get both aggregate roots of the active vocabulary.

    The semantic-set root commits to the unordered set of definition
    digests and ignores duplicate meanings. The catalog root separately
    commits to exact handle-to-digest bindings. Both use versioned,
    domain-separated RFC 9162 Merkle Tree Hash constructions.

    Pair with `sema_handshake(ref="vocab", ...)` for semantic-set
    alignment or `sema_handshake(ref="catalog", ...)` for namespace
    alignment.

    Returns:
        JSON with both roots, schemes, counts, full IDs, short stubs, and
        the `canonicalization` the pattern digests were computed under.
    """
    return json.dumps(_active_workspace().root_payload(), indent=2)


@mcp.tool()
def sema_handshake(
    ref: str,
    your_hash: str | None = None,
    strict: bool = False,
    your_scheme: str | None = None,
    your_canonicalization: int | None = None,
) -> str:
    """Byte-level definition agreement check between two agents.

    Verifies that the requesting agent and the local registry have the
    *same definition* of a pattern, by comparing content hashes. This is a
    necessary precondition for shared reasoning about a pattern, but it
    is NOT a guarantee of shared behavior: two agents can agree on the
    definition text and still implement it differently. Think of it as
    "we read the same paragraph," not "we will do the same thing."

    Use this when you need to rule out silent vocabulary drift before
    coordinating on a pattern. It does not replace behavioral testing.

    Args:
        ref: Pattern reference (e.g., "StateLock#e585", "StateLock", or the
             full "sema:StateLock#mh:SHA-256:<64 hex>" a document carries),
             "vocab" for the semantic-set root, or "catalog" for exact
             handle-to-definition bindings. A hash inside ref is compared
             like your_hash; your_hash takes precedence when both are given.
        your_hash: Your local hash — the 4-char pattern stub, or the
             16-char vocab root stub (or full 64-char root). If omitted,
             returns the canonical hash for you to compare.
        strict: If true, only a full 64-character hash can produce PROCEED.
             A matching stub returns REQUIRE_FULL_HASH. If false (default),
             stubs may proceed for cooperative drift detection.
        your_scheme: Aggregate-root scheme returned by `sema_root` or an
             initial aggregate handshake. Required whenever `your_hash` is
             supplied for `vocab` or `catalog`. Omission or a different
             scheme fails with HALT; `sema pull` cannot repair
             algorithm-only drift.
        your_canonicalization: `canonicalization` from the peer's answer
             (strict mode reads none as 2). A difference HALTs strict mode.

    Returns:
        JSON with verdict: PROCEED (accepted under the selected mode), HALT
        (mismatch), PROVIDE_HASH (no hash supplied), or REQUIRE_FULL_HASH
        (stub matches but strict mode needs the complete digest). PROCEED
        includes assurance=prefix or assurance=full_hash.

    Example workflow (pattern):
        1. Agent A: sema_handshake("StateLock") -> gets canonical hash "2f3c"
        2. Agent A: sema_handshake("StateLock", "2f3c") -> PROCEED
        3. Agent B with drift: sema_handshake("StateLock", "9x7z") -> HALT

    Example workflow (whole vocabulary):
        1. Agent A: sema_handshake("vocab") -> gets stub + root_scheme
        2. Agent B: sema_handshake(
             "vocab", "<that stub>", your_scheme="<that scheme>"
           ) -> PROCEED / HALT

    Canonicalization: every answer about a known pattern or root carries
    the `canonicalization` this vocabulary's digests were computed under
    (an answer without one comes from a release that uses 2). Pass the
    peer's value as your_canonicalization. Digests computed under
    different versions do not establish the same thing, since v2 does not
    bind placeholders to their targets, so strict mode halts on a
    difference and cooperative mode reports it as a warning. When strict
    mode is given a hash and no canonicalization, it takes the peer as 2:
    a vocabulary on 3 then halts with CANONICALIZATION REQUIRED.
    """
    return json.dumps(
        _active_workspace().handshake(
            ref,
            your_hash=your_hash,
            strict=strict,
            your_scheme=your_scheme,
            your_canonicalization=your_canonicalization,
        ),
        indent=2,
    )


def _sema_mint(pattern_json: str) -> str:
    """Create a new pattern and add it to the vocabulary.

    The pattern is validated (schema, dependency wiring, DAG check),
    hashed to produce a content-addressed identity, and added to the
    local database. Returns the new pattern's sema_id on success.

    Exposed by default. Deployments that want a read-only server can set
    `SEMA_DISABLE_MINT=true` to hide this tool.

    Args:
        pattern_json: JSON string of the pattern to mint. Required fields:
            - handle: PascalCase name (e.g., "MyPattern")
            - mechanism: How the pattern works
            - gloss: One-line summary
            Recommended: invariants, preconditions, postconditions,
            failure_modes, dependencies, _meta.path (layer and category),
            _meta.ring, and _meta.tier

    Returns:
        JSON with the minted pattern's sema_id, or validation errors.
    """
    from ..core.hashing import strict_json_loads
    from ..core.mint import mint_pattern
    from ..core.registry import is_managed_db, is_read_only_db
    from ..taxonomy_graph.graph_store import GraphStore

    if is_read_only_db(DEFAULT_DB_PATH):
        label = "installed library" if is_managed_db(DEFAULT_DB_PATH) else "bundled vocabulary"
        return json.dumps(
            {
                "success": False,
                "errors": [
                    f"Cannot mint into the {label} — it is a read-only snapshot. "
                    "Run `sema build my.db --preset full` then `sema use my.db` to create your own vocabulary first."
                ],
            }
        )

    try:
        pattern = strict_json_loads(pattern_json, label="Pattern JSON")
    except ValueError as e:
        return json.dumps({"success": False, "errors": [f"Invalid JSON: {e}"]})
    if not isinstance(pattern, dict):
        return json.dumps({"success": False, "errors": ["Pattern JSON must be an object"]})

    handle = pattern.get("handle")
    if not handle:
        return json.dumps({"success": False, "errors": ["Missing required field: 'handle'"]})
    if not pattern.get("mechanism"):
        return json.dumps({"success": False, "errors": ["Missing required field: 'mechanism'"]})

    try:
        store = GraphStore(DEFAULT_DB_PATH)
        result = mint_pattern(pattern, store)
        REGISTRY_MGR.refresh()

        if not result.success:
            return json.dumps(
                {"success": False, "errors": result.errors},
                indent=2,
            )

        return json.dumps(
            {
                "success": True,
                "handle": result.handle,
                "sema_ref": result.sema_ref,
                "sema_id": result.sema_id,
                "message": f"Pattern '{result.handle}' minted successfully.",
            },
            indent=2,
        )
    except Exception as e:
        return json.dumps({"success": False, "errors": [str(e)]}, indent=2)


@mcp.tool()
def sema_propose_context(handles: list[str]) -> str:
    """Propose a shared definition set for multi-agent coordination.

    Computes a truncated catalog Merkle root over the requested
    handle-to-definition bindings. The receiving agent calls
    sema_verify_context with the same handles and compares roots.

    Properties of the digest:
      - Order-independent: handle bindings are sorted before the versioned
        RFC 9162 tree construction.
      - Binding-sensitive: swapping two handles' definitions changes the root.
      - 32 bits wide (8 hex chars). Birthday collisions become likely after
        roughly 65k independently sampled contexts. This is sufficient to
        catch ACCIDENTAL vocabulary drift between cooperating agents, but
        NOT a security primitive: an active adversary can brute-force a
        matching 4-byte prefix.
      - What it verifies: that both agents have byte-identical definitions
        for every pattern in the set.
      - What it does NOT verify: that both agents will behave compatibly
        when executing those patterns.

    Workflow:
        1. Agent A: sema_propose_context(["StateLock", "Check", "Task"])
           -> returns context_hash "7f3a..." + root_scheme
        2. Agent A sends both values to Agent B
        3. Agent B: sema_verify_context(
             ["StateLock", "Check", "Task"], "7f3a...", "<scheme>"
           )
           -> PROCEED or HALT

    Args:
        handles: List of pattern handles to include in the context.

    Returns:
        JSON with the context_hash, root scheme, and pattern refs.
    """
    from ..core.actions import _compute_context_hash
    from ..core.hashing import CATALOG_ROOT_SCHEME

    REGISTRY_MGR.refresh()

    patterns = []
    resolved_handles = []
    refs = []
    missing = []

    for handle in handles:
        clean = handle.split("#")[0]
        pattern = REGISTRY_MGR.get_pattern(clean)
        if pattern:
            patterns.append(pattern)
            resolved_handles.append(clean)
            refs.append(pattern.get("sema_ref", clean))
        else:
            missing.append(handle)

    if missing:
        return json.dumps(
            {
                "verdict": "HALT",
                "reason": "Patterns not found",
                "missing": missing,
            },
            indent=2,
        )

    try:
        context_hash = _compute_context_hash(patterns, resolved_handles)
    except ValueError as exc:
        return json.dumps(
            {
                "verdict": "HALT",
                "reason": "Invalid context identity",
                "error": str(exc),
            },
            indent=2,
        )

    return json.dumps(
        {
            "context_hash": context_hash,
            "digest_kind": "truncated catalog Merkle root, 32 bits",
            "root_scheme": CATALOG_ROOT_SCHEME,
            "patterns": refs,
            "count": len(patterns),
            "action": (
                "Send context_hash and root_scheme to the other agent. "
                "They verify both with sema_verify_context."
            ),
        },
        indent=2,
    )


@mcp.tool()
def sema_verify_context(
    handles: list[str],
    remote_hash: str,
    remote_scheme: str | None = None,
) -> str:
    """Verify a semantic context proposed by another agent.

    Computes the local truncated catalog root for the given handle bindings
    and compares it against the remote agent's root under the declared scheme.
    PROCEED if both match, HALT if not. The short root is a drift-detection
    primitive between cooperating agents, not a security primitive against an
    adversary (see sema_propose_context for details).

    Args:
        handles: List of pattern handles in the proposed context.
        remote_hash: The context_hash received from the proposing agent.
        remote_scheme: The root_scheme received from the proposing agent.
             Omission or a different scheme fails closed.

    Returns:
        JSON with verdict: PROCEED (contexts match) or HALT (drift detected).
    """
    from ..core.actions import _compute_context_hash
    from ..core.hashing import CATALOG_ROOT_SCHEME

    if remote_scheme is None:
        return json.dumps(
            {
                "verdict": "HALT",
                "reason": "ROOT SCHEME REQUIRED",
                "root_scheme": CATALOG_ROOT_SCHEME,
                "action": (
                    "Supply the root_scheme that accompanied the remote context root; "
                    "a digest alone does not identify the aggregate construction."
                ),
            },
            indent=2,
        )

    if remote_scheme != CATALOG_ROOT_SCHEME:
        return json.dumps(
            {
                "verdict": "HALT",
                "reason": "ROOT SCHEME MISMATCH",
                "root_scheme": CATALOG_ROOT_SCHEME,
                "remote_scheme": remote_scheme,
                "action": "Upgrade both Sema installations before comparing context roots.",
            },
            indent=2,
        )

    REGISTRY_MGR.refresh()

    patterns = []
    resolved_handles = []
    missing = []

    for handle in handles:
        clean = handle.split("#")[0]
        pattern = REGISTRY_MGR.get_pattern(clean)
        if pattern:
            patterns.append(pattern)
            resolved_handles.append(clean)
        else:
            missing.append(handle)

    if missing:
        return json.dumps(
            {
                "verdict": "HALT",
                "reason": "Patterns not found locally",
                "missing": missing,
            },
            indent=2,
        )

    try:
        local_hash = _compute_context_hash(patterns, resolved_handles)
    except ValueError as exc:
        return json.dumps(
            {
                "verdict": "HALT",
                "reason": "Invalid local context identity",
                "error": str(exc),
                "root_scheme": CATALOG_ROOT_SCHEME,
            },
            indent=2,
        )

    if local_hash == remote_hash:
        return json.dumps(
            {
                "verdict": "PROCEED",
                "context_hash": local_hash,
                "root_scheme": CATALOG_ROOT_SCHEME,
                "patterns": [p.get("sema_ref", h) for p, h in zip(patterns, handles, strict=True)],
                "count": len(patterns),
                "message": "Context verified. All patterns match. Safe to coordinate.",
            },
            indent=2,
        )
    else:
        return json.dumps(
            {
                "verdict": "HALT",
                "reason": "Context digest mismatch",
                "local_hash": local_hash,
                "remote_hash": remote_hash,
                "root_scheme": CATALOG_ROOT_SCHEME,
                "patterns": handles,
                "action": (
                    "Vocabularies differ on at least one pattern in this set. "
                    "Inspect which handles resolved to which hashes (sema_handshake) "
                    "to find the disagreement. This is a drift-detection signal between "
                    "cooperating agents, not an authenticated security check."
                ),
            },
            indent=2,
        )


def _sema_pull(
    source: str | None = None,
    dry_run: bool = False,
    exclude: list[str] | None = None,
    preserve_superseded: bool = False,
) -> str:
    """Refresh the local vocabulary from upstream.

    Walks the upstream DAG in topological order and updates the active
    database in place. User-only patterns are preserved; hashes cascade
    automatically when their upstream deps change. Superseded handles are
    redirected to their replacements by default (opt out with
    `preserve_superseded=True`).

    Returns structured JSON with `success`, `added`, `updated`, `skipped`,
    `cascaded_user`, `superseded_removed`, `superseded_kept_orphan`,
    `upstream_removed`, `vocabulary_root_before`, `vocabulary_root_after`,
    `vocabulary_root_scheme`, `canonicalization_before` and
    `canonicalization_after` so callers can react programmatically instead of
    parsing the human log. On success, including previews, the
    `annotation_differences` lists identify cards whose local `caution`
    or `related` fields differ from upstream after the merge. Review them
    even when the roots match. The lists contain handles only.

    Exposed by default. Deployments that want a pinned vocabulary can set
    `SEMA_DISABLE_PULL=true` to hide this tool.

    Args:
        source: Optional path to an alternate upstream DB. Defaults to the
            bundled vocabulary shipped with the installed package.
        dry_run: If True, previews changes (including supersession
            redirects) without writing to the active DB.
        exclude: Handles to skip for this invocation. Unioned with the
            persistent `~/.config/sema/excluded` list.
        preserve_superseded: If True, retain locally superseded patterns
            alongside their upstream replacements instead of removing them.

    Returns:
        JSON string of the result dict.
    """
    from ..cli.main import update_db

    try:
        result = update_db(
            source=source,
            dry_run=dry_run,
            verify=False,
            exclude=list(exclude) if exclude else None,
            preserve_superseded=preserve_superseded,
        )
    except Exception as e:
        return json.dumps({"success": False, "error": str(e)}, indent=2)

    return json.dumps(result, indent=2, default=list)


# Mint and pull are exposed by default. Deployments wanting a read-only
# or pinned-vocabulary server set SEMA_DISABLE_MINT=true / SEMA_DISABLE_PULL=true.
if os.environ.get("SEMA_DISABLE_MINT", "").lower() != "true":
    sema_mint = mcp.tool(name="sema_mint")(_sema_mint)

if os.environ.get("SEMA_DISABLE_PULL", "").lower() != "true":
    sema_pull = mcp.tool(name="sema_pull")(_sema_pull)


def main():
    """Run the Sema MCP server."""
    global DEFAULT_VOCAB_DIR, DEFAULT_DB_PATH, REGISTRY_MGR

    # Check for custom paths via args
    paths_changed = False
    for i, arg in enumerate(sys.argv):
        if arg == "--vocab-dir" and i + 1 < len(sys.argv):
            DEFAULT_VOCAB_DIR = sys.argv[i + 1]
            paths_changed = True
        elif arg == "--db-path" and i + 1 < len(sys.argv):
            DEFAULT_DB_PATH = sys.argv[i + 1]
            paths_changed = True

    # REGISTRY_MGR was constructed at import time against the default paths.
    # Without a rebuild, every read tool (handshake, search, resolve...)
    # would keep answering from the default vocabulary while the banner
    # below reports the custom one — a silent split-brain.
    if paths_changed:
        REGISTRY_MGR = RegistryManager(DEFAULT_VOCAB_DIR, db_path=DEFAULT_DB_PATH)

    # Startup banner — to stderr so it doesn't pollute the MCP stdio protocol.
    try:
        from ..core.hashing import format_load_line, vocabulary_info

        info = vocabulary_info(DEFAULT_DB_PATH)
        print(format_load_line(info), file=sys.stderr, flush=True)
    except Exception as e:
        print(f"(startup banner skipped: {e})", file=sys.stderr, flush=True)

    # Run in stdio mode for MCP
    mcp.run()


if __name__ == "__main__":
    main()
