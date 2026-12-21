"""Run from the root with python3 -B -m unittest verification.rattle.test_clause_coverage."""

import json
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from . import definition_history, verify
from .clause_coverage import check_clause, check_row, read_cards, verify_coverage

ROOT = Path(__file__).resolve().parent


class CoverageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cards = read_cards(ROOT.parents[1] / "data/vocabulary")
        cls.rules = list(map(json.loads, (ROOT / "variants.jsonl").read_bytes().splitlines()))
        cls.by_name = {r["handle"]: r for r in cls.rules}
        cls.data = (ROOT / "coverage.jsonl").read_bytes()
        cls.rows = {r["handle"]: r for r in map(json.loads, cls.data.splitlines())}

    def test_complete_and_pinned_skill_index(self):
        src = ROOT.parents[1] / "libraries/agent-skills/cards.jsonl"
        cards = {r["handle"]: r for r in map(json.loads, src.read_bytes().splitlines())}
        rules = list(map(json.loads, (ROOT / "skills/variants.jsonl").read_bytes().splitlines()))
        data = verify.SKILL_COVERAGE.read_bytes()
        self.assertEqual(len(cards), 184)
        self.assertTrue(cards.keys().isdisjoint(self.cards))
        self.assertEqual(verify_coverage(data, cards, rules, skills=True), (552, 111))
        with self.assertRaisesRegex(ValueError, "coverage digest"):
            verify_coverage(data, cards, rules)  # Cannot use the Bootstrap pin.
        for value, error in (
            (data.split(b"\n", 1)[1], "one coverage row"),
            (data.replace(b'"status":"partial"', b'"status":"checked"', 1), "coverage digest"),
            (data.replace(b'"status":"separate"', b'"status":"checked"', 1), "dependencies"),
        ):
            with self.subTest(error=error), patch.object(verify, "SKILL_COVERAGE") as source:
                source.read_bytes.return_value = value
                with self.assertRaisesRegex(SystemExit, error):
                    verify.assemble()

    def test_definition_migration_is_exact_and_rejects_missing_or_duplicate_rows(self):
        target = verify.RECORD["bootstrap"]["variants_sha256"]
        self.assertEqual(verify.sha(definition_history.compiler_catalog()), target)
        current = (ROOT / "variants.jsonl").read_bytes()
        changes = (ROOT / "definition-revisions.jsonl").read_bytes()
        first, rest = changes.split(b"\n", 1)
        for wrong in (rest, first + b"\n" + changes, changes + b" "):
            with self.assertRaises(ValueError):
                definition_history.restore(current, wrong, target)
        broken = json.loads(first)
        broken["compiled_variant_sha256"] = "0" * 64
        altered = definition_history.compact(broken) + b"\n" + rest
        with self.assertRaisesRegex(ValueError, "beyond a definition"):
            definition_history.restore(current, altered, target)

    def test_reference_migration_cannot_hide_a_changed_rule(self):
        history = (ROOT / "definition-revisions.jsonl").read_bytes()
        target = verify.RECORD["bootstrap"]["variants_sha256"]
        rows = deepcopy(self.rules)
        row = rows[0]
        row["variant"]["predicate"] = "true"
        row["variant_sha256"] = verify.sha(definition_history.compact(row["variant"]))
        wrong = b"".join(definition_history.compact(r) + b"\n" for r in rows)
        with self.assertRaises(ValueError):
            definition_history.restore(wrong, history, target)
        with patch.object(verify, "compiler_catalog", return_value=wrong):
            with self.assertRaisesRegex(SystemExit, "Changed verification inputs for bootstrap"):
                verify.reconstruct()

    def test_complete_bootstrap(self):
        self.assertEqual(len(self.rows), 642)
        self.assertEqual(verify_coverage(self.data, self.cards, self.rules), (4436, 1556))

    def test_offline_cli_rejects_omissions_and_unreviewed_promotions(self):
        examples = (
            (self.data.split(b"\n", 1)[1], "one coverage row"),
            (self.data.replace(b'"status":"partial"', b'"status":"checked"', 1), "coverage digest"),
        )
        for data, reason in examples:
            with self.subTest(reason=reason), patch.object(verify, "COVERAGE") as source:
                source.read_bytes.return_value = data
                with patch("sys.argv", ["verify.py"]), self.assertRaisesRegex(SystemExit, reason):
                    verify.main()

    def test_missing_duplicate_and_unordered_cards(self):
        lines = self.data.splitlines()
        for prefix in ([lines[0]], [lines[0], lines[0]], [lines[1], lines[0]]):
            with self.subTest(count=len(prefix)), self.assertRaises(ValueError):
                verify_coverage(b"\n".join(prefix + lines[2:]), self.cards, self.rules)

    def test_duplicate_json_key(self):
        broken = self.data.replace(b'{"schema":', b'{"schema":"stale","schema":', 1)
        with self.assertRaisesRegex(ValueError, "duplicate key"):
            verify_coverage(broken, self.cards, self.rules)

    def test_stale_rule_or_extra_claim(self):
        for field in ("ref", "variant_sha256", "kind", "scope", "predicate", "schema", "proved"):
            row = {**self.rows["Vote"], field: "changed"}
            with self.subTest(field=field), self.assertRaises(ValueError):
                check_row(row, self.cards["Vote"], self.by_name)

    def test_changed_card_and_review_with_old_id(self):
        card = {**self.cards["Vote"], "mechanism": "Changed."}
        row = deepcopy(self.rows["Vote"])
        row["clauses"][0]["value"] = card["mechanism"]
        with self.assertRaisesRegex(ValueError, "current card"):
            check_row(row, card, self.by_name)

    def test_missing_repeated_or_moved_clause(self):
        row = self.rows["Vote"]
        clauses = row["clauses"]
        for changed in (clauses[:-1], [clauses[1], *clauses[1:]], clauses[::-1]):
            with self.assertRaises(ValueError):
                check_row({**row, "clauses": changed}, self.cards["Vote"], self.by_name)

    def test_verbatim_text_and_nested_value_types(self):
        row = deepcopy(self.rows["Abduction"])
        row["clauses"][1]["value"] += " "
        with self.assertRaisesRegex(ValueError, "/preconditions/0"):
            check_row(row, self.cards["Abduction"], self.by_name)
        clause = dict(
            path="/data_schema",
            value={"minimum": True},
            status="unchecked",
            inputs=[],
            note="No payload supplied.",
        )
        with self.assertRaisesRegex(ValueError, "differs from source"):
            check_clause(clause, "/data_schema", {"minimum": 1}, {}, "Test")

    def test_overclaimed_or_unbound_clause(self):
        name = "Abduction"
        for change in (
            {"status": "proved"},
            {"status": "checked", "inputs": []},
            {"status": "partial", "inputs": []},
            {"status": "unchecked", "inputs": ["n_anomalies"]},
            {"status": "partial", "inputs": ["n_anomalies", "n_anomalies"]},
            {"status": "checked", "inputs": ["n_not_in_rule"]},
            {"note": " "},
            {"verified": True},
        ):
            row = deepcopy(self.rows[name])
            row["clauses"][0].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                check_row(row, self.cards[name], self.by_name)

    def test_review_cannot_claim_whole_definition_verification(self):
        for changed, error in (
            (self.data.replace(b'"incomplete"', b'"complete"', 1), "definition_verification"),
            (
                self.data.replace(b'"definition_verification":"incomplete"', b'"complete":true', 1),
                "coverage fields",
            ),
        ):
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                verify_coverage(changed, self.cards, self.rules)

    def test_dependency_cannot_be_omitted_or_treated_as_checked(self):
        for name in ("Vote", "DensityRatchet"):
            row = self.rows[name]
            edges = row["dependencies"]
            with self.subTest(name=name), self.assertRaises(ValueError):
                check_row({**row, "dependencies": edges[1:]}, self.cards[name], self.by_name)
            for key in ("alias", "relation", "handle", "ref", "variant_sha256", "kind", "status"):
                altered = deepcopy(row)
                altered["dependencies"][0][key] = "checked" if key == "status" else "changed"
                with self.subTest(name=name, key=key), self.assertRaises(ValueError):
                    check_row(altered, self.cards[name], self.by_name)
