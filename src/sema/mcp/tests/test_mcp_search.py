"""MCP search response-size regression tests."""

from __future__ import annotations

import importlib.util
import json
import unittest

if importlib.util.find_spec("mcp") is None:
    raise unittest.SkipTest("mcp extra is not installed")

from sema.core.hashing import generate_sema_hash
from sema.core.registry import RegistryManager, get_bundled_db_path
from sema.mcp import server


def test_lookup_and_expansion_respect_the_exact_id(monkeypatch):
    database = get_bundled_db_path()
    assert database is not None
    manager = RegistryManager(db_path=database)
    monkeypatch.setattr(server, "REGISTRY_MGR", manager)
    monkeypatch.setattr(server, "DEFAULT_DB_PATH", database)
    card = manager.registry["Care"]
    ref = card["sema_id"]
    assert json.loads(server.sema_lookup(ref)) == card
    assert json.loads(server.sema_resolve(ref))["root"] == "Care"
    result = json.loads(server.sema_validate(json.dumps(card)))
    assert result["valid"] and result["sema_id"] == ref
    modified = {**card, "mechanism": "A different definition presented under the old ID."}
    result = json.loads(server.sema_validate(json.dumps(modified)))
    assert not result["valid"] and "sema_id" not in result
    assert json.loads(server.sema_lookup(ref)) == card
    wrong = ref[:-1] + ("0" if ref[-1] != "0" else "1")
    for result in (server.sema_lookup(wrong), server.sema_resolve(wrong)):
        assert set(json.loads(result)) == {"error"}


def test_search_checks_the_original_id_even_when_the_name_is_cached(monkeypatch):
    database = get_bundled_db_path()
    manager = RegistryManager(db_path=database)
    monkeypatch.setattr(server, "REGISTRY_MGR", manager)
    monkeypatch.setattr(server, "DEFAULT_DB_PATH", database)
    card = manager.registry["Care"]
    ref = card["sema_id"]
    for query, kind in [(card["sema_ref"], "short"), (ref, "full"), (ref, "full")]:
        (reply,) = json.loads(server.sema_search(query))
        assert reply["sema_id"] == ref and reply["reference_match"] == kind
    wrong = ref[:-1] + ("0" if ref[-1] != "0" else "1")
    for query in (card["_meta"]["supersedes"][0], wrong, f"Which card is {wrong}?"):
        assert set(json.loads(server.sema_search(query))) == {"error"}
    assert "filter" in json.loads(server.sema_search(ref, layer="Society"))["error"]


def test_validate_refuses_a_correctly_identified_card_with_an_inactive_dependency(monkeypatch):
    database = get_bundled_db_path()
    manager = RegistryManager(db_path=database)
    monkeypatch.setattr(server, "REGISTRY_MGR", manager)
    monkeypatch.setattr(server, "DEFAULT_DB_PATH", database)
    alternate = {**manager.registry["Work"], "mechanism": "A different edition of work."}
    old_work = generate_sema_hash(alternate)["full_id"]
    card = {
        "handle": "Received",
        "mechanism": "Record {{work}}.",
        "_meta": {"path": ["Mind", "Reasoning"], "ring": 1, "tier": 1},
        "dependencies": {"references": {"work": old_work}},
    }
    card["sema_id"] = generate_sema_hash(card)["full_id"]
    response = json.loads(server.sema_validate(json.dumps(card)))
    assert not response["valid"] and "sema_id" not in response
    assert "Work" in response["errors"][0]
    assert "Received" not in manager.registry


def test_broad_search_is_bounded_and_compact(monkeypatch):
    database = get_bundled_db_path()
    assert database is not None
    monkeypatch.setattr(server, "DEFAULT_DB_PATH", database)
    monkeypatch.setattr(server, "REGISTRY_MGR", RegistryManager(db_path=database))
    server._SESSION.reset()

    results = json.loads(server.sema_search("the", limit=500))

    assert len(results) == 20
    assert all("_summary" not in result for result in results[:3])
    assert all(result.get("_summary") is True for result in results[3:])
    assert all("mechanism" not in result for result in results[3:])
    assert len(server._SESSION.served_patterns) == 3


def test_search_inside_a_category(monkeypatch):
    database = get_bundled_db_path()
    assert database is not None
    monkeypatch.setattr(server, "DEFAULT_DB_PATH", database)
    monkeypatch.setattr(server, "REGISTRY_MGR", RegistryManager(db_path=database))
    server._SESSION.reset()

    results = json.loads(server.sema_search("the", limit=20, category="verification"))

    assert results
    assert {r.get("category") for r in results} == {"Verification"}


def test_search_with_an_unknown_category_lists_the_valid_ones(monkeypatch):
    database = get_bundled_db_path()
    assert database is not None
    monkeypatch.setattr(server, "DEFAULT_DB_PATH", database)
    monkeypatch.setattr(server, "REGISTRY_MGR", RegistryManager(db_path=database))
    server._SESSION.reset()

    response = json.loads(server.sema_search("lock", category="Verificaton"))

    assert "Unknown category 'Verificaton'" in response["error"]
    assert "Verification" in response["error"]
