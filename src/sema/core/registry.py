import json
import os
import re
import sqlite3
import tempfile
from contextlib import suppress
from pathlib import Path
from threading import Lock

import numpy as np
from pydantic import BaseModel, Field

from .dependencies import restore_empty_dependencies
from .hashing import (
    DEFAULT_CANONICALIZATION,
    HASH_ALGO,
    database_canonicalization,
    generate_sema_hash,
    pattern_hash_from_sema_id,
)
from .schema import check_schema_text

# Try to import client for auto-discovery
try:
    from sema.client import get_default_client
except ImportError:
    get_default_client = None


# Dev paths (prefer local development over installed)
_DEV_DB = Path(__file__).parent.parent.parent.parent / "data" / "taxonomy.db"
_DEV_VOCAB = Path(__file__).parent.parent.parent.parent / "data" / "vocabulary"

# Installed package paths (data bundled inside the wheel)
_PKG_DB = Path(__file__).parent.parent / "data" / "taxonomy.db"
_PKG_VOCAB = Path(__file__).parent.parent / "data" / "vocabulary"


def _get_config_dir() -> Path:
    """Return the per-user configuration directory.

    Follow the XDG base-directory convention when the user supplies an
    override. This keeps CLI and MCP sessions isolated in containers, tests,
    and project-specific wrappers without changing the normal platform path.
    """
    xdg_config_home = os.environ.get("XDG_CONFIG_HOME")
    base = Path(xdg_config_home).expanduser() if xdg_config_home else Path.home() / ".config"
    return base / "sema"


def _get_active_db_config() -> str | None:
    """Read the active DB path from the per-user Sema configuration."""
    config_file = _get_config_dir() / "active_db"
    if config_file.exists():
        path = config_file.read_text().strip()
        if path and Path(path).exists():
            return path
    return None


def get_configured_active_db() -> str | None:
    """Return the configured active DB, without applying environment overrides."""
    return _get_active_db_config()


def set_active_db(path: str | None):
    """Atomically write the active DB path to the Sema configuration."""
    config_dir = _get_config_dir()
    config_dir.mkdir(parents=True, exist_ok=True)
    config_file = config_dir / "active_db"
    if path is None:
        config_file.unlink(missing_ok=True)
    else:
        temp_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=config_dir,
                prefix=".active_db.",
                suffix=".tmp",
                delete=False,
            ) as temp_file:
                temp_path = Path(temp_file.name)
                temp_file.write(str(Path(path).expanduser().resolve()))
                temp_file.flush()
                os.fsync(temp_file.fileno())
            os.replace(temp_path, config_file)
        except Exception:
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)
            raise


def _get_db_registry_path() -> Path:
    return _get_config_dir() / "databases.json"


def _load_db_registry() -> dict[str, object]:
    """Load the database registry, tolerating missing or legacy-invalid files."""
    registry_file = _get_db_registry_path()
    if not registry_file.exists():
        return {}
    try:
        dbs = json.loads(registry_file.read_text())
    except (json.JSONDecodeError, ValueError):
        return {}
    return dbs if isinstance(dbs, dict) else {}


def _write_db_registry(dbs: dict[str, object]) -> None:
    """Atomically replace the database registry."""
    registry_file = _get_db_registry_path()
    registry_file.parent.mkdir(parents=True, exist_ok=True)
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=registry_file.parent,
            prefix=f".{registry_file.name}.",
            suffix=".tmp",
            delete=False,
        ) as temp_file:
            temp_path = Path(temp_file.name)
            json.dump(dbs, temp_file, indent=2)
            temp_file.write("\n")
            temp_file.flush()
            os.fsync(temp_file.fileno())
        os.replace(temp_path, registry_file)
    except Exception:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)
        raise


def _default_name(path: str) -> str:
    """Name a database after its file. A copy that a pull left keeps its whole name."""
    file = Path(path)
    copies = (".pull_bak", ".pull_previous", ".undone", ".damaged")
    return file.name if file.suffix in copies else file.stem


def _record_for_path(path: str, info: object) -> dict | None:
    """Return a normalized copy of a path-keyed registry record."""
    if not isinstance(info, dict):
        return None
    resolved = str(Path(path).expanduser().resolve())
    record = dict(info)
    record["path"] = resolved
    if record.get("name") in (None, Path(resolved).stem):
        record["name"] = _default_name(resolved)
    return record


def _is_managed_record(record: object) -> bool:
    return isinstance(record, dict) and record.get("kind") == "installed-library"


def register_db(path: str, name: str | None = None):
    """Register a DB while preserving any metadata already stored for it."""
    dbs = _load_db_registry()
    resolved = str(Path(path).expanduser().resolve())
    existing = dbs.get(resolved)
    record = dict(existing) if isinstance(existing, dict) else {}
    if name:
        record["name"] = name
    elif not record.get("name"):
        record["name"] = _default_name(resolved)
    record["path"] = resolved
    dbs[resolved] = record
    _write_db_registry(dbs)


def get_registered_db(name: str) -> dict | None:
    """Return the first registered DB whose name matches case-insensitively."""
    if not isinstance(name, str) or not name.strip():
        return None

    query = name.strip().casefold()
    matches: list[dict] = []
    for path, info in _load_db_registry().items():
        record = _record_for_path(path, info)
        if record is not None and str(record.get("name", "")).casefold() == query:
            matches.append(record)

    if not matches:
        return None
    for record in matches:
        if record.get("name") == name:
            return record
    return matches[0]


def get_registered_db_by_path(path: str | os.PathLike) -> dict | None:
    """Return a registered DB record by its resolved filesystem path."""
    resolved = str(Path(path).expanduser().resolve())
    return _record_for_path(resolved, _load_db_registry().get(resolved))


def validate_registry_db(path: str | os.PathLike) -> None:
    """Reject non-files and malformed SQLite files before activating them."""
    resolved = Path(path).expanduser().resolve()
    if not resolved.is_file():
        raise ValueError(f"Database is not a regular file: {resolved}")
    uri = f"{resolved.as_uri()}?mode=ro"
    try:
        connection = sqlite3.connect(uri, uri=True)
        try:
            quick_check = connection.execute("PRAGMA quick_check").fetchone()
            if not quick_check or quick_check[0] != "ok":
                raise ValueError(f"Database integrity check failed: {quick_check}")
            tables = {
                row[0]
                for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
            }
            if not {"nodes", "edges"} <= tables:
                raise ValueError("Database does not contain the Sema nodes and edges tables")
        finally:
            connection.close()
    except sqlite3.Error as exc:
        raise ValueError(f"Not a valid Sema SQLite database: {exc}") from exc


