"""Tests for sema pull (topological DAG walk to update patterns)."""

import io
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from contextlib import closing, redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import numpy as np

from sema.cli.main import _verify_hashes, apply_changes, show_pattern, undo_pull, update_db
from sema.core.registry import RegistryManager
from sema.taxonomy_graph.graph_store import GraphStore, NodeType


class TestPull(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.upstream_db = os.path.join(self.temp_dir, "upstream.db")
        self.user_db = os.path.join(self.temp_dir, "user.db")

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _add_pattern(self, db_path, handle, mechanism="Test mechanism", **kwargs):
        store = GraphStore(db_path)
        store.embedding_service.get_embedding = lambda _text: np.zeros(384, dtype=np.float32)
        pattern = {
            "handle": handle,
            "mechanism": mechanism,
            "gloss": kwargs.get("gloss", f"Gloss for {handle}"),
            "_meta": {
                "path": [
                    kwargs.get("layer", "Infrastructure"),
                    kwargs.get("category", "Primitives"),
                ],
                "ring": 0,
                "tier": 1,
            },
        }
        if "deps" in kwargs:
            pattern["dependencies"] = kwargs["deps"]
        if "extends" in kwargs:
            pattern["extends"] = kwargs["extends"]
        store.add_pattern(pattern)

    def _get_handles(self, db_path):
        store = GraphStore(db_path)
        return {
            data["text"]
            for _, data in store.get_nodes_by_type(NodeType.PATTERN)
            if data.get("text")
        }

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_pull_updates_existing_patterns(self, mock_bundled_check, mock_bundled, mock_db):
        """Pull updates patterns that exist in both upstream and target."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add_pattern(self.upstream_db, "Alpha", "Updated mechanism")
        self._add_pattern(self.user_db, "Alpha", "Old mechanism")

        result = update_db()

        self.assertTrue(result["success"])
        self.assertIn("Alpha", self._get_handles(self.user_db))

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_pull_adds_new_upstream_patterns(self, mock_bundled_check, mock_bundled, mock_db):
        """New patterns in upstream appear in target after pull."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add_pattern(self.upstream_db, "Alpha")
        self._add_pattern(self.upstream_db, "Beta", "Brand new")
        self._add_pattern(self.user_db, "Alpha")

        result = update_db()

        self.assertTrue(result["success"])
        handles = self._get_handles(self.user_db)
        self.assertIn("Alpha", handles)
        self.assertIn("Beta", handles)

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_pull_preserves_user_only_patterns(self, mock_bundled_check, mock_bundled, mock_db):
        """Patterns only in the user DB are not removed by pull."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add_pattern(self.upstream_db, "Alpha")
        self._add_pattern(self.user_db, "Alpha")
        self._add_pattern(self.user_db, "MyCustom", "My custom pattern")

        result = update_db()

        self.assertTrue(result["success"])
        handles = self._get_handles(self.user_db)
        self.assertIn("Alpha", handles)
        self.assertIn("MyCustom", handles)

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_pull_rejects_parent_update_that_would_strand_user_child(
        self, mock_bundled_check, mock_bundled, mock_db
    ):
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add_pattern(self.user_db, "Parent", "Parent version one")
        parent_v1 = self._sema_id(self.user_db, "Parent")
        self._add_pattern(self.user_db, "Child", extends=parent_v1)
        child_v1 = self._sema_id(self.user_db, "Child")
        self._add_pattern(self.upstream_db, "Parent", "Parent version two")

        result = update_db(verify=True)

        self.assertFalse(result["success"])
        self.assertIn("would strand Child", result["error"])
        self.assertIn("sema apply --add NAME.json --retarget-extends", result["error"])
        self.assertEqual(self._sema_id(self.user_db, "Parent"), parent_v1)
        self.assertEqual(self._sema_id(self.user_db, "Child"), child_v1)

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_pull_dry_run_no_changes(self, mock_bundled_check, mock_bundled, mock_db):
        """Dry run reports but doesn't modify the DB."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add_pattern(self.upstream_db, "Alpha")
        self._add_pattern(self.upstream_db, "Beta")
        self._add_pattern(self.user_db, "Alpha")

        result = update_db(dry_run=True)

        self.assertTrue(result["success"])
        self.assertEqual(result["added"], ["Beta"])
        self.assertEqual(result["updated"], [])
        self.assertEqual(result["skipped"], ["Alpha"])
        self.assertEqual(self._get_handles(self.user_db), {"Alpha"})

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_pull_rejects_bundled_target(self, mock_bundled_check, mock_db):
        """Cannot pull into the bundled (read-only) DB."""
        mock_db.return_value = self.user_db
        mock_bundled_check.return_value = True

        result = update_db()

        self.assertFalse(result["success"])

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_pull_topological_order(self, mock_bundled_check, mock_bundled, mock_db):
        """Patterns are applied in dependency order (leaves first)."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        # Leaf has no deps. Root depends on Leaf.
        self._add_pattern(self.upstream_db, "Leaf", "Leaf mechanism")
        self._add_pattern(
            self.upstream_db,
            "Root",
            mechanism="Uses {{leaf}}",
            deps={
                "references": {
                    "leaf": "sema:Leaf#mh:SHA-256:" + "a" * 64,
                }
            },
        )

        # Start with empty user DB
        GraphStore(self.user_db)

        result = update_db()

        self.assertTrue(result["success"])
        handles = self._get_handles(self.user_db)
        self.assertIn("Leaf", handles)
        self.assertIn("Root", handles)

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_pull_same_source_and_target_rejected(self, mock_bundled_check, mock_bundled, mock_db):
        """Cannot pull from a DB into itself."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.user_db
        mock_bundled_check.return_value = False

        self._add_pattern(self.user_db, "Alpha")

        result = update_db()

        self.assertFalse(result["success"])

    def _sema_id(self, db_path, handle):
        """Get the stored sema_id for a handle."""
        store = GraphStore(db_path)
        for _, data in store.get_nodes_by_type(NodeType.PATTERN):
            if data.get("text") == handle:
                meta = data.get("metadata", {})
                pattern = meta.get("pattern", {})
                return pattern.get("sema_id", "")
        return None

    def _run_hash_validity(self, db_path):
        """Run the hash validity check logic against a DB. Returns list of mismatches."""
        from sema.core.hashing import generate_sema_hash

        store = GraphStore(db_path)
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

        def lookup(h):
            return stored.get(h)

        mismatches = []
        for h, p in patterns.items():
            if h not in stored:
                continue
            computed = generate_sema_hash(p, lookup)["hash"]
            if computed != stored[h]:
                mismatches.append((h, stored[h][:12], computed[:12]))
        return mismatches

    # ---------- Priority 1: correctness ----------

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_T1_hash_cascade_three_levels(self, mock_bundled_check, mock_bundled, mock_db):
        """3-level chain Leaf→Mid→Root: every sema_id must match recomputed hash."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add_pattern(self.upstream_db, "Leaf", "Leaf mechanism v2")
        self._add_pattern(
            self.upstream_db,
            "Mid",
            mechanism="Uses {{leaf}}",
            deps={"references": {"leaf": "sema:Leaf#mh:SHA-256:" + "a" * 64}},
        )
        self._add_pattern(
            self.upstream_db,
            "Root",
            mechanism="Uses {{mid}}",
            deps={"references": {"mid": "sema:Mid#mh:SHA-256:" + "b" * 64}},
        )
        GraphStore(self.user_db)

        result = update_db()

        self.assertTrue(result["success"])
        mismatches = self._run_hash_validity(self.user_db)
        self.assertEqual(mismatches, [], f"Hash validity failed: {mismatches}")

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_T2_user_pattern_cascades_when_upstream_changes(
        self, mock_bundled_check, mock_bundled, mock_db
    ):
        """UserX depends on Alpha. Alpha's content changes upstream.
        After pull, UserX's hash should also change (via cascade)."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add_pattern(self.upstream_db, "Alpha", "Original mechanism")
        self._add_pattern(self.user_db, "Alpha", "Original mechanism")
        self._add_pattern(
            self.user_db,
            "UserX",
            mechanism="Uses {{alpha}}",
            deps={"references": {"alpha": "sema:Alpha#mh:SHA-256:" + "a" * 64}},
        )

        userx_before = self._sema_id(self.user_db, "UserX")

        # Now change Alpha in upstream
        shutil.rmtree(self.temp_dir, ignore_errors=True)
        os.makedirs(self.temp_dir)
        self._add_pattern(self.upstream_db, "Alpha", "UPDATED mechanism with more detail")
        self._add_pattern(self.user_db, "Alpha", "Original mechanism")
        self._add_pattern(
            self.user_db,
            "UserX",
            mechanism="Uses {{alpha}}",
            deps={"references": {"alpha": "sema:Alpha#mh:SHA-256:" + "a" * 64}},
        )

        userx_before = self._sema_id(self.user_db, "UserX")
        result = update_db()

        self.assertTrue(result["success"])
        userx_after = self._sema_id(self.user_db, "UserX")
        self.assertIsNotNone(userx_before)
        self.assertIsNotNone(userx_after)
        self.assertNotEqual(
            userx_before,
            userx_after,
            "UserX's hash should change because Alpha's hash changed",
        )
        mismatches = self._run_hash_validity(self.user_db)
        self.assertEqual(mismatches, [], f"Hash validity failed: {mismatches}")

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_T3_diamond_dependency(self, mock_bundled_check, mock_bundled, mock_db):
        """Top→Left, Top→Right, Left→Bottom, Right→Bottom. Pull, verify hash validity."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add_pattern(self.upstream_db, "Bottom", "Leaf of the diamond")
        self._add_pattern(
            self.upstream_db,
            "Left",
            mechanism="Uses {{bottom}}",
            deps={"references": {"bottom": "sema:Bottom#mh:SHA-256:" + "a" * 64}},
        )
        self._add_pattern(
            self.upstream_db,
            "Right",
            mechanism="Uses {{bottom}}",
            deps={"references": {"bottom": "sema:Bottom#mh:SHA-256:" + "a" * 64}},
        )
        self._add_pattern(
            self.upstream_db,
            "Top",
            mechanism="Uses {{left}} and {{right}}",
            deps={
                "references": {
                    "left": "sema:Left#mh:SHA-256:" + "b" * 64,
                    "right": "sema:Right#mh:SHA-256:" + "c" * 64,
                }
            },
        )
        GraphStore(self.user_db)

        result = update_db()

        self.assertTrue(result["success"])
        mismatches = self._run_hash_validity(self.user_db)
        self.assertEqual(mismatches, [], f"Diamond hash validity: {mismatches}")

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_T5_idempotence(self, mock_bundled_check, mock_bundled, mock_db):
        """Pulling twice produces identical sema_ids."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add_pattern(self.upstream_db, "Alpha")
        self._add_pattern(
            self.upstream_db,
            "Beta",
            mechanism="Uses {{alpha}}",
            deps={"references": {"alpha": "sema:Alpha#mh:SHA-256:" + "a" * 64}},
        )
        GraphStore(self.user_db)

        self.assertTrue(update_db()["success"])
        first_ids = {h: self._sema_id(self.user_db, h) for h in self._get_handles(self.user_db)}

        self.assertTrue(update_db()["success"])
        second_ids = {h: self._sema_id(self.user_db, h) for h in self._get_handles(self.user_db)}

        self.assertEqual(first_ids, second_ids, "Pull should be idempotent")

    # ---------- Priority 2: edge cases ----------

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_T6_empty_source(self, mock_bundled_check, mock_bundled, mock_db):
        """Pulling from an empty upstream is a no-op."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        GraphStore(self.upstream_db)
        self._add_pattern(self.user_db, "Alpha")

        result = update_db()

        self.assertTrue(result["success"])
        self.assertEqual(self._get_handles(self.user_db), {"Alpha"})

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_T7_empty_target(self, mock_bundled_check, mock_bundled, mock_db):
        """Pulling into an empty target acts like a full install."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add_pattern(self.upstream_db, "Alpha")
        self._add_pattern(self.upstream_db, "Beta")
        GraphStore(self.user_db)

        result = update_db()

        self.assertTrue(result["success"])
        self.assertEqual(self._get_handles(self.user_db), {"Alpha", "Beta"})

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_T10_deep_chain(self, mock_bundled_check, mock_bundled, mock_db):
        """10-level dependency chain A0→A1→...→A9 cascades correctly."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add_pattern(self.upstream_db, "A0", "Bottom of chain")
        for i in range(1, 10):
            self._add_pattern(
                self.upstream_db,
                f"A{i}",
                mechanism=f"Uses {{{{a{i - 1}}}}}",
                deps={"references": {f"a{i - 1}": f"sema:A{i - 1}#mh:SHA-256:" + "a" * 64}},
            )
        GraphStore(self.user_db)

        result = update_db()

        self.assertTrue(result["success"])
        self.assertEqual(len(self._get_handles(self.user_db)), 10)
        mismatches = self._run_hash_validity(self.user_db)
        self.assertEqual(mismatches, [], f"Deep chain hash validity: {mismatches}")

    # ---------- Priority 3: field preservation ----------

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_T12_semantic_fields_preserved(self, mock_bundled_check, mock_bundled, mock_db):
        """All semantic fields survive the pull round-trip."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        store = GraphStore(self.upstream_db)
        store.add_pattern(
            {
                "handle": "RichPattern",
                "mechanism": "Full mechanism text",
                "gloss": "Full gloss",
                "invariants": ["Invariant 1", "Invariant 2"],
                "preconditions": ["Pre 1"],
                "postconditions": ["Post 1"],
                "failure_modes": ["Mode A", "Mode B"],
                "_meta": {
                    "path": ["Infrastructure", "Primitives"],
                    "ring": 0,
                    "tier": 1,
                },
            }
        )
        GraphStore(self.user_db)

        result = update_db()

        self.assertTrue(result["success"])
        target_store = GraphStore(self.user_db)
        for _, data in target_store.get_nodes_by_type(NodeType.PATTERN):
            if data.get("text") == "RichPattern":
                meta = data.get("metadata", {})
                p = meta.get("pattern", {})
                self.assertEqual(p.get("mechanism"), "Full mechanism text")
                self.assertEqual(p.get("gloss"), "Full gloss")
                self.assertEqual(p.get("invariants"), ["Invariant 1", "Invariant 2"])
                self.assertEqual(p.get("preconditions"), ["Pre 1"])
                self.assertEqual(p.get("postconditions"), ["Post 1"])
                self.assertEqual(p.get("failure_modes"), ["Mode A", "Mode B"])
                return
        self.fail("RichPattern not found after pull")

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_user_pattern_hash_unchanged_when_no_upstream_dep(
        self, mock_bundled_check, mock_bundled, mock_db
    ):
        """User pattern that doesn't depend on anything upstream keeps same hash after pull."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add_pattern(self.upstream_db, "Alpha")
        self._add_pattern(self.user_db, "Alpha")
        self._add_pattern(self.user_db, "Standalone", "Self-contained, no deps")

        before_id = self._sema_id(self.user_db, "Standalone")

        result = update_db()

        self.assertTrue(result["success"])
        after_id = self._sema_id(self.user_db, "Standalone")
        self.assertEqual(
            before_id,
            after_id,
            "Standalone user pattern hash must not change after pull",
        )

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_user_removed_dep_restored_from_upstream(
        self, mock_bundled_check, mock_bundled, mock_db
    ):
        """User removed an upstream pattern. New upstream has something that depends on it.
        Pull should re-add the removed pattern and successfully mint the dependent."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add_pattern(self.upstream_db, "Foundation", "Foundational pattern")
        self._add_pattern(
            self.upstream_db,
            "Building",
            mechanism="Uses {{foundation}}",
            deps={"references": {"foundation": "sema:Foundation#mh:SHA-256:" + "a" * 64}},
        )
        self._add_pattern(self.user_db, "Alpha")

        result = update_db()

        self.assertTrue(result["success"])
        handles = self._get_handles(self.user_db)
        self.assertIn("Foundation", handles)
        self.assertIn("Building", handles)
        self.assertIn("Alpha", handles)

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_T13_caution_field_preserved(self, mock_bundled_check, mock_bundled, mock_db):
        """Unhashed _meta.caution survives the pull."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        store = GraphStore(self.upstream_db)
        store.add_pattern(
            {
                "handle": "CautionPattern",
                "mechanism": "Test mechanism",
                "gloss": "Test",
                "_meta": {
                    "path": ["Infrastructure", "Primitives"],
                    "ring": 0,
                    "tier": 1,
                    "caution": "This is a test caution notice",
                },
            }
        )
        GraphStore(self.user_db)

        result = update_db()

        self.assertTrue(result["success"])
        target_store = GraphStore(self.user_db)
        for _, data in target_store.get_nodes_by_type(NodeType.PATTERN):
            if data.get("text") == "CautionPattern":
                meta = data.get("metadata", {})
                p = meta.get("pattern", {})
                self.assertEqual(
                    p.get("_meta", {}).get("caution"),
                    "This is a test caution notice",
                )
                return
        self.fail("CautionPattern not found after pull")


class TestPullRealVocabulary(unittest.TestCase):
    """Test pull against the actual 427-pattern bundled vocabulary."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.user_db = os.path.join(self.temp_dir, "user.db")
        from pathlib import Path

        self.repo_db = str(Path(__file__).resolve().parents[4] / "data" / "taxonomy.db")
        if not os.path.exists(self.repo_db):
            self.skipTest(f"Repo DB not found at {self.repo_db}")

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_T4_real_vocabulary_pull(self, mock_bundled_check, mock_bundled, mock_db):
        """Pull the actual 427-pattern vocabulary into a fresh DB, verify hash validity."""
        from sema.core.hashing import generate_sema_hash

        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.repo_db
        mock_bundled_check.return_value = False

        GraphStore(self.user_db)

        result = update_db()

        self.assertTrue(result["success"], "Pull failed on real vocabulary")

        store = GraphStore(self.user_db)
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

        self.assertGreaterEqual(len(patterns), 400, f"Only {len(patterns)} patterns pulled")

        stored = {}
        for h, p in patterns.items():
            sid = p.get("sema_id", "")
            if "#mh:SHA-256:" in sid:
                stored[h] = sid.split("#mh:SHA-256:")[1]

        def lookup(h):
            return stored.get(h)

        mismatches = []
        for h, p in patterns.items():
            if h not in stored:
                continue
            computed = generate_sema_hash(p, lookup, canonicalization=store.canonicalization)[
                "hash"
            ]
            if computed != stored[h]:
                mismatches.append(h)

        self.assertEqual(
            mismatches,
            [],
            f"{len(mismatches)} patterns have invalid hashes after pull: {mismatches[:5]}",
        )


class TestPullEdgeCases(unittest.TestCase):
    """Tests for the design issues Gemini Deep Think flagged."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.upstream_db = os.path.join(self.temp_dir, "upstream.db")
        self.user_db = os.path.join(self.temp_dir, "user.db")

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _add(self, db, handle, mechanism="Test mechanism", **kwargs):
        store = GraphStore(db)
        pattern = {
            "handle": handle,
            "mechanism": mechanism,
            "gloss": kwargs.get("gloss", f"Gloss for {handle}"),
            "_meta": {
                "path": [
                    kwargs.get("layer", "Infrastructure"),
                    kwargs.get("category", "Primitives"),
                ],
                "ring": 0,
                "tier": 1,
                **kwargs.get("meta_extra", {}),
            },
        }
        if "deps" in kwargs:
            pattern["dependencies"] = kwargs["deps"]
        store.add_pattern(pattern)

    def _pattern(self, db, handle):
        store = GraphStore(db)
        for _, data in store.get_nodes_by_type(NodeType.PATTERN):
            if data.get("text") == handle:
                meta = data.get("metadata", {})
                return meta.get("pattern", {}) or {}
        return {}

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_alias_round_trip(self, mock_bundled_check, mock_bundled, mock_db):
        """Custom aliases (not snake_case of handle) survive a pull round-trip.

        Author writes `{"my_alias": "RefTarget"}` and references {{my_alias}}
        in the mechanism. After pull, the alias must still be `my_alias`,
        not regenerated as `ref_target`.
        """
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add(self.upstream_db, "RefTarget")
        self._add(
            self.upstream_db,
            "Source",
            mechanism="Uses {{my_alias}}",
            deps={"references": {"my_alias": "RefTarget"}},
        )
        GraphStore(self.user_db)

        result = update_db()
        self.assertTrue(result["success"])

        store = GraphStore(self.user_db)
        deps = store.get_dependencies_from_edges("Source")
        self.assertIn("my_alias", deps.get("references", {}))
        self.assertNotIn("ref_target", deps.get("references", {}))

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_multi_edge_same_target(self, mock_bundled_check, mock_bundled, mock_db):
        """Pattern with both `accepts` and `yields` of the same target preserves both edges.

        DiGraph would silently collapse to one edge, breaking the pattern's
        identity (Merkle hash). MultiDiGraph keeps both.
        """
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add(self.upstream_db, "Task")
        self._add(
            self.upstream_db,
            "Transformer",
            mechanism="Reads {{input}} and writes {{output}}",
            deps={
                "accepts": {"input": "Task"},
                "yields": {"output": "Task"},
            },
        )
        GraphStore(self.user_db)

        result = update_db()
        self.assertTrue(result["success"])

        store = GraphStore(self.user_db)
        deps = store.get_dependencies_from_edges("Transformer")
        self.assertIn("input", deps.get("accepts", {}))
        self.assertIn("output", deps.get("yields", {}))

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_meta_overlay_preserved_on_update(self, mock_bundled_check, mock_bundled, mock_db):
        """User's local _meta.caution survives an upstream content update.

        Upstream changes the mechanism; user has set a local caution. After
        pull, mechanism is updated AND the user's caution is intact.
        """
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add(self.upstream_db, "Foo", "v1 mechanism")
        self._add(
            self.user_db,
            "Foo",
            "v1 mechanism",
            meta_extra={"caution": "user-set-warning"},
        )

        # Now upstream evolves
        self._add(self.upstream_db, "Foo", "v2 UPDATED mechanism")

        result = update_db()
        self.assertTrue(result["success"])

        p = self._pattern(self.user_db, "Foo")
        self.assertIn("UPDATED", p.get("mechanism", ""))
        self.assertEqual(p.get("_meta", {}).get("caution"), "user-set-warning")

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_mid_pull_failure_rollback(self, mock_bundled_check, mock_bundled, mock_db):
        """If a pattern fails mid-pull, target DB is restored from backup."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add(self.upstream_db, "Alpha")
        self._add(self.upstream_db, "Beta")
        self._add(self.user_db, "Original")

        # Patch mint_pattern to fail on the second call
        from sema.core.mint import MintResult

        call_count = {"n": 0}
        original_mint = __import__("sema.core.mint", fromlist=["mint_pattern"]).mint_pattern

        def flaky_mint(pattern, store, **kwargs):
            call_count["n"] += 1
            if call_count["n"] >= 2:
                return MintResult(
                    success=False,
                    handle=pattern.get("handle", ""),
                    errors=["simulated failure"],
                )
            return original_mint(pattern, store, **kwargs)

        with patch("sema.core.mint.mint_pattern", side_effect=flaky_mint):
            result = update_db()

        self.assertFalse(result["success"], "Pull should fail")
        # User DB should still contain its original pattern, no upstream patterns
        handles = {
            data["text"] for _, data in GraphStore(self.user_db).get_nodes_by_type(NodeType.PATTERN)
        }
        self.assertIn("Original", handles)
        # Backup file should be cleaned up after restore
        self.assertFalse(os.path.exists(self.user_db + ".pull_bak"))

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_fast_path_skip_when_unchanged(self, mock_bundled_check, mock_bundled, mock_db):
        """When upstream sema_id matches target sema_id, no mint happens.

        Trick: patch mint_pattern to fail. If pull skips correctly, mint
        is never called and pull succeeds; if it doesn't skip, pull fails.
        """
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add(self.upstream_db, "Same")
        # User has the identical pattern (same content => same hash)
        self._add(self.user_db, "Same")

        from sema.core.mint import MintResult

        with patch(
            "sema.core.mint.mint_pattern",
            return_value=MintResult(success=False, handle="x", errors=["should not run"]),
        ):
            result = update_db()

        self.assertTrue(result["success"], "Pull should skip identical patterns via fast-path")


class TestTaxonomyOverlay(unittest.TestCase):
    """The paper's 'Mutable Overlay' semantics: upstream owns layer/category/tier/ring;
    user owns caution/related. Pull must propagate upstream taxonomy reorganizations
    even though they don't change the sema_id (since _meta is unhashed)."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.upstream_db = os.path.join(self.temp_dir, "upstream.db")
        self.user_db = os.path.join(self.temp_dir, "user.db")

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _add(self, db, handle, mechanism="Test", **kwargs):
        store = GraphStore(db)
        pattern = {
            "handle": handle,
            "mechanism": mechanism,
            "gloss": kwargs.get("gloss", f"Gloss for {handle}"),
            "_meta": {
                "path": [
                    kwargs.get("layer", "Infrastructure"),
                    kwargs.get("category", "Primitives"),
                ],
                "ring": kwargs.get("ring", 0),
                "tier": kwargs.get("tier", 1),
                **kwargs.get("meta_extra", {}),
            },
        }
        store.add_pattern(pattern)

    def _pattern_meta(self, db, handle):
        store = GraphStore(db)
        for _, data in store.get_nodes_by_type(NodeType.PATTERN):
            if data.get("text") == handle:
                meta = data.get("metadata", {})
                p = meta.get("pattern", {}) or {}
                return p.get("_meta", {})
        return {}

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_upstream_taxonomy_change_propagates_despite_same_hash(
        self, mock_bundled_check, mock_bundled, mock_db
    ):
        """Upstream re-categorizes a pattern (Physics → Society). Same content,
        same sema_id. Pull must NOT skip via fast-path — it must propagate
        the new layer/category to the user's DB."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        # Both DBs start with Foo as Physics/Time
        self._add(self.upstream_db, "Foo", layer="Physics", category="Time")
        self._add(self.user_db, "Foo", layer="Physics", category="Time")

        # Upstream re-categorizes to Society/Protocols (sema_id unchanged)
        self._add(self.upstream_db, "Foo", layer="Society", category="Protocols")

        preview = update_db(dry_run=True)
        self.assertEqual(preview["updated"], ["Foo"])
        result = update_db()
        self.assertTrue(result["success"])

        meta = self._pattern_meta(self.user_db, "Foo")
        self.assertEqual(
            meta.get("path"),
            ["Society", "Protocols"],
            "User's path must reflect upstream re-categorization",
        )

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_user_caution_survives_upstream_taxonomy_update(
        self, mock_bundled_check, mock_bundled, mock_db
    ):
        """Combined: upstream changes layer; user has local caution. After pull:
        - layer updated from upstream
        - caution preserved from user
        """
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add(self.upstream_db, "Foo", layer="Mind", category="Strategy")
        self._add(
            self.user_db,
            "Foo",
            layer="Mind",
            category="Strategy",
            meta_extra={"caution": "user note"},
        )
        self._add(self.upstream_db, "Foo", layer="Society", category="Protocols")

        update_db()

        meta = self._pattern_meta(self.user_db, "Foo")
        self.assertEqual(meta.get("path"), ["Society", "Protocols"])
        self.assertEqual(meta.get("caution"), "user note")

    def test_promoted_related_link_does_not_break_pull_or_restore_stale_duplicates(self):
        """A 0.11.0 annotation can duplicate an upstream dependency (Retry → Backoff)."""
        for db in (self.upstream_db, self.user_db):
            self._add(db, "Backoff")
        previous = "sema:Backoff#mh:SHA-256:" + "a" * 64
        self._add(
            self.user_db,
            "Retry",
            meta_extra={
                "related": [previous, "Backoff#1234", "Delay#5678", "MyLocalNote#abcd"],
                "caution": "check the cost first",
            },
        )
        upstream = GraphStore(self.upstream_db)
        result = upstream.add_pattern(
            {
                "handle": "Retry",
                "gloss": "Try again",
                "mechanism": "Use {{backoff}} before trying again.",
                "dependencies": {"composes_with": {"backoff": "Backoff"}},
                "_meta": {**self._pattern_meta(self.upstream_db, "Backoff"), "related": ["Delay"]},
            }
        )
        self.assertTrue(result["success"], result)
        with patch("sema.cli.main.get_default_db_path", return_value=self.user_db):
            preview = update_db(source=self.upstream_db, dry_run=True)
            self.assertIn(previous, self._pattern_meta(self.user_db, "Retry")["related"])
            applied = update_db(source=self.upstream_db, verify=True)
            self.assertTrue(applied["success"], applied)
            self.assertEqual(preview["updated"], applied["updated"])
            self.assertEqual(applied["updated"], ["Retry"])
            meta = self._pattern_meta(self.user_db, "Retry")
            self.assertEqual(meta["related"], ["Delay", "MyLocalNote#abcd"])
            self.assertEqual(meta["caution"], "check the cost first")
            self.assertEqual(
                GraphStore(self.user_db).get_pattern_hash("Retry"),
                upstream.get_pattern_hash("Retry"),
            )
            again = update_db(source=self.upstream_db)
            self.assertTrue(again["success"], again)
            self.assertEqual(again["updated"], [])
            for response in (preview, applied, again):
                self.assertEqual(
                    response["annotation_differences"], {"caution": ["Retry"], "related": ["Retry"]}
                )

    def test_a_hint_in_the_source_that_repeats_a_dependency_is_left_out(self):
        """Three cards of 0.11.0 have one. A pull takes them as an installation does."""
        self._add(self.upstream_db, "Backoff")
        self._add(self.user_db, "Retry", meta_extra={"related": ["MyNote"]})
        source = GraphStore(self.upstream_db)
        # Validation refuses this pair in a new card. A low-level write bypasses it.
        stored = source.add_pattern(
            {
                "handle": "Retry",
                "gloss": "Try again",
                "mechanism": "Wait for {{backoff}}.",
                "dependencies": {"references": {"backoff": "Backoff"}},
                "_meta": {
                    **self._pattern_meta(self.upstream_db, "Backoff"),
                    "related": ["Backoff", "Delay"],
                },
            }
        )
        self.assertTrue(stored["success"], stored)
        with patch("sema.cli.main.get_default_db_path", return_value=self.user_db):
            result = update_db(source=self.upstream_db, verify=True)
        self.assertTrue(result["success"], result)
        self.assertEqual(self._pattern_meta(self.user_db, "Retry")["related"], ["Delay", "MyNote"])
        local = GraphStore(self.user_db)
        self.assertEqual(local.get_pattern_hash("Retry"), source.get_pattern_hash("Retry"))
        self.assertEqual(
            local.get_dependencies_from_edges("Retry"),
            source.get_dependencies_from_edges("Retry"),
        )

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_user_layer_override_loses_to_upstream(self, mock_bundled_check, mock_bundled, mock_db):
        """If a user manually changed _meta.layer locally, pull replaces it
        with upstream's value. Layer is upstream-owned; only caution/related
        are user-owned. Documents the intentional behavior."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add(self.upstream_db, "Foo", layer="Society", category="Protocols")
        self._add(self.user_db, "Foo", layer="Mind", category="Strategy")  # user moved it

        update_db()

        meta = self._pattern_meta(self.user_db, "Foo")
        self.assertEqual(
            meta.get("path"),
            ["Society", "Protocols"],
            "User's local path override must be reverted to upstream",
        )


class TestMergeNodesMultiEdge(unittest.TestCase):
    """merge_nodes must dedupe by (edge_type, alias) not just edge_type.
    Otherwise parallel edges with distinct aliases collapse to one."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "merge.db")

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_merge_preserves_parallel_aliases(self):
        """Two ACCEPTS edges with different aliases survive a node merge."""
        from sema.taxonomy_graph.graph_store import EdgeType

        store = GraphStore(self.db_path)
        src = store.create_node(NodeType.PATTERN, "Source")
        tgt_keep = store.create_node(NodeType.PATTERN, "Keep")
        tgt_remove = store.create_node(NodeType.PATTERN, "Remove")

        # Two parallel ACCEPTS edges to the remove-node, different aliases
        store.create_edge(src, tgt_remove, EdgeType.ACCEPTS, alias="task1")
        store.create_edge(src, tgt_remove, EdgeType.ACCEPTS, alias="task2")

        ok = store.merge_nodes(tgt_keep, tgt_remove)
        self.assertTrue(ok)

        # Both aliases must appear on the surviving edges
        edges_kept = store._edges_between(src, tgt_keep)
        aliases = {e.get("alias") for e in edges_kept if e.get("edge_type") == EdgeType.ACCEPTS}
        self.assertEqual(
            aliases,
            {"task1", "task2"},
            "merge_nodes must preserve distinct aliases on parallel edges",
        )


class TestExclusionList(unittest.TestCase):
    """Pull respects ~/.config/sema/excluded and --exclude flag.

    A user who deletes a pattern can opt-out of having pull re-add it
    on the next sync, by listing the handle.
    """

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.upstream_db = os.path.join(self.temp_dir, "upstream.db")
        self.user_db = os.path.join(self.temp_dir, "user.db")

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _add(self, db, handle, mechanism="Test"):
        store = GraphStore(db)
        store.add_pattern(
            {
                "handle": handle,
                "mechanism": mechanism,
                "gloss": handle,
                "_meta": {
                    "path": ["Infrastructure", "Primitives"],
                    "ring": 0,
                    "tier": 1,
                },
            }
        )

    def _handles(self, db):
        return {
            data["text"]
            for _, data in GraphStore(db).get_nodes_by_type(NodeType.PATTERN)
            if data.get("text")
        }

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_exclude_arg_skips_handle(self, mock_bundled_check, mock_bundled, mock_db):
        """An --exclude arg prevents pull from re-adding the handle."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add(self.upstream_db, "Alpha")
        self._add(self.upstream_db, "Beta")
        # User has only Beta locally (deleted Alpha or never had it)
        self._add(self.user_db, "Beta")

        result = update_db(exclude=["Alpha"])

        self.assertTrue(result["success"])
        handles = self._handles(self.user_db)
        self.assertNotIn("Alpha", handles, "Alpha was excluded; must not be re-added")
        self.assertIn("Beta", handles)

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_exclusion_file_skips_handle(self, mock_bundled_check, mock_bundled, mock_db):
        """A handle in ~/.config/sema/excluded is skipped."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add(self.upstream_db, "Alpha")
        self._add(self.upstream_db, "Beta")
        self._add(self.user_db, "Beta")

        # Patch _load_exclusions to simulate the file
        with patch("sema.cli.main._load_exclusions", return_value={"Alpha"}):
            result = update_db()

        self.assertTrue(result["success"])
        self.assertNotIn("Alpha", self._handles(self.user_db))

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_exclusion_file_and_arg_combine(self, mock_bundled_check, mock_bundled, mock_db):
        """File exclusions and --exclude args are unioned."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        for h in ("Alpha", "Beta", "Gamma"):
            self._add(self.upstream_db, h)
        # Empty user DB

        with patch("sema.cli.main._load_exclusions", return_value={"Alpha"}):
            update_db(exclude=["Beta"])

        handles = self._handles(self.user_db)
        self.assertNotIn("Alpha", handles)
        self.assertNotIn("Beta", handles)
        self.assertIn("Gamma", handles)

    def test_exclusion_file_format(self):
        """_load_exclusions correctly parses comments and blank lines."""
        from sema.cli.main import _load_exclusions

        with tempfile.TemporaryDirectory() as tmp:
            cfg_dir = os.path.join(tmp, ".config", "sema")
            os.makedirs(cfg_dir)
            with open(os.path.join(cfg_dir, "excluded"), "w") as f:
                f.write("# This is a comment\n")
                f.write("\n")
                f.write("Alpha\n")
                f.write("Beta # inline comment\n")
                f.write("   Gamma   \n")
            with patch("pathlib.Path.home", return_value=__import__("pathlib").Path(tmp)):
                # Ensure XDG_CONFIG_HOME isn't set (would override Path.home)
                with patch.dict(os.environ, {}, clear=False) as _:
                    os.environ.pop("XDG_CONFIG_HOME", None)
                    result = _load_exclusions()
            self.assertEqual(result, {"Alpha", "Beta", "Gamma"})

    def test_exclusion_file_xdg_config_home(self):
        """Honor $XDG_CONFIG_HOME when set."""
        from sema.cli.main import _load_exclusions

        with tempfile.TemporaryDirectory() as tmp:
            cfg_dir = os.path.join(tmp, "sema")
            os.makedirs(cfg_dir)
            with open(os.path.join(cfg_dir, "excluded"), "w") as f:
                f.write("XdgPattern\n")
            with patch.dict(os.environ, {"XDG_CONFIG_HOME": tmp}):
                result = _load_exclusions()
            self.assertEqual(result, {"XdgPattern"})

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_transitive_exclusion_prevents_abort(self, mock_bundled_check, mock_bundled, mock_db):
        """If Alpha is excluded AND missing locally, Beta (which depends on
        Alpha) must be safely auto-skipped to prevent the whole pull from
        aborting via transaction rollback."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add(self.upstream_db, "Alpha")
        # Beta depends on Alpha
        store = GraphStore(self.upstream_db)
        store.add_pattern(
            {
                "handle": "Beta",
                "mechanism": "Uses {{a}}",
                "gloss": "Beta",
                "_meta": {
                    "path": ["Infrastructure", "Primitives"],
                    "ring": 0,
                    "tier": 1,
                },
                "dependencies": {"references": {"a": "Alpha"}},
            }
        )
        # Gamma is unrelated, should succeed
        self._add(self.upstream_db, "Gamma")

        # User has nothing locally
        GraphStore(self.user_db)

        result = update_db(exclude=["Alpha"])

        self.assertTrue(result["success"], "Pull must not abort when an excluded dep cascades")
        handles = self._handles(self.user_db)
        self.assertNotIn("Alpha", handles)
        self.assertNotIn("Beta", handles, "Beta needs missing Alpha and must be auto-skipped")
        self.assertIn("Gamma", handles, "Unrelated patterns still succeed")

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_extends_exclusion_prevents_abort(self, mock_bundled_check, mock_bundled, mock_db):
        """An excluded parent also auto-skips its extending child."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        # Keep this regression test independent of the process-wide embedding
        # cache, which may be read-only or contain different warmed entries.
        with patch(
            "sema.taxonomy_graph.embedding_service.EmbeddingService.get_embedding",
            return_value=np.zeros(384, dtype=np.float32),
        ):
            self._add(self.upstream_db, "Parent")
            store = GraphStore(self.upstream_db)
            parent_hash = store.get_pattern_hash("Parent")
            store.add_pattern(
                {
                    "handle": "Child",
                    "mechanism": "A specialised child.",
                    "gloss": "Child",
                    "extends": f"sema:Parent#mh:SHA-256:{parent_hash}",
                    "_meta": {
                        "path": ["Infrastructure", "Primitives"],
                        "ring": 0,
                        "tier": 1,
                    },
                }
            )
            self._add(self.upstream_db, "Unrelated")
            GraphStore(self.user_db)

            result = update_db(exclude=["Parent"])

        self.assertTrue(result["success"])
        handles = self._handles(self.user_db)
        self.assertNotIn("Parent", handles)
        self.assertNotIn("Child", handles)
        self.assertIn("Unrelated", handles)

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_exclusion_acts_as_version_pin(self, mock_bundled_check, mock_bundled, mock_db):
        """Emergent feature: if Alpha is excluded BUT exists locally, dependents
        link to the local frozen Alpha. Excluding without deleting = version pin."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        # Upstream has v2 of Alpha
        self._add(self.upstream_db, "Alpha", "v2 upstream")
        store = GraphStore(self.upstream_db)
        store.add_pattern(
            {
                "handle": "Beta",
                "mechanism": "Uses {{a}}",
                "gloss": "Beta",
                "_meta": {
                    "path": ["Infrastructure", "Primitives"],
                    "ring": 0,
                    "tier": 1,
                },
                "dependencies": {"references": {"a": "Alpha"}},
            }
        )

        # User has v1 of Alpha frozen locally
        self._add(self.user_db, "Alpha", "v1 frozen")

        result = update_db(exclude=["Alpha"])

        self.assertTrue(result["success"])
        handles = self._handles(self.user_db)
        self.assertIn("Alpha", handles)
        self.assertIn("Beta", handles, "Beta links to local frozen Alpha")

        # Verify Alpha was NOT overwritten — version pin worked
        store = GraphStore(self.user_db)
        for _, data in store.get_nodes_by_type(NodeType.PATTERN):
            if data.get("text") == "Alpha":
                p = data.get("metadata", {}).get("pattern", {})
                self.assertEqual(
                    p.get("mechanism"),
                    "v1 frozen",
                    "Local Alpha must not be overwritten by upstream v2",
                )
                return
        self.fail("Alpha not found")


class TestRecovery(unittest.TestCase):
    """Pre-pull snapshot retention and --undo restore."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.upstream_db = os.path.join(self.temp_dir, "upstream.db")
        self.user_db = os.path.join(self.temp_dir, "user.db")

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _add(self, db, handle, mechanism="Test"):
        store = GraphStore(db)
        store.add_pattern(
            {
                "handle": handle,
                "mechanism": mechanism,
                "gloss": handle,
                "_meta": {
                    "path": ["Infrastructure", "Primitives"],
                    "ring": 0,
                    "tier": 1,
                },
            }
        )

    def _handles(self, db):
        return {
            data["text"]
            for _, data in GraphStore(db).get_nodes_by_type(NodeType.PATTERN)
            if data.get("text")
        }

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_successful_pull_keeps_snapshot(self, mock_bundled_check, mock_bundled, mock_db):
        """After a pull that changes something, .pull_previous exists."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "OldPattern")  # ensure change: Alpha added

        update_db()

        self.assertTrue(os.path.exists(self.user_db + ".pull_previous"))
        self.assertFalse(os.path.exists(self.user_db + ".pull_bak"))

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_noop_pull_does_not_overwrite_snapshot(self, mock_bundled_check, mock_bundled, mock_db):
        """Critical: running pull twice must NOT erase the real safety net.
        Second pull (all skipped via fast-path) must preserve the snapshot
        created by the first pull."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "Legacy")

        # First pull: Alpha gets added, snapshot of (Legacy only) is saved
        update_db()
        first_snapshot = self.user_db + ".pull_previous"
        self.assertTrue(os.path.exists(first_snapshot))
        size_after_first = os.path.getsize(first_snapshot)

        # Second pull: no changes. Must NOT overwrite.
        update_db()
        self.assertTrue(os.path.exists(first_snapshot), "Snapshot erased by no-op pull")
        self.assertEqual(
            os.path.getsize(first_snapshot),
            size_after_first,
            "Snapshot was overwritten by no-op pull",
        )

        # And verify the snapshot still represents the pre-first-pull state
        # (only Legacy, no Alpha)
        snap_handles = self._handles(first_snapshot)
        self.assertEqual(snap_handles, {"Legacy"})

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_undo_restores_via_sqlite_backup(self, mock_bundled_check, mock_bundled, mock_db):
        """--undo restores the active DB to the pre-pull snapshot."""
        from sema.cli.main import undo_pull

        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "OnlyMine")

        # Pre-pull state has only OnlyMine
        update_db()
        post_pull_handles = self._handles(self.user_db)
        self.assertIn("Alpha", post_pull_handles)
        self.assertIn("OnlyMine", post_pull_handles)

        # Undo
        self.assertTrue(undo_pull())

        restored = self._handles(self.user_db)
        self.assertEqual(restored, {"OnlyMine"}, "Undo must restore pre-pull state")
        # Snapshot consumed
        self.assertFalse(os.path.exists(self.user_db + ".pull_previous"))

    @patch("sema.cli.main.get_default_db_path")
    def test_undo_without_snapshot_fails_cleanly(self, mock_db):
        """--undo with no snapshot reports clearly and returns False."""
        from sema.cli.main import undo_pull

        mock_db.return_value = self.user_db
        GraphStore(self.user_db)  # create empty DB

        self.assertFalse(undo_pull())

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_stranded_backup_aborts_next_pull(self, mock_bundled_check, mock_bundled, mock_db):
        """A stranded .pull_bak indicates a prior catastrophic rollback failure.
        The next pull must NOT overwrite it (that would destroy the user's
        only recoverable state). It must abort and warn."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "OldPattern")

        # Simulate a stranded backup from a prior catastrophic failure.
        # Touch an empty file — the abort check only inspects existence,
        # so we don't need a real DB copy here.
        backup_path = self.user_db + ".pull_bak"
        open(backup_path, "w").close()
        self.assertTrue(os.path.exists(backup_path))
        pre_size = os.path.getsize(backup_path)

        result = update_db()

        self.assertFalse(result["success"], "Pull must refuse when a stranded backup exists")
        # Stranded backup must be preserved untouched
        self.assertTrue(os.path.exists(backup_path))
        self.assertEqual(
            os.path.getsize(backup_path), pre_size, "Stranded backup was modified — data loss risk"
        )

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_an_interrupted_write_is_rolled_back(self, mock_bundled_check, mock_bundled, mock_db):
        """Ctrl+C can land between a write and its commit. That connection still holds
        the lock when the pull restores the database."""
        import sqlite3

        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False
        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "OnlyMine")

        class Interrupted(sqlite3.Connection):
            def commit(self):
                if self.in_transaction:
                    raise KeyboardInterrupt

        def connect(store):
            return sqlite3.connect(store.db_path, factory=Interrupted)

        with patch.object(GraphStore, "_connect", connect):
            result = update_db()

        self.assertIn("interrupted", result["error"])
        self.assertEqual(self._handles(self.user_db), {"OnlyMine"})
        self.assertFalse(os.path.exists(self.user_db + ".pull_bak"))

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_undo_restores_the_state_before_a_killed_pull(
        self, mock_bundled_check, mock_bundled, mock_db
    ):
        from sema.cli.main import undo_pull

        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False
        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "Oldest")
        self.assertTrue(update_db()["success"])
        self._add(self.user_db, "Newer")

        # The next pull is killed after its first word.
        shutil.copy(self.user_db, self.user_db + ".pull_bak")
        self._add(self.user_db, "Beta")
        self._add(self.upstream_db, "Beta")
        refused = update_db()
        self.assertFalse(refused["success"])
        self.assertIn("sema pull --undo", refused["error"])
        # 0.11.0 holds no lock between its writes. An undo in the middle would mix two states.
        self.assertIn("still running", refused["error"])

        self.assertTrue(undo_pull())
        self.assertEqual(self._handles(self.user_db), {"Oldest", "Alpha", "Newer"})
        self.assertTrue(update_db()["success"])
        self.assertEqual(self._handles(self.user_db), {"Oldest", "Alpha", "Newer", "Beta"})

    @patch("sema.cli.main.get_default_db_path")
    def test_an_unfinished_snapshot_never_replaces_the_database(self, mock_db):
        from sema.cli.main import undo_pull

        mock_db.return_value = self.user_db
        self._add(self.user_db, "OnlyMine")
        open(self.user_db + ".pull_bak", "w").close()
        self.assertFalse(undo_pull())
        self.assertEqual(self._handles(self.user_db), {"OnlyMine"})

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_locked_db_does_not_strand_backup(self, mock_bundled_check, mock_bundled, mock_db):
        """If the initial sqlite3.backup() fails (e.g. target DB locked by
        another agent), the partial 0-byte .pull_bak file must be cleaned
        up — otherwise the next pull will mistake it for a stranded backup
        from a catastrophic rollback failure and refuse to proceed."""
        import sqlite3 as _sqlite3

        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "OldPattern")

        backup_path = self.user_db + ".pull_bak"
        self.assertFalse(os.path.exists(backup_path))

        # sqlite3.Connection is an immutable C type — can't monkeypatch
        # `.backup` directly. Wrap _sqlite3.connect so the source-side
        # connection raises on backup(), simulating a locked DB.
        original_connect = _sqlite3.connect
        target_db = self.user_db

        class FailingBackupConn(_sqlite3.Connection):
            def backup(self, *args, **kwargs):
                raise _sqlite3.OperationalError("database is locked")

        def fake_connect(path, *args, **kwargs):
            if path == target_db and "factory" not in kwargs:
                kwargs["factory"] = FailingBackupConn
            return original_connect(path, *args, **kwargs)

        with patch.object(_sqlite3, "connect", fake_connect):
            result = update_db()

        self.assertFalse(result["success"], "Pull must fail when initial backup fails")
        self.assertFalse(
            os.path.exists(backup_path),
            "Locked-DB error must clean up the 0-byte .pull_bak — otherwise next pull "
            "false-positives as 'stranded backup from catastrophic rollback'",
        )


