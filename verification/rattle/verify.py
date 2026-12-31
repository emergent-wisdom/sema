"""Check both clause indexes and reconstruct the recorded Rattle crates in memory.

Optionally replay the compiler checks with Bazel.
"""

import argparse
import hashlib
import json
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

if sys.version_info < (3, 10):  # noqa: UP036 - direct use bypasses the package's version check
    raise SystemExit("Rattle verification requires Python 3.10 or later.")

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parents[1]))
from verification.rattle.clause_coverage import read_cards, verify_coverage
from verification.rattle.definition_history import ORIGINAL_SHA256, compiler_catalog

COVERAGE = ROOT / "coverage.jsonl"
SKILL_COVERAGE = ROOT / "skills/coverage.jsonl"
RECORD = json.loads((ROOT / "verified.json").read_bytes())
WORKSPACE = {
    ".bazelversion": b"9.3.1\n",
    ".bazelrc": b"build --define checked=off\nbuild --sandbox_default_allow_network=false\n",
    "MODULE.bazel": (
        b'bazel_dep(name = "rattle")\n'
        b'local_path_override(module_name = "rattle", path = ".tools/upstream/rattle")\n'
    ),
}
PRELUDE = """from Prim.Native.Nat use ℕ, ◌+◌
from native.Bool use eqb, leb, ltb
from std.Bool use Bool, not, ◌&&◌, ◌||◌

"""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def manifest(files):
    lines = "".join(f"{sha(data)}  {path}\n" for path, data in sorted(files.items()))
    return lines.encode("ascii")


def digest(files):
    return sha(manifest(files))


def rejection_digest(names):
    return sha("".join(f"{name}\n" for name in sorted(names)).encode("ascii"))


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def example_program(crate, rows, cases):
    """Prove and execute a positive and negative concrete call per rule."""
    lines = [
        '#![targets("x86_64-linux")]',
        "",
        "#[total]",
        "fn main() -> u8",
        "    ensures { result ≡ 0 }",
        "{",
    ]
    index = 0
    for row in rows:
        v = row["variant"]
        for accepted in (True, False):
            values = cases[row["handle"], accepted]
            args = ", ".join(str(values[k]).lower() for k in v["inputs"])
            call = f"{crate}::{v['function']}({args})"
            index += 1
            lines.append(f"    if {'!' if accepted else ''}{call} {{ return {index}; }}")
    lines.extend(["    0", "}", ""])
    folder = f"examples/{crate}"
    build = 'load("@rattle//bazel:rules.bzl", "rattle_binary")\n\n'
    build += f'rattle_binary(name = "examples_{crate}", deps = ["//rules/{crate}:{crate}"])\n'
    return folder, {
        f"{folder}/src/main.rt": "\n".join(lines).encode(),
        f"{folder}/BUILD.bazel": build.encode(),
        f"{folder}/proofs/Lib.antt": (ROOT / "pilot/smoke/proofs/Lib.antt").read_bytes(),
    }


def catalog(directory, size, ids):
    source = (directory / "variants.jsonl").read_bytes()
    fixtures = (directory / "fixtures/predicates.jsonl").read_bytes()
    rows = [json.loads(line) for line in source.splitlines()]
    require(len(rows) == size == len(ids), f"Unexpected count in {directory}")
    require({r["handle"] for r in rows} == ids.keys(), "Card and variant handles differ")
    cases = {}
    for line in fixtures.splitlines():
        case = json.loads(line)
        key = case["ref"], case["expected"]
        require(type(key[1]) is bool and key not in cases, f"Bad fixture {key}")
        cases[key] = case["inputs"]
    require(len(cases) == size * 2, "Expected two fixtures per rule")
    for row in rows:
        name, variant = row["handle"], row["variant"]
        require(variant["ref"] == ids[name], f"Stale card ID for {name}")
        require(variant["kind"] in {"mechanical", "assisted", "judgment"}, name)
        require(variant["scope"].strip(), f"Missing scope for {name}")
        for expected in (True, False):
            inputs = cases.get((name, expected), {})
            require(inputs.keys() == variant["inputs"].keys() and inputs, f"Bad inputs for {name}")
            for key, ty in variant["inputs"].items():
                x = inputs[key]
                valid = (ty == "bool" and type(x) is bool) or (
                    ty == "u32" and type(x) is int and 0 <= x < 2**32
                )
                require(valid, f"Invalid {ty} value for {name}.{key}")
    pins = {"count": size, "variants_sha256": sha(source), "fixtures_sha256": sha(fixtures)}
    return rows, cases, pins