def register_library(record: dict) -> dict:
    """Validate and atomically register an installed, read-only library."""
    if not isinstance(record, dict):
        raise TypeError("library record must be a dictionary")

    normalized = dict(record)
    for field in ("name", "version", "catalog_root"):
        value = normalized.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"library record requires a non-empty {field}")

    path = normalized.get("path")
    if not isinstance(path, str | os.PathLike) or not str(path).strip():
        raise ValueError("library record requires a non-empty path")
    if normalized.get("kind", "installed-library") != "installed-library":
        raise ValueError("library record kind must be 'installed-library'")
    if "read_only" in normalized and normalized["read_only"] is not True:
        raise ValueError("installed-library records must be read-only")

    normalized["name"] = normalized["name"].strip()
    normalized["version"] = normalized["version"].strip()
    normalized["catalog_root"] = normalized["catalog_root"].strip()
    normalized["path"] = str(Path(path).expanduser().resolve())
    normalized["kind"] = "installed-library"
    normalized["read_only"] = True

    dbs = _load_db_registry()
    old_keys: list[str] = []
    for old_path, old_info in dbs.items():
        if not isinstance(old_info, dict):
            continue
        old_name = old_info.get("name")
        if not isinstance(old_name, str) or old_name.casefold() != normalized["name"].casefold():
            continue
        if not _is_managed_record(old_info):
            raise ValueError(
                f"a local database is already registered with the name {normalized['name']!r}"
            )
        if (
            old_info.get("version") == normalized["version"]
            and old_info.get("catalog_root") != normalized["catalog_root"]
        ):
            raise ValueError(
                "an installed library with this name and version has a different catalog_root"
            )
        old_keys.append(old_path)

    for old_path in old_keys:
        del dbs[old_path]
    dbs[normalized["path"]] = normalized
    _write_db_registry(dbs)
    return dict(normalized)


def get_library(name: str) -> dict | None:
    """Return an installed-library record by case-insensitive name."""
    if not isinstance(name, str) or not name.strip():
        return None
    query = name.strip().casefold()
    for path, info in _load_db_registry().items():
        if not _is_managed_record(info):
            continue
        record = _record_for_path(path, info)
        if record is not None and str(record.get("name", "")).casefold() == query:
            return record
    return None


def is_managed_db(path: str | None) -> bool:
    """Return whether path is registered as an installed library."""
    if not path:
        return False
    resolved = str(Path(path).expanduser().resolve())
    info = _load_db_registry().get(resolved)
    return _is_managed_record(info)


def list_dbs() -> list[dict]:
    """List all known databases with their status."""
    active = _get_active_db_config()
    bundled = get_bundled_db_path()

    env_db = os.environ.get("SEMA_DB_PATH")
    if env_db:
        env_db = str(Path(env_db).expanduser().resolve())

    results = []

    # Bundled DB always listed first
    if bundled:
        results.append(
            {
                "name": "default",
                "path": bundled,
                "active": env_db == bundled or (active is None and not env_db),
                "bundled": True,
                "kind": "bundled",
                "read_only": is_bundled_db(bundled),
                "exists": Path(bundled).exists(),
            }
        )

    for path, info in _load_db_registry().items():
        record = _record_for_path(path, info)
        if record is None:
            continue
        record.update(
            {
                "active": (env_db == record["path"] if env_db else active == record["path"]),
                "bundled": False,
                "exists": Path(record["path"]).exists(),
            }
        )
        if _is_managed_record(record):
            record["read_only"] = True
        else:
            record.setdefault("read_only", False)
        results.append(record)

    known_paths = {record["path"] for record in results}
    if env_db and env_db not in known_paths:
        results.append(
            {
                "name": Path(env_db).stem or "environment",
                "path": env_db,
                "active": True,
                "bundled": False,
                "kind": "environment",
                "read_only": is_read_only_db(env_db),
                "exists": Path(env_db).exists(),
            }
        )

    return results


def get_bundled_db_path() -> str | None:
    """Find the bundled catalog DB, ignoring user config and SEMA_DB_PATH."""
    if _DEV_DB.exists():
        return str(_DEV_DB)
    if _PKG_DB.exists():
        return str(_PKG_DB)
    return None


def is_bundled_db(path: str | None) -> bool:
    """Check if a DB path points to the installed package's read-only catalog.

    The dev DB (repo data/) is NOT considered bundled — maintainers
    need to mint into it. Only the pip-installed copy is read-only.
    """
    if not path:
        return False
    resolved = Path(path).resolve()
    if _PKG_DB.exists() and resolved.exists():
        try:
            return resolved.samefile(_PKG_DB)
        except OSError:
            pass
    return str(resolved) == str(_PKG_DB.resolve())


def is_read_only_db(path: str | None) -> bool:
    """Return whether path is bundled or registered as read-only."""
    if not path:
        return False
    if is_bundled_db(path):
        return True
    resolved = str(Path(path).expanduser().resolve())
    info = _load_db_registry().get(resolved)
    if _is_managed_record(info):
        return True
    return isinstance(info, dict) and info.get("read_only") is True


def get_default_db_path() -> str | None:
    """Get default DB path.

    Priority:
      1. SEMA_DB_PATH env var (explicit override)
      2. Active DB from the per-user Sema configuration (set via `sema use`)
      3. Dev DB (repo data/ — for local development)
      4. Bundled package DB (read-only catalog)
      5. Client fallback (download)
    """
    if os.environ.get("SEMA_DB_PATH"):
        return str(Path(os.environ["SEMA_DB_PATH"]).expanduser().resolve())
    active = _get_active_db_config()
    if active:
        return active
    if _DEV_DB.exists():
        return str(_DEV_DB)
    if _PKG_DB.exists():
        return str(_PKG_DB)
    if get_default_client:
        try:
            client = get_default_client()
            return str(client.get_db_path())
        except Exception:
            pass
    return None


def get_default_vocab_dir() -> str | None:
    """Get default vocab dir. Priority: env var > dev vocab > client vocab."""
    if os.environ.get("SEMA_VOCAB_DIR"):
        return os.environ["SEMA_VOCAB_DIR"]
    if _DEV_VOCAB.exists():
        return str(_DEV_VOCAB)
    # Check if data is bundled inside the installed package
    if _PKG_VOCAB.exists():
        return str(_PKG_VOCAB)
    if get_default_client:
        try:
            client = get_default_client()
            return str(client.data_dir / "vocabulary")
        except Exception:
            pass
    return None


class SearchResult(BaseModel):
    """Structured result from a registry search."""

    handle: str
    gloss: str
    mechanism: str
    category: str
    layer: str
    sema_ref: str
    score: float = Field(default=0.0)


