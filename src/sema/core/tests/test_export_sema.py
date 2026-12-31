"""Tests for the vocabulary export script."""

import importlib.util
import json
from collections import Counter
from pathlib import Path


def load_export_module():
    repo_root = Path(__file__).resolve().parents[4]
    script = repo_root / "scripts" / "export" / "export_sema.py"
    spec = importlib.util.spec_from_file_location("export_sema", script)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_normalize_export_order_keeps_compat_fields_after_dependencies():
    export_sema = load_export_module()
    card = {
        "handle": "Example",
        "mechanism": "Uses {{thing}}.",
        "sema_id": "sema:Example#mh:SHA-256:" + ("a" * 64),
        "sema_ref": "Example#aaaa",
        "sema_stub": "aaaa",
        "sema_layer": "Mind",
        "sema_category": "Reasoning",
        "dependencies": {
            "references": {
                "thing": "sema:Thing#mh:SHA-256:" + ("b" * 64),
            }
        },
    }

    export_sema.normalize_export_order(card)

    assert list(card)[-3:] == ["dependencies", "sema_layer", "sema_category"]


def test_exporter_prioritizes_checkout_source():
    export_sema = load_export_module()
    repo_root = Path(__file__).resolve().parents[4]

    assert Path(export_sema.sys.path[0]).resolve() == repo_root / "src"
    assert Path(export_sema.generate_sema_hash.__code__.co_filename).resolve() == (
        repo_root / "src" / "sema" / "core" / "hashing.py"
    )


def test_packaged_graph_preserves_every_definition_and_typed_binding():
    data = Path(__file__).resolve().parents[4] / "data"
    graph = json.loads((data / "graph.json").read_bytes())
    cards = {p.stem: json.loads(p.read_bytes()) for p in (data / "vocabulary").glob("*.json")}
    ids = {node["id"]: node["sema_id"] for node in graph["nodes"]}
    assert len(ids) == len(graph["nodes"]) == graph["stats"]["node_count"]
    assert ids == {h: card["sema_id"] for h, card in cards.items()}
    expected = Counter(
        (h, relation, alias, target)
        for h, card in cards.items()
        for relation, links in card.get("dependencies", {}).items()
        for alias, target in links.items()
    )
    expected.update(
        (h, "extends", "extends", card["extends"]) for h, card in cards.items() if "extends" in card
    )
    assert graph["stats"]["edge_count"] == len(graph["edges"])
    assert (
        Counter(
            (edge["source"], edge["relation"], edge["key"], ids[edge["target"]])
            for edge in graph["edges"]
        )
        == expected
    )


def test_exporter_prefers_explicit_database_environment(monkeypatch, tmp_path):
    export_sema = load_export_module()
    explicit_db = tmp_path / "taxonomy.db"
    monkeypatch.setenv("SEMA_DB_PATH", str(explicit_db))

    def unexpected_get_config():
        raise AssertionError("profile config should not be read")

    monkeypatch.setattr(export_sema, "get_config", unexpected_get_config)

    assert export_sema.get_db_path() == str(explicit_db)
