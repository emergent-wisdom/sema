"""Lower the pinned Claims edition to a data-only tree and total Rattle questions.

The 643 existing profiles call their original compiled predicates. Additional
claims get separate crates, AnTT contracts, both examples and negative tests.
No part of a remote message is compiled. CI compares every tree to the Rust
compiler's export and checks the AnTT expressions independently in Lean.
"""

import json
import re
from pathlib import Path

from libraries.claims import verify as index
from verification.rattle import verify as proof
from verification.rattle.verify import require, sha

ROOT = Path(__file__).resolve().parents[1] / "libraries/claims"
GROUP = 24
COMPARISONS = {"==": "eq", "!=": "eq", "<": "lt", ">": "lt", "<=": "le", ">=": "le"}
ARITHMETIC = {"+": "plus", "-": "minus", "*": "times"}


def compact(value):
    return json.dumps(
        value, ensure_ascii=False, allow_nan=False, separators=(",", ":"), sort_keys=True
    )


def lower(source):
    """Translate only the bundled, acyclic, bounded Claims language."""
    nodes = {}
    types = {}
    unused = set()
    inputs = []
    rows = [line.split() for line in source.splitlines() if line.strip()]
    require(rows[0] == ["claims", "preview"] and rows[-1][:1] == ["report"], "Bad claim")

    def use(symbol, expected):
        if expected == "u32" and symbol.isdecimal():
            require(int(symbol) < 2**32 and str(int(symbol)) == symbol, "Bad literal")
            return {"lit": {"v": int(symbol)}}
        require(types.get(symbol) == expected, f"Bad operand: {symbol}")
        unused.discard(symbol)
        return nodes[symbol]

    for words in rows[1:-1]:
        cmd, name, *rest = words
        require(re.fullmatch(r"[a-zA-Z][a-zA-Z_0-9]{0,63}", name) and name not in nodes, name)
        if cmd == "input":
            [kind] = rest
            require(kind in ("bool", "u32") and len(inputs) == len(nodes) < 32, name)
            node = {"flag" if kind == "bool" else "slot": {"i": len(inputs)}}
            inputs.append({"name": name, "ty": kind})
        elif cmd in ("let", "test"):
            eq, a, op, b = rest
            require(eq == "=", name)
            kind = "u32" if cmd == "let" else "bool"
            key = (ARITHMETIC if cmd == "let" else COMPARISONS)[op]
            if op in (">", ">="):
                a, b = b, a
            node = {key: {"x": use(a, "u32"), "y": use(b, "u32")}}
            if op == "!=":
                node = {"neg": {"x": node}}
        else:
            eq, op, *terms = rest
            require(cmd == "claim" and eq == "=", name)
            kind = "bool"
            if op == "not":
                [term] = terms
                node = {"neg": {"x": use(term, kind)}}
            else:
                require(op in ("all", "any") and 2 <= len(terms) <= 64, name)
                node = use(terms[-1], kind)
                for term in reversed(terms[:-1]):
                    node = {"both" if op == "all" else "either": {"x": use(term, kind), "y": node}}
        nodes[name], types[name] = node, kind
        unused.add(name)
    _, result = rows[-1]
    require(inputs and unused == {result} and len(nodes) <= 128, "Expected one complete report")
    return {"name": result, "inputs": inputs, "root": use(result, "bool")}


def expression(tree, inputs):
    """Rattle and AnTT use unsigned 128-bit and natural arithmetic respectively."""
    [(op, args)] = tree.items()
    if op in ("slot", "flag"):
        name = "v_" + inputs[args["i"]]["name"]
        return (name, name, 1) if op == "flag" else (f"({name} as u128)", name, 2**32 - 1)
    if op == "lit":
        n = args["v"]
        return f"{n}u128", str(n), n
    a, left, m = expression(args["x"], inputs)
    if op == "neg":
        return f"(!{a})", f"(not {left})", 1
    b, right, n = expression(args["y"], inputs)
    if op in ("eq", "lt", "le"):
        sign = {"eq": "==", "lt": "<", "le": "<="}[op]
        return f"({a} {sign} {b})", f"({op}b {left} {right})", 1
    if op == "minus":
        return f"({a}.saturating_sub({b}))", f"({left} - {right})", m
    symbol, upper = {
        "plus": ("+", m + n),
        "times": ("*", m * n),
        "both": ("&&", 1),
        "either": ("||", 1),
    }[op]
    require(upper < 2**128, "Possible overflow in this claim")
    return f"({a} {symbol} {b})", f"({left} {symbol} {right})", upper


