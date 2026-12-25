import sqlite3
from contextlib import closing

import pytest

from sema.core.hashing import catalog_root, generate_sema_hash, vocabulary_root
from sema.core.registry import RegistryManager
from sema.core.workspace import (
    GraphWorkspace,
    WorkspaceCatalog,
    WorkspaceNotFoundError,
    WorkspaceSession,
    WorkspaceSource,
)
from sema.taxonomy_graph.graph_store import GraphStore


def _linked_card(handle, mechanism, **fields):
    card = {"handle": handle, "mechanism": mechanism, **fields}
    digest = generate_sema_hash(card)
    card.update(sema_id=digest["full_id"], sema_ref=digest["reference"], sema_stub=digest["stub"])
    return card


ALPHA = _linked_card(
    "Alpha", "Alpha mechanism", gloss="Alpha gloss", sema_layer="Mind", sema_category="Reasoning"
)
TASK = _linked_card(
    "Task",
    "Task mechanism",
    gloss="Task gloss",
    sema_layer="Infrastructure",
    sema_category="Data Structures",
)
ALPHA_HASH = ALPHA["sema_id"].rsplit(":", 1)[1]
TASK_HASH = TASK["sema_id"].rsplit(":", 1)[1]


class StubRegistry:
    source = "stub"
    db_path = "/tmp/workspace.db"
    vocab_dir = "/tmp/vocabulary"

    def __init__(self):
        self.registry = {"Alpha": ALPHA.copy(), "Task": TASK.copy()}

    def refresh(self):
        pass

    def search(self, query, use_semantic=True):
        return [
            {
                "handle": "Alpha",
                "sema_ref": ALPHA["sema_ref"],
                "gloss": "Alpha gloss",
                "mechanism": "Alpha mechanism",
                "score": 1.0,
            }
        ]

    def get_context(self, handle):
        return {"dependencies": [], "used_by": []}

    def resolve(self, handle, depth=1):
        if handle == "Alpha":
            return {"Alpha": self.registry["Alpha"], "Task": self.registry["Task"]}
        return None

    def get_pattern(self, handle):
        return self.registry.get(handle)

    def get_graph_skeleton(self):
        return "stub skeleton"


def make_workspace():
    return GraphWorkspace(
        WorkspaceSource(workspace_id="team-a", label="Team A", db_path="/tmp/workspace.db"),
        registry_manager=StubRegistry(),
    )


@pytest.mark.parametrize(
    "schema",
    [
        {"type": "string", "const": "Re\u0301gle\u0301"},
        {"enum": [{"status": "on  hold"}]},
        {"properties": {"status ": True}},
        {"required": ["\tstatus"]},
    ],
)
def test_schema_text_must_survive_normalization_at_validation_and_readback(schema):
    workspace = make_workspace()
    card = _linked_card(
        "DisplayStatus",
        "Report display status.",
        _meta={"path": ["Infrastructure", "Data Structures"], "tier": 2, "ring": 2},
        data_schema=schema,
    )
    result = workspace.validate_pattern(card)
    assert not result["valid"]
    assert "NFC" in str(result["errors"])
    workspace.registry_manager.registry[card["handle"]] = card
    # One such card stops a check of the whole library, so the answer names it.
    assert "'DisplayStatus'" in workspace.lookup(card["sema_id"], raw=True)["error"]
    assert workspace.handshake(card["sema_id"], strict=True)["verdict"] == "HALT"


def test_notes_inside_a_schema_may_use_line_breaks():
    """`title`, `description` and `$comment` never decide whether a payload is valid."""
    workspace = make_workspace()
    note = "Assigned by the shop.\nNever  reused, not even for Re\u0301gle\u0301."
    order_id = {"type": "string", "title": note, "description": note, "$comment": note}
    card = _linked_card(
        "OrderForm",
        "Record one order.",
        _meta={"path": ["Infrastructure", "Data Structures"], "tier": 2, "ring": 2},
        data_schema={
            "description": note,
            "properties": {
                "description": order_id,
                "const": order_id,
                "lines": {"items": order_id},
            },
        },
    )
    assert workspace.validate_pattern(card)["valid"]
    workspace.registry_manager.registry[card["handle"]] = card
    assert workspace.lookup(card["sema_id"], raw=True) == card
    assert workspace.handshake(card["sema_id"], strict=True)["verdict"] == "PROCEED"

    # The same key inside a literal is data that a payload has to match.
    literal = {**card, "data_schema": {"const": {"description": note}}}
    assert "NFC" in str(workspace.validate_pattern(literal)["errors"])


