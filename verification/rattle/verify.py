"""Reconstruct the recorded Rattle crates in memory. Optionally replay with Bazel."""

import argparse
import hashlib
import json
import platform
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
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


def digest(files):
    lines = "".join(f"{sha(data)}  {path}\n" for path, data in sorted(files.items()))
    return sha(lines.encode("ascii"))


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def reconstruct():
    variants = (ROOT / "variants.jsonl").read_bytes()
    fixtures = (ROOT / "fixtures/predicates.jsonl").read_bytes()
    require(sha(variants) == RECORD["variants_sha256"], "Changed variants.jsonl")
    require(sha(fixtures) == RECORD["fixtures_sha256"], "Changed fixtures/predicates.jsonl")
    rows = [json.loads(line) for line in variants.splitlines()]
    require(len(rows) == 617, "Expected 617 variants")
    packages = {"workspace": WORKSPACE, "pilot": {}, "pilot/smoke": {}}
    for path in (ROOT / "pilot").rglob("*"):
        if path.suffix in {".bazel", ".rt", ".antt"}:
            name = path.relative_to(ROOT).as_posix()
            package = "pilot/smoke" if name.startswith("pilot/smoke/") else "pilot"
            packages[package][name] = path.read_bytes()

    names = set()
    mutants = {}
    for i in range(0, len(rows), 24):
        crate = f"g{i // 24:02d}"
        folder = f"rules/{crate}"
        code = '#![targets("x86_64-linux")]\n\n'
        specs = PRELUDE
        group = rows[i : i + 24]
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

    require(len(names) == 617, "Duplicate function")
    require(packages.keys() == RECORD["inputs_sha256"].keys(), "Changed package list")
    for package, files in packages.items():
        require(digest(files) == RECORD["inputs_sha256"][package], f"Changed inputs for {package}")
    require(digest(mutants) == RECORD["mutants_sha256"], "Changed mutation inputs")
    print("Offline match for 617 variants, 26 rule crates, pilot, smoke, fixtures and mutations.")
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


def check_outputs(work, packages):
    smoke = "bazel-bin/pilot/smoke/smoke"
    paths = [smoke, smoke + ".verdict", smoke + ".theorem"]
    for package in packages:
        if package == "pilot" or package.startswith("rules/"):
            target = "sema_pilot" if package == "pilot" else package.split("/")[1]
            for suffix in ("theorem", "typing", "contracts"):
                paths.append(f"bazel-bin/{package}/{target}.{suffix}")
    outputs = {path: (work / path).read_bytes() for path in paths}
    require(len(outputs) == 84 and all(outputs.values()), "Missing proof output")
    require(outputs[smoke] == outputs[smoke + ".verdict"], "Executable differs from verdict")
    require(digest(outputs) == RECORD["outputs_sha256"], "Proof outputs differ from recorded run")
    subprocess.run([work / smoke], check=True, timeout=30)
    print("All 84 outputs match the recorded run and the smoke executable passed.")


def replay(args, work, packages, mutants, names):
    require((platform.system(), platform.machine()) == ("Linux", "x86_64"), "Need x86-64 Linux")
    require("avx2" in Path("/proc/cpuinfo").read_text().split(), "Need AVX2")
    stage_toolchain(work, args.rattle.resolve(), args.compiler)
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
    targets = ["//pilot:sema_pilot", "//pilot/smoke:smoke", "//rules/..."]
    subprocess.run([*build, *targets], cwd=work, check=True)
    check_outputs(work, packages)
    if args.negative:
        for path, data in mutants.items():
            (work / path).write_bytes(data)
        run = subprocess.run(
            [*build, "--keep_going", "//rules/..."],
            cwd=work,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        pattern = r"error: `(check_\w+)` has goals that its tactic doesn't prove"
        rejected = set(re.findall(pattern, run.stdout))
        if run.returncode == 0 or rejected != names:
            print(run.stdout[-3000:])
            raise SystemExit(f"Unexpected mutation diagnostics for {sorted(names ^ rejected)[:10]}")
        print("The compiler rejected all 617 negated bodies on their own proof obligations.")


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
