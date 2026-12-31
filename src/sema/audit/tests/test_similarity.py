"""The similarity audit has to compare the words that the database really holds."""

import sqlite3
from contextlib import closing

import numpy as np
import pytest

from sema.audit import similarity


@pytest.fixture
def database(tmp_path, monkeypatch):
    path = tmp_path / "words.db"
    with closing(sqlite3.connect(path)) as conn:
        conn.execute("CREATE TABLE nodes (id, node_type, text, metadata, embedding)")
        conn.execute("CREATE TABLE edges (id, source_id, target_id, edge_type, alias, metadata)")
        for name, vector in (("Near", [1, 0]), ("Close", [1, 0.1]), ("Far", [0, 1])):
            blob = np.array(vector, dtype=np.float32).tobytes()
            conn.execute("INSERT INTO nodes VALUES (?, 'PATTERN', ?, '{}', ?)", (name, name, blob))
        conn.commit()
    monkeypatch.setattr(similarity, "DB_PATH", str(path))
    return path


def test_similar_words_without_a_link_are_reported(database, capsys):
    similarity.audit_similarity()
    report = capsys.readouterr().out
    assert "Loaded 3 words" in report
    assert "Found 1 pairs" in report
    assert "Near <-> Close" in report


def test_any_link_between_two_words_counts(database, capsys):
    with closing(sqlite3.connect(database)) as conn:
        conn.execute("INSERT INTO edges VALUES ('e', 'Close', 'Near', 'REFERENCES', NULL, '{}')")
        conn.commit()
    similarity.audit_similarity()
    assert "Found 0 pairs" in capsys.readouterr().out


def test_an_audit_that_compares_nothing_does_not_pass(database):
    with closing(sqlite3.connect(database)) as conn:
        conn.execute("UPDATE nodes SET embedding = NULL")
        conn.commit()
    with pytest.raises(SystemExit, match="nothing was compared"):
        similarity.audit_similarity()
