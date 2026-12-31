#!/usr/bin/env python3
"""Compare Rust-compiled Claims trees to an independent reading of the pinned AnTT subset.
Write statements that Lean must check for every assignment, without fixture values.
"""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from verify import HERE as ROOT
from verify import VERIFICATION, check, digest, records
from verify import verify as check_index


class Specification:
    """Parser for the exact, fully parenthesized subset in verification/rattle/variants.jsonl."""

    def __init__(self, v, inputs):
        self.types = {}
        self.slots = {}
        fn = v["function"]
        heads, body = v["specification"].strip().splitlines()
        args = " ".join("v_" + name for name in v["inputs"])
        original = " → ".join(
            [{"bool": "Bool", "u32": "ℕ"}[ty] for ty in v["inputs"].values()] + ["Bool"]
        )
        check(heads == f"abbrev pub {fn} : {original}", heads)
        header, rhs = body.split(" = ")
        check(header == fn + " " + args, header)
        check(len(inputs) == len(v["inputs"]), fn)
        for i, k in enumerate(inputs):
            name = k["name"]
            check(v["inputs"][name] == k["ty"] and "v_" + name not in self.slots, name)
            self.types["v_" + name] = k["ty"]
            self.slots["v_" + name] = i
        self.tokens = re.findall(r"[()]|&&|\|\||[+*-]|[0-9]+|[A-Za-z_][A-Za-z0-9_]*", rhs)
        check("".join(self.tokens) == "".join(rhs.split()), rhs)
        self.at = 0
        self.root = self.expression("bool")
        check(self.at == len(self.tokens), (fn, self.tokens[self.at :]))

    def peek(self):
        return self.tokens[self.at]

    def take(self):
        token = self.tokens[self.at]
        self.at += 1
        return token

    def expression(self, kind):
        token = self.take()
        if token == "(":
            op = self.peek()
            if op in ("eqb", "ltb", "leb"):
                check(kind == "bool", op)
                self.take()
                out = (op, self.expression("u32"), self.expression("u32"))
            elif op == "not":
                check(kind == "bool", op)
                self.take()
                out = (op, self.expression("bool"))
            else:
                first = self.expression(kind)
                op = self.take()
                check(op in (("&&", "||") if kind == "bool" else ("+", "-", "*")), op)
                values = [first, self.expression(kind)]
                while self.peek() == op:
                    check(kind == "bool", "arithmetic must have explicit grouping")
                    self.take()
                    values.append(self.expression(kind))
                # All connectives in one chain are identical and pure.
                out = values[-1]
                for arg in reversed(values[:-1]):
                    out = (op, arg, out)
            check(self.take() == ")", "unclosed term")
            return out
        if token.isdigit():
            check(kind == "u32" and str(int(token)) == token, token)
            return ("const", int(token))
        check(token in self.slots and self.types[token] == kind, token)
        return ("nat" if kind == "u32" else "bool", self.slots[token])


def as_lean_spec(t):
    k, *args = t
    if k == "const":
        return str(args[0])
    if k == "nat":
        return f"(c.number {args[0]})"
    if k == "bool":
        return f"(c.flag {args[0]})"
    if k == "not":
        return f"(!{as_lean_spec(args[0])})"
    x, y = map(as_lean_spec, args)
    op = {"eqb": "=", "ltb": "<", "leb": "≤"}.get(k)
    if op:
        return f"(decide ({x} {op} {y}))"
    check(k in ("&&", "||", "+", "-", "*"), k)
    return f"({x} {k} {y})"


def as_lean_tree(obj):
    ((key, fields),) = obj.items()
    if key in ("slot", "lit", "flag"):
        v = fields["v" if key == "lit" else "i"]
        check(type(v) is int and v >= 0, key)
        return f"(.{key} {v})"
    x = as_lean_tree(fields["x"])
    if key == "neg":
        return f"(.neg {x})"
    check(key in ("eq", "lt", "le", "both", "either", "plus", "times", "minus"), key)
    return f"(.{key} {x} {as_lean_tree(fields['y'])})"


