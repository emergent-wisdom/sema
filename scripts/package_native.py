#!/usr/bin/env python3
"""Package a tested native executable without copying a checkout or build directory."""

import argparse
import gzip
import hashlib
import io
import json
import subprocess
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGETS = {
    "x86_64-apple-darwin": "macos-x86_64",
    "aarch64-apple-darwin": "macos-arm64",
    "x86_64-unknown-linux-musl": "linux-x86_64",
    "aarch64-unknown-linux-musl": "linux-arm64",
}
GUIDE = b"""# Sema

Two agents can check that they have the same definition, even when they
keep separate copies.

## Try it offline

Open a terminal in the unpacked folder and run

    ./sema demo

Two local programs follow a script. No model, network connection or API key
is needed. Watch the receiver find the sentence missing from a copy of a
definition. It reads the original from its own library using the agreed ID.

## Find a word

Describe a situation, then read the definition before using it.

    ./sema search '{"query":"Nobody answered when I asked for approval","limit":3}'
    ./sema lookup Silencevote
    ./sema lookup ObjectionWindow

A missing reply supplies no vote. A prior rule may let an action proceed
after notice. Check the actual agreement. When your library lacks the
original, ask the sender for the exact card and its dependencies. Check
them against the agreed full IDs before relying on them.

## Connect an agent

For stdio MCP, set the command to the absolute path of this executable
and the arguments to ["mcp"]. Set SEMA_DISABLE_MINT=true for read-only use.
Use ["mcp", "--with-claims"] to let the agent list and replay Claims too.

## Other demonstrations

    ./sema demo library
    ./sema demo fourth-clamp
    ./sema --library claims demo
    ./sema --library agent-skills demo

The library demo checks every rule against examples. The Fourth Clamp uses
simulated sensors and real signatures. Claims replay a specific calculation
on supplied inputs. See what one can and cannot establish with

    ./sema --library claims review CareProfile

Listening to someone can be care even when there is no feedback record.

Use the word for its meaning. Use a claim for a specific question.
Read the exact binding and review remaining clauses and dependencies.
Replaying a claim alone cannot authenticate its inputs or authorize action.
The Fourth Clamp uses a separate verification step for signed readings.

See https://github.com/emergent-wisdom/sema for the manuals and source.
"""


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify_target(binary, target):
    arm = target.startswith("aarch64")
    if "apple" in target:
        expected = 0x0100000C if arm else 0x01000007
        valid = (
            binary[:4] == b"\xcf\xfa\xed\xfe" and int.from_bytes(binary[4:8], "little") == expected
        )
    else:
        expected = 183 if arm else 62
        valid = (
            binary[:6] == b"\x7fELF\x02\x01" and int.from_bytes(binary[18:20], "little") == expected
        )
    if not valid:
        raise ValueError(f"Wrong executable format for {target}")


def notices(target):
    """Include license texts for the locked dependency graph of this platform."""
    meta = subprocess.check_output(
        [
            "cargo",
            "metadata",
            "--locked",
            "--offline",
            "--format-version",
            "1",
            "--manifest-path",
            str(ROOT / "rust/Cargo.toml"),
            "--filter-platform",
            target,
        ],
        cwd=ROOT,
    )
    result = {}
    for package in json.loads(meta)["packages"]:
        if package["source"] is None:
            continue
        folder = Path(package["manifest_path"]).parent
        name = f"{package['name']}-{package['version']}"
        files = [
            p
            for p in folder.iterdir()
            if p.name.upper().startswith(("LICENSE", "NOTICE", "COPYING", "COPYRIGHT", "UNLICENSE"))
            and p.is_file()
            and not p.is_symlink()
        ]
        if not files:
            raise ValueError(f"Missing dependency notices for {name}")
        for path in files:
            result[f"notices/rust/{name}/{path.name}"] = path.read_bytes()
    return result


