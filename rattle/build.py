"""Reconstruct the Rattle agent and optionally build it with the full compiler."""

import argparse
import json
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(REPO))

from rattle import claim_rules
from rattle.tools.unicode_table import LICENSE as UNICODE_LICENSE
from verification.rattle import verify as proof
from verification.rattle.verify import require, sha

# Codeload tarball of the same upstream revision as the Git replay. This
# alternative avoids needing a clone on disposable, disk-limited builders.
ARCHIVE_SHA256 = "4e5d430bc3da0ac290af65d97899923e08cb2941e95258d198666c8b752446f0"
OUTPUTS = (
    "app/sema",
    "app/sema.theorem",
    "app/sema.verdict",
    "effects/effects.typing",
    "effects/effects.contracts",
    "effects/effects.theorem",
)


def compact(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def catalog(cards, source):
    """Match rust/build.rs ordering, including the original order of input fields."""
    by_name = {c["handle"]: c for c in cards}
    rows = sorted(map(json.loads, source.read_bytes().splitlines()), key=lambda r: r["handle"])
    require(len(by_name) == len(cards) == len(rows), "Card count mismatch")
    lines = []
    for row in rows:
        name = row["handle"]
        card = by_name.pop(name)
        require(card["sema_id"] == row["variant"]["ref"], f"Wrong definition for {name}")
        record = {
            "handle": name,
            "bootstrap": card,
            "variant": row["variant"],
            "variant_sha256": row["variant_sha256"],
        }
        lines.append(compact(record) + "\n")
    return rows, "".join(lines).encode()


def routes(label, rows):
    """Generate bounded-size functions, independent of the order of the proof crates."""
    name = label.lower()
    code = [f"fn {name}(id: usize, a: &[u32]) -> bool {{"]
    blocks = []
    for first in range(0, len(rows), 24):
        part = rows[first : first + 24]
        route = f"{name}_{first // 24}"
        code.append(f"    if id < {first + len(part)} {{ return {route}(id, a); }}")
        blocks.extend(["", f"fn {route}(id: usize, a: &[u32]) -> bool {{", "    match id {"])
        for index, row in enumerate(part, first):
            v = row["variant"]
            args = []
            for i, t in enumerate(v["inputs"].values()):
                require(t in ("bool", "u32"), "Unrecognized rule input")
                args.append(f"a[{i}] != 0" if t == "bool" else f"a[{i}]")
            call = f"{v['crate']}::{v['function']}({', '.join(args)})"
            blocks.append(f"        {index} => {call},")
        blocks.extend(["        _ => false,", "    }", "}"])
    return code + ["    false", "}"] + blocks


def assemble(packages, claims=None):
    programs, links, extra, cases, edition = claims or claim_rules.edition()
    claim_files, _, _, _ = claim_rules.crates(extra, cases)
    data = {
        "coverage.jsonl": proof.COVERAGE.read_bytes(),
        "agent-skills-coverage.jsonl": proof.SKILL_COVERAGE.read_bytes(),
        "claims.jsonl": "".join(claim_rules.compact(x) + "\n" for x in programs).encode(),
        "claim-links.jsonl": "".join(claim_rules.compact(x) + "\n" for x in links).encode(),
        "claim-reviews.jsonl": (claim_rules.ROOT / "reviews.jsonl").read_bytes(),
    }
    dispatch = [
        "#![dialect(Rust)]",
        "",
        f'pub const COVERAGE_DIGEST: &str = "{sha(data["coverage.jsonl"])}";',
        f'pub const SKILL_COVERAGE_DIGEST: &str = "{sha(data["agent-skills-coverage.jsonl"])}";',
        f'pub const CLAIMS_DIGEST: &str = "{sha(data["claims.jsonl"])}";',
        f'pub const CLAIM_LINKS_DIGEST: &str = "{sha(data["claim-links.jsonl"])}";',
        f'pub const CLAIM_REVIEWS_DIGEST: &str = "{sha(data["claim-reviews.jsonl"])}";',
        f"pub const CLAIM_COUNT: usize = {len(programs)};",
        f"pub const LINK_COUNT: usize = {len(links)};",
        f'pub const CLAIM_EDITION: &str = r#"{claim_rules.compact(edition)}"#;',
    ]
    bootstrap = [json.loads(p.read_bytes()) for p in (REPO / "data/vocabulary").glob("*.json")]
    skills = list(
        map(json.loads, (REPO / "libraries/agent-skills/cards.jsonl").read_bytes().splitlines())
    )
    for label, file, cards, directory in (
        ("BOOTSTRAP", "bootstrap.jsonl", bootstrap, proof.ROOT),
        ("SKILLS", "agent-skills.jsonl", skills, proof.ROOT / "skills"),
    ):
        rows, data[file] = catalog(cards, directory / "variants.jsonl")
        examples = (directory / "fixtures/predicates.jsonl").read_bytes()
        data[file.replace(".jsonl", "-examples.jsonl")] = examples
        dispatch.extend(
            [
                f"pub const {label}_COUNT: usize = {len(rows)};",
                f'pub const {label}_DIGEST: &str = "{sha(data[file])}";',
                f'pub const {label}_EXAMPLES: &str = "{sha(examples)}";',
                "",
                *routes(label, rows),
                "",
            ]
        )
    dispatch.extend(routes("questions", extra))
    dispatch.extend(
        [
            "pub fn claim(id: usize, a: &[u32]) -> bool {",
            "    if id < BOOTSTRAP_COUNT { bootstrap(id, a) }",
            "    else { questions(id - BOOTSTRAP_COUNT, a) }",
            "}",
            "",
            "pub fn run(skills_library: bool, id: usize, a: &[u32]) -> bool {",
            "    if skills_library { skills(id, a) } else { bootstrap(id, a) }",
            "}",
            "",
        ]
    )
    deps = ["@rattle//library/std", "//pilot:sema_pilot", "//effects:effects"]
    deps += [f"//{p}:{p.split('/')[1]}" for p in sorted(packages) if p.startswith("rules/")]
    deps += sorted({f"//questions/{v}:{v}" for v in (r["variant"]["crate"] for r in extra)})
    build = 'load("@rattle//bazel:rules.bzl", "rattle_binary")\n\n'
    build += 'rattle_binary(name = "sema", large = True, deps = ' + json.dumps(deps) + ")\n"
    files = {"app/src/dispatch.rt": "\n".join(dispatch).encode(), "app/BUILD.bazel": build.encode()}
    files.update(claim_files)
    for root in ("src", "proofs", "effects"):
        for path in sorted((HERE / root).rglob("*")):
            if path.suffix in {".rt", ".antt", ".bazel"}:
                key = path.relative_to(HERE).as_posix()
                if root != "effects":
                    key = f"app/{key}"
                require(key not in files and not path.is_symlink(), f"Unexpected source {path}")
                files[key] = path.read_bytes()
    data["sema-rattle"] = (HERE / "sema-rattle").read_bytes()
    return files, data


def toolchain(args, work):
    if args.rattle:
        proof.stage_toolchain(work, args.rattle.resolve(), args.compiler)
        return
    require(args.compiler, "Supply the pinned compiler with --archive")
    require(sha(args.archive.read_bytes()) == ARCHIVE_SHA256, "Unexpected source archive")
    upstream = work / ".tools/upstream"
    upstream.mkdir(parents=True)
    subprocess.run(
        ["tar", "-xzf", args.archive, "-C", upstream, "--strip-components=1"], check=True
    )
    target = upstream / "rattle/build/rattle"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(args.compiler, target)
    require(
        sha(target.read_bytes()) == proof.RECORD["compiler_sha256"], "Unexpected Rattle compiler"
    )
    target.chmod(0o755)


def notices(upstream, out):
    shutil.copyfile(REPO / "LICENSE", out / "LICENSE")
    shutil.copyfile(REPO / "THIRD_PARTY_NOTICES.md", out / "THIRD_PARTY_NOTICES.md")
    # Sema's NFC tables use a later data release than the Rattle standard library.
    unicode_notice = out / "notices/sema/unicode/LICENSE"
    unicode_notice.parent.mkdir(parents=True, exist_ok=True)
    unicode_notice.write_text(UNICODE_LICENSE.strip() + "\n", encoding="utf-8")
    paths = [upstream / name for name in ("NOTICE", "LICENSE", "rattle/LICENSE", "rattle/NOTICE")]
    paths.extend(
        p
        for p in (upstream / "rattle/library").rglob("*")
        if p.is_file()
        and p.suffix.lower() not in {".rt", ".antt"}
        and p.name.upper().startswith(("LICENSE", "NOTICE", "COPYING", "COPYRIGHT", "UNLICENSE"))
    )
    for path in paths:
        dest = out / "notices" / path.relative_to(upstream)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, dest)


