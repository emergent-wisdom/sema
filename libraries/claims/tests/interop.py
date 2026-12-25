"""Replay the released examples through a fresh Bootstrap agent over stdio MCP."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "rust/tests"))
from interop import peer


def lines(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def check_input_pairs(tool, entry, pins, pairs):
    """Exhibit both answers for each field with every other observation fixed."""
    fields = [f["name"] for f in entry["inputs"]]
    assert fields == list(pairs), entry["name"]
    for field, (positive, alternative) in pairs.items():
        assert len(positive) == len(fields)
        reduced = dict(zip(fields, positive, strict=True))
        value = reduced.pop(field)
        assert type(value) is type(alternative) and value != alternative
        for expected, observations in (
            (True, {**reduced, field: value}),
            (False, {**reduced, field: alternative}),
            (None, reduced),
        ):
            result = tool("replay_claim", inputs=observations, **pins)
            assert result["binding_checked"] and result["link"] == entry["link"]
            assert result["predicate_result"] is expected, (entry["name"], field, result)
            assert result["missing"] == ([field] if expected is None else [])
            if expected is None:
                assert result["state"] == "unresolved"
    return len(fields)


def check_refusals(binary, work):
    """A refusal names the current word, or the input that it can't read."""

    def refused(*args):
        reply = subprocess.run(
            [binary, "--library", "claims", *args],
            capture_output=True,
            text=True,
            cwd=work,
            timeout=60,
        )
        assert reply.returncode and not reply.stdout, args
        return reply.stderr

    vote = json.loads((ROOT / "data/vocabulary/Vote.json").read_bytes())
    current = vote["sema_id"]
    link = next(
        json.loads(line)
        for line in (HERE / "bootstrap.jsonl").read_bytes().splitlines()
        if json.loads(line)["definition"] == current
    )
    for other in (vote["_meta"]["supersedes"][0], current[:-8] + "0" * 8):
        assert current in refused("for", other), other
        pins = {"claim": link["claim"], "definition": other, "binding": "link:sha256:" + "0" * 64}
        assert current in refused("replay", json.dumps({**pins, "inputs": {}})), other
    for value in (-1, 2**32, 1.0, "1", None, [1], True):
        query = {"claim": "EffectsCountedOnce", "inputs": {"required": value}}
        assert "wrong type for required" in refused("check", json.dumps(query)), value


def run(binary):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    requests = {}
    fixtures = {}
    pairs = {}
    for record in lines(HERE / "tests/input-pairs.jsonl"):
        assert record["claim"] not in pairs
        pairs[record["claim"]] = record["pairs"]
    field_count = 0
    for case in lines(HERE / "tests/examples.jsonl") + lines(HERE / "tests/regressions.jsonl"):
        fixtures.setdefault(case["claim"], []).append(case)
    for review in lines(HERE / "reviews.jsonl"):
        for key, expected in (("accept", True), ("reject", False)):
            fixtures[review["claim"]].append(
                {"inputs": review[key]["inputs"], "expected": expected}
            )
    assert pairs.keys() == fixtures.keys()
    former = {}
    for edit in lines(HERE / "revisions.jsonl"):
        for word, pins in edit["bindings"].items():
            if pins["previous"] is not None:
                former[pins["current"]] = (word, edit["previous"], pins["previous"])
    changed = len(former)
    links = {}
    for line in (HERE / "bootstrap.jsonl").read_bytes().splitlines():
        obj = json.loads(line)
        obj["binding"] = "link:sha256:" + hashlib.sha256(b"sema-link-v1\0" + line).hexdigest()
        links.setdefault(obj["definition"], []).append(obj)
    total = 0
    with tempfile.TemporaryDirectory() as work:
        check_refusals(binary, work)
    with tempfile.TemporaryDirectory() as work, peer(binary, Path(work), claims=True) as tool:
        for path in sorted((ROOT / "data/vocabulary").glob("*.json")):
            card = json.loads(path.read_bytes())
            ref = card["sema_id"]
            found = tool("claims", ref=ref)
            assert found["definition"] == ref and found["definition_verification"] == "incomplete"
            assert not found["dependencies_evaluated"]
            assert [v["link"] for v in found["claims"]] == links[ref]
            for item in found["claims"]:
                link = item["link"]
                pins = {k: link[k] for k in ("claim", "definition", "binding")}
                if link["claim"] in pairs:
                    field_count += check_input_pairs(tool, item, pins, pairs.pop(link["claim"]))
                if link["binding"] in former:
                    word, prior_id, prior_binding = former.pop(link["binding"])
                    assert word == card["handle"]
                    stale = {**pins, "binding": prior_binding}
                    tool("replay_claim", inputs={}, error=True, **stale)
                    if prior_id != link["claim"]:
                        for pair in (stale, pins):
                            tool(
                                "replay_claim", inputs={}, error=True, **{**pair, "claim": prior_id}
                            )
                for case in fixtures[pins["claim"]]:
                    observed = tool("replay_claim", inputs=case["inputs"], **pins)
                    assert observed["predicate_result"] is case["expected"]
                    assert observed["binding_checked"] and observed["link"] == link
                    assert (
                        not observed["inputs_authenticated"] and not observed["action_authorized"]
                    )
                    assert observed["definition_verification"] == "incomplete"
                    assert not observed["dependencies_evaluated"]
                    total += 1
                if "variant_sha256" in link:
                    requests[path.stem] = pins
            for old in card["_meta"].get("supersedes", []):
                if old != ref:
                    tool("replay_claim", inputs={}, error=True, **{**pins, "definition": old})
        assert not former
        assert not pairs
        print(f"Tested both outcomes and a decisive omission for {field_count} inputs.")
        print(f"Rejected obsolete pins for {changed} revised mappings.")
        regressions = lines(ROOT / "verification/rattle/fixtures/regressions.jsonl")
        for case in regressions:
            inputs = case["inputs"]
            link = requests[case["ref"]]
            answer = tool("replay_claim", inputs=inputs, **link)
            variant = answer["link"]["variant_sha256"]
            legacy = tool("check", ref=link["definition"], inputs=inputs, your_variant=variant)
            assert answer["predicate_result"] is case["expected"] is legacy["predicate_result"]
        print(f"Replayed {total} mapped examples and {len(regressions)} regressions through MCP.")


if __name__ == "__main__":
    run(Path(sys.argv[1]).resolve())