def assemble():
    repo = ROOT.parents[1]
    try:
        cards = read_cards(repo / "data/vocabulary")
        ids = {name: card["sema_id"] for name, card in cards.items()}
        bootstrap, cases, bootstrap_pins = catalog(ROOT, 643, ids)
        clauses, edges = verify_coverage(COVERAGE.read_bytes(), cards, bootstrap)
    except (OSError, ValueError) as error:
        raise SystemExit(f"Invalid Bootstrap coverage: {error}") from error
    print(f"Coverage index matched {len(cards)} cards, {clauses} clauses and {edges} direct edges.")
    skill_data = (repo / "libraries/agent-skills/cards.jsonl").read_bytes()
    try:
        records = [json.loads(line) for line in skill_data.splitlines()]
        skill_cards = {card["handle"]: card for card in records}
        require(len(skill_cards) == len(records), "Duplicate Agent Skills handle")
        ids = {name: card["sema_id"] for name, card in skill_cards.items()}
        skills, skill_cases, skill_pins = catalog(ROOT / "skills", 184, ids)
        clauses, edges = verify_coverage(
            SKILL_COVERAGE.read_bytes(), skill_cards, skills, skills=True
        )
    except (OSError, ValueError) as error:
        raise SystemExit(f"Invalid Agent Skills coverage: {error}") from error
    print(
        f"Coverage index matched {len(skills)} skills, {clauses} clauses and {edges} direct edges."
    )
    require(cases.keys().isdisjoint(skill_cases), "Overlapping rule handles")
    cases.update(skill_cases)
    packages = {"workspace": WORKSPACE, "pilot": {}, "pilot/smoke": {}}
    for path in (ROOT / "pilot").rglob("*"):
        if path.suffix in {".bazel", ".rt", ".antt"}:
            name = path.relative_to(ROOT).as_posix()
            package = "pilot/smoke" if name.startswith("pilot/smoke/") else "pilot"
            packages[package][name] = path.read_bytes()

    names = set()
    mutants = {}
    groups = [
        (f"{prefix}{i // 24:02d}", rows[i : i + 24])
        for prefix, rows in [("g", bootstrap), ("s", skills)]
        for i in range(0, len(rows), 24)
    ]
    for crate, group in groups:
        folder = f"rules/{crate}"
        code = '#![targets("x86_64-linux")]\n\n'
        # Extend only the crates that actually need these natural-number operations.
        imports = "".join(
            f", ◌{op}◌"
            for op in ("-", "*")
            if any(f" {op} " in r["variant"]["specification"] for r in group)
        )
        specs = PRELUDE.replace("ℕ, ◌+◌", "ℕ, ◌+◌" + imports)
        for row in group:
            v = row["variant"]
            data = json.dumps(v, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
            fn = "check_" + row["handle"].lower()
            require(sha(data.encode()) == row["variant_sha256"], f"Changed variant for {fn}")
            require(v["rattle_revision"] == RECORD["rattle_revision"], f"Wrong revision for {fn}")
            require(v["crate"] == crate and v["function"] == fn, f"Wrong assignment for {fn}")
            names.add(fn)
            code += v["rattle"] + "\n"
            specs += v["specification"] + "\n"
        build = 'load("@rattle//bazel:rules.bzl", "rattle_library")\n\n'
        build += f'rattle_library(name = "{crate}")\n'
        src = f"{folder}/src/lib.rt"
        packages[folder] = {
            src: code.encode(),
            f"{folder}/specs/Lib.antt": specs.encode(),
            f"{folder}/proofs/Lib.antt": packages["pilot"]["pilot/proofs/Lib.antt"],
            f"{folder}/BUILD.bazel": build.encode(),
        }
        negated, count = re.subn(r"^\{\n    ([^\n]+)\n\}$", r"{\n    !(\1)\n}", code, flags=re.M)
        require(count == len(group), f"Unexpected function shape in {src}")
        mutants[src] = negated.encode()

        example, files = example_program(crate, group, cases)
        packages[example] = files
    require(len(names) == len(bootstrap) + len(skills), "Duplicate function")
    pins = {
        "bootstrap": bootstrap_pins,
        "skills": skill_pins,
        "inputs_sha256": {name: digest(files) for name, files in sorted(packages.items())},
        "mutants_sha256": digest(mutants),
    }
    return packages, mutants, names, pins


def reconstruct():
    packages, mutants, names, pins = assemble()
    # Verify the historical chain independently. Never substitute historical
    # pins for the current inputs when checking the new compiler receipt.
    try:
        recorded_catalog = compiler_catalog()
    except (OSError, ValueError) as error:
        raise SystemExit(f"Invalid Bootstrap migration: {error}") from error
    require(sha(recorded_catalog) == ORIGINAL_SHA256, "Changed historical catalog")
    for key, value in pins.items():
        require(value == RECORD[key], f"Changed verification inputs for {key}")
    paths, _ = output_paths(packages)
    evidence = (ROOT / "outputs.sha256").read_bytes()
    require(sha(evidence) == RECORD["outputs_sha256"], "Changed output manifest")
    outputs = re.findall(rb"^[0-9a-f]{64}  (.+)$", evidence, re.M)
    require(
        len(paths) == RECORD["output_count"] and outputs == sorted(p.encode() for p in paths),
        "Unexpected output paths",
    )
    require(
        len(names) == RECORD["rejected_count"]
        and rejection_digest(names) == RECORD["rejected_sha256"],
        "Changed set of rejected functions",
    )
    print(f"Offline match for {len(names)} rules, both catalogs, examples, pilot and mutations.")
    print("Current inputs match the compiler receipt directly. No compiler ran here.")
    return packages, mutants, names


def stage_toolchain(work, rattle, compiler):
    # Export only the pinned Git tree. Ignore working edits and local build artifacts.
    upstream = work / ".tools/upstream"
    upstream.mkdir(parents=True)
    revision = RECORD["rattle_revision"]
    git = ["git", "--no-replace-objects", "-C", str(rattle.parent)]
    head = subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip()
    require(rattle.name == "rattle" and head == revision, f"Expected rattle/ at {revision}")
    archive = work.parent / "upstream.tar"
    subprocess.run([*git, "archive", "--format=tar", f"--output={archive}", revision], check=True)
    subprocess.run(["tar", "-xf", archive, "-C", upstream], check=True)
    target = upstream / "rattle/build/rattle"
    target.parent.mkdir(exist_ok=True)
    shutil.copyfile(compiler or rattle / "build/rattle", target)
    require(sha(target.read_bytes()) == RECORD["compiler_sha256"], "Unexpected Rattle compiler")
    target.chmod(0o755)


def output_paths(packages):
    binaries = ["bazel-bin/pilot/smoke/smoke"]
    paths = []
    for package in sorted(packages):
        name = package.split("/")[-1]
        if package == "pilot" or package.startswith("rules/"):
            target = "sema_pilot" if package == "pilot" else name
            for suffix in ("theorem", "typing", "contracts"):
                paths.append(f"bazel-bin/{package}/{target}.{suffix}")
        elif package.startswith("examples/"):
            binaries.append(f"bazel-bin/{package}/examples_{name}")
    for exe in binaries:
        paths.extend([exe, exe + ".verdict", exe + ".theorem"])
    return paths, binaries


def collect_outputs(work, packages):
    """Collect all nonempty outputs and check executable/verdict equality."""
    paths, binaries = output_paths(packages)
    outputs = {path: (work / path).read_bytes() for path in paths}
    require(
        len(outputs) == len(paths) == RECORD["output_count"] and all(outputs.values()),
        "Missing proof output",
    )
    for exe in binaries:
        require(outputs[exe] == outputs[exe + ".verdict"], f"Verdict mismatch for {exe}")
    return outputs, binaries


def run_examples(work, binaries):
    for exe in binaries:
        subprocess.run([work / exe], check=True, timeout=30)


def check_outputs(work, packages):
    outputs, binaries = collect_outputs(work, packages)
    require(
        manifest(outputs) == (ROOT / "outputs.sha256").read_bytes(),
        "Proof outputs differ from recorded run",
    )
    run_examples(work, binaries)
    print(f"All {len(outputs)} outputs matched and {len(binaries)} executables passed.")


def replay(args, work, packages, mutants, names):
    require((platform.system(), platform.machine()) == ("Linux", "x86_64"), "Need x86-64 Linux")
    require("avx2" in Path("/proc/cpuinfo").read_text().split(), "Need AVX2")
    stage_toolchain(work, args.rattle.resolve(), args.compiler)
    build, targets = prepare_build(work, packages)
    subprocess.run([*build, *targets], cwd=work, check=True)
    check_outputs(work, packages)
    if args.negative:
        check_negative(work, build, mutants, names)


def prepare_build(work, packages):
    """Write the reviewed crates and return the shared, proof-enabled Bazel invocation."""
    for files in packages.values():
        for path, data in files.items():
            (work / path).parent.mkdir(parents=True, exist_ok=True)
            (work / path).write_bytes(data)
    version = subprocess.check_output(["bazel", "--version"], cwd=work, text=True)
    require(version.strip() == "bazel 9.3.1", "Need Bazel 9.3.1")
    build = [
        "bazel",
        "--batch",
        "--ignore_all_rc_files",
        f"--output_user_root={work.parent / 'bazel'}",
        "build",
        "--define",
        "checked=off",
        "--sandbox_default_allow_network=false",
        "--color=no",
    ]
    targets = ["//pilot:sema_pilot", "//pilot/smoke:smoke", "//rules/...", "//examples/..."]
    return build, targets


def check_negative(work, build, mutants, names, targets=("//rules/...",)):
    for path, data in mutants.items():
        (work / path).write_bytes(data)
    run = subprocess.run(
        [*build, "--keep_going", *targets],
        cwd=work,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    pattern = r"error: `(\w+)` has goals that its tactic doesn't prove"
    rejected = set(re.findall(pattern, run.stdout))
    if run.returncode == 0 or rejected != names:
        print(run.stdout[-3000:])
        raise SystemExit(f"Unexpected mutation diagnostics for {sorted(names ^ rejected)[:10]}")
    print(f"The compiler rejected all {len(names)} changed bodies on their own proof obligations.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rattle", type=Path, help="rattle/ subdirectory in the pinned Git clone")
    parser.add_argument("--compiler", type=Path, help="default is <rattle>/build/rattle")
    parser.add_argument("--negative", action="store_true", help="also test all negated bodies")
    args = parser.parse_args()
    if not args.rattle and (args.compiler or args.negative):
        parser.error("--compiler and --negative require --rattle")
    inputs = reconstruct()
    if args.rattle:
        with tempfile.TemporaryDirectory(prefix="sema-rattle-") as tmp:
            replay(args, Path(tmp).resolve() / "workspace", *inputs)


if __name__ == "__main__":
    main()