def break_effects(files):
    """Deliberately credit an ack, ignore contradictions and bypass the slot check."""
    path = "effects/src/lib.rt"
    source = files[path]
    faults = {
        b"(seen, conflict)": b"(true, conflict)",
        b"seen && !conflict": b"seen || !conflict",
        b"&& complete && barrier": b"&& !complete && barrier",
    }
    for correct, wrong in faults.items():
        require(source.count(correct) == 1, f"Review mutation for {correct!r}")
        source = source.replace(correct, wrong)
    return {path: source}, {"observe", "credit", "release"}


def check_receipt(expected, record):
    outputs = expected.get("compiler_outputs")
    require(
        isinstance(outputs, dict)
        and outputs.keys() == set(OUTPUTS).union(record.get("claim_outputs", []))
        and all(isinstance(v, str) and re.fullmatch("[0-9a-f]{64}", v) for v in outputs.values())
        and outputs["app/sema"] == outputs["app/sema.verdict"],
        "Invalid compiler output record",
    )
    require(expected == {**record, "compiler_outputs": outputs}, "Agent inputs differ from receipt")
    for path in record.get("claim_outputs", []):
        if path.endswith(".verdict"):
            require(
                outputs.get(path.removesuffix(".verdict")) == outputs[path],
                f"Wrong verdict for {path}",
            )