def test_canonical_schema_text_does_not_restrict_ordinary_prose():
    workspace = make_workspace()
    card = _linked_card(
        "DisplayStatus",
        "Report  the status Re\u0301gle\u0301.",
        _meta={"path": ["Infrastructure", "Data Structures"], "tier": 2, "ring": 2},
        data_schema={"type": "string", "const": "Réglé"},
    )
    assert workspace.validate_pattern(card)["valid"]
    workspace.registry_manager.registry[card["handle"]] = card
    assert workspace.lookup(card["sema_id"], raw=True) == card


def test_search_session_cache_is_per_session():
    workspace = make_workspace()
    first_session = WorkspaceSession()
    second_session = WorkspaceSession()

    first_seen = workspace.search("alpha", session=first_session)
    first_compact = workspace.search("alpha", session=first_session)
    second_seen = workspace.search("alpha", session=second_session)

    assert "_seen" not in first_seen[0]
    assert first_compact[0]["_seen"] is True
    assert "_seen" not in second_seen[0]


def test_search_limits_broad_results_and_compacts_after_top_three():
    registry = StubRegistry()
    broad_results = [
        {
            "handle": f"Pattern{index}#{index:04x}",
            "sema_ref": f"Pattern{index}#{index:04x}",
            "gloss": f"Pattern {index} gloss",
            "mechanism": f"Pattern {index} detailed mechanism",
            "score": 1 - (index / 100),
        }
        for index in range(25)
    ]

    def broad_search(query, use_semantic=True):
        return broad_results

    registry.search = broad_search
    workspace = GraphWorkspace(registry_manager=registry)
    session = WorkspaceSession()

    results = workspace.search("broad", session=session, limit=10)

    assert len(results) == 10
    assert all("mechanism" in result for result in results[:3])
    assert all(result.get("_summary") is True for result in results[3:])
    assert all("mechanism" not in result for result in results[3:])
    assert len(session.served_patterns) == 3

    registry.search = lambda query, use_semantic=True: [broad_results[5]]
    targeted = workspace.search("Pattern5", session=session, limit=10)

    assert targeted[0]["mechanism"] == "Pattern 5 detailed mechanism"
    assert "_summary" not in targeted[0]


def test_resolve_marks_only_the_supplied_session():
    workspace = make_workspace()
    session = WorkspaceSession()

    result = workspace.resolve("Alpha", session=session)

    assert result["count"] == 2
    assert "Alpha" in session.served_patterns
    assert "Task" in session.served_patterns


def test_pinned_lookup_and_resolve_check_the_definition_before_expanding():
    workspace = make_workspace()
    card = workspace.registry["Alpha"]
    digest = generate_sema_hash(card)
    card.update(sema_id=digest["full_id"], sema_stub=digest["stub"], sema_ref=digest["reference"])
    tagged_prefix = "sema:Alpha#mh:SHA-256:" + digest["stub"]
    assert workspace.handshake(tagged_prefix, strict=True)["verdict"] == "REQUIRE_FULL_HASH"
    for ref in (card["sema_id"], card["sema_ref"], "Alpha#" + digest["hash"], tagged_prefix):
        returned = workspace.lookup(ref)
        assert returned == card
        returned["mechanism"] = "Client-side edit"
        assert workspace.resolve(ref)["patterns"]["Alpha"] == card
        assert card["mechanism"] == "Alpha mechanism"

    replacement = "0" if digest["hash"][-1] != "0" else "1"
    other = card["sema_id"][:-1] + replacement
    session = WorkspaceSession()
    for ref in (other, card["sema_ref"] + "#ignored", "Alpha#", "Alpha#mh:SHA-256:", "Alpha#zzzz"):
        for result in (workspace.lookup(ref), workspace.resolve(ref, session=session)):
            assert set(result) == {"error"}
            assert "does not match" in result["error"]
            assert "exact card" in result["error"]
    assert not session.served_patterns
    assert "not found" in workspace.lookup("Missing#" + digest["hash"])["error"]

    card["mechanism"] = "Changed under the stored ID"
    assert "does not match its ID" in workspace.lookup(card["sema_id"])["error"]
    assert "does not match its ID" in workspace.resolve(card["sema_ref"])["error"]


