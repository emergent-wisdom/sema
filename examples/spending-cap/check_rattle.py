"""Have the Rattle compiler prove the example, then record it in proof.json.

Needs x86-64 Linux with AVX2, GCC, Bazel 9.3.1 and a clone of Rattle at the revision in
verification/rattle/verified.json, with its compiler built or passed with --compiler.
"""

import argparse
import datetime
import json
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from verification.rattle import verify


def sources():
    """Return every file that the compiler reads."""
    found = [path for path in HERE.rglob("*") if path.suffix in {".rt", ".antt", ".bazel"}]
    return {path.relative_to(HERE).as_posix(): path.read_bytes() for path in sorted(found)}


def borrowed_contract(files):
    """Put Agent B's first code under Agent A's contract. No proof should exist."""
    contract = files["agent_a/src/lib.rt"].partition(b"\n{\n")[0]
    code = files["agent_b/src/lib.rt"].partition(b"\n{\n")[2]
    return {"agent_b/src/lib.rt": contract + b"\n{\n" + code}


def prove(work, files):
    build, _ = verify.prepare_build(work, {"settings": verify.WORKSPACE, "example": files})
    subprocess.run([*build, "//check"], cwd=work, check=True)
    program = work / "bazel-bin/check/check"
    verdict = program.with_suffix(".verdict")
    verify.require(program.read_bytes() == verdict.read_bytes(), "No verdict for this program")
    subprocess.run([program], check=True, timeout=30)
    verify.check_negative(work, build, borrowed_contract(files), {"pay"}, ["//agent_b"])


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--rattle", type=Path, required=True, help="rattle/ in the pinned clone")
    parser.add_argument("--compiler", type=Path, help="default is <rattle>/build/rattle")
    args = parser.parse_args()
    machine = platform.system(), platform.machine()
    verify.require(machine == ("Linux", "x86_64"), "Rattle builds only for x86-64 Linux")
    files = sources()
    with tempfile.TemporaryDirectory(prefix="spending-cap-") as folder:
        work = Path(folder).resolve() / "workspace"
        verify.stage_toolchain(work, args.rattle.resolve(), args.compiler)
        prove(work, files)
    receipt = {
        "date": datetime.datetime.now(datetime.timezone.utc).date().isoformat(),
        "rattle_revision": verify.RECORD["rattle_revision"],
        "compiler_sha256": verify.RECORD["compiler_sha256"],
        "files": {name: verify.sha(data) for name, data in files.items()},
    }
    (HERE / "proof.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print("Rattle proved all three programs and refused Agent B's first code under A's contract.")


if __name__ == "__main__":
    main()