def compile_agent(work, inputs, files, negative, questions, capture=None):
    packages, mutants, names = inputs
    _, question_outputs, broken_claims, claim_names = questions
    command, targets = proof.prepare_build(work, packages)
    for name, content in files.items():
        path = work / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    subprocess.run(
        [
            *command,
            "--keep_going",
            *targets,
            "//app:sema",
            "//claim_examples/...",
            "//questions/...",
        ],
        cwd=work,
        check=True,
    )
    proof.check_outputs(work, packages)
    outputs = {
        path: (work / "bazel-bin" / path).read_bytes() for path in (*OUTPUTS, *question_outputs)
    }
    require(all(outputs.values()), "Empty compiler output")
    require(outputs["app/sema"] == outputs["app/sema.verdict"], "Wrong executable for verdict")
    for path in question_outputs:
        if path.endswith(".verdict"):
            exe = path.removesuffix(".verdict")
            require(outputs[path] == outputs[exe], f"Wrong verdict for {exe}")
            subprocess.run([work / "bazel-bin" / exe], check=True, timeout=30)
    if capture:
        # A mutation rebuild can invalidate the original Bazel output tree.
        # Copy the checked results now, publish only after every check succeeds.
        paths, _ = proof.output_paths(packages)
        paths.extend(f"bazel-bin/{name}" for name in outputs)
        for path in paths:
            target = capture / path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(work / path, target)
    if negative:
        proof.check_negative(
            work,
            command,
            {**mutants, **broken_claims},
            names | claim_names,
            targets=("//rules/...", "//questions/..."),
        )
        broken, gates = break_effects(files)
        proof.check_negative(work, command, broken, gates, targets=("//effects:effects",))
    return outputs