@pytest.fixture
def linked_workspace(tmp_path, monkeypatch):
    child = _linked_card("Child", "First edition")
    root = _linked_card(
        "Root", "Read {{child}}", dependencies={"references": {"child": child["sema_id"]}}
    )
    registry = {"Root": root, "Child": child}
    monkeypatch.setattr(RegistryManager, "_load_registry", lambda self: registry)
    manager = RegistryManager(db_path=tmp_path / "offline.db")
    return GraphWorkspace(registry_manager=manager)


def test_pinned_expansion_checks_each_body_before_returning_any_card(linked_workspace):
    workspace = linked_workspace
    root = workspace.registry["Root"]
    expected = workspace.registry["Child"]
    fresh = workspace.resolve(root["sema_id"])
    assert fresh["patterns"]["Child"] == expected
    fresh["patterns"]["Child"]["mechanism"] = "Client edit"
    assert expected["mechanism"] == "First edition"
    expected["mechanism"] = "Changed without updating the ID"
    session = WorkspaceSession()
    for ref in (root["sema_id"], "Root"):
        result = workspace.resolve(ref, session=session)
        assert set(result) == {"error"} and "does not match its ID" in result["error"]
    assert not session.served_patterns
    del workspace.registry["Child"]
    assert "Child" in workspace.resolve(root["sema_id"])["error"]
    assert workspace.resolve(root["sema_id"], depth=0)["patterns"] == {"Root": root}


def test_a_card_that_lost_a_link_is_not_shown_by_its_name(tmp_path):
    child = _linked_card("Child", "First edition")
    root = _linked_card(
        "Root", "Read {{child}}", dependencies={"references": {"child": child["sema_id"]}}
    )
    path = tmp_path / "library.db"
    store = GraphStore(str(path))
    store.add_pattern(child)
    store.add_pattern(root)
    workspace = GraphWorkspace(registry_manager=RegistryManager(db_path=path))
    assert workspace.resolve("Root")["count"] == 2
    # The loader has nothing to link to, so the card that it reads names no link.
    with closing(sqlite3.connect(path)) as conn:
        conn.execute("DELETE FROM nodes WHERE text = 'Child'")
        conn.commit()
    for ref in ("Root", root["sema_ref"], root["sema_id"]):
        for depth in (0, 1):
            result = workspace.resolve(ref, depth=depth)
            assert set(result) == {"error"} and "does not match its ID" in result["error"]


def test_rendering_keeps_the_requested_version_if_a_different_one_is_local(linked_workspace):
    workspace = linked_workspace
    original_id = workspace.registry["Child"]["sema_id"]
    workspace.registry["Child"] = _linked_card("Child", "Second edition")
    result = workspace.lookup("Root")
    assert result["mechanism"] == f"Read {original_id}"
    assert result["dependencies"]["references"]["child"] == original_id
    assert "does not match local card 'Child'" in workspace.resolve("Root")["error"]


@pytest.mark.parametrize("short", ["Child", "Child#{stub}", "sema:Child#mh:SHA-256:{stub}"])
def test_a_pinned_card_cannot_expand_a_dependency_by_name_or_stub(linked_workspace, short):
    short = short.format(stub=linked_workspace.registry["Child"]["sema_stub"])
    assert linked_workspace.lookup(short, raw=True) == linked_workspace.registry["Child"]
    root = _linked_card("Root", "Read {{child}}", dependencies={"references": {"child": short}})
    linked_workspace.registry["Root"] = root
    result = linked_workspace.resolve(root["sema_id"])
    assert "needs a full Sema ID" in result["error"]


def test_resolution_checks_each_parent_pin_even_on_a_shared_descendant(linked_workspace):
    workspace = linked_workspace
    cards = workspace.registry
    other = _linked_card("Child", "Second edition")
    cards["Special"] = _linked_card("Special", "Narrower use", extends=other["sema_id"])
    cards["Top"] = _linked_card(
        "Top",
        "Both paths",
        dependencies={
            "references": {"first": cards["Root"]["sema_id"], "other": cards["Special"]["sema_id"]}
        },
    )
    ref = cards["Top"]["sema_id"]
    assert workspace.resolve(ref, depth=1)["count"] == 3
    assert "does not match local card 'Child'" in workspace.resolve(ref, depth=2)["error"]
    cards["Child"] = other
    assert set(workspace.resolve("Special")["patterns"]) == {"Special", "Child"}
    assert "does not match local card 'Child'" in workspace.resolve(ref, depth=2)["error"]