# Per-word keyword matching. The whole-query pass only finds a pattern whose
# text contains the query verbatim, so a question such as "make a failing test
# case smaller" found nothing without embeddings. Each meaningful query word is
# also matched against the same fields, with light suffix stripping applied to
# query and text alike, and rare words count for more than common ones.
_SEARCH_FIELD_WEIGHTS = {
    "handle": 1.00,
    "signature": 0.75,
    "gloss": 0.70,
    "mechanism": 0.55,
    "situations": 0.70,
}
_SEARCH_STOPWORDS = frozenset(
    "a an and are as at be been but by can could did do does for from had has have how "
    "i if in into is it its itself may might my no not of on or our should so still than "
    "that the their them then there these they this those to was we were what when where "
    "which who why will with would you your".split()
)
# One word of a compound name is weaker evidence than the whole name, which
# the whole-query pass scores 1.0, so "Break" still finds Break before
# CircuitBreaker.
_WORD_FIELD_WEIGHTS = {**_SEARCH_FIELD_WEIGHTS, "handle": 0.9}
_MAX_QUERY_WORDS = 16
_MAX_WORD_MATCHES = 50
_SUFFIXES = (("ies", "y"), ("ied", "y"), ("ings", ""), ("ing", ""))
_SUFFIXES += (("ed", ""), ("s", ""))


def _stem(word: str) -> str:
    """Strip one common English suffix, keeping at least three letters."""
    if len(word) >= 5 and word.endswith(("ches", "shes", "sses", "xes")):
        return word[:-2]
    for suffix, replacement in _SUFFIXES:
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            base = word[: -len(suffix)]
            if not replacement and len(base) >= 5 and base.endswith("er"):
                return base[:-2]
            if (
                not replacement
                and suffix != "s"
                and len(base) > 3
                and base[-1] == base[-2]
                and base[-1] in "bdgmnprtv"
            ):
                return base[:-1]
            return base + replacement
    if len(word) >= 5 and word.endswith("er"):
        return word[:-2]
    return word


def _word_stems(text: str) -> tuple[str, ...]:
    """Sorted distinct stems of a text, for prefix lookup by bisection."""
    return tuple(sorted({_stem(w) for w in re.findall(r"[a-z0-9]+", text.lower())}))


def _query_terms(query: str) -> dict[str, str]:
    """Keep the original term for display, even when its stem matched."""
    terms: dict[str, str] = {}
    for token in re.findall(r"[a-z0-9]+", query.lower()):
        if len(token) >= 3 and token not in _SEARCH_STOPWORDS:
            terms.setdefault(_stem(token), token)
            if len(terms) == _MAX_QUERY_WORDS:
                break
    return terms


def _situations(data: dict) -> list[str]:
    """Bound optional search hints. They do not participate in identity."""
    meta = data.get("_meta")
    items = meta.get("situations") if isinstance(meta, dict) else None
    if not isinstance(items, list):
        return []
    return [s for s in items[:3] if isinstance(s, str) and 0 < len(s.encode("utf-8")) <= 240]


def _see_also(handle: str, registry: dict) -> list[dict[str, str]]:
    """Suggest another question only while the target still advertises it."""
    meta = registry[handle].get("_meta")
    items = meta.get("see_also") if isinstance(meta, dict) else None
    if not isinstance(items, list):
        return []
    links = []
    for pair in items[:3]:
        if not isinstance(pair, dict):
            continue
        target, question = pair.get("handle"), pair.get("question")
        if not isinstance(target, str) or target == handle or target not in registry:
            continue
        if question in _situations(registry[target]):
            link = {"handle": target, "question": question}
            if link not in links:
                links.append(link)
    return links


def _hint_score(hint: str, query: str, words: list[str]) -> float:
    stems = _word_stems(hint)
    phrase = len(words) > 1 and query in hint.lower()
    return float(phrase) + sum(0.7 * _word_match(stems, w) for w in words)


def _word_match(stems: tuple[str, ...], word: str) -> float:
    """1.0 for the same stem, 0.6 when a text stem extends a stem of four or more letters."""
    from bisect import bisect_left

    i = bisect_left(stems, word)
    if i < len(stems) and stems[i] == word:
        return 1.0
    if len(word) >= 4 and i < len(stems) and stems[i].startswith(word):
        return 0.6
    return 0.0


def _card_id(run: str, query: str, registry: dict) -> bool:
    """Tell a card ID in a search from C#, issue#42 or the fragment of a web address.

    A card ID says ``sema:`` or ``mh:``, or puts four or more characters after a card's name.
    """
    name, _, digest = run.partition("#")
    digest = digest.partition("#")[0]
    if name.startswith("sema:") or digest.lower().startswith("mh:"):
        return "#" in run
    # A complete ID can also name a card that this library doesn't have.
    complete = run == query and re.fullmatch(r"[A-Z][A-Za-z0-9]{1,49}#[a-fA-F0-9]{4,64}", run)
    return len(digest) >= 4 and (bool(complete) or name in registry)


def definition_links(card: dict, handle: str, *, stored: bool = False) -> list[str]:
    """Keep distinct pins, even when two aliases name the same handle.

    A new card leaves out what holds no link. A card ``stored`` by an earlier release
    can say null there, and its ID covers that.
    """
    groups = card.get("dependencies", {})
    if stored and isinstance(groups, dict | None):
        groups = {name: group for name, group in (groups or {}).items() if group is not None}
    if not isinstance(groups, dict) or any(
        not isinstance(group, dict) for group in groups.values()
    ):
        raise ValueError(
            f"Invalid dependencies of '{handle}'. Leave out the field or a category "
            "when it holds no link."
        )
    links = [ref for group in groups.values() for ref in group.values()]
    if "extends" in card:
        links.append(card["extends"])
    if not all(isinstance(ref, str) for ref in links):
        raise ValueError(f"Invalid dependency of '{handle}'.")
    return links


def older_version(
    handle: str, digest: str | None, registry: dict, version: int | None
) -> tuple[list[str], str] | None:
    """Name the current version of an ID this library has replaced and say what to do.

    ``_meta.supersedes`` lies outside every ID. It can explain a refusal, never lift one.
    """
    marker = f"mh:{HASH_ALGO}:".lower()
    digest = (digest or "").strip().lower().removeprefix(marker)
    local = str((registry.get(handle) or {}).get("sema_id", "")).rpartition(":")[2]
    if not re.fullmatch("[0-9a-f]{4}|[0-9a-f]{64}", digest) or digest in (local, local[:4]):
        return None
    current = []
    for name, card in registry.items():
        for earlier in (card.get("_meta") or {}).get("supersedes") or []:
            known, _, full = str(earlier).removeprefix("sema:").partition("#")
            full = full.lower().removeprefix(marker)
            if known == handle and digest in (full, full[:4]):
                current.append(verified_card_id(card, name, version))
                break
    if not current:
        return None
    current.sort()
    return current, (
        f"{handle}#{digest[:4]} {'matches' if len(digest) == 4 else 'is'} an older version of "
        f"this word. The version here is {' or '.join(current)} and its meaning may differ. "
        "Ask the sender for the exact card they used, or agree with them on the current "
        "version before continuing."
    )


