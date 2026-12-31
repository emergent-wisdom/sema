"""Humans and JSON consumers can inspect why a keyword hit appeared."""

import json
from unittest.mock import Mock

import pytest

from sema.cli import main
from sema.core.registry import RegistryManager, get_bundled_db_path


def test_search_output_explains_keyword_matches(monkeypatch, capsys):
    match = {
        "handle": "Silencevote",
        "sema_ref": "Silencevote#0000",
        "gloss": "Count explicit assent.",
        "mechanism": "Record missing replies.",
        "layer": "Society",
        "category": "Protocols",
        "score": 0.6,
        "source": "keyword",
        "matched_terms": ["reply"],
        "matched_fields": ["situations"],
        "search_hint": "Nobody sent a reply.",
        "see_also": [{"handle": "ObjectionWindow", "question": "Can the period end?"}],
    }
    manager = Mock()
    manager.search.return_value = [match]
    manager.get_pattern.return_value = {"handle": "Silencevote"}
    manager.get_context.return_value = {"dependencies": [], "used_by": []}
    monkeypatch.setattr(main, "get_registry", lambda: manager)

    main.search_patterns("reply", use_semantic=False, as_json=True)
    output = capsys.readouterr()
    assert "Keyword search" in output.err
    (result,) = json.loads(output.out)
    for field in ("matched_terms", "matched_fields", "search_hint", "see_also"):
        assert result["_" + field] == match[field]
    main.search_patterns("reply", use_semantic=False, verbose=True)
    output = capsys.readouterr()
    assert "Keyword search" in output.out
    assert "Matched words: reply" in output.out
    assert "Matched fields: situations" in output.out
    assert "Can the period end?" in output.out


def test_search_json_distinguishes_reference_matches_and_refuses_substitution(monkeypatch, capsys):
    registry = RegistryManager(db_path=get_bundled_db_path())
    monkeypatch.setattr(main, "get_registry", lambda: registry)
    card = registry.registry["Care"]
    for ref, kind in ((card["sema_ref"], "short"), (card["sema_id"], "full")):
        main.search_patterns(ref, as_json=True)
        (hit,) = json.loads(capsys.readouterr().out)
        assert hit["_reference_match"] == kind
        assert hit["_search_source"] == "reference"
        assert hit["sema_id"] == card["sema_id"]

    old = card["_meta"]["supersedes"][0]
    for request in (old, "find " + old, old + " or " + card["sema_id"]):
        with pytest.raises(SystemExit) as exc:
            main.search_patterns(request, as_json=True, use_semantic=True)
        assert exc.value.code
        out = capsys.readouterr()
        assert out.err and not out.out


def test_show_and_resolve_check_the_supplied_digest(monkeypatch, capsys):
    registry = RegistryManager(db_path=get_bundled_db_path())
    monkeypatch.setattr(main, "get_registry", lambda: registry)
    card = registry.registry["Care"]
    for ref in ("Care", card["sema_ref"], card["sema_id"]):
        main.show_pattern(ref, as_json=True)
        assert json.loads(capsys.readouterr().out) == card
        assert "Care" in main.resolve_graph(ref)
        capsys.readouterr()

    old = card["_meta"]["supersedes"][0]
    for read in (main.show_pattern, main.resolve_graph):
        with pytest.raises(SystemExit) as exc:
            read(old)
        assert exc.value.code
        output = capsys.readouterr()
        assert "exact card" in output.err
        assert f"older version of this word. The version here is {card['sema_id']} " in output.err
        assert not output.out