def test_received_definition_is_checked_without_activating_it():
    workspace = make_workspace()
    pattern = {
        "handle": "Elsewhere",
        "mechanism": "A received definition.",
        "_meta": {"path": ["Mind", "Reasoning"], "ring": 1, "tier": 1},
    }
    ref = generate_sema_hash(pattern)["full_id"]
    pattern["sema_id"] = ref
    assert workspace.validate_pattern(pattern)["sema_id"] == ref
    assert "Elsewhere" not in workspace.registry
    for changed in (
        {"mechanism": "Another definition."},
        {"handle": "Different"},
        {"sema_id": "Elsewhere#1234"},
        {"sema_id": None},
        {"sema_ref": "Other#1234"},
        {"sema_stub": ""},
        {"extends": ["not a reference"]},
    ):
        result = workspace.validate_pattern({**pattern, **changed})
        assert not result["valid"]
        assert "sema_id" not in result


@pytest.mark.parametrize(
    "relation", ["references", "composes_with", "accepts", "yields", "extends"]
)
def test_validate_checks_the_active_definition_of_each_direct_link(linked_workspace, relation):
    child = linked_workspace.registry["Child"]
    ref = child["sema_id"]
    fields = (
        {"extends": ref} if relation == "extends" else {"dependencies": {relation: {"child": ref}}}
    )
    card = _linked_card(
        "Reader",
        "Specialized reading." if relation == "extends" else "Read {{child}}.",
        _meta={"path": ["Mind", "Reasoning"], "ring": 1, "tier": 1},
        **fields,
    )
    assert linked_workspace.validate_pattern(card)["sema_id"] == card["sema_id"]
    for replacement in (
        _linked_card("Child", "Another edition"),
        {**child, "mechanism": "Changed under the same ID"},
    ):
        linked_workspace.registry["Child"] = replacement
        result = linked_workspace.validate_pattern(card)
        assert not result["valid"] and "sema_id" not in result
        assert any("Child" in error for error in result["errors"])
    assert "Reader" not in linked_workspace.registry


def test_validate_uses_workspace_known_handles():
    workspace = make_workspace()
    workspace.registry["Task"] = _linked_card("Task", "Task mechanism")
    task_id = workspace.registry["Task"]["sema_id"]
    pattern = {
        "handle": "Consumer",
        "mechanism": "Consumes {{task}}.",
        "gloss": "Consumes task",
        "_meta": {"path": ["Mind", "Reasoning"], "ring": 1, "tier": 2},
        "dependencies": {"references": {"task": task_id}},
    }

    result = workspace.validate_pattern(pattern)

    assert result["valid"] is True
    assert result["errors"] == []


def test_validate_reports_missing_workspace_dependency():
    workspace = make_workspace()
    missing_id = "sema:Missing#mh:SHA-256:" + ("c" * 64)
    pattern = {
        "handle": "Consumer",
        "mechanism": "Consumes {{missing}}.",
        "gloss": "Consumes missing thing",
        "_meta": {"path": ["Mind", "Reasoning"], "ring": 1, "tier": 2},
        "dependencies": {"references": {"missing": missing_id}},
    }

    result = workspace.validate_pattern(pattern)

    assert result["valid"] is False
    assert any("Missing" in error for error in result["errors"])


def test_validate_reports_missing_workspace_extends_parent():
    workspace = make_workspace()
    pattern = {
        "handle": "Consumer",
        "mechanism": "A specialised consumer.",
        "gloss": "Specialised consumer",
        "extends": "sema:Missing#mh:SHA-256:" + ("c" * 64),
        "_meta": {"path": ["Mind", "Reasoning"], "ring": 1, "tier": 2},
    }

    result = workspace.validate_pattern(pattern)

    assert result["valid"] is False
    assert any("MISSING EXTENDS TARGET" in error for error in result["errors"])


def test_validate_reports_unresolvable_workspace_extends_version():
    workspace = make_workspace()
    pattern = {
        "handle": "Consumer",
        "mechanism": "A specialised consumer.",
        "gloss": "Specialised consumer",
        "extends": "sema:Task#mh:SHA-256:" + ("c" * 64),
        "_meta": {"path": ["Mind", "Reasoning"], "ring": 1, "tier": 2},
    }

    result = workspace.validate_pattern(pattern)

    assert result["valid"] is False
    assert any("UNRESOLVABLE SPECIALIZATION" in error for error in result["errors"])