def refusal(
    handle: str, digest: str | None, otherwise: str, registry: dict, version: int | None
) -> str:
    """Say that an ID was replaced, or else give the general refusal."""
    older = older_version(handle, digest, registry, version)
    return older[1] if older else otherwise


def verified_card_id(
    card: dict, handle: str, version: int | None, ref: str = "", registry: dict | None = None
) -> str:
    """Recompute the original definition before using a root or a dependency."""
    try:
        check_schema_text(card.get("data_schema"))
    except ValueError as exc:
        raise ValueError(f"Cannot use the definition of '{handle}'. {exc}") from exc
    if version is None:
        version = DEFAULT_CANONICALIZATION
    try:
        expected = pattern_hash_from_sema_id(card.get("sema_id"), expected_handle=handle)
        actual = generate_sema_hash(card, canonicalization=version)
    except (ValueError, TypeError, AttributeError) as exc:
        raise ValueError(f"Cannot verify the definition of '{handle}'.") from exc
    if card.get("handle") != handle or actual["hash"] != expected:
        raise ValueError(f"Definition of '{handle}' does not match its ID.")
    for label, key in (("sema_stub", "stub"), ("sema_ref", "reference")):
        if label in card and card[label] != actual[key]:
            raise ValueError(f"Short reference for '{handle}' does not match its full ID.")
    if "#" in ref:
        # Lookup accepts the same short forms as a cooperative handshake.
        # Dependencies separately require canonical, full IDs before this check.
        marker = f"mh:{HASH_ALGO}:".lower()
        suffix = ref.partition("#")[2].strip().lower().removeprefix(marker)
        if suffix not in (actual["hash"], actual["stub"]):
            mismatch = (
                f"Reference does not match local card '{handle}'. "
                "Ask the sender for the exact card and its full ID. "
                "Check the definition before resuming the affected step."
            )
            raise ValueError(refusal(handle, suffix, mismatch, registry or {handle: card}, version))
    return actual["full_id"]