class TestPullSupersessionCleanup(unittest.TestCase):
    """Supersession cleanup: upstream declares a pattern's old sema_id
    retired; the local copy at that sema_id gets removed on pull."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.upstream_db = os.path.join(self.temp_dir, "upstream.db")
        self.user_db = os.path.join(self.temp_dir, "user.db")

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _add(self, db, handle, mechanism="m", supersedes=None, deps=None, extends=None, path=None):
        store = GraphStore(db)
        store.embedding_service.get_embedding = lambda _text: np.zeros(384, dtype=np.float32)
        pat = {
            "handle": handle,
            "mechanism": mechanism,
            "gloss": f"Gloss {handle}",
            "_meta": {
                "path": path or ["Infrastructure", "Primitives"],
                "ring": 0,
                "tier": 1,
            },
        }
        if supersedes:
            pat["_meta"]["supersedes"] = supersedes
        if deps:
            pat["dependencies"] = deps
        if extends:
            pat["extends"] = extends
        store.add_pattern(pat)

    def _sema_id(self, db, handle):
        store = GraphStore(db)
        for _, data in store.get_nodes_by_type(NodeType.PATTERN):
            if data.get("text") == handle:
                return data.get("metadata", {}).get("pattern", {}).get("sema_id")
        return None

    def _handles(self, db):
        store = GraphStore(db)
        return {
            data["text"]
            for _, data in store.get_nodes_by_type(NodeType.PATTERN)
            if data.get("text")
        }

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_superseded_handle_removed_on_pull(self, mock_bundled_check, mock_bundled, mock_db):
        """User has OldName at hash X. Upstream has NewName with
        _meta.supersedes=[OldName#X]. After pull: OldName is gone."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add(self.user_db, "OldName", mechanism="original")
        old_sid = self._sema_id(self.user_db, "OldName")
        self.assertIsNotNone(old_sid)

        self._add(self.upstream_db, "NewName", mechanism="replacement", supersedes=[old_sid])

        result = update_db()
        self.assertTrue(result["success"])

        handles = self._handles(self.user_db)
        self.assertNotIn("OldName", handles, "supersession cleanup should remove OldName")
        self.assertIn("NewName", handles, "successor should be present")

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_pull_names_the_words_of_yours_that_it_replaces(
        self, mock_bundled_check, mock_bundled, mock_db
    ):
        """Upstream can add a word under a name that you already use for another idea."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False
        self._add(self.user_db, "Taken", "Your own idea.")
        self._add(self.user_db, "Known", "The text before.")
        for db, taken in ((self.user_db, "Your own idea."), (self.upstream_db, "Another idea.")):
            self._add(db, "Taken", taken)
            ref = self._sema_id(db, "Taken")
            self._add(db, "Follower", "See {{it}}.", deps={"references": {"it": ref}})
        self._add(
            self.upstream_db,
            "Known",
            "The text now.",
            supersedes=[self._sema_id(self.user_db, "Known")],
        )

        for dry_run in (True, False):
            with patch("builtins.print") as printed:
                result = update_db(dry_run=dry_run, exclude=["Taken"])
            self.assertEqual(result["replaced_local"], [])
            self.assertNotIn("you wrote", str(printed.call_args_list))
        self.assertEqual(sorted(result["updated"]), ["Follower", "Known"])

        for dry_run in (True, False):
            with patch("builtins.print") as printed:
                result = update_db(dry_run=dry_run)
            self.assertEqual(result["replaced_local"], ["Taken"])
            self.assertIn("you wrote", str(printed.call_args_list))

    def _pull(self, **options):
        """Pull from the upstream database and return the result with the printed text."""
        with (
            patch("sema.cli.main.get_default_db_path", return_value=self.user_db),
            patch("sema.cli.main.get_bundled_db_path", return_value=self.upstream_db),
            patch("sema.cli.main.is_bundled_db", return_value=False),
            patch("builtins.print") as printed,
        ):
            result = update_db(**options)
        return result, "\n".join(str(call.args[0]) for call in printed.call_args_list if call.args)

    def test_words_that_only_use_a_changed_word_are_not_called_yours(self):
        """An edit gives every word that uses the edited one another ID, not another text."""

        def edition(db, text, earlier=None):
            links = {"Middle": ["Base", "Other"], "Top": ["Middle"]}
            for handle in ("Base", "Other", "Middle", "Top"):
                self._add(
                    db,
                    handle,
                    " ".join(f"Uses {{{{{link.lower()}}}}}." for link in links.get(handle, []))
                    + text,
                    deps={
                        "references": {
                            link.lower(): self._sema_id(db, link) for link in links[handle]
                        }
                    }
                    if handle in links
                    else None,
                    supersedes=[self._sema_id(earlier, handle)] if earlier else None,
                )

        edition(self.user_db, "The text before.")
        edition(self.upstream_db, "The text now.", earlier=self.user_db)
        self._add(self.user_db, "Base", "Your text.")
        for dry_run in (True, False):
            result, text = self._pull(dry_run=dry_run)
            self.assertEqual(result["replaced_local"], ["Base"])
            self.assertIn("1 word that you wrote or changed", text)

        edition(self.user_db, "The text before.")
        self._add(self.user_db, "Base", "Your text.")
        ref = {"references": {"middle": self._sema_id(self.user_db, "Middle")}}
        self._add(self.user_db, "Top", "Uses {{middle}}. Your text too.", deps=ref)
        self.assertEqual(self._pull(dry_run=True)[0]["replaced_local"], ["Base", "Top"])

    def _lose_the_links_to(self, db, target):
        """Do what `sema apply --remove NAME --add NAME.json` did to other words in 0.11.0."""
        with closing(sqlite3.connect(db)) as conn:
            conn.execute(
                "DELETE FROM edges WHERE target_id = (SELECT id FROM nodes WHERE text = ?) "
                "AND edge_type = 'REFERENCES'",
                (target,),
            )
            conn.commit()

    def test_words_that_lost_a_link_are_restored_or_named(self):
        """The ID stays behind and no longer fits. Upstream only knows its own words."""
        for db in (self.upstream_db, self.user_db):
            self._add(db, "Base", "The same text.")
            ref = {"references": {"it": self._sema_id(db, "Base")}}
            self._add(db, "Theirs", "Uses {{it}}.", deps=ref)
        self._add(self.user_db, "Mine", "Uses {{it}} too.", deps=ref)
        self._lose_the_links_to(self.user_db, "Base")
        self.assertEqual(sorted(_verify_hashes(self.user_db)), ["Mine", "Theirs"])

        for dry_run in (True, False):
            result, text = self._pull(dry_run=dry_run)
            self.assertTrue(result["success"])
            self.assertEqual(result["wrong_ids"], ["Mine"])
            self.assertEqual(result["cascaded_user"], [])
            self.assertEqual(result["updated"], ["Theirs"])
            self.assertIn("Check 1 of your words: Mine", text)
            self.assertIn("handshakes on Mine and on the whole library stop", text)
        self.assertEqual(_verify_hashes(self.user_db), ["Mine"])

        # The way out that the message describes.
        with (
            patch("sema.cli.main.get_registry", lambda: RegistryManager(db_path=self.user_db)),
            patch("sema.cli.main.get_default_db_path", return_value=self.user_db),
        ):
            out, err = io.StringIO(), io.StringIO()
            with self.assertRaises(SystemExit) as stop, redirect_stdout(out), redirect_stderr(err):
                show_pattern("Mine", as_json=True)
            self.assertEqual(stop.exception.code, 1)
            self.assertIn("does not match its ID", err.getvalue())
            card = json.loads(out.getvalue())
            self.assertFalse({"sema_id", "sema_ref", "sema_stub"} & card.keys())
            card["dependencies"] = ref
            path = os.path.join(self.temp_dir, "Mine.json")
            Path(path).write_text(json.dumps(card))
            with redirect_stdout(io.StringIO()):
                self.assertTrue(apply_changes(add_files=[path]))
        self.assertEqual(_verify_hashes(self.user_db), [])
        self.assertEqual(self._pull(dry_run=True)[0]["wrong_ids"], [])

    def test_a_verified_pull_names_a_word_with_a_wrong_id_and_the_way_out(self):
        """The upgrade guide runs `--verify`, which can't pass until the word is corrected."""
        for db in (self.upstream_db, self.user_db):
            self._add(db, "Base", "The same text.")
        self._add(self.upstream_db, "New")
        ref = {"references": {"it": self._sema_id(self.user_db, "Base")}}
        self._add(self.user_db, "Mine", "Uses {{it}} too.", deps=ref)
        self._lose_the_links_to(self.user_db, "Base")

        _, text = self._pull(dry_run=True)
        self.assertIn("After the pull, save the card", text)
        self.assertIn("`sema pull --verify` stops too, so pull without it", text)
        result, text = self._pull(verify=True)
        self.assertEqual(result["invalid_hashes"], ["Mine"])
        self.assertIn("1 invalid pattern(s): Mine", text)
        self.assertIn("Pull without `--verify`", text)
        self.assertEqual(self._handles(self.user_db), {"Base", "Mine"})
        self.assertTrue(self._pull()[0]["success"])
        self.assertEqual(self._handles(self.user_db), {"Base", "Mine", "New"})

    def test_a_word_that_lost_a_link_is_named_even_if_it_gets_a_new_id(self):
        """The new ID belongs to the card without the link, so nothing showed the loss."""
        self._add(self.user_db, "Helper")
        self._add(self.user_db, "Base", "The text before.")
        helper, base = (self._sema_id(self.user_db, name) for name in ("Helper", "Base"))
        for name, links in (
            ("Both", {"it": helper, "base": base}),
            ("OnlyHelper", {"it": helper}),
        ):
            self._add(self.user_db, name, "Uses {{it}}.", deps={"references": links})
        for name, used in (("AboveBoth", "Both"), ("AboveOnly", "OnlyHelper")):
            ref = {"references": {"it": self._sema_id(self.user_db, used)}}
            self._add(self.user_db, name, "Uses {{it}}.", deps=ref)
        self._lose_the_links_to(self.user_db, "Helper")
        self._add(self.upstream_db, "Base", "The text now.", supersedes=[base])

        for dry_run in (True, False):
            result, text = self._pull(dry_run=dry_run)
            self.assertTrue(result["success"])
            self.assertEqual(result["wrong_ids"], ["Both", "OnlyHelper"])
            self.assertEqual(result["cascaded_user"], ["AboveBoth", "Both"])
            self.assertIn("handshakes on OnlyHelper and on the whole library stop", text)
            self.assertRegex(text, "The pull g[ai]ves? Both a new ID")
        self.assertEqual(self._pull(dry_run=True)[0]["wrong_ids"], ["OnlyHelper"])

    def test_a_word_that_moved_above_yours_is_named(self):
        """`sema apply` and `sema package` refuse such a word. A pull doesn't touch it."""
        for handle in ("Moved", "Stays"):
            self._add(self.user_db, handle)
        self._add(self.user_db, "Above", path=["Mind", "Reasoning"])
        for own, bucket, target in (
            ("Uses", "composes_with", "Moved"),
            ("Mentions", "references", "Moved"),
            ("Already", "composes_with", "Above"),
        ):
            ref = self._sema_id(self.user_db, target)
            self._add(self.user_db, own, "Uses {{it}}.", deps={bucket: {"it": ref}})
        self._add(self.upstream_db, "Moved", path=["Mind", "Reasoning"])
        self._add(self.upstream_db, "Stays")
        for dry_run in (True, False):
            result, text = self._pull(dry_run=dry_run)
            self.assertEqual(result["layer_conflicts"], [["Uses", "Moved"]])
            self.assertIn("Uses (Infrastructure) uses Moved (Mind)", text)
            self.assertNotIn("Already (", text)
        self.assertEqual(self._pull()[0]["layer_conflicts"], [])

    def test_a_refused_word_is_saved_with_the_words_that_use_it(self):
        """Removing it alone is refused, and the next message names the words that would go too."""
        self._add(self.user_db, "Parent", "The text before.")
        self._add(self.user_db, "Child", extends=self._sema_id(self.user_db, "Parent"))
        self._add(self.upstream_db, "Parent", "The text now.")
        result, text = self._pull()
        self.assertFalse(result["success"])
        self.assertIn("Do the same with the words that use it", text)

    def test_preview_names_your_words_that_change_or_go(self):
        """The upgrade guide says to read the preview for these words."""
        self._add(self.user_db, "Base", "The text before.")
        self._add(self.user_db, "OldName")
        for own, target in (("Mine", "Base"), ("MineToo", "Mine")):
            ref = self._sema_id(self.user_db, target)
            self._add(self.user_db, own, "Uses {{it}}.", deps={"references": {"it": ref}})
        self._add(self.user_db, "Unrelated")
        self._add(
            self.upstream_db,
            "Base",
            "The text now.",
            supersedes=[self._sema_id(self.user_db, "Base")],
        )
        self._add(self.upstream_db, "NewName", supersedes=[self._sema_id(self.user_db, "OldName")])

        preview, text = self._pull(dry_run=True)
        self.assertEqual(preview["cascaded_user"], ["Mine", "MineToo"])
        for name in ("Mine", "MineToo", "OldName"):
            self.assertRegex(text, rf"(?m)^    {name}\b")
        self.assertNotIn("Unrelated", text)
        self.assertIn("not in upstream stay: 3", text)

        result, text = self._pull()
        self.assertEqual(result["cascaded_user"], preview["cascaded_user"])
        self.assertEqual(result["superseded_removed"], preview["superseded_removed"])
        self.assertIn("3 local pattern(s) are not in upstream", text)

    def test_an_older_source_is_named_as_such(self):
        """A shared source that was not updated takes your words back a version."""
        self._add(self.upstream_db, "Shared", "The text before.")
        self._add(
            self.user_db,
            "Shared",
            "The text now.",
            supersedes=[self._sema_id(self.upstream_db, "Shared")],
        )
        for dry_run in (True, False):
            result, text = self._pull(dry_run=dry_run)
            self.assertEqual(result["earlier_version"], ["Shared"])
            self.assertEqual(result["replaced_local"], [])
            self.assertIn("The source is older", text)

    def test_a_source_that_does_not_exist_is_refused(self):
        self._add(self.user_db, "Mine")
        missing = os.path.join(self.temp_dir, "typo.db")
        for dry_run in (True, False):
            result, _text = self._pull(source=missing, dry_run=dry_run)
            self.assertFalse(result["success"])
            self.assertIn("typo.db", result["error"])
            self.assertFalse(os.path.exists(missing))

    @unittest.skipIf(getattr(os, "geteuid", lambda: 1)() == 0, "root can write anyway")
    def test_a_write_protected_database_is_refused_before_anything_happens(self):
        self._add(self.user_db, "Mine")
        self._add(self.upstream_db, "Alpha")
        os.chmod(self.user_db, 0o444)
        result, _text = self._pull()
        self.assertIn("write-protected", result["error"])
        self.assertFalse(os.path.exists(self.user_db + ".pull_bak"))
        os.chmod(self.user_db, 0o644)
        result, _text = self._pull()
        self.assertTrue(result["success"])

    def _undo(self):
        with (
            patch("sema.cli.main.get_default_db_path", return_value=self.user_db),
            patch("sema.cli.main.is_bundled_db", return_value=False),
            patch("builtins.print") as printed,
        ):
            done = undo_pull()
        return done, "\n".join(str(call.args[0]) for call in printed.call_args_list if call.args)

    def test_undo_keeps_a_copy_of_the_words_added_since(self):
        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "Mine")
        self.assertTrue(self._pull()[0]["success"])
        self._add(self.user_db, "Later")
        self.assertTrue(self._undo()[0])
        self.assertEqual(self._handles(self.user_db), {"Mine"})
        self.assertEqual(self._handles(self.user_db + ".undone"), {"Alpha", "Mine", "Later"})

    def test_undo_of_a_killed_pull_keeps_a_copy_too(self):
        """Nothing but the next pull mentions a killed one. People go on adding words."""
        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "Mine")
        shutil.copy(self.user_db, self.user_db + ".pull_bak")
        self._add(self.user_db, "Alpha")
        self._add(self.user_db, "Later")
        done, text = self._undo()
        self.assertTrue(done)
        self.assertIn(".undone", text)
        self.assertEqual(self._handles(self.user_db), {"Mine"})
        self.assertEqual(self._handles(self.user_db + ".undone"), {"Alpha", "Mine", "Later"})

    def test_a_second_undo_never_replaces_the_copy_of_the_first(self):
        """The copy of the newest words was overwritten with the restored database."""
        from sema.cli import main

        copy = main._copy_database
        kept = {"Alpha", "Mine", "Later"}

        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "Mine")
        self.assertTrue(self._pull()[0]["success"])
        self._add(self.user_db, "Later")
        with self.subTest("an undo that stopped before it deleted the snapshot"):
            with patch("sema.cli.main.os.remove", side_effect=KeyboardInterrupt):
                with self.assertRaises(KeyboardInterrupt):
                    self._undo()
            self.assertEqual(self._handles(self.user_db), {"Mine"})
            done, text = self._undo()
            self.assertTrue(done)
            self.assertIn(".undone", text)
            self.assertEqual(self._handles(self.user_db + ".undone"), kept)
            self.assertFalse(os.path.exists(self.user_db + ".pull_previous"))

        os.remove(self.user_db + ".undone")
        self.assertTrue(self._pull()[0]["success"])
        self._add(self.user_db, "Later")
        with self.subTest("an undo while another one runs"):
            answers = []

            def second(source, target, **options):
                copy(source, target, **options)
                if source == self.user_db + ".pull_previous" and not answers:
                    answers.append(None)
                    answers.append(self._undo())

            with patch("sema.cli.main._copy_database", second):
                self.assertTrue(self._undo()[0])
            self.assertFalse(answers[1][0])
            self.assertIn("running", answers[1][1])
            self.assertEqual(self._handles(self.user_db), {"Mine"})
            self.assertEqual(self._handles(self.user_db + ".undone"), kept)
            self.assertEqual(self._undo()[0], False)
            self.assertFalse(os.path.exists(self.user_db + ".pull_previous"))

    def test_an_undo_that_changed_nothing_names_the_way_to_the_pull_before(self):
        """It said "Restored" after a good pull and a killed one, and the good one stayed."""
        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "Mine")
        self.assertTrue(self._pull()[0]["success"])
        shutil.copy(self.user_db, self.user_db + ".pull_bak")  # A kill before any change.
        done, text = self._undo()
        self.assertTrue(done)
        self.assertIn("already had that state", text)
        self.assertIn("run `sema pull --undo` again", text)
        self.assertEqual(self._handles(self.user_db), {"Alpha", "Mine"})
        done, text = self._undo()
        self.assertTrue(done)
        self.assertNotIn("again", text)
        self.assertEqual(self._handles(self.user_db), {"Mine"})

    def test_undo_restores_a_database_that_is_gone_or_damaged(self):
        """The snapshot is needed most when nothing else is left."""
        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "Mine")
        self.assertTrue(self._pull()[0]["success"])
        snapshot = Path(self.user_db + ".pull_previous").read_bytes()
        whole = Path(self.user_db).read_bytes()
        damaged = {
            "gone": None,
            "empty": b"",
            "cut off": whole[: len(whole) // 2],
            "overwritten": whole[:4096] + b"\xff" * 40960 + whole[45056:],
            "no database": b"This is a text file." * 500,
        }
        for name, content in damaged.items():
            with self.subTest(name):
                Path(self.user_db + ".pull_previous").write_bytes(snapshot)
                Path(self.user_db + ".undone").write_bytes(b"an earlier copy")
                Path(self.user_db + ".damaged").unlink(missing_ok=True)
                Path(self.user_db).unlink(missing_ok=True)
                if content is not None:
                    Path(self.user_db).write_bytes(content)
                done, text = self._undo()
                self.assertTrue(done, text)
                self.assertEqual(self._handles(self.user_db), {"Mine"})
                kept = Path(self.user_db + ".damaged")
                self.assertEqual(kept.read_bytes() if kept.exists() else b"", content or b"")
                self.assertEqual(".damaged" in text, bool(content))
                self.assertEqual(Path(self.user_db + ".undone").read_bytes(), b"an earlier copy")

    def test_undo_moves_the_log_of_a_missing_database_aside(self):
        """SQLite replayed the log that was left over the restored words."""
        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "Mine")
        self.assertTrue(self._pull()[0]["success"])
        snapshot = Path(self.user_db + ".pull_previous").read_bytes()
        whole = Path(self.user_db).read_bytes()
        killed = (
            "import os, sqlite3, sys\n"
            "conn = sqlite3.connect(sys.argv[1])\n"
            "conn.execute('PRAGMA journal_mode=' + sys.argv[2])\n"
            "conn.execute('PRAGMA wal_autocheckpoint=0')\n"
            "conn.execute('PRAGMA cache_size=1')\n"
            "conn.execute('CREATE TABLE filler AS SELECT hex(randomblob(9000)) FROM nodes')\n"
            "conn.execute('UPDATE nodes SET embedding = randomblob(9000)')\n"
            "conn.commit() if sys.argv[2] == 'wal' else None\n"
            "os._exit(9)\n"
        )
        for mode, log in (("delete", "-journal"), ("wal", "-wal")):
            for left in (None, b""):
                with self.subTest(mode, left=left):
                    for name in os.listdir(self.temp_dir):
                        if name.startswith(os.path.basename(self.user_db)):
                            os.remove(os.path.join(self.temp_dir, name))
                    Path(self.user_db + ".pull_previous").write_bytes(snapshot)
                    Path(self.user_db).write_bytes(whole)
                    ended = subprocess.run([sys.executable, "-c", killed, self.user_db, mode])
                    self.assertEqual(ended.returncode, 9)
                    self.assertGreater(os.path.getsize(self.user_db + log), 0)
                    os.remove(self.user_db)
                    if left is not None:
                        Path(self.user_db).write_bytes(left)
                    done, text = self._undo()
                    self.assertTrue(done, text)
                    with closing(sqlite3.connect(self.user_db)) as conn:
                        self.assertEqual(conn.execute("PRAGMA integrity_check").fetchone(), ("ok",))
                    self.assertEqual(self._handles(self.user_db), {"Mine"})
                    self.assertEqual(_verify_hashes(self.user_db), [])
                    if left is None:  # SQLite drops the log of an empty file itself.
                        self.assertIn(".damaged" + log, text)
                        self.assertGreater(os.path.getsize(self.user_db + ".damaged" + log), 0)

    def test_a_locked_database_is_not_taken_for_a_damaged_one(self):
        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "Mine")
        self.assertTrue(self._pull()[0]["success"])
        with patch(
            "sema.cli.main._copy_database",
            side_effect=sqlite3.OperationalError("database is locked"),
        ):
            done, text = self._undo()
        self.assertFalse(done)
        self.assertIn("locked", text)
        self.assertEqual(self._handles(self.user_db), {"Alpha", "Mine"})
        self.assertTrue(self._undo()[0])

    def test_nothing_interferes_with_a_running_pull(self):
        """An undo in the middle restored the old words, and the pull went on over them."""
        from sema.core import mint

        for handle in ("First", "Second", "Third"):
            self._add(self.user_db, handle, "The text before.")
            self._add(self.upstream_db, handle, "The text now.")
        real, answers = mint.mint_pattern, []

        def interrupted(pattern, store, **options):
            if pattern["handle"] == "Second":
                answers.append(self._undo())
                answers.append((self._pull()[0]["error"], ""))
            return real(pattern, store, **options)

        with patch("sema.core.mint.mint_pattern", interrupted):
            result, text = self._pull()
        self.assertTrue(result["success"])
        self.assertEqual(answers[0][0], False)
        self.assertIn("A pull or another undo is running", answers[0][1])
        self.assertIn("Another pull or an undo is running", answers[1][0])
        self.assertIn("snapshot saved", text)
        self.assertEqual(_verify_hashes(self.user_db), [])
        done, _text = self._undo()
        self.assertTrue(done)
        mechanisms = {
            card["metadata"]["pattern"]["mechanism"]
            for _, card in GraphStore(self.user_db).get_nodes_by_type(NodeType.PATTERN)
        }
        self.assertEqual(mechanisms, {"The text before."})

    def test_other_programs_wait_until_a_pull_has_finished(self):
        """The pull wrote its old copy over a word that they changed meanwhile."""
        from sema.core import mint

        for handle in ("First", "Second"):
            self._add(self.user_db, handle, "The text before.")
            self._add(self.upstream_db, handle, "The text now.")
        real, seen = mint.mint_pattern, []

        def watched(pattern, store, **options):
            with closing(sqlite3.connect(self.user_db, timeout=0)) as other:
                rows = other.execute(
                    "SELECT json_extract(metadata, '$.pattern.mechanism') FROM nodes "
                    "WHERE node_type = 'PATTERN'"
                )
                texts = {text for (text,) in rows}
                try:
                    other.execute("BEGIN IMMEDIATE")
                    seen.append((texts, "free"))
                except sqlite3.OperationalError as error:
                    seen.append((texts, str(error)))
            return real(pattern, store, **options)

        with patch("sema.core.mint.mint_pattern", watched):
            self.assertTrue(self._pull()[0]["success"])
        self.assertEqual(seen, [({"The text before."}, "database is locked")] * 2)

    def test_a_pull_stops_if_another_program_wrote_while_it_read(self):
        from sema.cli import main

        def change(text):
            ref = self._sema_id(self.user_db, "Shared")
            self._add(self.user_db, "Mine", text, deps={"references": {"it": ref}})

        self._add(self.user_db, "Shared", "The text before.")
        self._add(self.upstream_db, "Shared", "The text now.")
        change("My text. See {{it}}.")
        project, late = main._specialization_projection_errors, ["My new text. See {{it}}."]

        def projection(*args, **options):
            found = project(*args, **options)
            if late:
                change(late.pop())
            return found

        with patch("sema.cli.main._specialization_projection_errors", projection):
            result, text = self._pull()
        self.assertFalse(result["success"])
        self.assertIn("Another program changed this library", result["error"])
        self.assertIn("Nothing was changed", text)
        self.assertFalse(os.path.exists(self.user_db + ".pull_bak"))

        self.assertTrue(self._pull()[0]["success"])
        mine = {
            data["text"]: data["metadata"]["pattern"]["mechanism"]
            for _, data in GraphStore(self.user_db).get_nodes_by_type(NodeType.PATTERN)
        }
        self.assertEqual(mine, {"Shared": "The text now.", "Mine": "My new text. See {{it}}."})
        self.assertEqual(_verify_hashes(self.user_db), [])

    def test_a_pull_does_not_start_while_an_undo_runs(self):
        """It replaced the snapshot that the undo was about to restore."""
        from sema.cli import main

        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "Mine")
        self.assertTrue(self._pull()[0]["success"])
        self._add(self.upstream_db, "Beta")
        compare, answers = main._same_content, []

        def slow(*databases):
            answers.append(self._pull()[0])
            return compare(*databases)

        with patch("sema.cli.main._same_content", slow):
            done, text = self._undo()
        self.assertTrue(done, text)
        self.assertEqual(self._handles(self.user_db), {"Mine"})
        self.assertIn("undo is running", answers[0]["error"])

    def test_an_undo_does_not_start_while_another_program_writes(self):
        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "Mine")
        self.assertTrue(self._pull()[0]["success"])
        with closing(sqlite3.connect(self.user_db)) as other:
            other.execute("BEGIN IMMEDIATE")
            done, text = self._undo()
        self.assertFalse(done)
        self.assertIn("Another program is writing", text)
        self.assertTrue(self._undo()[0])
        self.assertEqual(self._handles(self.user_db), {"Mine"})

    def test_a_pull_that_was_killed_does_not_block_the_next_one(self):
        """It changed nothing. The way back would take away words that were added since."""
        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "Mine")
        shutil.copy(self.user_db, self.user_db + ".pull_bak")
        result, text = self._pull()
        self.assertTrue(result["success"], text)
        self.assertEqual(self._handles(self.user_db), {"Mine", "Alpha"})
        self.assertFalse(os.path.exists(self.user_db + ".pull_bak"))
        self.assertEqual(self._handles(self.user_db + ".pull_previous"), {"Mine"})

    def test_a_pull_deletes_no_snapshot_before_it_has_the_library(self):
        """Until then the snapshot can belong to another pull that has just begun."""
        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "Mine")
        snapshot = self.user_db + ".pull_bak"
        shutil.copy(self.user_db, snapshot)
        started, seen = GraphStore.transaction, []

        def begun(store):
            seen.append(os.path.exists(snapshot))
            return started(store)

        with patch.object(GraphStore, "transaction", begun):
            self.assertTrue(self._pull()[0]["success"])
        self.assertEqual(seen, [True])
        self.assertFalse(os.path.exists(snapshot))

    def test_nobody_sees_a_pull_that_fails_its_check(self):
        """The check ran after the commit. Restoring the snapshot then took away what
        another program had written meanwhile."""
        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "Mine")
        seen = []

        def failing(*_library):
            with closing(sqlite3.connect(self.user_db, timeout=0)) as other:
                words = other.execute("SELECT text FROM nodes WHERE node_type = 'PATTERN'")
                seen.append([text for (text,) in words])
                try:
                    other.execute("BEGIN IMMEDIATE")
                except sqlite3.OperationalError as error:
                    seen.append(str(error))
            return ["Alpha"]

        with patch("sema.cli.main._verify_hashes", failing):
            result, text = self._pull(verify=True)
        self.assertEqual(seen, [["Mine"], "database is locked"])
        self.assertEqual(result["invalid_hashes"], ["Alpha"])
        self.assertNotIn("without `--verify`", text)
        self.assertIn("Nothing was changed", text)
        self.assertEqual(self._handles(self.user_db), {"Mine"})
        self.assertFalse(os.path.exists(self.user_db + ".pull_bak"))

    def test_the_check_of_a_pull_reads_what_the_pull_wrote(self):
        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "Mine")
        mint = GraphStore.add_pattern

        def damage(store, pattern, **options):
            result = mint(store, pattern, **options)
            with store._write() as conn:
                conn.execute(
                    "UPDATE nodes SET metadata = replace(metadata, 'Gloss Alpha', 'Other')"
                )
            return result

        with patch.object(GraphStore, "add_pattern", damage):
            result, text = self._pull(verify=True)
        self.assertEqual(result["invalid_hashes"], ["Alpha"], text)
        self.assertEqual(self._handles(self.user_db), {"Mine"})

    def test_an_interrupt_after_the_commit_leaves_a_whole_pull(self):
        """Ctrl+C during the commit arrives when SQLite has finished it."""
        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "Mine")

        class Interrupted(sqlite3.Connection):
            def commit(self):
                writing = self.in_transaction
                super().commit()
                if writing:
                    raise KeyboardInterrupt

        def connect(store):
            return sqlite3.connect(store.db_path, factory=Interrupted)

        with patch.object(GraphStore, "_connect", connect):
            result, text = self._pull()
        self.assertIn("interrupted", result["error"])
        self.assertIn("sema pull --undo", text)
        self.assertEqual(self._handles(self.user_db), {"Mine", "Alpha"})
        self.assertFalse(os.path.exists(self.user_db + ".pull_bak"))
        self.assertTrue(self._undo()[0])
        self.assertEqual(self._handles(self.user_db), {"Mine"})

    def test_a_pull_that_cannot_commit_changes_nothing(self):
        """Another program that still reads keeps the commit out."""
        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "Mine")

        def connect(store):
            return sqlite3.connect(store.db_path, timeout=0)

        with closing(sqlite3.connect(self.user_db)) as reader:
            reader.execute("BEGIN")
            reader.execute("SELECT text FROM nodes").fetchall()
            with patch.object(GraphStore, "_connect", connect):
                result, text = self._pull()
        self.assertIn("locked", result["error"])
        self.assertIn("Nothing was changed", text)
        self.assertNotIn("CRITICAL", text)
        self.assertEqual(self._handles(self.user_db), {"Mine"})
        self.assertFalse(os.path.exists(self.user_db + ".pull_bak"))
        self.assertTrue(self._pull()[0]["success"])

    def test_nobody_writes_while_an_undo_copies_the_present_state(self):
        """Such a word was in neither file afterwards."""
        from sema.cli import main

        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "Mine")
        self.assertTrue(self._pull()[0]["success"])
        copy, seen = main._copy_database, []

        def watched(source, target, **options):
            for moment in ("before", "after"):
                if moment == "after":
                    copy(source, target, **options)
                with closing(sqlite3.connect(self.user_db, timeout=0)) as other:
                    try:
                        other.execute("BEGIN IMMEDIATE")
                        seen.append("free")
                    except sqlite3.OperationalError as error:
                        seen.append(str(error))

        with patch("sema.cli.main._copy_database", watched):
            self.assertTrue(self._undo()[0])
        # Also between the copy and the restore, where another program had its chance.
        self.assertEqual(seen, ["database is locked"] * 4)
        self.assertEqual(self._handles(self.user_db), {"Mine"})
        self.assertEqual(self._handles(self.user_db + ".undone"), {"Mine", "Alpha"})

    def test_an_undo_lets_a_program_finish_that_is_writing(self):
        """Each of the two kept what the other one waited for."""
        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "Mine")
        self.assertTrue(self._pull()[0]["success"])
        writing, answers = threading.Event(), []

        def write():
            with closing(sqlite3.connect(self.user_db, timeout=2)) as other:
                try:
                    other.execute("BEGIN IMMEDIATE")
                    other.execute("UPDATE nodes SET text = 'Beta' WHERE text = 'Alpha'")
                    writing.set()
                    time.sleep(0.3)
                    other.commit()
                    answers.append("written")
                except sqlite3.OperationalError as error:
                    answers.append(str(error))

        program = threading.Thread(target=write)

        def compared(*_paths):
            program.start()
            self.assertTrue(writing.wait(10))
            return False

        with patch("sema.cli.main._same_content", compared):
            done, text = self._undo()
        program.join()
        self.assertEqual(answers, ["written"])
        self.assertTrue(done, text)
        self.assertEqual(self._handles(self.user_db), {"Mine"})
        self.assertEqual(self._handles(self.user_db + ".undone"), {"Mine", "Beta"})

    def test_a_removed_link_to_the_parent_is_a_change_of_yours(self):
        for db in (self.user_db, self.upstream_db):
            self._add(db, "Parent")
            self._add(db, "Child", extends=self._sema_id(db, "Parent"))
        self.assertEqual(self._pull(dry_run=True)[0]["replaced_local"], [])
        with closing(sqlite3.connect(self.user_db)) as conn:
            conn.execute("DELETE FROM edges")
            conn.execute("DELETE FROM nodes WHERE text = 'Child'")
            conn.commit()
        self._add(self.user_db, "Child")
        self.assertEqual(self._pull(dry_run=True)[0]["replaced_local"], ["Child"])

    def test_a_fragment_of_a_snapshot_does_not_block_the_way(self):
        """Sema 0.11.0 wrote straight to this file. A kill during the copy left a part."""
        self._add(self.upstream_db, "Alpha")
        self._add(self.user_db, "Mine")
        self.assertTrue(self._pull()[0]["success"])
        fragment = Path(self.user_db + ".pull_bak")
        for content in (b"", Path(self.user_db).read_bytes()[:12288]):
            fragment.write_bytes(content)
            result, _text = self._pull()
            self.assertFalse(result["success"])
            self.assertIn("incomplete", result["error"])
            self.assertNotIn("--undo", result["error"])
        done, text = self._undo()
        self.assertTrue(done, text)
        self.assertEqual(self._handles(self.user_db), {"Mine"})
        fragment.unlink()  # as the refusal advises
        self.assertTrue(self._pull()[0]["success"])

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_preserve_superseded_flag_keeps_both(self, mock_bundled_check, mock_bundled, mock_db):
        """With preserve_superseded=True, the old handle is retained
        alongside the new one."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add(self.user_db, "OldName")
        old_sid = self._sema_id(self.user_db, "OldName")

        self._add(self.upstream_db, "NewName", supersedes=[old_sid])

        result = update_db(preserve_superseded=True)
        self.assertTrue(result["success"])

        handles = self._handles(self.user_db)
        self.assertIn("OldName", handles, "preserve_superseded should retain the old handle")
        self.assertIn("NewName", handles)

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_orphan_guard_blocks_removal(self, mock_bundled_check, mock_bundled, mock_db):
        """If a USER-ONLY local pattern depends on OldName, pull must
        NOT remove OldName — the orphan guard kicks in."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add(self.user_db, "OldName")
        old_sid = self._sema_id(self.user_db, "OldName")
        self._add(
            self.user_db,
            "UserOnly",
            deps={"references": {"oldname": old_sid}},
        )

        self._add(self.upstream_db, "NewName", supersedes=[old_sid])

        result = update_db()
        self.assertTrue(result["success"])

        handles = self._handles(self.user_db)
        self.assertIn(
            "OldName",
            handles,
            "orphan guard should keep OldName — UserOnly still depends on it",
        )
        self.assertIn("UserOnly", handles)
        self.assertIn("NewName", handles)

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_orphan_guard_counts_exact_specializing_children(
        self, mock_bundled_check, mock_bundled, mock_db
    ):
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add(self.user_db, "OldName")
        old_sid = self._sema_id(self.user_db, "OldName")
        self._add(self.user_db, "UserChild", extends=old_sid)
        self._add(self.upstream_db, "NewName", supersedes=[old_sid])

        result = update_db()

        self.assertTrue(result["success"])
        self.assertIn("OldName", self._handles(self.user_db))
        self.assertIn("UserChild", self._handles(self.user_db))
        self.assertEqual(len(result["superseded_kept_orphan"]), 1)

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_dry_run_reports_exact_child_as_supersession_orphan(
        self, mock_bundled_check, mock_bundled, mock_db
    ):
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add(self.user_db, "OldName")
        old_sid = self._sema_id(self.user_db, "OldName")
        self._add(self.user_db, "UserChild", extends=old_sid)
        self._add(self.upstream_db, "NewName", supersedes=[old_sid])

        result = update_db(dry_run=True)

        self.assertTrue(result["success"])
        self.assertEqual(result["superseded_removed"], [])
        self.assertEqual(
            result["superseded_kept_orphan"],
            [("OldName", ["NewName"], ["UserChild"])],
        )
        self.assertEqual(result["upstream_removed"], ["OldName", "UserChild"])
        self.assertEqual(self._handles(self.user_db), {"OldName", "UserChild"})

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_superseded_removal_runs_before_cascade(
        self, mock_bundled_check, mock_bundled, mock_db
    ):
        """Supersession cleanup must run BEFORE the cascade sweep —
        otherwise cascade rewrites the local sema_id and the match misses.

        Regression guard for the experimental.db pull: AbductiveLeap at
        v0.1.27's sema_id got its hash rewritten by cascade (because its
        dep Leaf changed upstream) BEFORE supersession check ran, so the
        cleanup missed it. Test: OldName depends on Leaf, Leaf changes
        upstream — OldName must still get cleaned up."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add(self.upstream_db, "Leaf", mechanism="leaf v2")

        self._add(self.user_db, "Leaf", mechanism="leaf v1")
        leaf_sid_local = self._sema_id(self.user_db, "Leaf")
        self._add(
            self.user_db,
            "OldName",
            deps={"references": {"leaf": leaf_sid_local}},
        )
        old_sid = self._sema_id(self.user_db, "OldName")

        self._add(self.upstream_db, "NewName", supersedes=[old_sid])

        result = update_db()
        self.assertTrue(result["success"])

        handles = self._handles(self.user_db)
        self.assertNotIn(
            "OldName",
            handles,
            "OldName must be removed even though Leaf change would've cascaded it",
        )
        self.assertIn("NewName", handles)
        self.assertIn("Leaf", handles)

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_non_superseded_user_patterns_retained(self, mock_bundled_check, mock_bundled, mock_db):
        """User-only patterns NOT in any supersedes list must survive."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add(self.user_db, "OldName")
        old_sid = self._sema_id(self.user_db, "OldName")
        self._add(self.user_db, "PurelyLocal", mechanism="user-only")

        self._add(self.upstream_db, "NewName", supersedes=[old_sid])

        result = update_db()
        self.assertTrue(result["success"])

        handles = self._handles(self.user_db)
        self.assertNotIn("OldName", handles, "supersession should fire")
        self.assertIn("PurelyLocal", handles, "unrelated user pattern must survive")

    @patch("sema.cli.main.get_default_db_path")
    @patch("sema.cli.main.get_bundled_db_path")
    @patch("sema.cli.main.is_bundled_db")
    def test_supersedes_entry_for_different_hash_no_op(
        self, mock_bundled_check, mock_bundled, mock_db
    ):
        """Upstream's supersedes entry points at a hash the user doesn't
        have: the entry is a no-op, OldName survives as user-only."""
        mock_db.return_value = self.user_db
        mock_bundled.return_value = self.upstream_db
        mock_bundled_check.return_value = False

        self._add(self.user_db, "OldName", mechanism="current-local")
        current_local_sid = self._sema_id(self.user_db, "OldName")

        fake_old_sid = (
            "sema:OldName#mh:SHA-256:"
            "deadbeefcafebabe0000000000000000000000000000000000000000000000aa"
        )
        self.assertNotEqual(current_local_sid, fake_old_sid)

        self._add(self.upstream_db, "NewName", supersedes=[fake_old_sid])

        result = update_db()
        self.assertTrue(result["success"])

        handles = self._handles(self.user_db)
        self.assertIn("OldName", handles, "sema_id mismatch — no supersession fires")
        self.assertIn("NewName", handles)


if __name__ == "__main__":
    unittest.main()
