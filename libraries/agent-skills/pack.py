"""Rebuild the offline agent-skills 0.2.0 release with a Sema v3 manifest."""

import argparse
import hashlib
import io
import json
import stat
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

from sema.core.hashing import generate_sema_hash, strict_json_loads, vocabulary_roots

# Original 0.2.0 release. The archive digest also covers non-semantic metadata.
VERSION = "0.2.0"
ARCHIVE = f"agent-skills-patterns-{VERSION}.zip"
ARCHIVE_SHA256 = "6d9f2f892ad500562663b957ec743d4884582315fa0bb4cd8f52e22fa3c1492c"
SEMANTIC_ROOT = "0cba0b4b5b43dd987eff7fc6c8e5664b16a06762c86b868f28a4cc76d7a2fb2e"
CATALOG_ROOT = "725a63774106169a64522dceb2e4e526712d9ec698e90570435eae40672be8f3"


def release_json(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()


def build():
    cards = {}
    bindings = {}
    for number, line in enumerate((HERE / "cards.jsonl").read_bytes().splitlines(), 1):
        label = f"cards.jsonl line {number}"
        card = strict_json_loads(line, label=label)
        if not isinstance(card, dict) or not isinstance(card.get("handle"), str):
            raise ValueError(f"{label} needs a card with a handle")
        handle = card["handle"]
        if handle in cards:
            raise ValueError(f"Duplicate handle {handle}")
        identity = generate_sema_hash(card, canonicalization=3)
        if card.get("sema_id") != identity["full_id"]:
            raise ValueError(f"Incorrect v3 identity for {handle}")
        cards[handle] = card
        bindings[handle] = identity["hash"]

    roots = vocabulary_roots(bindings.items())
    if (len(cards), roots["semantic_root"], roots["catalog_root"]) != (
        184,
        SEMANTIC_ROOT,
        CATALOG_ROOT,
    ):
        raise ValueError("The cards do not match the agent-skills 0.2.0 release")

    # Mirror sema.core.libraries._write_pattern_archive without loading the CLI
    # or installer dependencies. Fixed timestamps and modes keep all bytes stable.
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for handle, card in sorted(cards.items()):
            info = zipfile.ZipInfo(f"patterns/{handle}.json", (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            archive.writestr(info, release_json(card), compress_type=zipfile.ZIP_STORED)
    data = buffer.getvalue()
    if hashlib.sha256(data).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("ZIP differs from the original agent-skills 0.2.0 archive")

    manifest = {
        "manifest_schema": 2,
        "canonicalization": 3,
        "name": "agent-skills",
        "version": VERSION,
        "pattern_count": len(cards),
        "update_url": "library.json",
        "patterns": {
            "format": "sema-patterns-zip-v1",
            "url": ARCHIVE,
            "size_bytes": len(data),
            "sha256": ARCHIVE_SHA256,
        },
        "roots": {
            key: {"scheme": roots[f"{key}_root_scheme"], "sha256": roots[f"{key}_root"]}
            for key in ("semantic", "catalog")
        },
    }
    return {ARCHIVE: data, "library.json": release_json(manifest)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    target = parser.parse_args().output_dir
    try:
        files = build()
        target.mkdir(parents=True, exist_ok=True)
        for name, data in files.items():
            path = target / name
            if path.exists() and path.read_bytes() != data:
                raise ValueError(f"Refusing to overwrite {path}")
        for name, data in files.items():
            path = target / name
            if not path.exists():
                with path.open("xb") as stream:
                    stream.write(data)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(target / "library.json")


if __name__ == "__main__":
    main()