def variant(rule, program, position):
    name = rule["name"]
    fn = "claim_" + name.lower()
    inputs = {x["name"]: x["ty"] for x in program["inputs"]}
    params = ", ".join(f"v_{k}: {ty}" for k, ty in inputs.items())
    args = " ".join("v_" + k for k in inputs)
    signature = " → ".join([{"bool": "Bool", "u32": "ℕ"}[v] for v in inputs.values()] + ["Bool"])
    code, spec, _ = expression(program["root"], program["inputs"])
    body = (
        f"#[total]\npub fn {fn}({params}) -> bool\n"
        f"    ensures {{ result ≡ specs.{fn} {args} }}\n{{\n    {code}\n}}\n"
    )
    contract = f"abbrev pub {fn} : {signature}\n{fn} {args} = {spec}\n"
    v = dict(
        ref=rule["id"],
        function=fn,
        inputs=inputs,
        crate=f"q{position // GROUP:02d}",
        rattle=body,
        specification=contract,
    )
    return dict(handle=name, variant=v, variant_sha256=sha(compact(v).encode()))


def edition():
    """Bind the unmodified claim and link bytes to the current Bootstrap snapshot."""
    manifest = json.loads((ROOT / "manifest.json").read_bytes())
    require(
        manifest["schema"] == "sema-claims-v1" and manifest["canonicalization"] == 3,
        "Wrong Claims edition",
    )
    for key, file in (("claims_sha256", "claims.jsonl"), ("mapping_sha256", "bootstrap.jsonl")):
        require(sha((ROOT / file).read_bytes()) == manifest[key], f"Wrong digest for {file}")
    examples = index.records(ROOT / "tests/examples.jsonl")
    rules = index.validate_claims(index.records(ROOT / "claims.jsonl"), examples)
    links = index.records(ROOT / "bootstrap.jsonl")
    catalog = sorted(index.records(proof.ROOT / "variants.jsonl"), key=lambda r: r["handle"])
    cards = {
        c["sema_id"]: c
        for c in proof.read_cards(proof.ROOT.parents[1] / "data/vocabulary").values()
    }
    reviews = {c["ref"]: c for c in index.records(proof.COVERAGE)}
    _, profiles = index.validate_links(rules, links, cards, reviews)
    require(
        profiles.keys() == cards.keys() and len(set(profiles.values())) == len(cards),
        "Expected one distinct original profile per word",
    )
    routes = {profiles[c["variant"]["ref"]]: i for i, c in enumerate(catalog)}
    programs, extra = [], []
    for rule in sorted(rules.values(), key=lambda r: r["name"]):
        program = lower(rule["program"])
        ref = rule["id"]
        if ref in routes:
            route = routes[ref]
            args = catalog[route]["variant"]["inputs"]
            require(
                program["inputs"] == [dict(name=k, ty=v) for k, v in args.items()],
                f"Input order differs from Bootstrap for {ref}",
            )
        else:
            route = len(catalog) + len(extra)
            extra.append(variant(rule, program, len(extra)))
        programs.append(dict(rule=rule, program=program, route=route))
    require(
        len(programs) == 816 and len(links) == 877 and len(extra) == 173, "Wrong edition counts"
    )
    require(len({x["variant"]["function"] for x in extra}) == len(extra), "Duplicate function")
    for link, raw in zip(links, (ROOT / "bootstrap.jsonl").read_bytes().splitlines(), strict=True):
        link["binding"] = "link:sha256:" + sha(b"sema-link-v1\0" + raw)
    cases = {(rules[c["claim"]]["name"], c["expected"]): c["inputs"] for c in examples}
    require(len(cases) == len(examples) == 2 * len(programs), "Wrong Claims example count")
    return programs, links, extra, cases, manifest


def crates(rows, cases):
    files, outputs, mutants, names = {}, [], {}, set()
    for start in range(0, len(rows), GROUP):
        group = rows[start : start + GROUP]
        crate = group[0]["variant"]["crate"]
        root = f"questions/{crate}"
        build = 'load("@rattle//bazel:rules.bzl", "rattle_library")\n\n'
        files[root + "/BUILD.bazel"] = (build + f'rattle_library(name = "{crate}")\n').encode()
        code = '#![targets("x86_64-linux")]\n\n'
        specs = proof.PRELUDE.replace("ℕ, ◌+◌", "ℕ, ◌+◌, ◌-◌, ◌*◌")
        for row in group:
            v = row["variant"]
            names.add(v["function"])
            code += v["rattle"] + "\n"
            specs += v["specification"] + "\n"
        src = root + "/src/lib.rt"
        files[src] = code.encode()
        files[root + "/specs/Lib.antt"] = specs.encode()
        files[root + "/proofs/Lib.antt"] = (proof.ROOT / "pilot/proofs/Lib.antt").read_bytes()
        broken, count = re.subn(r"^\{\n    ([^\n]+)\n\}$", r"{\n    !(\1)\n}", code, flags=re.M)
        require(count == len(group), f"Unexpected claim shape for {crate}")
        mutants[src] = broken.encode()
        _, tests = proof.example_program(crate, group, cases)
        for path, content in tests.items():
            files[path.replace("examples/", "claim_examples/")] = content.replace(
                b"//rules/", b"//questions/"
            )
        outputs.extend(f"{root}/{crate}.{s}" for s in ("typing", "contracts", "theorem"))
        outputs.extend(
            f"claim_examples/{crate}/examples_{crate}{s}" for s in ("", ".theorem", ".verdict")
        )
    return files, outputs, mutants, names