def statements(variants, trees):
    out = ["import Typed", "open Typed", "namespace Correspondence", "set_option maxRecDepth 8192"]
    for row in variants:
        h = row["handle"]
        tree = trees[h]
        v = row["variant"]
        spec = Specification(v, tree["inputs"])
        out.extend(
            [
                f"-- {h}   {row['variant_sha256']}",
                f"def program_{h} : Formula := {as_lean_tree(tree['root'])}",
                f"def expected_{h} (c : Complete) : Bool := {as_lean_spec(spec.root)}",
                f"theorem matches_{h} (c : Complete) : meaning c program_{h} = expected_{h} c := by rfl",
                f"theorem full_{h} (a : Observations) (c : Complete) (h : present a c program_{h}) :",
                f"    readRule a program_{h} = some (expected_{h} c) :=",
                f"  (complete_report a c _ h).trans (congrArg some (matches_{h} c))",
                f"theorem partial_{h} (a : Observations) (c : Complete) (e : Extends a c) (b : Bool)",
                f"    (h : readRule a program_{h} = some b) : b = expected_{h} c :=",
                f"  (report_sound e program_{h} b h).trans (matches_{h} c)",
                f"#print axioms full_{h}",
                f"#print axioms partial_{h}",
                "",
            ]
        )
    out.append("end Correspondence")
    return "\n".join(out) + "\n"


def compiled(equivalents, variants, bundled):
    output = subprocess.check_output([ROOT / "target/release/sema-claims", "trees"], timeout=45)
    programs = {}
    for row in map(json.loads, output.splitlines()):
        check(row["claim"] not in programs, "Duplicate compiled claim")
        programs[row["claim"]] = row["program"]
    check(
        {x["rule"]["id"]: x["program"] for x in bundled} == programs,
        "Rattle and Rust disagree about the Claims expressions",
    )
    trees = {}
    for row in variants:
        ref = row["variant"]["ref"]
        claim = equivalents[ref] if ref.startswith("sema:") else ref
        trees[row["handle"]] = programs[claim]
    check(len(trees) == len(programs), "The correspondence must cover every claim")
    return trees


def verify(src, rows, folder):
    p = folder / "Correspondence.lean"
    p.write_text(src)
    run = subprocess.run(
        ["lake", "env", "lean", "-o", str(folder / "Correspondence.olean"), str(p)],
        cwd=ROOT,
        text=True,
        capture_output=True,
        timeout=420,
    )
    (folder / "assumptions.txt").write_text(run.stdout + run.stderr)
    if run.returncode:
        faults = [x for x in run.stdout.splitlines() if "error" in x]
        raise SystemExit(f"Lean did not accept the statements. {faults[:3]} {run.stderr[:300]}")
    wanted = {k + r["handle"] for r in rows for k in ("full_", "partial_")}
    got = set()
    for line in run.stdout.splitlines():
        if not line.strip():
            continue
        one = re.fullmatch(
            r"'Correspondence\.(\w+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)",
            line,
        )
        check(one and one[1] in wanted and one[1] not in got, line)
        got.add(one[1])
        check(set(filter(None, (one[2] or "").split(", "))) <= {"propext", "Quot.sound"}, line)
    check(got == wanted, "missing audit rows")
    print(
        f"Lean accepted {len(rows)} specification equalities, {len(rows)} complete and {len(rows)} partial correspondence theorems"
    )
    print("Statements SHA256", digest(src.encode()))
    print("Assumptions SHA256", digest(run.stdout.encode()))


def main():
    equivalents = check_index()
    sys.path.insert(0, str(ROOT.parents[1]))
    from rattle.claim_rules import edition

    bundled, _, extra, _, _ = edition()
    variants = records(VERIFICATION / "variants.jsonl")
    check(len(variants) == len(equivalents), "Wrong translation count")
    variants += extra
    subprocess.run(["cargo", "build", "--release", "--locked"], cwd=ROOT, check=True)
    subprocess.run(["lake", "build", "--wfail"], cwd=ROOT, check=True)
    trees = compiled(equivalents, variants, bundled)
    src = statements(variants, trees)
    with tempfile.TemporaryDirectory(dir=ROOT / ".lake") as folder:
        verify(src, variants, Path(folder))


if __name__ == "__main__":
    main()
