"""Minting over MCP checks the versions a card names before it stores anything."""

from __future__ import annotations

import importlib.util
import json
import unittest

import pytest

if importlib.util.find_spec("mcp") is None:
    raise unittest.SkipTest("mcp extra is not installed")

from sema.core.hashing import generate_sema_hash
from sema.mcp import server
from sema.taxonomy_graph.graph_store import GraphStore


def word(handle, mechanism, *path, **fields):
    meta = {"path": list(path or ("Physics", "Dynamics")), "ring": 0, "tier": 1}
    return {
        "handle": handle,
        "mechanism": mechanism,
        "gloss": f"{handle} in short.",
        "_meta": meta | fields.pop("meta", {}),
        **fields,
    }


EARLIER = generate_sema_hash(word("Gate", "Open the gate by hand."))["full_id"]


@pytest.fixture
def cards(tmp_path, monkeypatch):
    database = str(tmp_path / "workspace.db")
    store = GraphStore(database)
    store.add_pattern(word("Gate", "Open the gate on a signal.", meta={"supersedes": [EARLIER]}))
    store.add_pattern(word("Council", "Decide together.", "Society", "Governance"))
    monkeypatch.setattr(server, "DEFAULT_DB_PATH", database)
    monkeypatch.setattr(server, "REGISTRY_MGR", server.RegistryManager(db_path=database))
    return server.REGISTRY_MGR.registry


def mint(card):
    return json.loads(server._sema_mint(json.dumps(card)))


def linked(ref, kind="references", **fields):
    return word("Door", "Pass the {{gate}}.", dependencies={kind: {"gate": ref}}, **fields)


def test_a_link_to_another_version_is_refused_before_anything_is_stored(cards):
    current = cards["Gate"]["sema_id"]
    explained = f"Gate#{EARLIER.split(':')[-1][:4]} is an older version of this word. "
    made_up = "sema:Gate#mh:SHA-256:" + "0" * 64
    for card, reason in (
        (linked(EARLIER), explained + f"The version here is {current}"),
        (word("Door", "Pass.", extends=EARLIER), explained + f"The version here is {current}"),
        (linked(made_up), "does not match local card"),
        (word("Door", "Pass.", extends=made_up), "is not the active definition of 'Gate'"),
    ):
        answer = mint(card)
        assert answer["success"] is False
        assert any(reason in error for error in answer["errors"]), answer
        assert GraphStore(server.DEFAULT_DB_PATH).get_pattern_hash("Door") is None


def test_an_earlier_id_of_the_card_itself_is_replaced(cards):
    card = linked(cards["Gate"]["sema_id"], sema_id=EARLIER, sema_ref="Door#1234", sema_stub="1234")
    answer = mint(card)
    assert answer["success"] is True
    assert answer["sema_id"] == generate_sema_hash(card)["full_id"]


def test_hard_links_cannot_point_to_a_higher_layer(cards):
    council = cards["Council"]["sema_id"]
    for kind in ("accepts", "composes_with"):
        answer = mint(linked(council, kind))
        assert answer["success"] is False and "Layer direction violation" in answer["errors"][0]
    for kind in ("yields", "references"):
        assert mint(linked(council, kind))["success"] is True


def test_a_word_cannot_move_above_the_words_that_use_it(cards):
    assert mint(linked(cards["Gate"]["sema_id"], "accepts"))["success"] is True
    above = word("Gate", "Open the gate after a vote.", "Society", "Governance")
    answer = mint(above)
    assert answer["success"] is False
    assert "'Door' (Physics) cannot depend on 'Gate' (Society)" in answer["errors"][0]
    assert cards["Gate"]["mechanism"] == "Open the gate on a signal."
    assert mint(linked(cards["Gate"]["sema_id"], "references"))["success"] is True
    assert mint(above)["success"] is True


def test_the_short_name_of_the_metadata_counts_too(cards):
    """The schema reads `meta` as `_meta`. The layer check didn't, and the word had no layer."""

    def shortened(card):
        return {"meta" if key == "_meta" else key: value for key, value in card.items()}

    refused = mint(shortened(linked(cards["Council"]["sema_id"], "accepts")))
    assert refused["success"] is False and "Layer direction violation" in refused["errors"][0]
    card = linked(cards["Gate"]["sema_id"])
    assert mint(shortened(card))["sema_id"] == generate_sema_hash(card)["full_id"]
    stored = server.REGISTRY_MGR.registry["Door"]
    assert (stored["_meta"], stored["sema_layer"]) == (card["_meta"], "Physics")
    assert "meta" not in stored


def test_the_answer_names_a_word_that_was_replaced(cards):
    first = mint(word("Door", "Pass."))
    assert first["message"] == "Pattern 'Door' minted successfully."
    assert mint(word("Door", "Pass."))["message"] == first["message"]
    second = mint(word("Door", "Pass quickly."))
    assert second["message"] == f"{first['message']} It replaces {first['sema_id']}."
