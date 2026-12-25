"""Cross-check a compiled Sema server with this checkout's Python core.

From the repository root, run python3 -B rust/tests/interop.py rust/target/debug/sema.
Requires Python 3.10+ and no third-party packages. Only the test reads the exported
cards and observation fixtures. The binary starts in an empty directory.
"""

import hashlib
import json
import re
import signal
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path
from threading import Timer

ROOT = Path(__file__).resolve().parents[2]
RATTLE = ROOT / "verification/rattle"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from sema.core.actions import _compute_context_hash
from sema.core.handshake import HandshakeMode, decide_handshake
from sema.core.hashing import (
    CATALOG_ROOT_SCHEME,
    SEMANTIC_ROOT_SCHEME,
    generate_sema_hash,
    vocabulary_roots,
)
from verification.rattle.definition_history import compiler_catalog, prior_edition


CLAIMS = {"claims", "replay_claim"}
# A plain Bootstrap server offers these. Its operator can add Claims or a policy.
PLAIN = set(
    "use reset_session graph_skeleton stats root search resolve lookup variant coverage "
    "handshake tree propose_context verify_context coordinate tally check payload validate "
    "mint".split()
)


@contextmanager
def peer(binary, cwd, workspace=None, *, library=None, claims=False):
    """Run one stdio MCP session and fail on transport errors or a stalled peer."""
    command = [binary]
    if library is not None:
        command.extend(["--library", library])
    if workspace is not None:
        command.extend(["--workspace", workspace])
    command.append("mcp")
    if claims:
        command.append("--with-claims")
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
            # A closed tool refuses every call, so testing its refusals would show nothing.
            assert claims or name not in CLAIMS, "Open this peer with claims=True"
            result = rpc("tools/call", {"name": "sema_" + name, "arguments": args})
            text = result["content"][0]["text"]
            assert result["isError"] is error, (name, serial, str(args)[:140], text[:240])
            return text if error else json.loads(text)

        tool.rpc = rpc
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


def explanation(old, current):
    """What every agent says about an ID that its library has replaced."""
    name, _, digest = old.removeprefix("sema:").partition("#")
    digest = digest.removeprefix("mh:SHA-256:")
    return (
        f"{name}#{digest[:4]} {'matches' if len(digest) == 4 else 'is'} an older version of this "
        f"word. The version here is {current} and its meaning may differ. Ask the sender for the "
        "exact card they used, or agree with them on the current version before continuing."
    )


