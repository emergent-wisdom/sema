"""Issue candidate rule receipts in a fresh directory after a full compiler run."""

import argparse
import json
import platform
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from rattle import build
from verification.rattle import verify


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--archive", type=Path, help="Pinned upstream source archive")
    source.add_argument("--rattle", type=Path, help="rattle/ directory in the pinned checkout")
    parser.add_argument("--compiler", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    verify.require(
        (platform.system(), platform.machine()) == ("Linux", "x86_64"), "Need x86-64 Linux"
    )
    verify.require("avx2" in Path("/proc/cpuinfo").read_text().split(), "Need AVX2")
    verify.require(not args.output.exists(), "Use a fresh output directory")
    verify.compiler_catalog()
    packages, mutants, names, pins = verify.assemble()
    expected = pins["bootstrap"]["count"] + pins["skills"]["count"]
    verify.require(len(names) == expected, "Expected one negative test per current rule")
    with tempfile.TemporaryDirectory(prefix="sema-rule-receipt-") as tmp:
        work = Path(tmp) / "workspace"
        build.toolchain(args, work)
        command, targets = verify.prepare_build(work, packages)
        subprocess.run([*command, *targets], cwd=work, check=True)
        outputs, binaries = verify.collect_outputs(work, packages)
        verify.run_examples(work, binaries)
        verify.check_negative(work, command, mutants, names)
    evidence = verify.manifest(outputs)
    record = {
        "rattle_revision": verify.RECORD["rattle_revision"],
        "compiler_sha256": verify.RECORD["compiler_sha256"],
        **pins,
        "output_count": len(outputs),
        "outputs_sha256": verify.sha(evidence),
        "rejected_count": len(names),
        "rejected_sha256": verify.rejection_digest(names),
    }
    args.output.mkdir(parents=True)
    (args.output / "outputs.sha256").write_bytes(evidence)
    (args.output / "verified.json").write_text(json.dumps(record, indent=2) + "\n")
    print(f"Recorded {len(outputs)} outputs after {len(binaries)} executables passed.")


if __name__ == "__main__":
    main()
