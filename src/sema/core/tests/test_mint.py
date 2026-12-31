"""Integration tests for mint_pattern with a real temp GraphStore DB."""

import os
import shutil
import sqlite3
import tempfile
from contextlib import closing, nullcontext

import numpy as np
import pytest

from sema.cli.main import _verify_hashes
from sema.core.hashing import generate_sema_hash
from sema.core.mint import MintResult, mint_pattern
from sema.core.registry import RegistryManager
from sema.core.workspace import GraphWorkspace
from sema.taxonomy_graph.graph_store import EdgeType, GraphStore, NodeType


@pytest.fixture
def temp_store():
    """Create a temporary GraphStore for testing."""
    temp_dir = tempfile.mkdtemp()
    db_path = os.path.join(temp_dir, "test_mint.db")
    store = GraphStore(db_path)
    yield store
    shutil.rmtree(temp_dir)


class TestMintPattern:
    """Test mint_pattern in isolation."""

    def test_valid_pattern_mints_successfully(self, temp_store):
        """Valid pattern produces correct sema_ref."""
        pattern = {
            "handle": "TestMint",
            "mechanism": "A test pattern for minting.",
            "gloss": "Test mint",
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }
        result = mint_pattern(pattern, temp_store)
        assert result.success is True
        assert result.handle == "TestMint"
        assert result.sema_ref.startswith("TestMint#")
        assert result.sema_id.startswith("sema:TestMint#mh:SHA-256:")
        assert len(result.sema_stub) == 4
        assert result.errors == []

    def test_missing_mechanism_rejected(self, temp_store):
        """Pattern without mechanism fails validation."""
        pattern = {
            "handle": "NoMechanism",
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }
        result = mint_pattern(pattern, temp_store)
        assert result.success is False
        assert len(result.errors) > 0

    def test_invalid_handle_rejected(self, temp_store):
        """Pattern with invalid handle (lowercase) fails validation."""
        pattern = {
            "handle": "lowercase",
            "mechanism": "Bad handle.",
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }
        result = mint_pattern(pattern, temp_store)
        assert result.success is False
        assert any("CamelCase" in e for e in result.errors)

    @pytest.mark.parametrize("handle", ["TestMint ", "TestMint\n", " TestMint"])
    def test_a_handle_is_checked_as_written(self, temp_store, handle):
        """A stored blank would hide the word and stop the roots of the whole library."""
        pattern = {
            "handle": handle,
            "mechanism": "A test pattern for minting.",
            "gloss": "Test mint",
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }
        result = mint_pattern(pattern, temp_store)
        assert result.success is False
        assert any("CamelCase" in e for e in result.errors)

    @pytest.mark.parametrize("batch", [False, True])
    def test_a_failed_write_does_not_lock_the_database(self, temp_store, batch):
        """The MCP server keeps running after a refusal. Its next word must get in."""
        card = {"pattern": {"sema_id": f"sema:Same#mh:SHA-256:{'a' * 64}"}}
        temp_store.create_node(NodeType.PATTERN, "Same", metadata=card)
        with pytest.raises(sqlite3.IntegrityError) as refused:
            with temp_store.transaction() if batch else nullcontext():
                if batch:
                    temp_store.create_node(NodeType.PATTERN, "Uncommitted")
                temp_store.create_node(NodeType.PATTERN, "Same again", metadata=card)
        assert refused.tb  # the traceback still holds the failed write
        with closing(sqlite3.connect(temp_store.db_path, timeout=0)) as db:
            db.execute("BEGIN IMMEDIATE")
            assert db.execute("SELECT text FROM nodes").fetchall() == [("Same",)]
            db.execute("UPDATE nodes SET text = 'Next' WHERE text = 'Same'")
            db.commit()

    @pytest.mark.parametrize("older_database", [False, True])
    def test_an_empty_dependencies_field_stays_in_the_definition(self, temp_store, older_database):
        """The ID covers the field. Sema 0.11.0 left it out of the stored card."""
        pattern = {
            "handle": "TestMint",
            "mechanism": "A test pattern for minting.",
            "gloss": "Test mint",
            "dependencies": {},
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }
        result = mint_pattern(pattern, temp_store)
        assert result.sema_id == generate_sema_hash(pattern)["full_id"]
        if older_database:
            with closing(sqlite3.connect(temp_store.db_path)) as db:
                db.execute(
                    "UPDATE nodes SET metadata = json_remove(metadata, '$.pattern.dependencies')"
                )
                db.commit()
        manager = RegistryManager(db_path=temp_store.db_path)
        assert manager.get_pattern("TestMint")["dependencies"] == {}
        workspace = GraphWorkspace(registry_manager=manager)
        answer = workspace.handshake(result.sema_id, strict=True, your_canonicalization=3)
        assert answer["verdict"] == "PROCEED"
        assert _verify_hashes(temp_store.db_path) == []

    @pytest.mark.parametrize(
        "dependencies",
        [
            None,
            {"references": None},
            dict.fromkeys(["accepts", "yields", "composes_with", "references"]),
        ],
    )
    def test_an_older_card_with_null_dependencies_still_opens(self, temp_store, dependencies):
        """Sema 0.11.0 covered the null with the ID and left it out of the stored card."""
        pattern = {
            "handle": "TestMint",
            "mechanism": "A test pattern for minting.",
            "gloss": "Test mint",
            "dependencies": dependencies,
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }
        identity = generate_sema_hash(pattern)
        stored = {key: value for key, value in pattern.items() if key != "dependencies"}
        stored |= {"sema_id": identity["full_id"], "sema_ref": identity["reference"]}
        temp_store.create_node(NodeType.PATTERN, "TestMint", metadata={"pattern": stored})
        store = GraphStore(temp_store.db_path)
        user = {
            "handle": "UserOfIt",
            "mechanism": "It uses {{test_mint}}.",
            "gloss": "A user",
            "dependencies": {"references": {"test_mint": identity["full_id"]}},
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }
        assert mint_pattern(user, store).errors == []

        workspace = GraphWorkspace(registry_manager=RegistryManager(db_path=store.db_path))
        for full_id in (identity["full_id"], user["sema_id"]):
            answer = workspace.handshake(full_id, strict=True, your_canonicalization=3)
            assert answer["verdict"] == "PROCEED"
        assert workspace.handshake("vocab")["verdict"] == "PROVIDE_HASH"
        assert "error" not in workspace.resolve("UserOfIt")
        assert _verify_hashes(store.db_path) == []
        # A new card leaves the field out. All three agents refuse null there.
        refused = workspace.validate_pattern(pattern | {"handle": "NewCard"})
        assert not refused["valid"] and "Leave out the field" in refused["errors"][0]

    @pytest.mark.parametrize("bad_handle", [1, None, ["Pattern"]])
    def test_non_string_handle_fails_without_graph_mutation(self, temp_store, bad_handle):
        pattern = {
            "handle": bad_handle,
            "mechanism": "Bad handle.",
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }
        before_nodes = temp_store.graph.number_of_nodes()
        before_edges = temp_store.graph.number_of_edges()

        result = mint_pattern(pattern, temp_store)
        bypass_result = temp_store.add_pattern(pattern)

        assert result.success is False
        assert bypass_result["success"] is False
        assert temp_store.graph.number_of_nodes() == before_nodes
        assert temp_store.graph.number_of_edges() == before_edges

    def test_malformed_dependency_list_is_rejected_before_graph_mutation(self, temp_store):
        pattern = {
            "handle": "MalformedDependency",
            "mechanism": "Uses {{bad}}.",
            "dependencies": {"references": {"bad": ["Ghost", 1]}},
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }
        before_nodes = temp_store.graph.number_of_nodes()
        before_edges = temp_store.graph.number_of_edges()

        result = mint_pattern(pattern, temp_store)
        bypass_result = temp_store.add_pattern(pattern)

        assert result.success is False
        assert bypass_result["success"] is False
        assert "Dependency references must be strings" in bypass_result["error"]
        assert temp_store._find_pattern_id("MalformedDependency") is None
        assert temp_store.graph.number_of_nodes() == before_nodes
        assert temp_store.graph.number_of_edges() == before_edges

    def test_non_finite_value_is_rejected_before_graph_mutation(self, temp_store):
        pattern = {
            "handle": "NonFinite",
            "mechanism": "A malformed pattern.",
            "parameters": [
                {
                    "name": "threshold",
                    "type": "Float",
                    "range": "unbounded",
                    "description": "Invalid non-finite default",
                    "default": float("nan"),
                }
            ],
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }

        result = mint_pattern(pattern, temp_store)

        assert result.success is False
        assert "INVALID CANONICAL JSON" in result.errors[0]
        assert temp_store._find_pattern_id("NonFinite") is None

        bypass_result = temp_store.add_pattern(pattern)
        assert bypass_result["success"] is False
        assert "Invalid canonical JSON" in bypass_result["error"]
        assert temp_store._find_pattern_id("NonFinite") is None

    def test_normalized_key_collision_is_rejected_before_graph_mutation(self, temp_store):
        pattern = {
            "handle": "CollidingKeys",
            "mechanism": "A malformed data structure.",
            "data_schema": {
                "type": "object",
                "properties": {
                    "a": {"type": "string"},
                    "a ": {"type": "number"},
                },
            },
            "_meta": {
                "path": ["Infrastructure", "Data Structures"],
                "ring": 0,
                "tier": 1,
            },
        }
        before_nodes = temp_store.graph.number_of_nodes()
        before_edges = temp_store.graph.number_of_edges()

        result = mint_pattern(pattern, temp_store)

        assert result.success is False
        assert "collide after normalization" in result.errors[0]
        assert temp_store.graph.number_of_nodes() == before_nodes
        assert temp_store.graph.number_of_edges() == before_edges
        assert temp_store._find_pattern_id("CollidingKeys") is None

        bypass_result = temp_store.add_pattern(pattern)
        assert bypass_result["success"] is False
        assert "collide after normalization" in bypass_result["error"]
        assert temp_store.graph.number_of_nodes() == before_nodes
        assert temp_store.graph.number_of_edges() == before_edges

    def test_missing_extends_parent_rejected(self, temp_store):
        pattern = {
            "handle": "Child",
            "mechanism": "A specialised pattern.",
            "extends": "sema:MissingParent#mh:SHA-256:" + ("a" * 64),
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }

        result = mint_pattern(pattern, temp_store)

        assert result.success is False
        assert result.errors == ["Missing extends target: MissingParent"]

    def test_existing_parent_handle_with_unknown_version_is_rejected(self, temp_store):
        temp_store.embedding_service.get_embedding = lambda _text: np.zeros(384, dtype=np.float32)
        parent = {
            "handle": "Parent",
            "mechanism": "The active parent definition.",
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }
        assert mint_pattern(parent, temp_store).success is True
        child = {
            "handle": "Child",
            "mechanism": "A specialised pattern.",
            "extends": "sema:Parent#mh:SHA-256:" + ("b" * 64),
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }

        result = mint_pattern(child, temp_store)

        assert result.success is False
        assert "Unresolvable extends target" in result.errors[0]

    def test_legacy_derived_from_is_read_without_new_relation_semantics(self, temp_store):
        temp_store.embedding_service.get_embedding = lambda _text: np.zeros(384, dtype=np.float32)
        legacy = {
            "handle": "LegacyChild",
            "mechanism": "A pre-0.4 card.",
            "derived_from": "sema:RetiredParent",
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }

        result = mint_pattern(legacy, temp_store)

        assert result.success is True
        child_id = temp_store._find_pattern_id("LegacyChild")
        assert not any(
            edge.get("edge_type") == EdgeType.IS_A
            for target in temp_store.graph.successors(child_id)
            for edge in temp_store._edges_between(child_id, target)
        )

    def test_null_legacy_key_is_rejected_before_graph_mutation(self, temp_store):
        temp_store.embedding_service.get_embedding = lambda _text: np.zeros(384, dtype=np.float32)
        parent = {
            "handle": "Parent",
            "mechanism": "The parent definition.",
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }
        parent_result = mint_pattern(parent, temp_store)
        child = {
            "handle": "Child",
            "mechanism": "A malformed child.",
            "extends": parent_result.sema_id,
            "derived_from": None,
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }

        result = temp_store.add_pattern(child)

        assert result["success"] is False
        assert "both extends and legacy derived_from" in result["error"]
        assert temp_store._find_pattern_id("Child") is None

    def test_direct_parent_update_cannot_strand_exact_child(self, temp_store):
        temp_store.embedding_service.get_embedding = lambda _text: np.zeros(384, dtype=np.float32)
        parent = {
            "handle": "Parent",
            "mechanism": "The first parent definition.",
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }
        parent_result = mint_pattern(parent, temp_store)
        child = {
            "handle": "Child",
            "mechanism": "A specialised child.",
            "extends": parent_result.sema_id,
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }
        assert mint_pattern(child, temp_store).success is True

        updated_parent = {**parent, "mechanism": "The second parent definition."}
        result = mint_pattern(updated_parent, temp_store)

        assert result.success is False
        assert "would strand exact `extends`" in result.errors[0]
        assert temp_store.get_pattern_hash("Parent") == parent_result.sema_id.rsplit(":", 1)[-1]

    def test_direct_extends_mint_rejects_mixed_dependency_cycle(self, temp_store):
        temp_store.embedding_service.get_embedding = lambda _text: np.zeros(384, dtype=np.float32)
        beta = {
            "handle": "Beta",
            "mechanism": "The initial beta definition.",
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }
        beta_result = mint_pattern(beta, temp_store)
        alpha = {
            "handle": "Alpha",
            "mechanism": "Uses {{beta}}.",
            "dependencies": {"references": {"beta": beta_result.sema_id}},
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }
        alpha_result = mint_pattern(alpha, temp_store)
        updated_beta = {**beta, "extends": alpha_result.sema_id}

        result = mint_pattern(updated_beta, temp_store)

        assert result.success is False
        assert "Cycle detected" in result.errors[0]
        assert temp_store.get_pattern_hash("Beta") == beta_result.sema_id.rsplit(":", 1)[-1]

    def test_direct_mint_rejects_cycle_through_ordinary_dependencies(self, temp_store):
        temp_store.embedding_service.get_embedding = lambda _text: np.zeros(384, dtype=np.float32)
        beta = {
            "handle": "Beta",
            "mechanism": "The initial beta definition.",
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }
        beta_result = mint_pattern(beta, temp_store)
        alpha = {
            "handle": "Alpha",
            "mechanism": "Uses {{beta}}.",
            "dependencies": {"references": {"beta": beta_result.sema_id}},
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }
        alpha_result = mint_pattern(alpha, temp_store)
        updated_beta = {
            **beta,
            "mechanism": "Now uses {{alpha}}.",
            "dependencies": {"references": {"alpha": alpha_result.sema_id}},
        }

        result = mint_pattern(updated_beta, temp_store)

        assert result.success is False
        assert "Cycle detected" in result.errors[0]
        assert "Beta --> Alpha --> Beta" in result.errors[0]
        assert temp_store.get_pattern_hash("Beta") == beta_result.sema_id.rsplit(":", 1)[-1]
        assert temp_store.get_dependencies_from_edges("Beta") == {}

    def test_direct_mint_rejects_ordinary_self_dependency(self, temp_store):
        self_ref = {
            "handle": "SelfRef",
            "mechanism": "Uses {{self_ref}}.",
            "dependencies": {
                "references": {
                    "self_ref": "sema:SelfRef#mh:SHA-256:" + ("0" * 64),
                }
            },
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }

        result = mint_pattern(self_ref, temp_store)

        assert result.success is False
        assert "SelfRef --> SelfRef" in result.errors[0]
        assert temp_store._find_pattern_id("SelfRef") is None

    def test_store_rejects_bare_extends_reference_when_validation_is_bypassed(self, temp_store):
        child = {
            "handle": "Child",
            "mechanism": "A specialised pattern.",
            "extends": "Parent",
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }

        result = temp_store.add_pattern(child)

        assert result["success"] is False
        assert result["error"] == "Invalid extends reference: expected full sema_id"

    def test_store_rejects_non_string_extends_when_validation_is_bypassed(self, temp_store):
        child = {
            "handle": "Child",
            "mechanism": "A specialised pattern.",
            "extends": 42,
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }

        result = temp_store.add_pattern(child)

        assert result["success"] is False
        assert result["error"] == "Invalid extends reference: expected full sema_id"

    def test_store_rejects_self_extends_when_validation_is_bypassed(self, temp_store):
        child = {
            "handle": "Child",
            "mechanism": "A specialised pattern.",
            "extends": "sema:Child#mh:SHA-256:" + ("a" * 64),
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }

        result = temp_store.add_pattern(child)

        assert result["success"] is False
        assert result["error"] == "Pattern 'Child' cannot extend itself"

    def test_warnings_propagated(self, temp_store):
        """Warnings from validation are propagated through result."""
        pattern = {
            "handle": "TestWarnings",
            "mechanism": "A test pattern.",
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 0, "tier": 1},
        }
        result = mint_pattern(pattern, temp_store)
        assert result.success is True
        # warnings field exists (may be empty for a clean pattern)
        assert isinstance(result.warnings, list)

    def test_result_dataclass_fields(self, temp_store):
        """MintResult has all expected fields."""
        result = MintResult(success=False, handle="X", errors=["err"])
        assert result.success is False
        assert result.handle == "X"
        assert result.sema_ref == ""
        assert result.sema_id == ""
        assert result.sema_stub == ""
        assert result.errors == ["err"]
        assert result.warnings == []
