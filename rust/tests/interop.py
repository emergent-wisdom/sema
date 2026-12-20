"""Cross-check a compiled Sema server with this checkout's Python core.

From the repository root, run python3 -B rust/tests/interop.py rust/target/debug/sema.
Requires Python 3.10+ and no third-party packages. Only the test reads the exported
cards and observation fixtures. The binary starts in an empty directory.
"""

import hashlib
import json
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path
from threading import Timer

ROOT = Path(__file__).resolve().parents[2]
RATTLE = ROOT / "verification/rattle"
sys.path.insert(0, str(ROOT / "src"))

from sema.core.actions import _compute_context_hash
from sema.core.handshake import HandshakeMode, decide_handshake
from sema.core.hashing import (
    CATALOG_ROOT_SCHEME,
    SEMANTIC_ROOT_SCHEME,
    generate_sema_hash,
    vocabulary_roots,
)


@contextmanager
def peer(binary, cwd, workspace=None, *, library=None):
    """Run one stdio MCP session and fail on transport errors or a stalled peer."""
    command = [binary]
    if library is not None:
        command.extend(["--library", library])
    if workspace is not None:
        command.extend(["--workspace", workspace])
    command.append("mcp")
    with subprocess.Popen(
        command, cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, encoding="utf-8"
    ) as process:
        deadline = Timer(180, process.kill)
        deadline.start()
        serial = 0

        def rpc(method, params, *, notify=False):
            nonlocal serial
            request = dict(jsonrpc="2.0", method=method, params=params)
            if not notify:
                serial += 1
                request["id"] = serial
            process.stdin.write(json.dumps(request, allow_nan=False) + "\n")
            process.stdin.flush()
            if notify:
                return None
            line = process.stdout.readline()
            assert line, (method, serial, process.poll())
            reply = json.loads(line)
            assert reply["jsonrpc"] == "2.0" and reply["id"] == serial, reply
            assert "error" not in reply, reply
            return reply["result"]

        def tool(name, *, error=False, **args):
            result = rpc("tools/call", {"name": "sema_" + name, "arguments": args})
            text = result["content"][0]["text"]
            assert result["isError"] is error, (name, serial, str(args)[:140], text[:240])
            return text if error else json.loads(text)

        try:
            rpc(
                "initialize",
                {
                    "protocolVersion": "2025-11-25",
                    "clientInfo": {"name": "sema-interop", "version": "1"},
                    "capabilities": {},
                },
            )
            rpc("notifications/initialized", {}, notify=True)
            yield tool
            process.stdin.close()
            assert process.wait(timeout=10) == 0
        finally:
            deadline.cancel()
            if process.poll() is None:
                process.kill()


def check_roots(actual, expected):
    assert actual["canonicalization"] == 3
    for key in (
        "semantic_root",
        "catalog_root",
        "semantic_root_scheme",
        "catalog_root_scheme",
        "pattern_count",
        "definition_count",
    ):
        assert actual[key] == expected[key], (key, actual[key], expected[key])


def compare_handshakes(tool, ref, digest, stub, scheme=None):
    for mode in HandshakeMode:
        for presented in (None, stub, digest, "0" * 64):
            args = dict(ref=ref, mode=mode.value, your_canonicalization=3)
            if scheme is not None:
                args["your_scheme"] = scheme
            if presented is not None:
                args["your_hash"] = presented
            expected = decide_handshake(
                available=digest is not None,
                presented_hash=presented,
                canonical_stub=stub,
                canonical_full=digest,
                mode=mode,
            )
            result = tool("handshake", **args)
            assert result["verdict"] == expected.value, (args, expected, result)
            if result["verdict"] == "PROCEED":
                assurance = "full_hash" if presented == digest else "prefix"
                assert result["assurance"] == assurance, (args, result)


