"""Clause reviews must never follow an edited card by handle alone."""

import json
import sys
from pathlib import Path

import pytest

from sema.cli import main as cli
from sema.core import coverage
from sema.core.hashing import generate_sema_hash
from sema.core.registry import RegistryManager, get_bundled_db_path


@pytest.fixture(scope="module")
def bootstrap():
    path = get_bundled_db_path()
    assert path
    return RegistryManager(db_path=path)


def test_bundled_reviews_match_the_full_bootstrap(bootstrap):
    cards = bootstrap.registry
    assert cards.keys() == coverage._reviews().keys()
    for handle, card in cards.items():
        report = coverage.coverage_report(cards, card["sema_id"])
        assert report["root"] == handle
        assert report["count"] == 1
        row = report["records"][handle]
        assert row["ref"] == card["sema_id"]
        assert row["schema"] == "sema-coverage-v2"
        assert row["definition_verification"] == "incomplete"
        assert any(c["status"] != "checked" for c in row["clauses"])


def test_active_skills_and_dependency_pins(bootstrap):
    path = Path(__file__).resolve().parents[4] / "libraries/agent-skills/cards.jsonl"
    if not path.is_file():
        pytest.skip("Agent Skills definitions are a separate install")
    skills = {c["handle"]: c for c in map(json.loads, path.read_bytes().splitlines())}
    assert coverage._reviews(skills=True).keys() == skills.keys()
    cards = bootstrap.registry | skills
    for name, card in skills.items():
        report = coverage.coverage_report(cards, card["sema_id"], 1)
        review = report["records"][name]
        assert len(review["clauses"]) == 3
        assert review["schema"] == "sema-coverage-v2"
        assert review["definition_verification"] == "incomplete"
        assert any(c["status"] != "checked" for c in review["clauses"])
        assert report["records"].keys() == {name, *(d["handle"] for d in review["dependencies"])}
    with pytest.raises(ValueError, match="Unknown pattern"):
        coverage.coverage_report(bootstrap.registry, "BehaviorTestSlices")
    with pytest.raises(ValueError, match="Reference does not match"):
        coverage.coverage_report(skills, "BehaviorTestSlices#aaaa")
    cards["DeepModuleDesign"] = dict(cards["DeepModuleDesign"], mechanism="Local revision")
    with pytest.raises(ValueError, match="DeepModuleDesign"):
        coverage.coverage_report(cards, "BehaviorTestSlices")


def test_review_pins_are_independent(monkeypatch):
    coverage._reviews.cache_clear()
    monkeypatch.setattr(coverage, "SKILL_COVERAGE_SHA256", "0" * 64)
    with pytest.raises(ValueError, match="Agent Skills clause review digest mismatch"):
        coverage._reviews(skills=True)
    assert len(coverage._reviews()) == 643


def test_depth_and_distinct_targets(bootstrap):
    cards = bootstrap.registry
    report = coverage.coverage_report(cards, cards["Think"]["sema_ref"], 2)
    assert report["depth"] == 2
    assert report["count"] == 5
    assert set(report["records"]) == {"Think", "Context", "Datum", "Identity", "Constraint"}
    report = coverage.coverage_report(cards, "ExponentialBackoff", 1)
    assert report["count"] == 2
    assert "Backoff" in report["records"]
    edges = report["records"]["ExponentialBackoff"]["dependencies"]
    assert {edge["relation"] for edge in edges} == {"extends", "references"}


def test_reports_do_not_share_mutable_reviews(bootstrap):
    report = coverage.coverage_report(bootstrap.registry, "Think")
    report["records"]["Think"]["dependencies"].clear()
    assert coverage.coverage_report(bootstrap.registry, "Think", 1)["count"] == 3


def test_active_handle_must_match_before_normalization(bootstrap):
    cards = bootstrap.registry.copy()
    cards["Think"] = dict(cards["Think"], handle="Think!")
    with pytest.raises(ValueError, match="Think"):
        coverage.coverage_report(cards, "Think")


@pytest.mark.parametrize("ref", ["Unknown", "Think#", "Think#5", "Think#0000", "Think#" + "f" * 64])
def test_rejects_bad_reference(bootstrap, ref):
    with pytest.raises(ValueError):
        coverage.coverage_report(bootstrap.registry, ref)


@pytest.mark.parametrize("depth", [-1, True, 0.1])
def test_rejects_invalid_depth(bootstrap, depth):
    with pytest.raises(ValueError, match="nonnegative integer"):
        coverage.coverage_report(bootstrap.registry, "Think", depth)


