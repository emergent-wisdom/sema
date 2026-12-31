"""Compare two independent agents on the complete Claims edition over CLI and MCP."""

import json
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from contextlib import ExitStack
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "rust/tests"))
from interop import peer


def canonical(value):
    # Distinguish a numeric one from a boolean true.
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False)


def compare(pair, note):
    a, b = pair
    assert canonical(a) == canonical(b), (note, str(a)[:600], str(b)[:600])
    return a


def cli(binaries, cwd):
    def run(*args, data=None, error=False):
        replies = []
        for binary in binaries:
            p = subprocess.run(
                [binary, "--library", "claims", *args],
                input=data,
                capture_output=True,
                timeout=60,
                cwd=cwd,
            )
            if error:
                assert p.returncode and not p.stdout, (binary, args, p.stdout[:120])
                continue
            assert p.returncode == 0, (binary, args, p.stderr[:240])
            replies.append([json.loads(line) for line in p.stdout.splitlines()])
        if not error:
            return compare(replies, args)

    assert run("stats")[0]["counts"] == {"bindings": 877, "claims": 816, "mapped_words": 643}
    assert len(run("list")[0]) == len(run("trees")) == 816
    assert [r["result"]["state"] for r in run("demo")[0]["results"]] == [
        "supported",
        "contradicted",
        "unresolved",
    ]
    link = run("lookup", "EffectsCountedOnce")[0]["bindings"][0]
    assert link in [r["link"] for r in run("for", "EffectBarrier")[0]["claims"]]
    assert run("for", link["definition"]) == run("for", "EffectBarrier")
    assert run("lookup", link["claim"]) == run("lookup", "EffectsCountedOnce")
    for name in ("BeamSearchProfile", "UnanimousInputPreserved", "RollbackSlower"):
        entry = run("lookup", name)[0]
        review = run("review", name)[0]
        assert review == run("review", entry["rule"]["id"])[0]
        assert review["scope"] == entry["rule"]["scope"]
        assert {v["binding"] for v in review["links"].values()} == {
            v["binding"] for v in entry["bindings"]
        }
    run("review", link["claim"] + "0", error=True)
    query = {"claim": "EffectsCountedOnce", "inputs": {"required": 0}}
    payload = canonical(query).encode()
    answer = run("check", "-", data=payload)[0]
    assert not answer["binding_checked"] and answer["state"] == "contradicted"
    run("replay", "-", data=payload, error=True)
    run("check", "-", data=payload + b" " * 65536, error=True)
    run(
        "check",
        "-",
        data=payload.replace(b'"required": 0', b'"required": 0, "required": 1'),
        error=True,
    )
    for kind, field in (("for", "definition"), ("lookup", "claim")):
        run(kind, link[field] + "0", error=True)
    for key in ("claim", "definition", "binding"):
        query[key] = link[key]
    assert run("replay", canonical(query))[0]["binding_checked"]
    return query


def exercise(tools):
    fixtures = defaultdict(list)
    path = ROOT / "libraries/claims/tests/examples.jsonl"
    for source in (path, path.with_name("regressions.jsonl")):
        for case in map(json.loads, source.read_bytes().splitlines()):
            fixtures[case["claim"]].append(case)
    for review in map(json.loads, (path.parents[1] / "reviews.jsonl").read_bytes().splitlines()):
        for key, expected in (("accept", True), ("reject", False)):
            fixtures[review["claim"]].append(
                {"inputs": review[key]["inputs"], "expected": expected}
            )
    states = Counter()
    links = set()
    covered = set()
    for file in sorted((ROOT / "data/vocabulary").glob("*.json")):
        reference = json.loads(file.read_bytes())["sema_id"]
        rows = compare([t("claims", ref=reference) for t in tools], reference)
        assert rows["definition"] == reference and not rows["dependencies_evaluated"]
        for row in rows["claims"]:
            link = row["link"]
            links.add(link["binding"])
            covered.add(link["claim"])
            pins = {k: link[k] for k in ("claim", "definition", "binding")}

            def replay(inputs, *, pins=pins, link=link, name=row["name"]):
                result = compare(
                    [t("replay_claim", inputs=inputs, **pins) for t in tools],
                    (name, inputs),
                )
                assert result["binding_checked"] and result["link"] == link
                assert result["result_scope"] == "claim_only"
                assert result["definition_verification"] == "incomplete"
                assert not any(
                    result[k]
                    for k in (
                        "inputs_authenticated",
                        "action_authorized",
                        "dependencies_evaluated",
                    )
                )
                states[result["state"]] += 1
                return result

            for case in fixtures[link["claim"]]:
                observed = case["inputs"]
                assert replay(observed)["predicate_result"] is case["expected"]
                for missing in observed:
                    reduced = {k: v for k, v in observed.items() if k != missing}
                    answer = replay(reduced)
                    assert answer["missing"] == [missing]
                    # A decisive partial result must agree with this completion.
                    assert answer["predicate_result"] in (None, case["expected"])
            for number in (0, 4294967295):
                replay(
                    {
                        f["name"]: bool(number) if f["ty"] == "bool" else number
                        for f in row["inputs"]
                    }
                )
    assert len(links) == 877 and covered == fixtures.keys() and len(covered) == 816
    assert set(states) == {"supported", "contradicted", "unresolved"}
    print(f"Matched {sum(states.values())} replays across {len(links)} bindings. {dict(states)}")


def refusals(tool, query):
    for key in ("claim", "definition", "binding"):
        tool("replay_claim", error=True, **{k: v for k, v in query.items() if k != key})
        tool("replay_claim", error=True, **{**query, key: query[key] + "0"})
    for bad in (None, True, 1.0, -1, 4294967296, "1", [], {}):
        tool("replay_claim", error=True, **{**query, "inputs": {"required": bad}})
    tool("replay_claim", error=True, **{**query, "inputs": {"unknown": True}})
    tool("replay_claim", error=True, **query, action_authorized=True)
    other = tool("claims", ref="Brakefade")["claims"][0]["link"]
    tool("replay_claim", error=True, **{**query, "binding": other["binding"]})
    tool("claims", ref=query["definition"] + "0", error=True)


def main(binaries):
    with tempfile.TemporaryDirectory() as work:
        cwd = Path(work)
        query = cli(binaries, cwd)
        with ExitStack() as stack:
            tools = [stack.enter_context(peer(b, cwd, claims=True)) for b in binaries]
            for tool in tools:
                refusals(tool, query)
            exercise(tools)
        for binary in binaries:
            with peer(binary, cwd, library="agent-skills") as skills:
                for name, arguments in (
                    ("claims", {"ref": "EffectBarrier"}),
                    ("replay_claim", query),
                ):
                    call = {"name": "sema_" + name, "arguments": arguments}
                    assert skills.rpc("tools/call", call)["isError"]
    print(
        "Both agents rejected stale or mixed references, invalid inputs and out-of-library replays."
    )


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit(
            "usage: python3 -B rattle/tests/claims.py path-to-sema path-to-sema-rattle"
        )
    main([Path(value).resolve() for value in sys.argv[1:]])
