"""Replay fixed English queries through a local Sema MCP server without a model."""

import argparse
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "rust" / "tests"))
from interop import peer  # noqa: E402


def native_lists(binary, cases):
    results = []
    with tempfile.TemporaryDirectory() as work, peer(binary.resolve(), Path(work)) as tool:
        for _, query in cases:
            hits = tool("search", query=query, limit=20)
            names = [hit["handle"] for hit in hits]
            if len(names) != len(set(names)) or len(names) > 20:
                raise ValueError(f"Invalid result list for {query!r}")
            results.append(names)
    return results


def keyword_index(*, examples):
    # Keep the native-only replay usable without any Python dependencies.
    from sema.core.hashing import generate_sema_hash
    from sema.core.registry import RegistryManager

    data = HERE.parents[1] / "data"
    index = RegistryManager(db_path=data / "taxonomy.db", vocab_dir=data / "vocabulary")
    if not index.registry:
        raise ValueError("Could not read the checkout's vocabulary")
    for card in index.registry.values():
        if not examples:
            card["_meta"].pop("situations", None)
        if generate_sema_hash(card)["full_id"] != card["sema_id"]:
            raise ValueError(f"Definition changed for {card['handle']}")
    return index


def keyword_lists(index, cases):
    return [
        [hit["handle"] for hit in index.search(query, use_semantic=False)[:20]]
        for _, query in cases
    ]


def ranks(cases, lists):
    return [
        names.index(expected) + 1 if expected in names else 21
        for (expected, _), names in zip(cases, lists, strict=True)
    ]


def summary(label, values):
    counts = [sum(rank <= k for rank in values) for k in (1, 3, 5, 10, 20)]
    print(f"{label}  top 1 / 3 / 5 / 10 / 20    " + " / ".join(map(str, counts)))


def display(rank):
    return str(rank) if rank <= 20 else ">20"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path, help="Local native Sema executable")
    compare = parser.add_mutually_exclusive_group()
    compare.add_argument("--baseline", type=Path, help="Compare against a second executable")
    compare.add_argument(
        "--compare-examples",
        action="store_true",
        help="Compare keyword search with and without situation examples (needs Python Sema)",
    )
    parser.add_argument("--details", action="store_true", help="Print all ranks and queries")
    args = parser.parse_args()
    if args.compare_examples:
        full = keyword_index(examples=True)
        omitted = keyword_index(examples=False)
    for group in ("held-out", "informal"):
        cases = json.loads((HERE / f"{group}.json").read_text(encoding="utf-8"))
        print(f"{group} ({len(cases)} queries)")
        current = native_lists(args.binary, cases)
        before = None
        if args.baseline:
            before = ranks(cases, native_lists(args.baseline, cases))
            summary("Baseline ", before)
        if args.compare_examples:
            for case, native, keyword in zip(
                cases, current, keyword_lists(full, cases), strict=True
            ):
                if native != keyword:
                    raise ValueError(f"Native and Python results disagree for {case[1]!r}")
            before = ranks(cases, keyword_lists(omitted, cases))
            summary("No examples", before)
        after = ranks(cases, current)
        summary("Candidate", after)
        if before is not None:
            gains = sum(b > 5 >= a for b, a in zip(before, after, strict=True))
            losses = sum(b <= 5 < a for b, a in zip(before, after, strict=True))
            print(f"Entered top five {gains}, left top five {losses}")
        for i, (word, query) in enumerate(cases):
            if args.details or after[i] > 5 or (before is not None and before[i] > 5):
                previous = f"{display(before[i])} -> " if before is not None else ""
                print(f"  {previous}{display(after[i])}  {word}  {query}")


if __name__ == "__main__":
    main()