@pytest.mark.parametrize("handle,depth", [("Think", 0), ("Context", 0), ("Constraint", 2)])
@pytest.mark.parametrize("keep_stale_id", [False, True])
def test_edited_definitions_cannot_borrow_a_review(bootstrap, handle, depth, keep_stale_id):
    cards = bootstrap.registry.copy()
    changed = cards[handle] = dict(cards[handle], mechanism="Local replacement")
    if not keep_stale_id:
        changed["sema_id"] = generate_sema_hash(changed)["full_id"]
    with pytest.raises(ValueError, match=handle):
        coverage.coverage_report(cards, "Think", depth)


def test_missing_dependency_and_unreviewed_local_card(bootstrap):
    cards = bootstrap.registry.copy()
    del cards["Datum"]
    with pytest.raises(ValueError, match="Datum"):
        coverage.coverage_report(cards, "Think")
    cards["Local"] = {"handle": "Local", "mechanism": "Local definition"}
    with pytest.raises(ValueError, match="No clause review for Local"):
        coverage.coverage_report(cards, "Local")


def test_rejects_changed_review_file(bootstrap, monkeypatch):
    coverage._reviews.cache_clear()
    monkeypatch.setattr(coverage, "COVERAGE_SHA256", "0" * 64)
    with pytest.raises(ValueError, match="digest mismatch"):
        coverage.coverage_report(bootstrap.registry, "Think")


def test_coverage_command(bootstrap, monkeypatch, capsys):
    monkeypatch.setattr(cli, "_registry_manager", bootstrap)
    monkeypatch.setattr(sys, "argv", ["sema", "coverage", "Think", "--depth", "1"])
    cli.main()
    assert json.loads(capsys.readouterr().out) == coverage.coverage_report(
        bootstrap.registry, "Think", 1
    )
    monkeypatch.setattr(sys, "argv", ["sema", "coverage", "Think#bad"])
    with pytest.raises(SystemExit) as exc:
        cli.main()
    assert exc.value.code != 0
    assert "Think" in capsys.readouterr().err


@pytest.mark.parametrize("interface", ["command", "mcp"])
def test_a_replaced_id_is_explained_in_an_older_database(monkeypatch, capsys, tmp_path, interface):
    """A database from 0.10.0 or earlier records its IDs under canonicalization 2."""
    from sema.taxonomy_graph.graph_store import GraphStore

    def word(handle, mechanism, **fields):
        meta = {"path": ["Mind", "Reasoning"], "ring": 0, "tier": 1}
        meta["supersedes"] = fields.pop("supersedes", [])
        return {"handle": handle, "mechanism": mechanism, "gloss": "Kept.", "_meta": meta, **fields}

    base = word("Base", "Decide.")
    base_id = generate_sema_hash(base, canonicalization=2)["full_id"]
    old = generate_sema_hash(word("Kept", "The rule before."), canonicalization=2)["full_id"]
    # The two canonicalizations give this card different IDs.
    kept = word("Kept", "Ask {{judge}}.", supersedes=[old])
    kept["dependencies"] = {"references": {"judge": base_id}}
    ids = {generate_sema_hash(kept, canonicalization=version)["full_id"] for version in (2, 3)}
    assert len(ids) == 2
    db = str(tmp_path / "older.db")
    store = GraphStore(db)
    store.set_canonicalization(2)
    store.add_pattern(base)
    store.add_pattern(kept)
    manager = RegistryManager(db_path=db)
    if interface == "mcp":
        pytest.importorskip("mcp")
        from sema.mcp import server

        monkeypatch.setattr(server, "REGISTRY_MGR", manager)
        answer = json.loads(server.sema_coverage(old))["error"]
    else:
        monkeypatch.setattr(cli, "_registry_manager", manager)
        monkeypatch.setattr(sys, "argv", ["sema", "coverage", old])
        with pytest.raises(SystemExit):
            cli.main()
        answer = capsys.readouterr().err
    assert "is an older version of this word" in answer
    assert manager.registry["Kept"]["sema_id"] in answer


def test_mcp_coverage_uses_active_store_and_sees_changes(bootstrap, monkeypatch, tmp_path):
    pytest.importorskip("mcp")
    import shutil
    import sqlite3

    from sema.mcp import server

    db = tmp_path / "workspace.db"
    shutil.copyfile(bootstrap.db_path, db)
    monkeypatch.setattr(server, "REGISTRY_MGR", RegistryManager(db_path=str(db)))
    assert json.loads(server.sema_coverage("Think")) == coverage.coverage_report(
        bootstrap.registry, "Think"
    )
    con = sqlite3.connect(db)
    try:
        con.execute("DELETE FROM nodes WHERE node_type='PATTERN' AND text='Context'")
        con.commit()
    finally:
        con.close()
    assert "error" in json.loads(server.sema_coverage("Think"))
