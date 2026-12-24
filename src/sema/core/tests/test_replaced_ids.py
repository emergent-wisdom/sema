"""An ID from an older version is refused, and the answer names the current word."""

import pytest

from sema.core.coverage import coverage_report
from sema.core.hashing import generate_sema_hash
from sema.core.registry import RegistryManager, get_bundled_db_path, older_version
from sema.core.workspace import GraphWorkspace


def explanation(old, current):
    name, _, digest = old.removeprefix("sema:").partition("#")
    digest = digest.removeprefix("mh:SHA-256:")
    return (
        f"{name}#{digest[:4]} {'matches' if len(digest) == 4 else 'is'} an older version of this "
        f"word. The version here is {current} and its meaning may differ. Ask the sender for the "
        "exact card they used, or agree with them on the current version before continuing."
    )


@pytest.fixture(scope="module")
def workspace():
    registry = RegistryManager(db_path=get_bundled_db_path())
    # Thousands of calls read one unchanged database.
    registry.refresh = lambda: None
    return GraphWorkspace(registry_manager=registry)


def replaced(registry):
    for card in registry.values():
        for old in card["_meta"].get("supersedes", []):
            yield old, card["sema_id"]


def word(handle, mechanism="A rule.", **fields):
    card = {"handle": handle, "mechanism": mechanism, **fields}
    digest = generate_sema_hash(card)
    return card | {"sema_id": digest["full_id"], "sema_stub": digest["stub"]}


def test_every_replaced_id_is_refused_with_the_current_word(workspace):
    count = 0
    for old, current in replaced(workspace.registry):
        name, digest = old.removeprefix("sema:").split("#mh:SHA-256:")
        short = f"{name}#{digest[:4]}"
        for ref, args, strict in (
            (old, {"ref": old}, True),
            (old, {"ref": short, "your_hash": digest}, False),
            (short, {"ref": name, "your_hash": digest[:4]}, False),
        ):
            assert workspace.handshake(**args, strict=strict) == {
                "verdict": "HALT",
                "handle": name,
                "reason": "OLDER VERSION",
                "full_sema_id": current,
                "action": explanation(ref, current),
                "canonicalization": 3,
                "mode": "strict" if strict else "cooperative",
            }
        assert workspace.lookup(old) == {"error": explanation(old, current)}
        count += 1
    assert count == 2063


def test_a_renamed_word_is_explained_wherever_its_old_id_is_read(workspace):
    renamed = [
        pair
        for pair in replaced(workspace.registry)
        if pair[0].split(":")[1].split("#")[0] not in workspace.registry
    ]
    assert len(renamed) == 7
    for old, current in renamed:
        why = explanation(old, current)
        assert workspace.lookup(old, raw=True) == workspace.resolve(old) == {"error": why}
        for read in (
            workspace.registry_manager.search,
            lambda ref: coverage_report(workspace.registry, ref),
        ):
            with pytest.raises(ValueError) as refusal:
                read(old)
            assert str(refusal.value) == why
        for verifying in (True, False):
            group = workspace.context_snapshot(["Vote", old], verifying=verifying)
            assert group["verdict"] == "HALT" and "context_hash" not in group
            assert group["missing"] == [old] and group["action"] == why
        for card in (
            word("Fresh", "Use {{it}}.", dependencies={"references": {"it": old}}),
            word("Fresh", extends=old),
        ):
            card["_meta"] = {"path": ["Society", "Protocols"], "ring": 2, "tier": 3}
            answer = workspace.validate_pattern(card)
            assert answer["valid"] is False and why in answer["errors"]


def test_current_unknown_and_conflicting_ids_keep_their_answers(workspace):
    card = workspace.registry["Vote"]
    current, old = card["sema_id"], card["_meta"]["supersedes"][0]
    for ref in (current, card["sema_ref"]):
        assert workspace.handshake(ref)["verdict"] == "PROCEED"
    made_up = current[:-4] + ("0000" if current[-4:] != "0000" else "1111")
    assert workspace.handshake(made_up)["reason"] == "SEMANTIC DRIFT DETECTED"
    assert "does not match local card" in workspace.lookup(made_up)["error"]
    assert "action" not in workspace.context_snapshot(["Missing#0000"])
    for ref, digest in ((old, current.split(":")[-1]), ("Vote#", old.split(":")[-1])):
        halted = workspace.handshake(ref, digest)
        assert halted["verdict"] == "HALT" and halted["reason"] == "IDENTITY CHECK FAILED"
    # Empty text means that the caller gave no separate hash.
    assert workspace.handshake(old, "") == workspace.handshake(old)
    assert workspace.handshake(old)["reason"] == "OLDER VERSION"


def test_a_claimed_history_never_changes_a_current_id():
    kept = word("Kept", "The rule as it stands.")
    earlier = word("Kept", "The rule before.")["sema_id"]
    other = word("Other") | {"_meta": {"supersedes": [earlier, kept["sema_id"]]}}
    cards = {"Kept": kept | {"_meta": {"supersedes": [earlier]}}, "Other": other}
    digest = kept["sema_id"].split(":")[-1]
    for current in (digest, digest[:4]):
        assert older_version("Kept", current, cards, 3) is None
    # Two words can replace one. Name both and choose neither.
    found, action = older_version("Kept", earlier.split(":")[-1], cards, 3)
    assert found == [kept["sema_id"], other["sema_id"]]
    assert action == explanation(earlier, " or ".join(found))
    # An edited definition must not be recommended under its old ID.
    cards["Other"] = other | {"mechanism": "Edited."}
    with pytest.raises(ValueError, match="does not match its ID"):
        older_version("Kept", earlier.split(":")[-1], cards, 3)


@pytest.mark.parametrize("claim", [None, "Kept", [None, 3, "", "Kept", "Kept#", "sema:Kept#ab"]])
def test_a_malformed_history_is_ignored(claim):
    cards = {"Other": word("Other") | {"_meta": {"supersedes": claim}}}
    for digest in (None, "", "ab", "abcd", "a" * 64, "z" * 64):
        assert older_version("Kept", digest, cards, 3) is None
