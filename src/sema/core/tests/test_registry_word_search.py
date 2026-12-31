"""Keyword search matches each meaningful query word, not only the whole query."""

import json
import sqlite3
from pathlib import Path

import pytest

from sema.core.registry import RegistryManager


def _registry(tmp_path, patterns):
    database = tmp_path / "taxonomy.db"
    connection = sqlite3.connect(database)
    connection.execute(
        "CREATE TABLE nodes (id TEXT PRIMARY KEY, text TEXT NOT NULL, metadata TEXT NOT NULL,"
        " node_type TEXT NOT NULL, embedding BLOB)"
    )
    connection.execute(
        "CREATE TABLE edges (id TEXT PRIMARY KEY, source_id TEXT, target_id TEXT,"
        " edge_type TEXT, alias TEXT)"
    )
    for handle, gloss, layer, category in patterns:
        pattern = {
            "handle": handle,
            "sema_ref": f"{handle}#0000",
            "gloss": gloss,
            "mechanism": "",
            "sema_layer": layer,
            "sema_category": category,
        }
        connection.execute(
            "INSERT INTO nodes VALUES (?, ?, ?, 'PATTERN', NULL)",
            (f"node-{handle}", handle, json.dumps({"pattern": pattern})),
        )
    connection.commit()
    connection.close()
    return RegistryManager(vocab_dir=tmp_path / "vocabulary", db_path=str(database))


def _handles(results):
    return [r["handle"] for r in results]


@pytest.fixture
def registry(tmp_path):
    return _registry(
        tmp_path,
        [
            ("Shrink", "Reduce a failing input to the smallest case", "Mind", "Strategy"),
            ("Compress", "Make a message smaller", "Infrastructure", "Primitives"),
            ("Break", "Stop a loop", "Infrastructure", "Primitives"),
            ("CircuitBreaker", "Stop calls to a failing service", "Infrastructure", "Primitives"),
            ("Unrelated", "Something else entirely", "Society", "Protocols"),
        ],
    )


def test_shared_bootstrap_queries_work_without_embeddings():
    root = Path(__file__).resolve().parents[4]
    registry = RegistryManager(
        vocab_dir=root / "data/vocabulary", db_path=str(root / "data/taxonomy.db")
    )
    queries = (root / "rust/tests/search.jsonl").read_bytes()
    for query, name, term in map(json.loads, queries.splitlines()):
        hit = registry.search(query, use_semantic=False)[0]
        assert hit["handle"] == name and term in hit["matched_terms"]
        assert "situations" in hit["matched_fields"]
        assert hit["search_hint"] in registry.registry[name]["_meta"]["situations"]
    assert registry.search("jvzqxrslk", use_semantic=False) == []
    hit = registry.search("Brakefade", use_semantic=False)[0]
    assert hit["see_also"][0]["handle"] == "StopDrill"


def test_reference_search_stops_before_text_ranking_or_embeddings(monkeypatch):
    root = Path(__file__).resolve().parents[4]
    registry = RegistryManager(db_path=str(root / "data/taxonomy.db"))
    card = registry.registry["Care"]
    current = card["sema_id"]
    old = card["_meta"]["supersedes"][0]
    monkeypatch.setattr(registry, "_search_word_index", lambda: pytest.fail("text ranking"))
    for ref, match in [(card["sema_ref"], "short"), (current, "full")]:
        (row,) = registry.search(ref)
        assert row["sema_id"] == current and row["reference_match"] == match
    with pytest.raises(ValueError, match="filter"):
        registry.search(current, layer="Physics")
    for ref in (
        old,
        current[:-1],
        old + " or " + current,
        "What is " + old + "?",
        f"What is {card['sema_ref']}?",
        f"({card['sema_ref']})",
        card["sema_ref"] + "#",
        "StateLock#zzzz",
        "Nowhere#12ab",
        "Nowhere#mh:SHA-256:12ab",
        "sema:Care#",
    ):
        with pytest.raises(ValueError):
            registry.search(ref)
    card["mechanism"] += " Edited."
    with pytest.raises(ValueError, match="does not match"):
        registry.search(current)


@pytest.mark.parametrize(
    "query",
    [
        "C#",
        "F# parser",
        "C#/.NET",
        "issue #42",
        "issue#1234",
        "PR#12 is waiting",
        "tickets #12 and #14",
        "a#b",
        "#planning",
        "Break#42 is blocked",
        "https://example.org/#section",
    ],
)
def test_ordinary_text_may_contain_a_number_sign(registry, query):
    assert registry._reference_results(query, None) is None
    assert isinstance(registry.search(query, use_semantic=False), list)