def check_replaced_ids(binary, cwd, cards):
    # A strict comparison would first ask for the version of the ID rules.
    # A replaced word is explained before that question.
    renamed = count = 0
    with peer(binary, cwd) as tool:
        for card in cards.values():
            current = card["sema_id"]
            for old in card["_meta"].get("supersedes", []):
                count += 1
                name, digest = old.removeprefix("sema:").split("#mh:SHA-256:")
                short = f"{name}#{digest[:4]}"
                reply = dict(verdict="HALT", variant_checked=False, reason="Older version")
                reply.update(canonicalization=3, full_sema_id=current)
                for args, ref in (
                    (dict(ref=old, mode="strict"), old),
                    (dict(ref=short, your_hash=digest), old),
                    (dict(ref=name, your_hash=digest[:4]), short),
                ):
                    wanted = {**reply, "action": explanation(ref, current)}
                    assert tool("handshake", **args) == wanted, args
                assert tool("lookup", ref=old, error=True) == explanation(old, current)
                if name in cards and name != "Delegate":
                    continue
                renamed += name not in cards
                for ref in (old, short):
                    why = explanation(ref, current)
                    assert tool("search", query=ref, error=True) == why
                    assert tool("coverage", ref=ref, error=True) == why
                    assert tool("resolve", handle=ref) == {"error": why}
                    group = tool("propose_context", refs=["Vote", ref])
                    assert group["verdict"] == "HALT" and group["reason"] == why
                # A dependency must be a full ID, so only the full form is explained there.
                dependent = {
                    "handle": "Dependent",
                    "mechanism": "Use {{part}}.",
                    "dependencies": {"references": {"part": old}},
                    "_meta": {"path": ["Mind", "Memory"], "ring": 0, "tier": 0},
                }
                refused = tool("validate", card=dependent, error=True)
                assert refused == explanation(old, current)
        assert (count, renamed) == (2063, 7)

        vote = cards["Vote"]
        current, old = vote["sema_id"], vote["_meta"]["supersedes"][0]
        # A group that agreed on an older edition hears the same before anyone counts.
        poll = tool("propose_context", refs=["Ballot", "Quorum", "Vote"])
        short = f"Vote#{old.rsplit(':', 1)[1][:4]}"
        poll["patterns"] = [short if ref == vote["sema_ref"] else ref for ref in poll["patterns"]]
        for name in ("coordinate", "tally"):
            assert explanation(short, current) in tool(name, context=poll, error=True)
        made_up = current[:-4] + ("0000" if current[-4:] != "0000" else "1111")
        for args, reason in (
            (dict(ref=made_up), "Reference does not match local card"),
            (
                dict(ref=current, mode="strict"),
                "Set your_canonicalization to the version sent with the ID",
            ),
            (
                dict(ref=current, mode="strict", your_canonicalization=2),
                "Canonicalization mismatch",
            ),
            (dict(ref="Vote#"), "Empty digest"),
            (dict(ref=old, your_hash=current.split(":")[-1]), "Conflicting reference and digest"),
        ):
            halted = tool("handshake", **args)
            assert halted["verdict"] == "HALT" and halted["reason"] == reason, args
        # Some clients fill every field that they don't use with empty text.
        empty = dict.fromkeys(("your_hash", "your_scheme", "your_variant", "mode"), "")
        assert tool("handshake", ref=current, **empty)["assurance"] == "full_hash"
        assert tool("handshake", ref=made_up, **empty)["verdict"] == "HALT"
        for ref in ("Vote", "vocab", "catalog"):
            assert tool("handshake", ref=ref, **empty) == tool("handshake", ref=ref)
        for ref in (current, vote["sema_ref"]):
            assert tool("resolve", handle=ref) == tool("resolve", handle="Vote")

        # A local card can claim any history. The current ID stays current, and
        # an old ID with two successors names both without choosing one.
        claim = {
            "handle": "Successor",
            "mechanism": "Another word.",
            "_meta": {
                "path": ["Mind", "Memory"],
                "ring": 0,
                "tier": 0,
                "supersedes": [current, old],
            },
        }
        minted = tool("mint", card=claim)["sema_id"]
        same = tool("handshake", ref=current, mode="strict", your_canonicalization=3)
        assert same["verdict"] == "PROCEED" and tool("lookup", ref=current) == vote
        split = tool("handshake", ref=old)
        assert split["action"] == explanation(old, f"{minted} or {current}")
        assert split["verdict"] == "HALT" and "full_sema_id" not in split
    print(f"Refused all {count} replaced IDs and named the current word for each.")