def test_validate_rejects_extends_parent_without_active_sema_id():
    workspace = make_workspace()
    del workspace.registry["Task"]["sema_id"]
    pattern = {
        "handle": "Consumer",
        "mechanism": "A specialised consumer.",
        "gloss": "Specialised consumer",
        "extends": TASK["sema_id"],
        "_meta": {"path": ["Mind", "Reasoning"], "ring": 1, "tier": 2},
    }

    result = workspace.validate_pattern(pattern)

    assert result["valid"] is False
    assert any("UNRESOLVABLE SPECIALIZATION" in error for error in result["errors"])


def test_validate_keeps_legacy_derived_from_opaque():
    workspace = make_workspace()
    pattern = {
        "handle": "LegacyConsumer",
        "mechanism": "A pre-0.4 card.",
        "gloss": "Legacy consumer",
        "derived_from": "sema:RetiredParent",
        "_meta": {"path": ["Mind", "Reasoning"], "ring": 1, "tier": 2},
    }

    result = workspace.validate_pattern(pattern)

    assert result["valid"] is True
    assert any("DEPRECATED FIELD" in warning for warning in result["warnings"])


def test_vocabulary_root_exposes_semantic_and_catalog_commitments():
    workspace = make_workspace()
    expected = vocabulary_root([ALPHA_HASH, TASK_HASH])
    expected_catalog = catalog_root([("Alpha", ALPHA_HASH), ("Task", TASK_HASH)])

    root = workspace.vocabulary_root()

    assert root["hash"] == expected
    assert root["stub"] == expected[:16]
    assert root["catalog_root"] == expected_catalog
    assert root["pattern_count"] == 2


def test_vocabulary_root_rejects_hashless_registry_entry():
    workspace = make_workspace()
    del workspace.registry_manager.registry["Alpha"]["sema_id"]

    with pytest.raises(ValueError, match="Alpha.*invalid sema_id"):
        workspace.vocabulary_root()


def test_handshake_is_scoped_to_workspace():
    workspace = make_workspace()

    provide = workspace.handshake("Alpha")
    proceed = workspace.handshake("Alpha", your_hash=ALPHA_HASH[:4])
    halt = workspace.handshake("Alpha", your_hash="zzzz")

    assert provide["verdict"] == "PROVIDE_HASH"
    assert proceed["verdict"] == "PROCEED"
    assert halt["verdict"] == "HALT"
    assert halt["canonical_hash"] == ALPHA_HASH[:4]


def test_handshake_pattern_accepts_full_hash():
    """An agent holding the full 64-char hash must not get a false HALT."""
    workspace = make_workspace()

    proceed = workspace.handshake("Alpha", your_hash=ALPHA_HASH)

    assert proceed["verdict"] == "PROCEED"
    assert proceed["assurance"] == "full_hash"


def test_handshake_cooperative_stub_reports_prefix_assurance():
    workspace = make_workspace()

    proceed = workspace.handshake("Alpha", your_hash=ALPHA_HASH[:4])

    assert proceed["verdict"] == "PROCEED"
    assert proceed["assurance"] == "prefix"
    assert proceed["mode"] == "cooperative"


@pytest.mark.parametrize(
    "ref",
    [
        "sema:Alpha#mh:SHA-256:" + ALPHA_HASH,
        "Alpha#mh:SHA-256:" + ALPHA_HASH,
        "SEMA:Alpha#MH:SHA-256:" + ALPHA_HASH.upper(),
    ],
)
def test_handshake_accepts_a_full_written_reference(ref):
    """Pasting the full reference a document carries must verify, not halt."""
    workspace = make_workspace()

    result = workspace.handshake(ref, strict=True)

    assert result["verdict"] == "PROCEED"
    assert result["assurance"] == "full_hash"


def test_handshake_full_reference_with_another_hash_halts():
    workspace = make_workspace()

    result = workspace.handshake("sema:Alpha#mh:SHA-256:" + "c" * 64, strict=True)

    assert result["verdict"] == "HALT"
    assert "DRIFT" in result["reason"]


def test_handshake_short_reference_with_sema_prefix():
    workspace = make_workspace()

    result = workspace.handshake("sema:" + ALPHA["sema_ref"])

    assert result["verdict"] == "PROCEED"
    assert result["handle"] == "Alpha"


def test_handshake_a_matching_reference_cannot_hide_a_different_digest():
    workspace = make_workspace()

    result = workspace.handshake(ALPHA["sema_ref"], your_hash="zzzz")

    assert result["verdict"] == "HALT"