def rattle_files(directory):
    """Keep the checked executable, data, optional signature launcher and notices together."""
    if directory.is_symlink() or any(
        (directory / name).is_symlink() for name in ("verified.json", "notices")
    ):
        raise ValueError("Unexpected link in Rattle distribution")
    receipt = (ROOT / "rattle/verified.json").read_bytes()
    record = json.loads(receipt)
    if (directory / "verified.json").read_bytes() != receipt:
        raise ValueError("This agent was built for a different receipt")
    expected = dict(record["distribution_inputs"])
    expected["sema-rattle-core"] = record["compiler_outputs"]["app/sema"]
    files = {"verified.json": receipt}
    for name, fingerprint in expected.items():
        if Path(name).name != name or (directory / name).is_symlink():
            raise ValueError(f"Unexpected agent file {name}")
        data = (directory / name).read_bytes()
        if digest(data) != fingerprint:
            raise ValueError(f"Changed agent file {name}")
        files[name] = data
    for path in sorted((directory / "notices").rglob("*")):
        if path.is_symlink():
            raise ValueError("Unexpected notice link")
        if path.is_file():
            if not path.name.upper().startswith(
                ("LICENSE", "NOTICE", "COPYING", "COPYRIGHT", "UNLICENSE")
            ) or path.suffix.lower() not in ("", ".txt", ".md"):
                raise ValueError(f"Unexpected file in notices: {path.name}")
            name = path.relative_to(directory)
            if name.parts[1] == "rust" or any(p.startswith(".") for p in name.parts):
                raise ValueError(f"Unexpected notice path {name}")
            files[name.as_posix()] = path.read_bytes()
    for source in ("LICENSE", "NOTICE", "rattle/LICENSE", "rattle/NOTICE", "sema/unicode/LICENSE"):
        if not files.get(f"notices/{source}"):
            raise ValueError(f"Missing upstream notice {source}")
    return files


def package(binary, target, out, rattle_dir=None):
    if binary.is_symlink() or not binary.is_file():
        raise ValueError("Provide the native binary from the tested build")
    data = binary.read_bytes()
    verify_target(data, target)
    if str(Path.home()).encode() in data or str(ROOT).encode() in data:
        raise ValueError("Build with --remap-path-prefix to omit private build paths")
    if rattle_dir and target != "x86_64-unknown-linux-musl":
        raise ValueError("The Rattle peer requires Linux x86-64 with AVX2")
    files = {
        "sema": data,
        "README.md": GUIDE,
        "LICENSE": (ROOT / "LICENSE").read_bytes(),
        "THIRD_PARTY_NOTICES.md": (ROOT / "THIRD_PARTY_NOTICES.md").read_bytes(),
        **notices(target),
    }
    prefix = "sema-rust-" + TARGETS[target]
    if rattle_dir:
        prefix = "sema-rust-rattle-linux-x86_64"
        files.update(rattle_files(rattle_dir))
        files["README.md"] += b"""
## Run the two implementations together

On Linux x86-64 with AVX2, install Python 3 and PyNaCl for the Ed25519
signature checks. Keep the data files beside the executables.

    ./sema demo fourth-clamp --rattle ./sema-rattle

To run the Rattle core without signature verification or Python, try

    ./sema-rattle-core --library claims demo
    ./sema-rattle-core demo
"""
    files["SHA256SUMS"] = "".join(
        f"{digest(body)}  {name}\n" for name, body in sorted(files.items())
    ).encode()
    out.mkdir(parents=True, exist_ok=True)
    dest = out / (prefix + ".tar.gz")
    with dest.open("xb") as raw, gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz:
        with tarfile.open(fileobj=gz, mode="w|") as archive:
            for name, body in sorted(files.items()):
                item = tarfile.TarInfo(f"{prefix}/{name}")
                item.mode = 0o755 if name in {"sema", "sema-rattle", "sema-rattle-core"} else 0o644
                item.size = len(body)
                archive.addfile(item, io.BytesIO(body))
    with tarfile.open(dest, "r:gz") as archive:
        if archive.getnames() != [f"{prefix}/{name}" for name in sorted(files)]:
            raise ValueError("Unexpected archive member")
        for item in archive:
            expected = files[item.name.removeprefix(prefix + "/")]
            if not item.isfile() or archive.extractfile(item).read() != expected:
                raise ValueError(f"Archive contents changed for {item.name}")
    print(f"{digest(dest.read_bytes())}  {dest.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", required=True, choices=TARGETS)
    parser.add_argument("--binary", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument(
        "--rattle-dir", type=Path, help="Include the independently built Rattle peer"
    )
    args = parser.parse_args()
    package(args.binary, args.target, args.output_dir, args.rattle_dir)