def check_streams(binary, cwd):
    """An unreadable line gets an answer. A reader that stops early is no failure."""
    lines = b'{"text":"caf\xe9"}\n{"jsonrpc":"2.0","id":5,"method":"ping"}\n'
    served = subprocess.run([binary, "mcp"], input=lines, capture_output=True, cwd=cwd, timeout=60)
    replies = [json.loads(line) for line in served.stdout.splitlines()]
    assert served.returncode == 0 and len(replies) == 2, served
    assert replies[0]["error"]["code"] == -32700 and replies[1]["id"] == 5
    for args in (["--help"], ["demo"], ["stats"], ["--library", "claims", "trees"]):
        # `sema demo | head -1` closes the pipe like this.
        with subprocess.Popen(
            [binary, *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=cwd
        ) as process:
            process.stdout.close()
            assert process.stderr.read() == b"", args
            assert process.wait(60) in (0, -signal.SIGPIPE), args


def check_guide_handshake(tool):
    """The agents' guide prints one strict handshake. Its ID and rule digest must be current."""
    guide = (ROOT / "rust/README.md").read_text(encoding="utf-8")
    message = json.loads(guide.split("./sema handshake '", 1)[1].split("'", 1)[0])
    answer = tool("handshake", **message)
    assert answer["verdict"] == "PROCEED" and answer["variant_checked"], answer
    first = message["your_variant"][0]
    assert f"initial `{first}` in the rule digest to `0`" in guide
    message["your_variant"] = "0" + message["your_variant"][1:]
    assert tool("handshake", **message)["verdict"] == "CONTRACT_MISMATCH"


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


def check_original_bootstrap():
    # Check the three historical identity lists against the compiler edition.
    original = compiler_catalog()
    lines = original.splitlines()
    refs = [json.loads(line)["variant"]["ref"] for line in lines]
    for size, digest in (
        (617, "0ce5d8ecf9af44da8fc7564cf693ace1a4648ca8d52d016f74c25553c6b14aaf"),
        (620, "2d02f1cfc64c59914db0eb93dc300fb3227efec444540f525495c76801ffefde"),
        (642, "f15667da45c69e61182551cb796600ff45e77ec57e00b249711712543c119c8b"),
    ):
        identities = b"".join(compact_json(ref) + b"\n" for ref in refs[:size])
        assert hashlib.sha256(identities).hexdigest() == digest

    # Pin the revised rule and fixture prefixes separately from definition identity.
    for path, size, expected in (
        ("variants.jsonl", 617, "3512a8255f89a57b70c01cc48ec8ee4a54ad8cc17b22de08e6316fc9fd264f15"),
        ("variants.jsonl", 620, "4bb678b51daa0eadf1d67b4e0614295f5072ac46af555a8559fc538473e13b4d"),
        (
            "fixtures/predicates.jsonl",
            1234,
            "c6e25d80eb3c677c634f1b7a98c2076898d95aca4de2f5cb375dade7510bfb82",
        ),
        (
            "fixtures/predicates.jsonl",
            1240,
            "bcdc8a23465edd8497309b24a3a15fb10bbecda622f1baf37d7f64baeba1b37a",
        ),
    ):
        data = original if path == "variants.jsonl" else prior_edition()[1]
        prefix = data.splitlines(keepends=True)[:size]
        assert hashlib.sha256(b"".join(prefix)).hexdigest() == expected, (path, size)


def catalog_digest(records):
    # The catalog binds the complete exports and checks in native lookup order.
    catalog = b"".join(compact_json(records[name]) + b"\n" for name in sorted(records))
    return hashlib.sha256(catalog).hexdigest()


def check_previous_edition(tool, records):
    # The original 620 handles form a usable subset with their current identities.
    previous = dict(list(records.items())[:620])
    # Earlier card bodies no longer belong to this edition. Recover the exact
    # old identities and rules without mixing old IDs with today's text.
    prefix = b"".join(prior_edition()[0].splitlines(keepends=True)[:620])
    assert hashlib.sha256(prefix).hexdigest() == (
        "062909141158b06cd531bbc6829d82de95c2143e42464ddd3995c027b4c9fd3d"
    )
    prior = {r["handle"]: r["variant"]["ref"] for r in map(json.loads, prefix.splitlines())}
    assert prior.keys() == previous.keys()
    historical = [dict(handle=k, sema_id=prior[k]) for k in sorted(prior)]
    earlier_root = _compute_context_hash(historical, sorted(prior), 64)
    assert earlier_root == "94f0b3b44fd89b53fea23bf3699918140cd2b4a6ed1acba940d8fdf958e2d116"
    earlier = tool(
        "handshake",
        ref="catalog",
        mode="strict",
        your_hash=earlier_root,
        your_scheme=CATALOG_ROOT_SCHEME,
        your_canonicalization=3,
        your_variant="430b6be890483d75e74e3662929dcce15e128244fbd853cc705ad2c1b640e886",
    )
    assert earlier["verdict"] == "HALT" and earlier["variant_checked"] is False
    digest = catalog_digest(previous)
    names = sorted(previous)
    cards = [previous[name]["bootstrap"] for name in names]
    root = _compute_context_hash(cards, names, 64)
    context = tool("propose_context", refs=names)
    assert context["catalog_root"] == root
    assert context["bindings"] == [
        [card["sema_id"], previous[card["handle"]]["variant_sha256"]] for card in cards
    ]
    verified = tool("verify_context", context=context)
    assert verified["verdict"] == "PROCEED" and verified["variant_checked"] is True
    old = tool(
        "handshake",
        ref="catalog",
        mode="strict",
        your_hash=root,
        your_scheme=CATALOG_ROOT_SCHEME,
        your_canonicalization=3,
        your_variant=digest,
    )
    assert old["verdict"] == "HALT" and old["variant_checked"] is False
    stale = tool(
        "handshake",
        ref="catalog",
        mode="strict",
        your_hash=root,
        your_scheme=CATALOG_ROOT_SCHEME,
        your_canonicalization=3,
        your_variant="73c1b23c14b076e89f92f3de2f2ba7e625d3b11ce261c92d56b920782b07a86e",
    )
    assert stale["verdict"] == "HALT" and stale["variant_checked"] is False


def check_variants(tool, cards, directory):
    variants = {}
    records = {}
    for line in (directory / "variants.jsonl").read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        name = row["handle"]
        assert name not in variants and row["variant"]["ref"] == cards[name]["sema_id"], name
        digest = hashlib.sha256(compact_json(row["variant"])).hexdigest()
        assert digest == row["variant_sha256"], name
        variants[name] = digest
        records[name] = dict(
            handle=name, bootstrap=cards[name], variant=row["variant"], variant_sha256=digest
        )
        assert tool("variant", ref=cards[name]["sema_id"]) == dict(
            variant=row["variant"], variant_sha256=digest
        ), name
    assert variants.keys() == cards.keys()
    if directory == RATTLE:
        check_previous_edition(tool, records)
    expected = catalog_digest(records)
    roots = tool("root")
    assert roots["variant_catalog_sha256"] == expected
    for scope, key in (("vocab", "semantic_root"), ("catalog", "catalog_root")):
        strict = dict(
            ref=scope,
            strict=True,
            your_hash=roots[key],
            your_scheme=roots[key + "_scheme"],
            your_canonicalization=3,
        )
        same = tool("handshake", **strict, your_variant=expected)
        assert same["verdict"] == "PROCEED" and same["variant_checked"] is True
        drift = tool("handshake", **strict, your_variant="0" * 64)
        assert drift["verdict"] == "CONTRACT_MISMATCH" and drift["variant_checked"] is False
    return variants


def links(card):
    for relation, group in card.get("dependencies", {}).items():
        for alias, ref in group.items():
            yield relation, alias, ref
    if "extends" in card:
        yield "extends", None, card["extends"]


def direct_targets(card):
    return sorted({ref.split("#")[0].removeprefix("sema:") for _, _, ref in links(card)})


def check_coverage(tool, cards, variants, *, skills=False):
    directory = RATTLE / "skills" if skills else RATTLE
    rows = list(map(json.loads, (directory / "coverage.jsonl").read_bytes().splitlines()))
    assert [row["handle"] for row in rows] == sorted(cards)
    reviews = {row["handle"]: row for row in rows}
    summaries = {
        name: {
            "tool": "sema_coverage",
            "definition_verification": "incomplete",
            "open_on_pass": [c["path"] for c in row["clauses"] if c["status"] != "checked"],
            **{
                status: sum(clause["status"] == status for clause in row["clauses"])
                for status in ("checked", "partial", "unchecked")
            },
        }
        for name, row in reviews.items()
    }
    edge_count = 0
    for name, card in cards.items():
        row = reviews[name]
        assert row["definition_verification"] == "incomplete"
        assert summaries[name]["open_on_pass"]
        assert row["ref"] == card["sema_id"] and row["variant_sha256"] == variants[name]
        direct = list(links(card))
        assert len(row["dependencies"]) == len(direct)
        for edge in row["dependencies"]:
            target = edge["handle"]
            direct.remove((edge["relation"], edge["alias"], edge["ref"]))
            assert edge["ref"] == cards[target]["sema_id"]
            assert edge["variant_sha256"] == variants[target]
            assert edge["status"] == "separate"
            edge_count += 1
        assert tool("coverage", ref=card["sema_id"]) == {
            "root": name,
            "depth": 0,
            "records": {name: row},
            "count": 1,
        }
        # Preserve every alias in its source row but include each target once.
        targets = {name, *direct_targets(card)}
        assert tool("coverage", ref=card["sema_ref"], depth=1) == {
            "root": name,
            "depth": 1,
            "records": {h: reviews[h] for h in targets},
            "count": len(targets),
        }
        resolved = tool("resolve", ref=name)
        assert resolved["coverage"] == row and resolved["bootstrap"] == card
        assert resolved["variant_sha256"] == variants[name]
        for key in ("predicate", "kind", "scope"):
            assert resolved["variant"][key] == row[key]
        expanded = tool("resolve", handle=name)
        assert expanded["coverage"] == {h: summaries[h] for h in expanded["patterns"]}
    assert edge_count == (111 if skills else 1556)
    probes = (
        ("BehaviorTestSlices", "InProductUpgradePrompt", "LarkMeetingDigest")
        if skills
        else ("Vote", "OptimisticSolver", "EmpathySim")
    )
    for name in probes:
        targets = {name}
        for _ in range(3):
            targets |= {child for h in targets for child in direct_targets(cards[h])}
        report = tool("coverage", ref=name, depth=3)
        assert report["count"] == len(targets)
        assert report["records"] == {h: reviews[h] for h in targets}
    print(f"Matched {len(rows)} clause reviews and {edge_count} dependency links.")
    return summaries


def check_predicates(tool, variants, directory, cards, summaries):
    examples = (directory / "fixtures/predicates.jsonl").read_text(encoding="utf-8").splitlines()
    batches = {True: {}, False: {}}
    for line in examples:
        vector = json.loads(line)
        name, expected = vector["ref"], vector["expected"]
        result = tool("check", ref=name, inputs=vector["inputs"], your_variant=variants[name])
        assert result["predicate_result"] is expected, (vector, result)
        assert result["variant_sha256"] == variants[name], name
        assert result["result_scope"] == "predicate_only"
        assert result["coverage"] == summaries[name]
        assert result["ref"] == cards[name]["sema_id"]
        assert result["definition_verification"] == "incomplete"
        assert ("predicate passed" if expected else "predicate failed") in result["message"]
        assert result["direct_dependencies"] == {
            "included": [],
            "separate": direct_targets(cards[name]),
        }
        assert name not in batches[expected]
        batches[expected][name] = vector["inputs"]
    assert len(examples) == 2 * len(variants)
    context = tool("propose_context", refs=list(variants))
    for expected, observations in batches.items():
        assert observations.keys() == variants.keys()
        batch = tool("coordinate", context=context, observations=observations)
        assert batch["result"] == ("PASS" if expected else "FAIL")
        assert batch["result_scope"] == "predicate_only"
        assert batch["definition_verification"] == "incomplete"
        assert batch["variant_hash"] == context["variant_hash"]
        assert [row["handle"] for row in batch["checks"]] == sorted(variants)
        for row in batch["checks"]:
            assert row["predicate_result"] is expected
            assert row["definition_verification"] == "incomplete"
            assert row["variant_sha256"] == variants[row["handle"]]
            assert row["coverage"] == summaries.get(row["handle"])
            assert row["direct_dependencies"] == {
                "included": direct_targets(cards[row["handle"]]),
                "separate": [],
            }
    sample = next(iter(variants))
    tool("check", ref=sample, your_variant="0" * 64, inputs=batches[True][sample], error=True)
    context["bindings"][0][1] = "0" * 64
    tool("coordinate", context=context, observations=batches[True], error=True)
    print(f"Matched all {len(examples)} accepting and rejecting predicate examples.")


def check_contexts(tool, cards, variants, pair):
    for names in ([], pair[:1], pair, list(reversed(cards))):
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
        assert tool("root")["variant_catalog_sha256"] is None
    with peer(binary, cwd, workspace) as tool:
        assert tool("lookup", ref=ref) == minted["card"]
        check_roots(tool("root"), expanded)
        assert tool("root")["variant_catalog_sha256"] is None
        assert tool("use")["uncompiled"] == 1
        assert (
            tool(
                "handshake",
                ref="catalog",
                strict=True,
                your_canonicalization=3,
                your_hash=expanded["catalog_root"],
                your_scheme=CATALOG_ROOT_SCHEME,
                your_variant="0" * 64,
            )["verdict"]
            == "HALT"
        )
        tool("variant", ref=ref, error=True)
        tool("coverage", ref=ref, error=True)
        assert tool("resolve", ref=ref)["coverage"] is None
        assert tool("coverage", ref="Think")["count"] == 1
        tool("check", ref=ref, inputs={}, error=True)
        assert tool("propose_context", handles=[card["handle"]])["verdict"] == "HALT"
        assert tool("payload", ref=ref, value=0)["valid"] is True
        for bad in (-1, True, 10**15):
            assert tool("payload", ref=ref, value=bad)["valid"] is False
        assert tool("payload", ref="Probability", value=0.5)["valid"] is True
        assert tool("payload", ref="Probability", value=1.1)["valid"] is False
    # A previous base library used a smaller index. Its records must never be skipped.
    stored = workspace / f"sema-{len(bindings)}.json"
    legacy = workspace / "sema-620.json"
    stored.rename(legacy)
    before = legacy.read_bytes()
    result = subprocess.run(
        [binary, "--workspace", workspace, "root"], cwd=cwd, capture_output=True, timeout=30
    )
    assert result.returncode != 0 and b"Workspace slot" in result.stderr
    assert legacy.read_bytes() == before
    print("Verified a persisted mint, restart, updated roots and uncompiled schema checks.")

    # JSON Schema compares property names and literal strings exactly. A
    # proposed schema must already use the spelling its definition commits to.
    literals = cwd / "schema-text"
    literals.mkdir()
    status = {**card, "handle": "DisplayStatus", "mechanism": "Report display status."}
    good = {**status, "data_schema": {"type": "string", "const": "Réglé"}}
    with peer(binary, cwd, literals) as tool:
        for schema in (
            {"type": "string", "const": "Re\u0301gle\u0301"},
            {"enum": [{"status": "on  hold"}]},
            {"properties": {"status ": True}},
            {"required": ["\tstatus"]},
        ):
            proposal = {**status, "data_schema": schema}
            tool("validate", pattern_json=json.dumps(proposal), error=True)
            tool("mint", card=proposal, error=True)
        # A title or a description may run over several lines, as in schemas
        # that a program generates. It never decides whether a payload is valid.
        note = "Set by  the shop.\nNever Re\u0301gle\u0301 twice."
        noted = {
            **status,
            "handle": "OrderForm",
            "data_schema": {
                "description": note,
                "properties": {"description": {"type": "string", "title": note}},
            },
        }
        assert tool("validate", pattern_json=json.dumps(noted))["valid"] is True
        form = tool("mint", card=noted)
        assert form["sema_id"] == generate_sema_hash(noted)["full_id"]
        assert form["card"]["data_schema"] == noted["data_schema"]
        assert tool("payload", ref=form["sema_id"], value={"description": "a"})["valid"] is True
        assert tool("payload", ref=form["sema_id"], value={"description": 1})["valid"] is False

        # Every keyword that the agents' guide lists works. The refusal of any other
        # schema points to that list.
        guide = (ROOT / "rust/README.md").read_text(encoding="utf-8")
        guide = guide.split("can contain these keywords:\n\n", 1)[1].split("\n\n", 1)[0]
        samples = {
            **dict.fromkeys(("title", "description", "format"), "date"),
            **dict.fromkeys(("default", "const", "minimum", "maximum"), 1),
            **dict.fromkeys(("exclusiveMinimum", "exclusiveMaximum"), 1),
            **dict.fromkeys(("minLength", "maxLength", "minItems", "maxItems"), 1),
            **dict.fromkeys(("minProperties", "maxProperties"), 1),
            **dict.fromkeys(("items", "additionalProperties", "propertyNames", "not"), True),
            **dict.fromkeys(("anyOf", "oneOf"), [{"type": "string"}, False]),
            **dict(type="string", enum=[1], pattern=r"\S", uniqueItems=True),
            **dict(properties={"a": True}, required=["a"], dependencies={"a": ["b"]}),
        }
        assert set(re.findall(r"`(\w+)`", guide)) == set(samples)
        for keyword, value in samples.items():
            sample = {**status, "data_schema": {keyword: value}}
            assert tool("validate", pattern_json=json.dumps(sample))["valid"] is True, keyword
        for schema in (
            {"$ref": "#"},
            {"allOf": [True]},
            {"multipleOf": 2},
            {"pattern": "^a"},
            {"items": [True]},
            {"type": ["string", "null"]},
        ):
            sample = json.dumps({**status, "data_schema": schema})
            assert "rust/README.md" in tool("validate", pattern_json=sample, error=True)

        # Only {{name}} is a placeholder. Other braces are ordinary text.
        for text, valid in (
            ('Return {"a":{"b":1}}.', True),
            ("Write {{ to open and }} to close.", True),
            ("{{}} {{#if x}} {{two words}}", True),
            ("Hold a {{vote}} first.", False),
            ("Hold a {{{ vote }}} first.", False),
        ):
            braces = json.dumps({**card, "handle": "BraceText", "mechanism": text})
            reply = tool("validate", pattern_json=braces, error=not valid)
            assert not valid or reply["valid"] is True, reply

        minted = tool("mint", card=good)
        status_id = minted["sema_id"]
        assert status_id == generate_sema_hash(good)["full_id"]
        assert tool("payload", ref=status_id, value="Réglé")["valid"] is True
        assert tool("payload", ref=status_id, value="Re\u0301gle\u0301")["valid"] is False
        assert tool("payload", ref=status_id, value="Réglé ")["valid"] is False
    with peer(binary, cwd, literals) as tool:
        assert tool("lookup", ref=status_id) == minted["card"]
        assert (
            tool("handshake", ref=status_id, strict=True, your_canonicalization=3)["verdict"]
            == "PROCEED"
        )
    print("Schema literals and keys survived unchanged. Payload spelling remained exact.")


def check_claims_switch(binary, cwd):
    """Claims stay closed until the operator asks, even to a client that knows their names."""

    def offered(tool):
        return {t["name"].removeprefix("sema_") for t in tool.rpc("tools/list", {})["tools"]}

    for library, plain in ((None, PLAIN), ("agent-skills", PLAIN - {"tally", "mint"})):
        with peer(binary, cwd, library=library) as tool:
            assert offered(tool) == plain, (library, offered(tool) ^ plain)
            for name in CLAIMS:
                reply = tool.rpc(
                    "tools/call", {"name": "sema_" + name, "arguments": {"ref": "Brakefade"}}
                )
                assert reply["isError"] and "--with-claims" in reply["content"][0]["text"], reply
                # The short names of the command line must not open a way around the switch.
                try:
                    tool.rpc("tools/call", {"name": name, "arguments": {"ref": "Brakefade"}})
                except AssertionError as refusal:
                    assert "Unknown tool" in str(refusal), refusal
                else:
                    raise AssertionError(name + " bypassed the switch")
    with peer(binary, cwd, claims=True) as tool:
        assert offered(tool) == PLAIN | CLAIMS, offered(tool) ^ PLAIN
        link = tool("claims", ref="Brakefade")["claims"][0]["link"]
        pins = {key: link[key] for key in ("claim", "definition", "binding")}
        assert tool("replay_claim", inputs={}, **pins)["binding_checked"] is True
    for arguments in (
        ["mcp", "--with-claim"],
        ["mcp", "--with-claims", "extra"],
        ["--library", "agent-skills", "mcp", "--with-claims"],
    ):
        run = subprocess.run(
            [binary, *arguments], cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True, timeout=30
        )
        assert run.returncode and not run.stdout and run.stderr, (arguments, run)
    print("Offered Claims over MCP only after the operator asked for them.")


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
        assert status["compiled"] == len(cards) and status["uncompiled"] == 0
        assert status["mint_enabled"] is False
        kinds = tool("stats")["by_kind"]
        assert "uncompiled" not in kinds and sum(kinds.values()) == len(cards)
        check_roots(tool("root"), roots)
        variants = check_variants(tool, cards, RATTLE / "skills")
        for scope, key in (("vocab", "semantic_root"), ("catalog", "catalog_root")):
            digest = roots[key]
            compare_handshakes(tool, scope, digest, digest[:16], roots[key + "_scheme"])

        sample = "AdCreativeTestBrief"
        summaries = check_coverage(tool, cards, variants, skills=True)
        tool("coverage", ref="Vote", error=True)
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
            assert match["variant_checked"] is False and match["variant_sha256"] == variants[handle]
            same = tool("handshake", **strict, your_variant=variants[handle])
            assert same["verdict"] == "PROCEED" and same["variant_checked"] is True
            drift = tool("handshake", **strict, your_variant="0" * 64)
            assert drift["verdict"] == "CONTRACT_MISMATCH" and drift["variant_checked"] is False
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
            reply = tool("resolve", handle=handle, depth=1)
            resolved = reply["patterns"]
            assert reply["coverage"] == {h: summaries[h] for h in resolved}
            assert set(resolved) == {handle, *(by_id[target]["handle"] for target in dependencies)}
            for name, pattern in resolved.items():
                assert pattern["sema_id"] == cards[name]["sema_id"], (handle, name)
        assert references == 200
        check_predicates(tool, variants, RATTLE / "skills", cards, summaries)
        check_contexts(tool, cards, variants, [sample, "BehaviorTestSlices"])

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


def check_discovery(tool, cards):
    """Search hints can lead to a word, never add a hard dependency."""
    for name, card in cards.items():
        (hit,) = tool("search", query=name, limit=1)
        assert hit["handle"] == name and hit["sema_ref"] == card["sema_ref"], name
    queries = Path(__file__).with_name("search.jsonl").read_bytes()
    for query, name, term in map(json.loads, queries.splitlines()):
        tool("reset_session")
        (hit,) = tool("search", query=query, limit=1)
        assert hit["handle"] == name and term in hit["matched_terms"], query
        assert "situations" in hit["matched_fields"]
        assert hit["search_hint"] in cards[name]["_meta"]["situations"]
        (again,) = tool("search", query=query, limit=1)
        assert again["_seen"] and "search_hint" not in again
        assert again["matched_terms"] == hit["matched_terms"]
    tool("reset_session")
    assert tool("search", query="jvzqxrslk") == []
    # Ordinary text may contain a number sign. A card ID stays by itself.
    for query in (
        "C#",
        "F# parser",
        "C#/.NET",
        "issue #42",
        "issue#1234",
        "PR#12 is waiting",
        "tickets #12 and #14",
        "a#b",
        "#planning",
        "Task#42 is blocked",
        "https://example.org/#section",
    ):
        assert isinstance(tool("search", query=query), list), query
    care = cards["Care"]
    for query in (
        care["_meta"]["supersedes"][0],
        care["sema_id"][:-1],
        f"What is {care['sema_ref']}?",
        f"({care['sema_ref']})",
        care["sema_ref"] + "#",
        "StateLock#zzzz",
        "Nowhere#12ab",
        "Nowhere#mh:SHA-256:12ab",
        "sema:Care#",
    ):
        tool("search", query=query, error=True)
    for name, card in cards.items():
        links = card["_meta"].get("see_also")
        if links:
            (hit,) = tool("search", query=name, limit=1)
            assert hit["see_also"] == links, name
            for link in links:
                target = cards[link["handle"]]
                assert target != card and link["question"] in target["_meta"]["situations"]
    tool("reset_session")
    resolved = tool("resolve", handle="Brakefade", depth=1)["patterns"]
    assert "StopDrill" not in resolved
    assert "situations" not in resolved["Brakefade"]["_meta"]
    assert tool("lookup", ref="Brakefade") == cards["Brakefade"]
    tool("reset_session")
    print(f"Found all {len(cards)} exact handles and checked search hints and related questions.")


def main(binary):
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    check_original_bootstrap()
    exports = sorted((ROOT / "data/vocabulary").glob("*.json"))
    cards = {path.stem: json.loads(path.read_text(encoding="utf-8")) for path in exports}
    assert len(cards) == len(exports) == 643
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
            check_discovery(tool, cards)
            check_catalog(tool, cards, identities, roots)
            check_alias_bindings(tool, cards)
            check_guide_handshake(tool)
            status = tool("use")
            assert status["source"] == "Bootstrap" and status["compiled"] == len(cards)
            variants = check_variants(tool, cards, RATTLE)
            summaries = check_coverage(tool, cards, variants)
            check_predicates(tool, variants, RATTLE, cards, summaries)
            check_contexts(tool, cards, variants, ["Vote", "Quorum"])
        check_streams(binary, cwd)
        check_replaced_ids(binary, cwd, cards)
        check_claims_switch(binary, cwd)
        check_workspace(binary, cwd, bindings)
        check_agent_skills(binary, cwd)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python3 -B rust/tests/interop.py path-to-sema")
    main(Path(sys.argv[1]).resolve())
