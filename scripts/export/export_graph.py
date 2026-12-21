"""Regenerate the compact offline graph shipped with the Python package.

Keep the original node fields and edge types for existing graph readers.
The relation field preserves the exact dependency role. Specialization
is a separate edge, even if the child also references the same parent.
"""

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from sema.core.hashing import extract_handle_from_ref  # noqa: E402

EDGE_TYPES = {
    "references": "DEPENDS_ON",
    "composes_with": "DEPENDS_ON",
    "accepts": "ACCEPTS",
    "yields": "YIELDS",
    "extends": "IS_A",
}


def graph(cards):
    nodes, edges = [], []
    for handle, card in sorted(cards.items()):
        nodes.append(
            {
                "id": handle,
                "sema_id": card["sema_id"],
                "sema_stub": card["sema_stub"],
                "gloss": card["gloss"],
                "layer": card["sema_layer"],
                "category": card["sema_category"],
                "tier": card["_meta"]["tier"],
            }
        )
        links = [
            (role, alias, ref)
            for role, bindings in card.get("dependencies", {}).items()
            for alias, ref in bindings.items()
        ]
        if "extends" in card:
            links.append(("extends", "extends", card["extends"]))
        for role, alias, ref in sorted(links):
            target = extract_handle_from_ref(ref)
            if target not in cards or cards[target]["sema_id"] != ref:
                raise ValueError(f"{handle} has an unresolved {role} link to {ref}")
            edges.append(
                {
                    "source": handle,
                    "target": target,
                    "key": alias,
                    "type": EDGE_TYPES[role],
                    "relation": role,
                }
            )
    counts = Counter(edge["type"] for edge in edges)
    stats = {
        "node_count": len(nodes),
        "edge_count": len(edges),
        "accepts_count": counts["ACCEPTS"],
        "yields_count": counts["YIELDS"],
        "depends_count": counts["DEPENDS_ON"],
        "extends_count": counts["IS_A"],
    }
    return {"nodes": nodes, "edges": edges, "stats": stats}


if __name__ == "__main__":
    data = ROOT / "data"
    cards = {
        path.stem: json.loads(path.read_bytes()) for path in (data / "vocabulary").glob("*.json")
    }
    snapshot = graph(cards)
    (data / "graph.json").write_text(
        json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(snapshot["stats"])
