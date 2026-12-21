"""Cross-check Bootstrap instance shapes, independently of any Rattle verdict.

These fictional packets test JSON shape only. A fixture signature is just a
string, and the examples do not assert that a sensor observation occurred.
Run python -B rust/tests/payloads.py rust/target/release/sema from the repository.
"""
import json
import sys
import tempfile
from pathlib import Path

from interop import ROOT, peer
from jsonschema import Draft7Validator


def variants(value):
    """Remove a field or change one value, including in arrays and nested records."""
    if isinstance(value, dict):
        for name, child in value.items():
            copy = value.copy()
            del copy[name]
            yield copy
            for other in variants(child):
                yield {**value, name: other}
    elif isinstance(value, list):
        yield value + value
        for index, child in enumerate(value):
            for other in variants(child):
                yield [*value[:index], other, *value[index + 1:]]
    for other in (None, False, -1, 0, 1, 1.5, "", "\t\u001c\u00a0", [], {}):
        if type(value) is not type(other) or other != value:
            yield other


def boundaries(fixtures):
    # The expected answers here come from the words, independently of both validators.
    spec = fixtures["AcceptSpec"]["criteria"][0]
    quantified = dict(metric="cost", threshold=0, comparator="<=")
    yield "AcceptSpec", {"criteria": [{**spec, **quantified}]}, True
    yield "AcceptSpec", {"criteria": [{**spec, "threshold": 0}]}, False
    yield "Criteria", {"criteria_id": "c", "rule": "Operator approves"}, True
    yield "Criteria", {"criteria_id": "c", "rule": "OK", "metric": "x"}, False
    yield "Ballot", dict(ballot_id="b", proposal_id="p", voter_id="v", choice="no"), True
    yield "Ballot", {k: v for k, v in fixtures["Ballot"].items() if k != "sequence"}, False
    yield "Summary", {"source_ref": "x", "summary_ref": "y"}, True
    yield "Summary", {"source_ref": "x", "summary_ref": "y", "content": "short"}, True
    yield "Summary", {"source_ref": "x", "content": "short", "compression_ratio": 1}, False
    yield "PerformanceSignal", {"solver_ref": "x", "outcome": "accepted"}, True
    yield "PerformanceSignal", {**fixtures["PerformanceSignal"], "outcome": "accepted"}, False
    yield "PerformanceSignal", {"solver_ref": "x", "outcome": "frame_error", "frame_error_ref": "e"}, True
    bid = fixtures["Bid"]
    yield "Bid", {**bid, "terms": {**bid["terms"], "confidence": 0.9}}, False
    yield "SynergisticMode", {**fixtures["SynergisticMode"], "target_agents": ["α"]}, True
    yield "SynergisticMode", {**fixtures["SynergisticMode"], "target_agents": ["  "]}, False
    yield "Contract", {**fixtures["Contract"], "signatures": {" ": "x"}}, False
    yield "Ledger", {"ledger_id": "a", "entries": [{"from_agent": "a", "to_agent": "b"}]}, False


def main(binary):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    schemas = {}
    for path in sorted((ROOT / "data/vocabulary").glob("*.json")):
        card = json.loads(path.read_bytes())
        if "data_schema" in card:
            schema = card["data_schema"]
            Draft7Validator.check_schema(schema)
            schemas[card["handle"]] = Draft7Validator(schema)
    packets = Path(__file__).with_suffix(".jsonl").read_bytes().splitlines()
    fixtures = dict(map(json.loads, packets))
    assert len(packets) == len(fixtures) and schemas.keys() == fixtures.keys()
    accepted = rejected = 0
    with tempfile.TemporaryDirectory(prefix="sema-payloads-") as directory, peer(
        binary, Path(directory)
    ) as tool:

        def compare(handle, value, expected=None):
            nonlocal accepted, rejected
            python = schemas[handle].is_valid(value)
            if expected is not None:
                assert python is expected, (handle, value, expected)
            rust = tool("payload", ref=handle, value=value)
            assert rust["valid"] is python, (handle, value, python, rust)
            accepted += int(python)
            rejected += int(not python)

        for handle, value in fixtures.items():
            compare(handle, value, True)
            compare(handle, None, False)
            for other in variants(value):
                compare(handle, other)
        for args in boundaries(fixtures):
            compare(*args)
    print(f"{len(schemas)} data schemas agreed on {accepted} valid and {rejected} invalid packets.")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