def test_handshake_reads_empty_optional_fields_as_absent():
    workspace = make_workspace()
    ref = "sema:Alpha#mh:SHA-256:" + ALPHA_HASH

    result = workspace.handshake(ref, your_hash="", your_scheme="")

    assert result["verdict"] == "PROCEED"
    assert result["assurance"] == "full_hash"
    other = workspace.handshake(ref[:-64] + "c" * 64, your_hash="", your_scheme="")
    assert other["verdict"] == "HALT"
    assert workspace.handshake("sema:Alpha#", your_hash="")["verdict"] == "HALT"


def test_handshake_accepts_a_full_vocab_reference():
    workspace = make_workspace()
    root = workspace.vocabulary_root()
    ref = f"sema:vocab#mh:SHA-256:{root['hash']}"

    without_scheme = workspace.handshake(ref, strict=True)
    with_scheme = workspace.handshake(ref, strict=True, your_scheme=root["root_scheme"])

    assert without_scheme["verdict"] == "HALT"
    assert without_scheme["reason"] == "ROOT SCHEME REQUIRED"
    assert with_scheme["verdict"] == "PROCEED"
    assert with_scheme["assurance"] == "full_hash"


def test_handshake_strict_stub_requests_full_hash():
    workspace = make_workspace()

    result = workspace.handshake("Alpha", your_hash=ALPHA_HASH[:4], strict=True)

    assert result["verdict"] == "REQUIRE_FULL_HASH"
    assert result["mode"] == "strict"
    assert result["full_sema_id"].endswith(ALPHA_HASH)


def test_handshake_strict_full_hash_proceeds():
    workspace = make_workspace()

    result = workspace.handshake("Alpha", your_hash=ALPHA_HASH, strict=True)

    assert result["verdict"] == "PROCEED"
    assert result["assurance"] == "full_hash"
    assert result["mode"] == "strict"


def test_handshake_pattern_normalizes_case_and_whitespace():
    workspace = make_workspace()

    proceed_stub = workspace.handshake("Alpha", your_hash=f"  {ALPHA_HASH[:4].upper()}  ")
    proceed_full = workspace.handshake("Alpha", your_hash=ALPHA_HASH.upper())

    assert proceed_stub["verdict"] == "PROCEED"
    assert proceed_full["verdict"] == "PROCEED"


def test_handshake_pattern_blank_hash_asks_for_hash():
    workspace = make_workspace()

    result = workspace.handshake("Alpha", your_hash="   ")

    assert result["verdict"] == "PROVIDE_HASH"


def test_handshake_pattern_full_hash_drift_still_halts():
    workspace = make_workspace()

    halt = workspace.handshake("Alpha", your_hash="f" * 64)

    assert halt["verdict"] == "HALT"


def test_workspace_description_exposes_hosted_identity_fields():
    workspace = make_workspace()

    description = workspace.describe()

    assert description["workspace_id"] == "team-a"
    assert description["label"] == "Team A"
    assert description["pattern_count"] == 2
    assert description["db_path"] == "/tmp/workspace.db"
    assert description["data_source"] == "stub"


def test_workspace_catalog_opens_each_tenant_lazily_once():
    opened = []

    def factory(source):
        opened.append(source.workspace_id)
        return GraphWorkspace(source, registry_manager=StubRegistry())

    catalog = WorkspaceCatalog(
        [
            WorkspaceSource(workspace_id="team-a", db_path="/tmp/a.db"),
            WorkspaceSource(workspace_id="team-b", db_path="/tmp/b.db"),
        ],
        workspace_factory=factory,
    )

    team_a = catalog.resolve("team-a")

    assert catalog.resolve("team-a") is team_a
    assert catalog.resolve("team-b") is not team_a
    assert opened == ["team-a", "team-b"]


def test_workspace_catalog_replacing_source_invalidates_cached_workspace():
    catalog = WorkspaceCatalog(
        [WorkspaceSource(workspace_id="team-a", label="Old")],
        workspace_factory=lambda source: GraphWorkspace(source, registry_manager=StubRegistry()),
    )
    old_workspace = catalog.resolve("team-a")

    catalog.register_source(WorkspaceSource(workspace_id="team-a", label="New"))
    new_workspace = catalog.resolve("team-a")

    assert new_workspace is not old_workspace
    assert new_workspace.source.label == "New"


def test_workspace_catalog_rejects_unknown_or_ambiguous_ids():
    catalog = WorkspaceCatalog()

    with pytest.raises(ValueError, match="surrounding whitespace"):
        catalog.register_source(WorkspaceSource(workspace_id=" team-a "))

    with pytest.raises(WorkspaceNotFoundError, match="missing"):
        catalog.resolve("missing")