class RegistryManager:
    def __init__(self, vocab_dir=None, db_path=None):
        self.vocab_dir = vocab_dir or get_default_vocab_dir()
        self.db_path = db_path or get_default_db_path()
        self._semantic_lock = Lock()
        self._embedding_service = None
        self._semantic_candidates = None
        self._word_index = None

        self.source = "unknown"
        self.registry = self._load_registry()

    def _load_registry(self):
        registry = {}

        # Priority 1: Load from DB (Fast)
        if self.db_path and os.path.exists(self.db_path):
            try:
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()

                # Load patterns
                cursor.execute("SELECT id, text, metadata FROM nodes WHERE node_type='PATTERN'")
                node_id_to_handle = {}
                for node_id, handle, meta_json in cursor.fetchall():
                    try:
                        meta = json.loads(meta_json)
                        # Extract the full pattern data
                        # Structure is {"pattern": {...}} in DB
                        data = meta.get("pattern", {}) if "pattern" in meta else meta

                        if data and handle:
                            registry[handle] = data
                            node_id_to_handle[node_id] = handle
                    except Exception:
                        continue

                # Load dependencies from graph edges (database is source of truth)
                edge_type_map = {
                    "REFERENCES": "references",
                    "COMPOSES_WITH": "composes_with",
                    "ACCEPTS": "accepts",
                    "YIELDS": "yields",
                }

                # The alias column preserves the key the author minted with
                # (e.g. {"references": {"my_gate": ...}}). Dropping it and
                # substituting snake_case(handle) would rename dependency
                # keys, so {{my_gate}} templates could never resolve and the
                # registry view would disagree with the graph-store view
                # (get_dependencies_from_edges reads the same column).
                try:
                    cursor.execute(
                        "SELECT source_id, target_id, edge_type, alias FROM edges "
                        "WHERE edge_type IN ('REFERENCES', 'COMPOSES_WITH', 'ACCEPTS', 'YIELDS')"
                    )
                    edge_rows = cursor.fetchall()
                except sqlite3.OperationalError:
                    # Legacy DB without the alias column (pre-migration,
                    # never opened via GraphStore). Fall back gracefully.
                    cursor.execute(
                        "SELECT source_id, target_id, edge_type, NULL FROM edges "
                        "WHERE edge_type IN ('REFERENCES', 'COMPOSES_WITH', 'ACCEPTS', 'YIELDS')"
                    )
                    edge_rows = cursor.fetchall()

                for source_id, target_id, edge_type, alias in edge_rows:
                    source_handle = node_id_to_handle.get(source_id)
                    target_handle = node_id_to_handle.get(target_id)

                    if source_handle and target_handle and source_handle in registry:
                        dep_category = edge_type_map.get(edge_type)
                        if dep_category:
                            if "dependencies" not in registry[source_handle]:
                                registry[source_handle]["dependencies"] = {}
                            if dep_category not in registry[source_handle]["dependencies"]:
                                registry[source_handle]["dependencies"][dep_category] = {}

                            # Get target's sema_id for full reference
                            target_sema_id = registry.get(target_handle, {}).get(
                                "sema_id", target_handle
                            )

                            key = alias
                            if not key:
                                # Legacy edges that pre-date alias storage:
                                # fall back to snake_case of the handle.
                                s1 = re.sub("(.)([A-Z][a-z]+)", r"\1_\2", target_handle)
                                key = re.sub("([a-z0-9])([A-Z])", r"\1_\2", s1).lower()

                            registry[source_handle]["dependencies"][dep_category][key] = (
                                target_sema_id
                            )

                conn.close()
                # The shipped cards are complete. A version that this release can't
                # read is reported by whoever checks an ID.
                if str(self.db_path) != get_bundled_db_path():
                    with suppress(ValueError):
                        version = database_canonicalization(self.db_path)
                        restore_empty_dependencies(registry.values(), version)
                if registry:
                    self.source = "database"
                    return registry
            except Exception:
                # Fallback to file system if DB read fails
                pass

        return registry

    def refresh(self):
        refreshed_registry = self._load_registry()
        with self._semantic_lock:
            self.registry = refreshed_registry
            self._semantic_candidates = None
            self._word_index = None

    def count(self) -> int:
        return len(self.registry)

    def _get_ref(self, data, default=None):
        """Helper to get the canonical reference (Handle#stub) from pattern data."""
        if not data:
            return default

        # 1. Prefer explicit sema_ref
        if "sema_ref" in data:
            return data["sema_ref"]

        # 2. Construct from Handle + Stub
        handle = data.get("handle")
        stub = data.get("stub") or data.get("sema_stub")
        if handle and stub:
            return f"{handle}#{stub}"

        # 3. Fallback to Handle or default
        return handle if handle else default

    def resolve_templates(self, text, context=None):
        """Replace {{Handle}} with Pattern#Hash (sema_ref), checking local context first."""
        if not isinstance(text, str):
            return text

        # Lazy build lower map if missing or the handle set changed.
        # Key is lowercase with underscores removed for flexible matching.
        # (A pure len() check misses same-size swaps — e.g. a supersession
        # pull replacing one handle with another — leaving a stale map that
        # points at handles no longer in the registry.)
        registry_keys = set(self.registry.keys())
        if (
            not hasattr(self, "_lower_map")
            or getattr(self, "_lower_map_keys", None) != registry_keys
        ):
            self._lower_map = {k.lower().replace("_", ""): k for k in registry_keys}
            self._lower_map_keys = registry_keys

        def replacer(match):
            content = match.group(1)
            # Handle is the part before any # if present in the template link
            handle = content.split("#")[0]

            # 1. Check Local Context (e.g. dependencies like 'source_content' -> 'Datum')
            if context:
                # Try exact match in context
                if handle in context:
                    return context[handle]

                # Normalize for context check
                normalized_ctx = handle.lower().replace("_", "")
                # We need to scan context keys if we want normalized matching there too.
                # But typically dependency keys are exact.
                # Let's assume exact or simple lower for now.
                # If strict normalization is needed for context keys:
                for ctx_key, ctx_val in context.items():
                    if ctx_key.lower().replace("_", "") == normalized_ctx:
                        return ctx_val

            # 2. Check Global Registry
            # Try exact match
            if handle in self.registry:
                return self._get_ref(self.registry[handle], default=content)

            # Normalize: lowercase and remove underscores for flexible matching
            # e.g., "confidence_calibrate" -> "confidencecalibrate" matches "ConfidenceCalibrate"
            normalized = handle.lower().replace("_", "")
            if normalized in self._lower_map:
                real_handle = self._lower_map[normalized]
                return self._get_ref(self.registry[real_handle], default=content)

            return match.group(0)  # Keep original if not found

        # Matches {{Handle}} or {{Handle#Hash}}
        return re.sub(r"\{\{\s*([A-Za-z0-9_#]+)\s*\}\}", replacer, text)

    def _display_link(self, ref):
        """Shorten a matching pin, never redirect it to another local edition."""
        if not isinstance(ref, str):
            return ref
        handle, marker, digest = ref.removeprefix("sema:").partition("#")
        if marker:
            target = self.registry.get(handle)
            if target and target.get("sema_id") == ref:
                return f"{handle}#{digest.rsplit(':', 1)[-1][:4]}"
            return ref
        if handle not in self.registry:
            handle = getattr(self, "_lower_map", {}).get(handle.lower(), handle)
        return self._get_ref(self.registry.get(handle), default=ref)

    def get_pattern(self, handle):
        data = self.registry.get(handle)
        if not data:
            return None
        return self.render_pattern(data)

    def render_pattern(self, data: dict) -> dict:
        """Expand references for display without reselecting a card by name."""
        # Build local context from dependencies for template resolution
        local_context = {}
        raw_deps = data.get("dependencies", {})
        if isinstance(raw_deps, dict):
            for _category, items in raw_deps.items():
                if isinstance(items, dict):
                    for key, ref in items.items():
                        local_context[key] = str(self._display_link(ref))

        # Return a copy with resolved templates
        resolved = data.copy()
        fields_to_resolve = [
            "gloss",
            "mechanism",
            "invariants",
            "usage_examples",
            "preconditions",
            "postconditions",
            "failure_modes",
        ]
        for field in fields_to_resolve:
            if field in resolved:
                val = resolved[field]
                if isinstance(val, str):
                    resolved[field] = self.resolve_templates(val, context=local_context)
                elif isinstance(val, list):
                    resolved[field] = [
                        self.resolve_templates(v, context=local_context) for v in val
                    ]

        # Ensure top-level handle is overlaid
        resolved["handle"] = resolved.get("sema_ref", resolved.get("handle"))

        # Resolve dependencies to Overlay format
        if "dependencies" in resolved and isinstance(resolved["dependencies"], dict):
            new_deps = {}
            for rel_type, targets in resolved["dependencies"].items():
                if isinstance(targets, dict):
                    new_deps[rel_type] = {
                        key: self._display_link(ref) for key, ref in targets.items()
                    }
            resolved["dependencies"] = new_deps

        # Resolve 'related' list in _meta
        if "_meta" in resolved and isinstance(resolved["_meta"], dict):
            related_source = resolved["_meta"].get("related")
            if isinstance(related_source, list):
                new_related = []
                for item in related_source:
                    if isinstance(item, str):
                        h = item.split("#")[0]
                        if h in self.registry:
                            new_related.append(self._get_ref(self.registry[h], default=item))
                        elif hasattr(self, "_lower_map") and h.lower() in self._lower_map:
                            real = self._lower_map[h.lower()]
                            new_related.append(self._get_ref(self.registry[real], default=item))
                        else:
                            new_related.append(item)
                    else:
                        new_related.append(item)
                # data.copy() above is shallow — writing into the original
                # _meta would mutate the shared registry entry in place.
                resolved["_meta"] = {**resolved["_meta"], "related": new_related}

        return resolved

    def _search_word_index(self) -> dict[str, dict[str, tuple[str, ...]]]:
        """Stems per field for every pattern, built once per loaded registry."""
        registry = self.registry
        if self._word_index is not None and self._word_index[0] is registry:
            return self._word_index[1]
        index = {}
        for handle, data in registry.items():
            index[handle] = {
                "handle": _word_stems(
                    " ".join(re.findall(r"[A-Z][a-z0-9]*|[a-z0-9]+", handle)) + " " + handle
                ),
                "signature": _word_stems(" ".join(data.get("signature") or [])),
                "gloss": _word_stems(data.get("gloss", "")),
                "mechanism": _word_stems(data.get("mechanism", "")),
                "situations": _word_stems(" ".join(_situations(data))),
            }
        self._word_index = (registry, index)
        return index

    def _word_scores(
        self, words: list[str], scope: set[str] | None
    ) -> dict[str, tuple[float, list[str]]]:
        """Score patterns by the share of query words they contain.

        Each word counts by its best field weight and by its rarity across the
        whole vocabulary (BM25 inverse document frequency), so a pattern that
        contains every rare word scores near 1 and one that shares a common
        word scores low.
        """
        import math

        index = self._search_word_index()
        total = len(index)
        matches: dict[str, list[tuple[float, set[str]]]] = {}
        weights = []
        for word in words:
            found = {}
            for handle, fields in index.items():
                best, where = 0.0, set()
                for field, stems in fields.items():
                    hit = _word_match(stems, word) * _WORD_FIELD_WEIGHTS[field]
                    if hit:
                        where.add(field)
                        best = max(best, hit)
                if best:
                    found[handle] = (best, where)
            df = len(found)
            weights.append(math.log((total - df + 0.5) / (df + 0.5) + 1))
            matches[word] = found
        weight_sum = sum(weights) or 1.0
        scores: dict[str, tuple[float, list[str]]] = {}
        for weight, word in zip(weights, words, strict=True):
            for handle, (best, where) in matches[word].items():
                if scope is not None and handle not in scope:
                    continue
                score, fields = scores.get(handle, (0.0, []))
                fields = [f for f in _SEARCH_FIELD_WEIGHTS if f in where or f in fields]
                scores[handle] = (score + weight * best / weight_sum, fields)
        return scores

    def scope_handles(
        self, layer: str | None = None, category: str | None = None
    ) -> set[str] | None:
        """Handles in a layer and/or category, matched case-insensitively.

        Returns None when neither is given. Raises ValueError naming the
        valid choices when nothing matches, so a misspelt category is not
        mistaken for an empty one.
        """
        if not layer and not category:
            return None
        want_layer = layer.strip().lower() if layer else None
        want_category = category.strip().lower() if category else None
        handles = set()
        layers: set[str] = set()
        categories: set[str] = set()
        for handle, data in self.registry.items():
            p_layer = data.get("sema_layer") or data.get("layer") or "Unknown"
            p_category = data.get("sema_category") or data.get("category") or "Unknown"
            layers.add(p_layer)
            if want_layer and p_layer.lower() != want_layer:
                continue
            categories.add(p_category)
            if want_category and p_category.lower() != want_category:
                continue
            handles.add(handle)
        if handles:
            return handles
        if want_layer and not categories:
            raise ValueError(f"Unknown layer '{layer}'. Layers: {', '.join(sorted(layers))}")
        where = f" in layer '{layer}'" if want_layer else ""
        raise ValueError(
            f"Unknown category '{category}'{where}. Categories: {', '.join(sorted(categories))}"
        )

    def _reference_results(self, ref: str, scope: set[str] | None) -> list[dict] | None:
        """Return a reference match or refusal. None means ordinary search text."""
        if "#" not in ref:
            return None
        name, _, suffix = ref.partition("#")
        bare_stub = not name and re.fullmatch(r"[a-fA-F0-9]{4}", suffix)
        if not bare_stub:
            runs = re.split(r"[^A-Za-z0-9_#:-]", ref)
            if not any(_card_id(run, ref, self.registry) for run in runs):
                return None
            if "#" in suffix or len(runs) > 1:
                raise ValueError("Search one card ID by itself. Keep the original ID intact.")
        handle = name.removeprefix("sema:")
        registry = self.registry
        version = (
            database_canonicalization(self.db_path)
            if self.db_path and os.path.isfile(self.db_path)
            else getattr(self, "canonicalization", None)
        )
        if bare_stub:
            names = sorted(
                h for h, row in registry.items() if row.get("sema_stub") == suffix.lower()
            )
        else:
            if handle not in registry:
                missing = "Exact card not found. Ask for the original JSON and full ID."
                raise ValueError(refusal(handle, suffix, missing, registry, version))
            names = [handle]
        results = []
        for name in names:
            source = registry[name]
            full_id = verified_card_id(source, name, version, ref, registry)
            if scope is not None and name not in scope:
                continue
            data = self.render_pattern(source)
            results.append(
                {
                    "handle": name,
                    "sema_ref": source.get("sema_ref", f"{name}#{full_id.rsplit(':', 1)[1][:4]}"),
                    "sema_id": full_id,
                    "reference_match": "full" if len(suffix.rsplit(":", 1)[-1]) == 64 else "short",
                    "gloss": data.get("gloss", ""),
                    "mechanism": data.get("mechanism", ""),
                    "layer": source.get("sema_layer", ""),
                    "category": source.get("sema_category", ""),
                    "score": 1.0,
                    "source": "reference",
                }
            )
        if names and not results:
            raise ValueError(
                "The reference matches a card outside these filters. Clear the filters."
            )
        return results

    def search(
        self,
        query: str,
        use_semantic: bool = True,
        *,
        layer: str | None = None,
        category: str | None = None,
    ) -> list[dict]:
        """Search the registry. Returns a list of dicts (compatible with SearchResult).

        ``layer`` and ``category`` restrict both the keyword and the semantic
        pass, so the closest matches inside a category are found rather than
        whatever of the overall top matches happens to fall in it.
        """
        import re

        scope = self.scope_handles(layer, category)
        references = self._reference_results(query.strip(), scope)
        if references is not None:
            return references

        # 1. Keyword Search with tiered scoring
        #
        # Every keyword hit used to get a flat 1.0 regardless of where it
        # matched, which meant a handle-match and a substring-buried-in-
        # a-400-word-mechanism came back indistinguishable. Now each field
        # has a weight, exact-word hits beat substring hits, and repeated
        # hits accumulate so "consensus consensus consensus" beats a single
        # off-hand mention.
        keyword_results = []
        query_lower = query.strip().lower()
        if not query_lower:
            return []
        terms = _query_terms(query)
        words = list(terms)

        # Build a word-boundary regex for exact token matching.
        # re.escape handles punctuation; \b gives us word boundaries.
        try:
            word_re = re.compile(rf"\b{re.escape(query_lower)}\b")
        except re.error:
            word_re = None

        # Field weights (max attainable per field if the match is clean).
        # Handle > signature > gloss > mechanism matches the cognitive
        # hierarchy of what a term "means" in a pattern.
        field_weights = _SEARCH_FIELD_WEIGHTS

        def _field_score(text: str, weight: float) -> float:
            """Score a field: word-boundary hit gets full weight, substring
            hit gets 60% of weight, and additional occurrences add a small
            log bonus (so frequency matters but doesn't dominate)."""
            if not text:
                return 0.0
            text_lower = text.lower()
            if query_lower not in text_lower:
                return 0.0
            # Exact word hit beats substring hit
            has_word = bool(word_re and word_re.search(text_lower))
            base = weight if has_word else weight * 0.6
            # Frequency bonus (capped)
            n = text_lower.count(query_lower)
            if n > 1:
                import math

                base = min(1.0, base + 0.05 * math.log2(n))
            return base

        keyword_scores: dict[str, tuple[float, list[str]]] = {}
        for handle, data in self.registry.items():
            if scope is not None and handle not in scope:
                continue
            gloss = data.get("gloss", "")
            mechanism = data.get("mechanism", "")
            signatures = " ".join(data.get("signature") or [])

            # Per-field sub-scores
            scores = {
                "handle": _field_score(handle, field_weights["handle"]),
                "signature": _field_score(signatures, field_weights["signature"]),
                "gloss": _field_score(gloss, field_weights["gloss"]),
                "mechanism": _field_score(mechanism, field_weights["mechanism"]),
                "situations": field_weights["situations"]
                if len(words) > 1 and any(query_lower in s.lower() for s in _situations(data))
                else 0.0,
            }
            total_score = max(scores.values())
            if total_score == 0.0:
                continue
            # Record which field the top score came from (debug aid)
            keyword_scores[handle] = (total_score, [f for f, s in scores.items() if s > 0])

        # Per-word pass: a pattern keeps the better of its whole-query and its
        # per-word score. Word matches reach far more patterns than the whole
        # query, so a multi-word query keeps only the best of them.
        if words:
            for handle, (score, fields) in self._word_scores(words, scope).items():
                phrase_score, phrase_fields = keyword_scores.get(handle, (0.0, []))
                merged_fields = [f for f in field_weights if f in fields or f in phrase_fields]
                keyword_scores[handle] = (max(score, phrase_score), merged_fields)
        ranked = sorted(
            keyword_scores.items(),
            key=lambda item: (item[0].lower() != query_lower, -item[1][0], item[0]),
        )
        if len(words) >= 2:
            ranked = ranked[:_MAX_WORD_MATCHES]

        word_index = self._search_word_index() if terms else {}
        for handle, (total_score, matched_fields) in ranked:
            data = self.registry[handle]
            details = {}
            if "situations" in matched_fields:
                details["search_hint"] = max(
                    _situations(data), key=lambda hint: _hint_score(hint, query_lower, words)
                )
            fields = word_index.get(handle, {})
            keyword_results.append(
                {
                    "handle": handle,
                    # Resolve templates only for the results returned
                    "gloss": self.resolve_templates(data.get("gloss", "")),
                    "mechanism": self.resolve_templates(data.get("mechanism", "")),
                    "category": data.get("sema_category") or data.get("category", "Unknown"),
                    "layer": data.get("sema_layer") or data.get("layer", "Unknown"),
                    "sema_ref": data.get("sema_ref", f"{handle}#????"),
                    "score": round(total_score, 3),
                    "source": "keyword",
                    "matched_fields": matched_fields,
                    "matched_terms": [
                        token
                        for stem, token in terms.items()
                        if any(_word_match(stems, stem) for stems in fields.values())
                    ],
                    **details,
                }
            )

        # 2. Semantic Search (Optional)
        semantic_results = []
        if use_semantic and self.db_path and os.path.exists(self.db_path):
            try:
                from sema.taxonomy_graph.embedding_service import EmbeddingService

                with self._semantic_lock:
                    if self._embedding_service is None:
                        self._embedding_service = EmbeddingService(self.db_path)
                    service = self._embedding_service
                    query_vec = service.get_embedding(query)

                    if self._semantic_candidates is None:
                        conn = sqlite3.connect(self.db_path)
                        cursor = conn.cursor()
                        cursor.execute(
                            "SELECT id, text, embedding FROM nodes "
                            "WHERE node_type='PATTERN' AND embedding IS NOT NULL"
                        )

                        candidates = []
                        handle_map = {}  # ID -> Handle

                        for node_id, text, blob in cursor.fetchall():
                            if blob:
                                vec = np.frombuffer(blob, dtype=np.float32)
                                candidates.append((node_id, vec))
                                handle_map[node_id] = text  # text column is the Handle
                        conn.close()
                        self._semantic_candidates = (candidates, handle_map)

                    candidates, handle_map = self._semantic_candidates
                    threshold = 0.2
                    if scope is not None:
                        candidates = [c for c in candidates if handle_map.get(c[0]) in scope]
                        # Inside a chosen scope, show its closest patterns even
                        # when they are weak matches; the scores say how weak.
                        threshold = 0.0
                    sim_results = (
                        service.find_similar(query_vec, candidates, top_k=20, threshold=threshold)
                        if candidates
                        else []
                    )

                for node_id, score in sim_results:
                    handle_name = handle_map.get(node_id)
                    if handle_name and handle_name in self.registry:
                        data = self.registry[handle_name]

                        resolved_gloss = self.resolve_templates(data.get("gloss", ""))
                        resolved_mechanism = self.resolve_templates(data.get("mechanism", ""))

                        semantic_results.append(
                            {
                                "handle": handle_name,
                                "gloss": resolved_gloss,
                                "mechanism": resolved_mechanism,
                                "category": data.get("sema_category")
                                or data.get("category", "Unknown"),
                                "layer": data.get("sema_layer") or data.get("layer", "Unknown"),
                                "sema_ref": data.get("sema_ref", f"{handle_name}#????"),
                                "score": float(score),
                                "source": "semantic",
                            }
                        )
            except (ImportError, Exception):
                pass

        # 3. Merge and Deduplicate
        merged = {}

        # Add keyword results (high priority)
        for r in keyword_results:
            h = r["handle"]
            merged[h] = r

        # Add semantic results
        for r in semantic_results:
            h = r["handle"]
            if h not in merged:
                merged[h] = r
            else:
                # Boost score if found in both
                merged[h]["score"] = max(merged[h]["score"], r["score"])
                merged[h]["source"] = "hybrid"

        # Sort by score
        final_results = list(merged.values())
        final_results.sort(key=lambda x: (x["handle"].lower() != query_lower, -x.get("score", 0)))
        for result in final_results:
            links = _see_also(result["handle"], self.registry)
            if links:
                result["see_also"] = links

        return final_results

    def resolve(self, handle, depth=1):
        registry = self.registry
        # 1. Check for Polymorphic Signature: "Intent(Target)"
        if "(" in handle and ")" in handle:
            # Search for a pattern that claims this signature
            target_pattern = None
            query_sig = handle.strip()
            for p_handle, p_data in registry.items():
                signatures = p_data.get("signature", [])
                if query_sig in signatures:
                    target_pattern = p_handle
                    break

            if target_pattern:
                # Redirect resolution to the concrete pattern
                handle = target_pattern
            else:
                return None

        if handle not in registry:
            return None

        version = (
            database_canonicalization(self.db_path)
            if self.db_path and os.path.isfile(self.db_path)
            else getattr(self, "canonicalization", None)
        )
        # A lost link leaves no trace in the card. Its ID still covers the link.
        if registry[handle].get("sema_id"):
            verified_card_id(registry[handle], handle, version)
        subgraph = {handle: registry[handle]}
        to_expand = [handle]
        checked = set()
        for _ in range(depth):
            if not to_expand:
                break
            next_expand = []
            for current in to_expand:
                pattern = subgraph[current]
                for ref in definition_links(pattern, current, stored=True):
                    target = ref.removeprefix("sema:").partition("#")[0]
                    if "sema_id" in pattern:
                        try:
                            pattern_hash_from_sema_id(ref, expected_handle=target)
                        except ValueError as exc:
                            raise ValueError(
                                f"Dependency of '{current}' needs a full Sema ID."
                            ) from exc
                    # Two parents can require different editions of the same handle.
                    # Check each distinct pin before deduplicating the graph nodes.
                    if "#" in ref and ref not in checked:
                        if target not in registry:
                            missing = (
                                f"Dependency '{target}' of '{current}' not found. "
                                "Ask the sender for the exact card and its full ID."
                            )
                            digest = ref.partition("#")[2]
                            raise ValueError(refusal(target, digest, missing, registry, version))
                        verified_card_id(registry[target], target, version, ref, registry)
                        checked.add(ref)
                    if target in registry and target not in subgraph:
                        subgraph[target] = registry[target]
                        next_expand.append(target)
            to_expand = next_expand
        return subgraph

    def get_graph_skeleton(self) -> str:
        """Generate a minimal graph skeleton (regions, hubs) for orientation."""
        if not self.db_path or not os.path.exists(self.db_path):
            return "No database found."

        try:
            # Lazy import to avoid heavy dependencies
            # Ensure root is in path if needed, though usually resolved by package structure

            from networkx.algorithms import community

            from sema.taxonomy_graph.graph_store import GraphStore

            store = GraphStore(self.db_path)
            graph = store.graph

            if graph.number_of_nodes() == 0:
                return "Empty graph."

            # Calculate degrees
            degree = dict(graph.degree())

            # Detect communities
            undirected = graph.to_undirected()
            try:
                communities = community.louvain_communities(undirected)
            except Exception:
                try:
                    communities = community.greedy_modularity_communities(undirected)
                except Exception:
                    communities = []

            # Build region summaries
            region_summaries = []
            for i, comm in enumerate(communities):
                nodes_in_comm = list(comm)
                sorted_nodes = sorted(
                    [(n, degree[n], graph.nodes[n].get("text", "")) for n in nodes_in_comm],
                    key=lambda x: x[1],
                    reverse=True,
                )
                if not sorted_nodes:
                    continue

                label = sorted_nodes[0][2]
                label = " ".join(label.split(" ")[:3])
                region_summaries.append({"label": label, "count": len(nodes_in_comm), "id": i})

            region_summaries.sort(key=lambda x: x["count"], reverse=True)

            # Get hubs
            hubs = sorted(
                [(n, d, graph.nodes[n].get("text", "")) for n, d in degree.items()],
                key=lambda x: x[1],
                reverse=True,
            )[:5]

            # Build output
            out = [f"{graph.number_of_nodes()}n {graph.number_of_edges()}e", ""]

            out.append("Regions:")
            main_regions = region_summaries[:7]
            small_count = len(region_summaries) - 7

            for r in main_regions:
                out.append(f"  {r['label']} ({r['count']}) [R{r['id']}]")

            if small_count > 0:
                out.append(f"  +{small_count} smaller")

            out.append("")
            out.append("Hubs: " + " · ".join([h[2] for h in hubs]))
            out.append("")
            out.append("→ sema_tree() or sema_search() for details")

            return "\n".join(out)

        except Exception as e:
            return f"Error generating skeleton: {str(e)}"

    def get_context(self, handle: str, include_content: bool = True) -> dict:
        """Get graph context: dependencies and prominent consumers (reverse deps).

        Args:
            handle: Pattern handle to get context for
            include_content: If True, include gloss for each neighbor pattern
        """
        context = {"dependencies": [], "used_by": []}

        if not self.db_path or not os.path.exists(self.db_path):
            return context

        try:
            # Lazy import

            from sema.taxonomy_graph.graph_store import GraphStore, NodeType

            # Init store (lightweight if DB exists)
            store = GraphStore(self.db_path)
            graph = store.graph

            # Find node ID for handle
            node_id = None
            # Fast lookup if text matches handle directly (most cases)
            # We iterate because ID is UUID, text is Handle
            for nid, data in graph.nodes(data=True):
                if data.get("text") == handle and data.get("node_type") == NodeType.PATTERN:
                    node_id = nid
                    break

            if not node_id:
                return context

            def _enrich(h: str) -> dict:
                """Return the compact identity and gloss for a neighbor."""
                if not include_content:
                    return {"handle": h}
                pattern = self.registry.get(h, {})
                if pattern:
                    neighbor = {"handle": h}
                    for field in ("sema_ref", "gloss"):
                        value = pattern.get(field)
                        if isinstance(value, str) and value:
                            neighbor[field] = value
                    return neighbor
                return {"handle": h}

            # 1. Dependencies (Successors)
            deps = []
            for succ in graph.successors(node_id):
                succ_node = graph.nodes[succ]
                if succ_node.get("node_type") == NodeType.PATTERN:
                    deps.append(succ_node.get("text"))
            context["dependencies"] = [_enrich(h) for h in sorted(deps)]

            # 2. Used By (Predecessors) - Prominent ones
            # Sort by degree (importance)
            consumers = []
            degree = dict(graph.degree())

            for pred in graph.predecessors(node_id):
                pred_node = graph.nodes[pred]
                if pred_node.get("node_type") == NodeType.PATTERN:
                    consumers.append(
                        {"handle": pred_node.get("text"), "degree": degree.get(pred, 0)}
                    )

            # Sort by degree desc, take top 5
            consumers.sort(key=lambda x: x["degree"], reverse=True)
            context["used_by"] = [_enrich(c["handle"]) for c in consumers[:5]]

        except Exception:
            pass

        return context
