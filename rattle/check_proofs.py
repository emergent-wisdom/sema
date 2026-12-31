"""Check a proofs/ tar.gz against both receipts in this checkout without extracting it."""

import argparse
import hashlib
import json
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULES = HERE.parent / "verification/rattle"


def expected_files():
    rules = (RULES / "verified.json").read_bytes()
    agent = (HERE / "verified.json").read_bytes()
    record = json.loads(agent)
    if hashlib.sha256(rules).hexdigest() != record["rules_receipt_sha256"]:
        raise ValueError("The two receipts belong to different builds")
    outputs = {}
    for line in (RULES / "outputs.sha256").read_text().splitlines():
        digest, name = line.split("  ", 1)
        outputs[name] = digest
    for name, digest in record["compiler_outputs"].items():
        outputs["bazel-bin/" + name] = digest
    outputs["rules.json"] = hashlib.sha256(rules).hexdigest()
    outputs["agent.json"] = hashlib.sha256(agent).hexdigest()
    manifest = "".join(sorted(f"{digest}  {name}\n" for name, digest in outputs.items()))
    outputs["SHA256SUMS"] = hashlib.sha256(manifest.encode("ascii")).hexdigest()
    return outputs


def check_bundle(path, expected):
    remaining = dict(expected)
    with tarfile.open(path, "r|gz") as archive:
        for item in archive:
            if item.isdir():
                continue
            name = item.name.removeprefix("proofs/")
            if not item.isfile() or name == item.name or name not in remaining:
                raise ValueError(f"Unexpected or duplicate entry {item.name}")
            digest = hashlib.sha256()
            with archive.extractfile(item) as stream:
                while chunk := stream.read(1024 * 1024):
                    digest.update(chunk)
            if digest.hexdigest() != remaining.pop(name):
                raise ValueError(f"Changed bytes for {name}")
    if remaining:
        raise ValueError(f"Missing file {min(remaining)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    files = expected_files()
    try:
        check_bundle(args.archive, files)
    except (OSError, EOFError, ValueError, tarfile.TarError) as error:
        raise SystemExit(str(error)) from error
    print(f"Matched {len(files) - 3} compiler outputs, two receipts and the manifest.")
    print("This is an offline byte comparison. No compiler was run.")