def test_a_question_finds_the_pattern_holding_its_words(registry):
    results = registry.search("make a failing test case smaller", use_semantic=False)

    assert _handles(results)[0] == "Shrink"
    assert "Unrelated" not in _handles(results)


def test_suffixes_are_stripped_on_both_sides(registry):
    results = registry.search("shrinking inputs", use_semantic=False)

    assert _handles(results)[0] == "Shrink"


def test_a_whole_name_beats_a_name_that_contains_it(registry):
    assert _handles(registry.search("Break", use_semantic=False))[0] == "Break"
    assert _handles(registry.search("circuit breaker", use_semantic=False))[0] == "CircuitBreaker"


def test_search_questions_point_at_another_word_without_inflating_the_sender(registry):
    question = "Which calls should be blocked during repeated failures?"
    link = {"handle": "CircuitBreaker", "question": question}
    registry.registry["Break"]["_meta"] = {"see_also": [link, link, {"handle": []}]}
    registry.registry["CircuitBreaker"]["_meta"] = {"situations": [question]}
    results = registry.search("Break", use_semantic=False)
    assert results[0]["see_also"] == [link]
    assert _handles(registry.search(question, use_semantic=False))[0] == "CircuitBreaker"
    assert "Break" not in _handles(registry.search("blocked calls", use_semantic=False))
    assert list(registry.resolve("Break")) == ["Break"]

    registry.registry["CircuitBreaker"]["_meta"]["situations"] = ["A different question"]
    assert "see_also" not in registry.search("Break", use_semantic=False)[0]


def test_situations_are_search_hints_and_report_the_original_terms(registry):
    registry.registry["Shrink"]["_meta"] = {
        "situations": [
            "I want a smaller example",
            "Thousands of log entries hide the one record that triggers a crash",
        ]
    }
    hit = registry.search("logs triggering crashes", use_semantic=False)[0]
    assert hit["handle"] == "Shrink"
    assert hit["matched_fields"] == ["situations"]
    assert hit["matched_terms"] == ["logs", "triggering", "crashes"]
    assert hit["search_hint"].startswith("Thousands")
    assert "situations" not in hit
    assert "Shrink" not in _handles(
        registry.search("logs triggering crashes", category="Primitives", use_semantic=False)
    )
    assert registry.search("stopping", use_semantic=False)[0]["matched_terms"] == ["stopping"]


def test_untrusted_or_very_long_search_hints_are_bounded(registry):
    registry.registry["Break"]["_meta"] = {"situations": "unexpected"}
    registry.registry["Shrink"]["_meta"] = {
        "situations": [None, {"query": "unexpected"}, "unexpected " * 25, "unexpected"]
    }
    assert registry.search("unexpected", use_semantic=False) == []
    assert registry.search("  ", use_semantic=False) == []


def test_one_exact_handle_beats_every_incidental_match(registry):
    registry.registry["Break"]["_meta"] = {"situations": ["Compress " * 20]}
    registry.registry["Break"]["mechanism"] = "Compress " * 600
    assert _handles(registry.search("Compress", use_semantic=False))[0] == "Compress"


def test_long_question_searches_beyond_eight_terms(registry):
    words = "wheat flour eggs butter milk buns coffee tea failing input"
    hit = registry.search(words, use_semantic=False)[0]
    assert hit["handle"] == "Shrink"
    assert hit["matched_terms"] == ["failing", "input"]


def test_rare_words_count_more_than_common_ones(tmp_path):
    common = [(f"Common{i}", "a failing step", "Mind", "Strategy") for i in range(20)]
    registry = _registry(tmp_path, common + [("Rare", "an idempotent write", "Mind", "Strategy")])

    results = registry.search("idempotent failing", use_semantic=False)

    assert _handles(results)[0] == "Rare"


def test_word_matches_respect_the_scope(registry):
    results = registry.search("failing smaller", use_semantic=False, category="Primitives")

    assert set(_handles(results)) <= {"Compress", "Break", "CircuitBreaker"}
    assert "Shrink" not in _handles(results)


def test_word_matches_are_capped(tmp_path):
    many = [(f"Pattern{i}", "a failing step", "Mind", "Strategy") for i in range(80)]
    registry = _registry(tmp_path, many)

    assert len(registry.search("failing step", use_semantic=False)) == 50
