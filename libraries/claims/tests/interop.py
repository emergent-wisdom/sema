"""Replay the released examples through a fresh Bootstrap agent over stdio MCP."""
from __future__ import annotations

import hashlib
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "rust/tests"))
from interop import peer


def lines(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def run(binary):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    requests = {}
    fixtures = {}
    for case in lines(HERE / "tests/examples.jsonl"):
        fixtures.setdefault(case["claim"], []).append(case)
    links = {}
    for line in (HERE / "bootstrap.jsonl").read_bytes().splitlines():
        obj = json.loads(line)
        obj["binding"] = "link:sha256:" + hashlib.sha256(b"sema-link-v1\0" + line).hexdigest()
        links.setdefault(obj["definition"], []).append(obj)
    total = 0
    with tempfile.TemporaryDirectory() as work, peer(binary, Path(work)) as tool:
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
                for case in fixtures[pins["claim"]]:
                    observed = tool("replay_claim", inputs=case["inputs"], **pins)
                    assert observed["predicate_result"] is case["expected"]
                    assert observed["binding_checked"] and observed["link"] == link
                    assert not observed["inputs_authenticated"] and not observed["action_authorized"]
                    assert observed["definition_verification"] == "incomplete"
                    assert not observed["dependencies_evaluated"]
                    total += 1
                if "variant_sha256" in link:
                    requests[path.stem] = pins
            for old in card["_meta"].get("supersedes", []):
                if old != ref:
                    tool("replay_claim", inputs={}, error=True, **{**pins, "definition": old})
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