def check_catalog(tool, cards, identities, roots):
    check_roots(tool("root"), roots)
    for handle, card in cards.items():
        identity = identities[handle]
        assert identity["full_id"] == card["sema_id"], handle
        assert tool("lookup", ref=identity["full_id"]) == card, handle
        # The runtime must calculate its own ID even when no cached fields exist.
        candidate = {k: v for k, v in card.items() if not k.startswith("sema_")}
        assert tool("validate", card=candidate)["sema_id"] == identity["full_id"], handle
        compare_handshakes(tool, handle, identity["hash"], identity["stub"])

    compare_handshakes(tool, "UnknownInteropCard", None, "")
    for scope, key, wrong in (
        ("vocab", "semantic_root", CATALOG_ROOT_SCHEME),
        ("catalog", "catalog_root", SEMANTIC_ROOT_SCHEME),
    ):
        digest = roots[key]
        compare_handshakes(tool, scope, digest, digest[:16], roots[key + "_scheme"])
        args = dict(ref=scope, mode="strict", your_hash=digest, your_canonicalization=3)
        assert tool("handshake", **args)["verdict"] == "HALT"
        assert tool("handshake", **args, your_scheme=wrong)["verdict"] == "HALT"

    strict = dict(ref=cards["Vote"]["sema_id"], mode="strict")
    assert tool("handshake", **strict)["verdict"] == "HALT"
    assert tool("handshake", **strict, your_canonicalization=2)["verdict"] == "HALT"
    variant = tool("variant", ref="Vote")["variant_sha256"]
    strict["your_canonicalization"] = 3
    same = tool("handshake", **strict, your_variant=variant)
    assert same["verdict"] == "PROCEED" and same["variant_checked"] is True
    drift = tool("handshake", **strict, your_variant="0" * 64)
    assert drift["verdict"] == "CONTRACT_MISMATCH" and drift["variant_checked"] is False
    print(f"Matched {len(cards)} v3 identities, both roots and Python handshake verdicts.")


def check_alias_bindings(tool, cards):
    # Swapping targets under role aliases is invisible to v2 but changes v3.
    a, b = cards["Vote"]["sema_id"], cards["Quorum"]["sema_id"]
    legacy, current = set(), set()
    for first, second in ((a, b), (b, a)):
        candidate = {
            "handle": "InteropBinding",
            "_meta": {"path": ["Society", "Coordination"], "ring": 2, "tier": 3},
            "mechanism": "Run {{first}} before {{second}}.",
            "dependencies": {"references": {"first": first, "second": second}},
        }
        legacy.add(generate_sema_hash(candidate, canonicalization=2)["full_id"])
        expected = generate_sema_hash(candidate, canonicalization=3)["full_id"]
        actual = tool("validate", card=candidate)["sema_id"]
        assert actual == expected, (candidate, actual, expected)
        current.add(actual)
    assert len(legacy) == 1 and len(current) == 2