def save_proofs(capture, destination, record):
    """Validate the captured files against both receipts before exporting."""
    manifest = (proof.ROOT / "outputs.sha256").read_text().splitlines()
    manifest.extend(
        f"{digest}  bazel-bin/{name}" for name, digest in record["compiler_outputs"].items()
    )
    for line in manifest:
        digest, name = line.split("  ", 1)
        require(
            sha((capture / name).read_bytes()) == digest, f"Proof changed during capture: {name}"
        )
    for name, data in {
        "rules.json": (proof.ROOT / "verified.json").read_bytes(),
        "agent.json": (json.dumps(record, indent=2) + "\n").encode(),
    }.items():
        (capture / name).write_bytes(data)
        manifest.append(f"{sha(data)}  {name}")
    (capture / "SHA256SUMS").write_text("\n".join(sorted(manifest)) + "\n", encoding="ascii")
    shutil.copytree(capture, destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--rattle", type=Path, help="Pinned checkout's rattle/ directory")
    source.add_argument("--archive", type=Path, help="Pinned upstream codeload .tar.gz")
    parser.add_argument("--compiler", type=Path, help="Full Rattle compiler")
    parser.add_argument("--output", type=Path, help="New directory for the standalone agent")
    parser.add_argument(
        "--proofs", type=Path, help="Export all compiler outputs to a new directory"
    )
    parser.add_argument(
        "--negative",
        action="store_true",
        help="Also reject 1000 negated rules and three broken effect functions",
    )
    parser.add_argument(
        "--record", action="store_true", help="Produce a candidate receipt for review"
    )
    args = parser.parse_args()
    building = bool(args.rattle or args.archive)
    if building != bool(args.output) or (
        not building and (args.compiler or args.negative or args.record or args.proofs)
    ):
        parser.error(
            "Provide both a source and --output to compile, or no arguments to check offline"
        )
    if args.record and not args.negative:
        parser.error("--record requires --negative")
    inputs = proof.reconstruct()
    claims = claim_rules.edition()
    files, data = assemble(inputs[0], claims)
    questions = claim_rules.crates(claims[2], claims[3])
    _, claim_outputs, broken_claims, claim_names = questions
    broken, gates = break_effects(files)
    record = {
        "rattle_revision": proof.RECORD["rattle_revision"],
        "compiler_sha256": proof.RECORD["compiler_sha256"],
        "rules_receipt_sha256": sha((proof.ROOT / "verified.json").read_bytes()),
        "application_sources_sha256": proof.digest(files),
        "claim_outputs": claim_outputs,
        "claims": len(claims[0]),
        "claim_links": len(claims[1]),
        "claim_examples_sha256": sha((claim_rules.ROOT / "tests/examples.jsonl").read_bytes()),
        "claim_mutations_sha256": proof.digest(broken_claims),
        "rejected_claims": len(claim_names),
        "rejected_claims_sha256": proof.rejection_digest(claim_names),
        "effect_mutations_sha256": proof.digest(broken),
        "rejected_effects": sorted(gates),
        "distribution_inputs": {name: sha(content) for name, content in data.items()},
    }
    if not args.record:
        expected = json.loads((HERE / "verified.json").read_bytes())
        check_receipt(expected, record)
    if not building:
        print("Offline source, catalog, coverage and launcher match. No compiler was run.")
        return
    require((platform.system(), platform.machine()) == ("Linux", "x86_64"), "Need x86-64 Linux")
    require("avx2" in Path("/proc/cpuinfo").read_text().split(), "Need AVX2")
    out = args.output.resolve()
    require(not out.exists(), "Use a fresh output directory")
    if args.proofs:
        dest = args.proofs.resolve()
        require(
            not dest.exists() and not dest.is_relative_to(out) and not out.is_relative_to(dest),
            "Use a separate fresh directory for proof outputs",
        )
    with tempfile.TemporaryDirectory(prefix="sema-agent-") as tmp:
        work = Path(tmp) / "workspace"
        toolchain(args, work)
        capture = Path(tmp) / "proofs" if args.proofs else None
        outputs = compile_agent(work, inputs, files, args.negative, questions, capture)
        record["compiler_outputs"] = {name: sha(content) for name, content in outputs.items()}
        if not args.record:
            require(record == expected, "Agent compiler outputs differ from receipt")
        if capture:
            save_proofs(capture, dest, record)
        out.mkdir(parents=True)
        notices(work / ".tools/upstream", out)
        for name, content in data.items():
            (out / name).write_bytes(content)
        (out / "sema-rattle-core").write_bytes(outputs["app/sema"])
        for name in ("sema-rattle", "sema-rattle-core"):
            (out / name).chmod(0o755)
        (out / "verified.json").write_text(json.dumps(record, indent=2) + "\n")
        print(f"Checked executable and proof outputs. Agent written to {out}")


if __name__ == "__main__":
    main()