def compact_json(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def variant_hashes(cards):
    variants = {}
    for line in (RATTLE / "variants.jsonl").read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        name = row["handle"]
        assert name not in variants and row["variant"]["ref"] == cards[name]["sema_id"], name
        digest = hashlib.sha256(compact_json(row["variant"])).hexdigest()
        assert digest == row["variant_sha256"], name
        variants[name] = digest
    assert variants.keys() == cards.keys()
    return variants


def check_predicates(tool, variants):
    examples = (RATTLE / "fixtures/predicates.jsonl").read_text(encoding="utf-8").splitlines()
    seen = set()
    for line in examples:
        vector = json.loads(line)
        name, expected = vector["ref"], vector["expected"]
        result = tool("check", ref=name, inputs=vector["inputs"])
        assert result["predicate_result"] is expected, (vector, result)
        assert result["variant_sha256"] == variants[name], name
        seen.add((name, expected))
    assert len(examples) == 2 * len(variants)
    assert seen == {(name, expected) for name in variants for expected in (True, False)}
    print(f"Matched all {len(examples)} accepting and rejecting predicate examples.")


def check_contexts(tool, cards, variants):
    for names in ([], ["Vote"], ["Vote", "Quorum"], list(reversed(cards))):
        patterns = [cards[name] for name in names]
        short = _compute_context_hash(patterns, names)
        proposal = tool("propose_context", handles=names)
        assert proposal["context_hash"] == short
        assert proposal["catalog_root"] == _compute_context_hash(patterns, names, 64)
        assert proposal["root_scheme"] == CATALOG_ROOT_SCHEME
        legacy = dict(handles=sorted(names), remote_hash=short, remote_scheme=CATALOG_ROOT_SCHEME)
        result = tool("verify_context", **legacy)
        assert result["verdict"] == "PROCEED" and result["assurance"] == "prefix"
        assert result["variant_checked"] is False
        for change in ({"remote_hash": "0" * 8}, {"remote_scheme": SEMANTIC_ROOT_SCHEME}):
            assert tool("verify_context", **{**legacy, **change})["verdict"] == "HALT"
        pairs = [[cards[name]["sema_id"], variants[name]] for name in sorted(names)]
        framed = b"sema-rattle-context-v1\0" + compact_json(pairs)
        assert proposal["bindings"] == pairs
        assert proposal["variant_hash"] == hashlib.sha256(framed).hexdigest()
        full = tool("verify_context", context=proposal)
        assert full["verdict"] == "PROCEED" and full["variant_checked"] is True
        altered = dict(proposal, variant_hash="0" * 64)
        assert tool("verify_context", context=altered)["verdict"] == "HALT"
    print("Matched Python legacy contexts and checked full variant verification.")


def check_workspace(binary, cwd, bindings):
    workspace = cwd / "workspace"
    workspace.mkdir()
    card = {
        "handle": "InteropSample",
        "_meta": {"path": ["Infrastructure", "Data Structures"], "ring": 2, "tier": 3},
        "mechanism": "Record Cafe\u0301 and \u1100\u1161\u11a8.",
        "data_schema": {"type": "number", "minimum": -0.0, "maximum": 70368744177664.125},
    }
    identity = generate_sema_hash(card, canonicalization=3)
    ref = identity["full_id"]
    expanded = vocabulary_roots({**bindings, card["handle"]: identity["hash"]}.items())
    with peer(binary, cwd, workspace) as tool:
        minted = tool("mint", card=card)
        assert minted["sema_id"] == ref and minted["compiled"] is False
        tool("mint", card=dict(card, mechanism="Different."), error=True)
        check_roots(tool("root"), expanded)
    with peer(binary, cwd, workspace) as tool:
        assert tool("lookup", ref=ref) == minted["card"]
        check_roots(tool("root"), expanded)
        tool("variant", ref=ref, error=True)
        tool("check", ref=ref, inputs={}, error=True)
        assert tool("propose_context", handles=[card["handle"]])["verdict"] == "HALT"
        assert tool("payload", ref=ref, value=0)["valid"] is True
        for bad in (-1, True, 10**15):
            assert tool("payload", ref=ref, value=bad)["valid"] is False
        assert tool("payload", ref="Probability", value=0.5)["valid"] is True
        assert tool("payload", ref="Probability", value=1.1)["valid"] is False
    print("Verified a persisted mint, restart, updated roots and uncompiled schema checks.")


def check_agent_skills(binary, cwd):
    path = ROOT / "libraries/agent-skills/cards.jsonl"
    exports = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    cards = {card["handle"]: card for card in exports}
    by_id = {card["sema_id"]: card for card in exports}
    assert len(exports) == len(cards) == len(by_id) == 184
    identities = {
        name: generate_sema_hash(card, canonicalization=3) for name, card in cards.items()
    }
    roots = vocabulary_roots((name, identity["hash"]) for name, identity in identities.items())
    # Pin both 0.2.0 roots independently of the embedded and on-disk exports.
    assert (
        roots["semantic_root"] == "0cba0b4b5b43dd987eff7fc6c8e5664b16a06762c86b868f28a4cc76d7a2fb2e"
    )
    assert (
        roots["catalog_root"] == "725a63774106169a64522dceb2e4e526712d9ec698e90570435eae40672be8f3"
    )

    with peer(binary, cwd, library="agent-skills") as tool:
        status = tool("use")
        assert status["source"] == "agent-skills" and status["total_patterns"] == len(cards)
        assert status["compiled"] == 0 and status["mint_enabled"] is False
        assert tool("stats")["by_kind"] == {"uncompiled": len(cards)}
        actual = tool("root")
        check_roots(actual, roots)
        assert actual["variant_catalog_sha256"] is None
        for scope, key in (("vocab", "semantic_root"), ("catalog", "catalog_root")):
            digest = roots[key]
            compare_handshakes(tool, scope, digest, digest[:16], roots[key + "_scheme"])

        sample = "AdCreativeTestBrief"
        hit = tool("search", query=sample, category="Economics", limit=1)[0]
        assert hit["sema_ref"] == cards[sample]["sema_ref"]
        compare_handshakes(tool, sample, identities[sample]["hash"], identities[sample]["stub"])
        tool("lookup", ref="Vote", error=True)  # Bootstrap is a separate namespace.
        references = 0
        for handle, card in cards.items():
            identity = identities[handle]
            ref = identity["full_id"]
            assert (card["sema_id"], card["sema_ref"], card["sema_stub"]) == (
                ref,
                identity["reference"],
                identity["stub"],
            ), handle
            assert tool("lookup", ref=card["sema_ref"]) == card, handle
            candidate = {k: v for k, v in card.items() if not k.startswith("sema_")}
            assert tool("validate", card=candidate)["sema_id"] == ref, handle
            strict = dict(ref=ref, strict=True, your_canonicalization=3)
            match = tool("handshake", **strict)
            assert match["verdict"] == "PROCEED" and match["assurance"] == "full_hash", handle
            assert match["variant_checked"] is False and match["variant_sha256"] is None, handle
            assert tool("handshake", **strict, your_variant="0" * 64)["verdict"] == "HALT"
            tool("variant", ref=ref, error=True)
            tool("check", ref=ref, inputs={}, error=True)

            # Only dependency links expand at depth one. Related IDs must resolve too.
            dependencies = [
                target
                for group in card.get("dependencies", {}).values()
                for target in group.values()
            ]
            for target in dependencies + card["_meta"].get("related", []):
                assert target in by_id and tool("lookup", ref=target) == by_id[target], (
                    handle,
                    target,
                )
                references += 1
            resolved = tool("resolve", handle=handle, depth=1)["patterns"]
            assert set(resolved) == {handle, *(by_id[target]["handle"] for target in dependencies)}
            for name, pattern in resolved.items():
                assert pattern["sema_id"] == cards[name]["sema_id"], (handle, name)
        assert references == 200
        assert tool("propose_context", handles=list(cards))["verdict"] == "HALT"

        probe = {
            "handle": "ReadOnlyInteropProbe",
            "mechanism": "Record an observation.",
            "_meta": {"path": ["Infrastructure", "Primitives"], "ring": 2, "tier": 3},
        }
        assert tool("validate", card=probe)["valid"] is True
        tool("mint", card=probe, error=True)
        tool("lookup", ref=probe["handle"], error=True)
        check_roots(tool("root"), roots)
    print(
        f"Matched {len(cards)} read-only Agent Skills IDs, both roots and {references} Sema links."
    )


def main(binary):
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    exports = sorted((ROOT / "data/vocabulary").glob("*.json"))
    cards = {path.stem: json.loads(path.read_text(encoding="utf-8")) for path in exports}
    assert len(cards) == 617
    identities = {
        name: generate_sema_hash(card, canonicalization=3) for name, card in cards.items()
    }
    bindings = {name: identity["hash"] for name, identity in identities.items()}
    roots = vocabulary_roots(bindings.items())
    with tempfile.TemporaryDirectory(prefix="sema-interop-") as directory:
        cwd = Path(directory)
        check_roots(
            json.loads(subprocess.check_output([binary, "root"], cwd=cwd, timeout=30)), roots
        )
        with peer(binary, cwd) as tool:
            check_catalog(tool, cards, identities, roots)
            check_alias_bindings(tool, cards)
            variants = variant_hashes(cards)
            check_predicates(tool, variants)
            check_contexts(tool, cards, variants)
        check_workspace(binary, cwd, bindings)
        check_agent_skills(binary, cwd)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python3 -B rust/tests/interop.py path-to-sema")
    main(Path(sys.argv[1]).resolve())
