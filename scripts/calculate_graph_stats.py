import json
import math
import os
import sqlite3
import statistics
from collections import Counter

VOCAB_DIR = "data/vocabulary"
OUTPUT_TEX = "paper/generated_stats.tex"


def _load_fan_in():
    """Load the audit script's dependency traversal, so the paper and audits agree."""
    import importlib.util

    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "audit", "fan_in.py")
    spec = importlib.util.spec_from_file_location("fan_in", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def calculate_stats():
    patterns = []
    for filename in os.listdir(VOCAB_DIR):
        if filename.endswith(".json"):
            with open(os.path.join(VOCAB_DIR, filename)) as f:
                patterns.append(json.load(f))

    pattern_count = len(patterns)
    mechanism_texts = [p.get("mechanism", "") for p in patterns]
    nonempty_mechanisms = [text for text in mechanism_texts if text.strip()]
    unique_mechanism_count = len(set(nonempty_mechanisms))
    duplicate_mechanism_count = len(nonempty_mechanisms) - unique_mechanism_count

    # Field-projection edges, not stored SQLite edges. Project each card's
    # mechanism and clauses as links, alongside dependencies and related links.
    total_edges = 0
    pattern_edges = 0
    for p in patterns:
        deps = p.get("dependencies", {})
        for cat in deps:
            total_edges += len(deps[cat])
            pattern_edges += len(deps[cat])

        # Count _meta.related as edges
        total_edges += len(p.get("_meta", {}).get("related", []))

        # Each clause occurrence contributes one projected edge.
        total_edges += len(p.get("invariants", []))
        total_edges += len(p.get("preconditions", []))
        total_edges += len(p.get("postconditions", []))
        total_edges += len(p.get("failure_modes", []))
        # One mechanism-field node and edge per pattern.
        total_edges += 1

    unique_invariants = set()
    unique_preconditions = set()
    unique_postconditions = set()
    unique_failures = set()
    for p in patterns:
        for i in p.get("invariants", []):
            unique_invariants.add(i.strip().lower())
        for i in p.get("preconditions", []):
            unique_preconditions.add(i.strip().lower())
        for i in p.get("postconditions", []):
            unique_postconditions.add(i.strip().lower())
        for i in p.get("failure_modes", []):
            unique_failures.add(i.strip().lower())

    # Projected nodes: patterns, their mechanism fields, and clause strings
    # deduplicated within each field after stripping and lowercasing. Taxonomy
    # path nodes and the store's similarity-based clause merging are not modeled.
    total_nodes = (
        pattern_count
        + len(unique_invariants)
        + len(unique_preconditions)
        + len(unique_postconditions)
        + len(unique_failures)
        + pattern_count
    )

    # Preserve the existing macro name; the paper labels this quantity as
    # unique precondition/postcondition clauses, not a separate node type.
    principles_count = len(unique_preconditions) + len(unique_postconditions)

    avg_edges = total_edges / pattern_count if pattern_count else 0

    print(f"Field-projection nodes: {total_nodes}")
    print(f"Field-projection edges: {total_edges}")
    print(f"Solution patterns: {pattern_count}")
    print(f"Unique invariants: {len(unique_invariants)}")
    print(f"Unique pre/postcondition clauses: {principles_count}")
    print(f"Unique failure-mode clauses: {len(unique_failures)}")
    # Table 3 Metrics
    with_invariants = 0
    with_pre = 0
    with_post = 0
    with_io = 0
    with_params = 0
    total_params = 0
    with_compose = 0

    for p in patterns:
        if p.get("invariants"):
            with_invariants += 1
        if p.get("preconditions"):
            with_pre += 1
        if p.get("postconditions"):
            with_post += 1

        deps = p.get("dependencies", {})
        if deps.get("accepts") or deps.get("yields"):
            with_io += 1
        if deps.get("composes_with"):
            with_compose += 1

        params = p.get("parameters", [])
        if params:
            with_params += 1
            total_params += len(params)

    def whole_pct(count):
        """Share of the library as a whole percentage, rounded (not truncated)."""
        return round(count * 100 / pattern_count)

    print("\n--- Table 3 ---")
    print(f"Total patterns: {pattern_count}")
    print(
        f"Patterns with invariant clauses: {with_invariants} ({with_invariants / pattern_count:.0%})"
    )
    print(f"Patterns with preconditions: {with_pre} ({with_pre / pattern_count:.0%})")
    print(f"Patterns with postconditions: {with_post} ({with_post / pattern_count:.0%})")
    print(f"Patterns with typed I/O: {with_io} ({with_io / pattern_count:.0%})")
    print(f"Patterns with parameters: {with_params} ({with_params / pattern_count:.0%})")
    print(f"Total parameters: {total_params}")
    print(f"Patterns that compose: {with_compose} ({with_compose / pattern_count:.0%})")

    # Required for later sections of the generated file. Import before opening
    # OUTPUT_TEX so a missing local paper dependency cannot truncate the
    # previously committed stats file.
    try:
        import numpy as np
        import tiktoken
    except ModuleNotFoundError as exc:
        raise RuntimeError(
            "paper stats generation requires numpy and tiktoken; install the "
            "paper/dev environment before regenerating paper/generated_stats.tex"
        ) from exc

    # Generate LaTeX file
    with open(OUTPUT_TEX, "w") as f:
        f.write("% Auto-generated stats from calculate_graph_stats.py\n")
        f.write(f"\\newcommand{{\\semaPatternCount}}{{{pattern_count}}}\n")
        f.write(f"\\newcommand{{\\semaUniqueMechanisms}}{{{unique_mechanism_count}}}\n")
        f.write(f"\\newcommand{{\\semaDuplicateMechanisms}}{{{duplicate_mechanism_count}}}\n")
        f.write(f"\\newcommand{{\\semaTotalNodes}}{{{total_nodes:,}}}\n")
        f.write(f"\\newcommand{{\\semaTotalEdges}}{{{total_edges:,}}}\n")
        f.write(f"\\newcommand{{\\semaAvgEdges}}{{{avg_edges:.1f}}}\n")
        f.write(f"\\newcommand{{\\semaInvariantCount}}{{{len(unique_invariants)}}}\n")
        f.write(f"\\newcommand{{\\semaPrinciplesCount}}{{{principles_count}}}\n")
        f.write(f"\\newcommand{{\\semaFailureModeCount}}{{{len(unique_failures)}}}\n")

        # Table 3 stats (use \% for LaTeX-escaped percent)
        f.write(f"\\newcommand{{\\semaPatternsWithInvariants}}{{{with_invariants}}}\n")
        f.write(f"\\newcommand{{\\semaInvariantPct}}{{{whole_pct(with_invariants)}\\%}}\n")

        f.write(f"\\newcommand{{\\semaPatternsWithPre}}{{{with_pre}}}\n")
        f.write(f"\\newcommand{{\\semaPrePct}}{{{whole_pct(with_pre)}\\%}}\n")

        f.write(f"\\newcommand{{\\semaPatternsWithPost}}{{{with_post}}}\n")
        f.write(f"\\newcommand{{\\semaPostPct}}{{{whole_pct(with_post)}\\%}}\n")

        f.write(f"\\newcommand{{\\semaPatternsWithIO}}{{{with_io}}}\n")
        f.write(f"\\newcommand{{\\semaIOPct}}{{{whole_pct(with_io)}\\%}}\n")

        f.write(f"\\newcommand{{\\semaPatternsWithParams}}{{{with_params}}}\n")
        f.write(f"\\newcommand{{\\semaParamPct}}{{{whole_pct(with_params)}\\%}}\n")

        f.write(f"\\newcommand{{\\semaPatternsWithCompose}}{{{with_compose}}}\n")
        f.write(f"\\newcommand{{\\semaComposePct}}{{{whole_pct(with_compose)}\\%}}\n")

        f.write(f"\\newcommand{{\\semaTotalParams}}{{{total_params}}}\n")

        # Tier and category counts
        tier_counts = Counter()
        categories = set()
        for p in patterns:
            meta = p.get("_meta", {})
            tier = meta.get("tier")
            cat = meta.get("category") or p.get("sema_category")
            if tier is not None:
                tier_counts[tier] += 1
            if cat:
                categories.add(cat)
        # The tiers paragraph in sema.tex names three tiers of rigor and a tier 0
        # that marks ring-0 primitives, with Actor as its example. Stop the build
        # if the released data stops matching that sentence.
        if set(tier_counts) - {0, 1, 2, 3} or sum(tier_counts.values()) != pattern_count:
            raise RuntimeError(
                "Tiers in the vocabulary are no longer exactly 0 to 3 on every card. "
                "Update the tiers paragraph in sema.tex and calculate_graph_stats.py."
            )
        tier_zero = [p for p in patterns if p.get("_meta", {}).get("tier") == 0]
        if any(p.get("_meta", {}).get("ring") != 0 for p in tier_zero) or not any(
            p.get("handle") == "Actor" for p in tier_zero
        ):
            raise RuntimeError(
                "The tiers paragraph in sema.tex says tier 0 marks ring-0 primitives such "
                "as Actor, which no longer holds. Update the paragraph."
            )
        f.write(f"\\newcommand{{\\semaTierZeroCount}}{{{tier_counts.get(0, 0)}}}\n")
        f.write(f"\\newcommand{{\\semaTierOneCount}}{{{tier_counts.get(1, 0)}}}\n")
        f.write(f"\\newcommand{{\\semaTierTwoCount}}{{{tier_counts.get(2, 0)}}}\n")
        f.write(f"\\newcommand{{\\semaTierThreeCount}}{{{tier_counts.get(3, 0)}}}\n")
        f.write(f"\\newcommand{{\\semaCategoryCount}}{{{len(categories)}}}\n")

        # Birthday bound for the collision proposition, |V|^2 / 2^257, written as
        # the next multiple of a power of ten above it, so that the sentence
        # stays true as the library grows.
        bound = pattern_count**2 / 2**257
        exponent = math.floor(math.log10(bound))
        mantissa = math.floor(bound / 10**exponent) + 1
        if mantissa == 10:
            mantissa, exponent = 1, exponent + 1
        bound_tex = f"10^{{{exponent}}}"
        if mantissa > 1:
            bound_tex = f"{mantissa} \\times " + bound_tex
        f.write(f"\\newcommand{{\\semaCollisionBound}}{{{bound_tex}}}\n")

        # Cascade: a card's hash covers the full ids of the cards it depends
        # on, so editing it changes the identity of every card that depends
        # on it, directly or transitively. The traversal is the audit
        # script's, which descends into the nested dependency roles; it does
        # not follow `extends`.
        fan_in = _load_fan_in()
        graph = fan_in.load()
        _, in_edges = fan_in.build_graph(graph)
        reach = {h: len(fan_in.transitive_dependents([h], in_edges)) for h in graph}
        if "System" not in reach:
            raise RuntimeError(
                "The cascade paragraph in sema.tex cites System, which is not in the "
                "default vocabulary. Update it and calculate_graph_stats.py."
            )
        by_layer = {}
        for handle, card in graph.items():
            by_layer.setdefault(card.get("sema_layer"), []).append(reach[handle])
        layer_median = {layer: statistics.median(values) for layer, values in by_layer.items()}
        if layer_median.get("Mind") != 0 or layer_median.get("Society") != 0:
            raise RuntimeError(
                "The cascade paragraph in sema.tex says the median Mind or Society card "
                "has no dependents, which no longer holds. Update the paragraph."
            )
        leaves = sum(1 for n in reach.values() if n == 0)
        hubs = sum(1 for n in reach.values() if n >= 100)
        f.write(f"\\newcommand{{\\semaCascadeLeaves}}{{{leaves}}}\n")
        f.write(f"\\newcommand{{\\semaCascadeLeafPct}}{{{whole_pct(leaves)}\\%}}\n")
        f.write(f"\\newcommand{{\\semaCascadeHubs}}{{{hubs}}}\n")
        f.write(f"\\newcommand{{\\semaCascadeSystem}}{{{reach['System']}}}\n")
        f.write(f"\\newcommand{{\\semaCascadeSystemPct}}{{{whole_pct(reach['System'])}\\%}}\n")
        f.write(
            f"\\newcommand{{\\semaCascadeMedianInfrastructure}}"
            f"{{{layer_median['Infrastructure']:g}}}\n"
        )

        # Earlier identities recorded in the unhashed `_meta.supersedes`. The
        # store keeps one definition per handle; the Limitations paragraph
        # says it holds none of their content, which needs no earlier digest
        # to equal a current one.
        current = {p["sema_id"].split(":SHA-256:")[-1] for p in patterns}
        earlier = [ref for p in patterns for ref in (p.get("_meta", {}).get("supersedes") or [])]
        if any(ref.split(":SHA-256:")[-1] in current for ref in earlier):
            raise RuntimeError(
                "An identity in _meta.supersedes equals a current definition, so the "
                "Historical Version Storage sentence in sema.tex no longer holds."
            )
        with_earlier = sum(1 for p in patterns if p.get("_meta", {}).get("supersedes"))
        f.write(f"\\newcommand{{\\semaSupersedesCards}}{{{with_earlier}}}\n")
        f.write(f"\\newcommand{{\\semaSupersedesIds}}{{{len(earlier):,}}}\n")

        # Compression stats — compute token counts for representative
        # patterns using tiktoken's cl100k_base tokenizer.
        # "Ref" = short reference form Handle#stub that
        # appears in the paper. "Full" = mechanism + invariants +
        # preconditions + postconditions + failure_modes (the semantic
        # payload an agent would need to transmit if content-addressing
        # were unavailable).
        enc = tiktoken.get_encoding("cl100k_base")

        representative = ["StateLock", "SpectralTune", "BayesUpdate", "SteelmanCheck"]
        pattern_by_handle = {p.get("handle"): p for p in patterns}

        comp_rows = []
        for handle in representative:
            p = pattern_by_handle.get(handle)
            if not p:
                raise RuntimeError(
                    f"Compression table references '{handle}' which is not in "
                    f"the default vocabulary. Update the representative list "
                    f"in calculate_graph_stats.py and the table in sema.tex."
                )
            stub = p["sema_id"].split(":SHA-256:")[-1][:4]
            ref_str = f"{handle}#{stub}"
            ref_tokens = len(enc.encode(ref_str))

            parts = [p.get("mechanism", "")]
            parts.extend(p.get("invariants", []))
            parts.extend(p.get("preconditions", []))
            parts.extend(p.get("postconditions", []))
            parts.extend(p.get("failure_modes", []))
            full_str = " ".join(s for s in parts if s)
            full_tokens = len(enc.encode(full_str))
            ratio = full_tokens / ref_tokens if ref_tokens else 0.0

            comp_rows.append((handle, stub, ref_tokens, full_tokens, ratio))

            f.write(f"\\newcommand{{\\semaComp{handle}Stub}}{{{stub}}}\n")
            f.write(f"\\newcommand{{\\semaComp{handle}Ref}}{{{ref_tokens}}}\n")
            f.write(f"\\newcommand{{\\semaComp{handle}Full}}{{{full_tokens}}}\n")
            f.write(f"\\newcommand{{\\semaComp{handle}Ratio}}{{{ratio:.1f}}}\n")

        comp_avg_ref = sum(r[2] for r in comp_rows) / len(comp_rows)
        comp_avg_full = sum(r[3] for r in comp_rows) / len(comp_rows)
        comp_avg_ratio = comp_avg_full / comp_avg_ref if comp_avg_ref else 0.0
        # Two decimals, without trailing zeros, so that the printed mean divides
        # to the printed ratio (four references of 6, 7, 6 and 6 tokens average 6.25).
        comp_avg_ref_text = f"{comp_avg_ref:.2f}".rstrip("0").rstrip(".")
        f.write(f"\\newcommand{{\\semaCompAvgRef}}{{{comp_avg_ref_text}}}\n")
        f.write(f"\\newcommand{{\\semaCompAvgFull}}{{{comp_avg_full:.1f}}}\n")
        f.write(f"\\newcommand{{\\semaCompAvgRatio}}{{{comp_avg_ratio:.1f}}}\n")

        # Per-layer compression: compute the same ref/full token counts
        # across the entire default library, then average by layer. This
        # reveals whether different layers carry different semantic weight
        # per hash: mind/society patterns tend to be denser (invariants,
        # failure modes) while infrastructure patterns are often terser.
        layer_buckets = {"Physics": [], "Infrastructure": [], "Mind": [], "Society": []}
        identifier_tokens = 0
        for p in patterns:
            handle = p.get("handle")
            layer = p.get("_meta", {}).get("layer") or p.get("sema_layer")
            if not handle or layer not in layer_buckets:
                continue
            stub = p["sema_id"].split(":SHA-256:")[-1][:4]
            ref_tokens = len(enc.encode(f"{handle}#{stub}"))
            parts = [p.get("mechanism", "")]
            parts.extend(p.get("invariants", []))
            parts.extend(p.get("preconditions", []))
            parts.extend(p.get("postconditions", []))
            parts.extend(p.get("failure_modes", []))
            full_tokens = len(enc.encode(" ".join(s for s in parts if s)))
            if ref_tokens and full_tokens:
                layer_buckets[layer].append((ref_tokens, full_tokens))
                identifier_tokens += len(enc.encode(p["sema_id"]))

        for layer, rows in layer_buckets.items():
            if not rows:
                continue
            ar = sum(r[0] for r in rows) / len(rows)
            af = sum(r[1] for r in rows) / len(rows)
            rt = af / ar if ar else 0.0
            f.write(f"\\newcommand{{\\semaLayerComp{layer}Count}}{{{len(rows)}}}\n")
            f.write(f"\\newcommand{{\\semaLayerComp{layer}Ref}}{{{ar:.1f}}}\n")
            f.write(f"\\newcommand{{\\semaLayerComp{layer}Full}}{{{af:.1f}}}\n")
            f.write(f"\\newcommand{{\\semaLayerComp{layer}Ratio}}{{{rt:.1f}}}\n")

        # Ratio of mean token counts across all default patterns. This is
        # not the unweighted mean of the per-pattern ratios.
        all_rows = [r for rows in layer_buckets.values() for r in rows]
        if all_rows:
            lib_ref = sum(r[0] for r in all_rows) / len(all_rows)
            lib_full = sum(r[1] for r in all_rows) / len(all_rows)
            lib_ratio = lib_full / lib_ref if lib_ref else 0.0
            lib_id = identifier_tokens / len(all_rows)
            f.write(f"\\newcommand{{\\semaLibCompRef}}{{{lib_ref:.1f}}}\n")
            f.write(f"\\newcommand{{\\semaLibCompFull}}{{{lib_full:.1f}}}\n")
            f.write(f"\\newcommand{{\\semaLibCompRatio}}{{{lib_ratio:.1f}}}\n")
            f.write(f"\\newcommand{{\\semaLibIdTokens}}{{{lib_id:.1f}}}\n")
            f.write(f"\\newcommand{{\\semaLibIdRatio}}{{{lib_full / lib_id:.1f}}}\n")

        # Cached PATTERN embeddings from taxonomy.db. The graph-store input
        # text is Handle + Gloss + Mechanism, not mechanism text alone.
        db_path = os.path.join(os.path.dirname(OUTPUT_TEX), "..", "data", "taxonomy.db")
        if os.path.exists(db_path):
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT id, embedding FROM nodes
                WHERE node_type = 'PATTERN' AND embedding IS NOT NULL
                """
            )
            vecs = []
            for _, blob in cursor.fetchall():
                if blob:
                    vecs.append(np.frombuffer(blob, dtype=np.float32))
            conn.close()

            n_emb = len(vecs)
            f.write(f"\\newcommand{{\\semaNodeEmbeddingCount}}{{{n_emb}}}\n")

            if n_emb > 1:
                # Compute pairwise cosine similarities
                mat = np.stack(vecs)
                norms = np.linalg.norm(mat, axis=1, keepdims=True)
                norms[norms == 0] = 1
                normed = mat / norms
                sim_matrix = normed @ normed.T

                # Extract upper triangle (exclude diagonal)
                upper = sim_matrix[np.triu_indices(n_emb, k=1)]
                total_pairs = len(upper)
                mean_sim = float(np.mean(upper))
                max_sim = float(np.max(upper))

                # Cover the full cosine range, including negative similarities
                # and the upper endpoint (allowing for floating-point roundoff).
                bin_negative = int(np.sum(upper < 0.0))
                bin_a = int(np.sum((upper >= 0.0) & (upper < 0.3)))
                bin_b = int(np.sum((upper >= 0.3) & (upper < 0.5)))
                bin_c = int(np.sum((upper >= 0.5) & (upper < 0.7)))
                bin_d = int(np.sum(upper >= 0.7))
                high_pairs = int(np.sum(upper >= 0.70))
                if bin_negative + bin_a + bin_b + bin_c + bin_d != total_pairs:
                    raise RuntimeError("Embedding similarity bins do not cover every pair")

                def pct(n: int) -> str:
                    share = n * 100 / total_pairs
                    # Preserve a nonzero tail when only a few pairs qualify.
                    precision = 4 if 0 < share < 0.01 else 2
                    return f"{share:.{precision}f}\\%"

                f.write(f"\\newcommand{{\\semaEmbPairs}}{{{total_pairs:,}}}\n")
                f.write(f"\\newcommand{{\\semaEmbMean}}{{{mean_sim:.2f}}}\n")
                f.write(f"\\newcommand{{\\semaEmbMax}}{{{max_sim:.2f}}}\n")
                f.write(f"\\newcommand{{\\semaEmbBinNegative}}{{{bin_negative:,}}}\n")
                f.write(f"\\newcommand{{\\semaEmbBinNegativePct}}{{{pct(bin_negative)}}}\n")
                f.write(f"\\newcommand{{\\semaEmbBinA}}{{{bin_a:,}}}\n")
                f.write(f"\\newcommand{{\\semaEmbBinAPct}}{{{pct(bin_a)}}}\n")
                f.write(f"\\newcommand{{\\semaEmbBinB}}{{{bin_b:,}}}\n")
                f.write(f"\\newcommand{{\\semaEmbBinBPct}}{{{pct(bin_b)}}}\n")
                f.write(f"\\newcommand{{\\semaEmbBinC}}{{{bin_c:,}}}\n")
                f.write(f"\\newcommand{{\\semaEmbBinCPct}}{{{pct(bin_c)}}}\n")
                f.write(f"\\newcommand{{\\semaEmbBinD}}{{{bin_d:,}}}\n")
                f.write(f"\\newcommand{{\\semaEmbBinDPct}}{{{pct(bin_d)}}}\n")
                f.write(f"\\newcommand{{\\semaEmbHighPairs}}{{{high_pairs}}}\n")
                f.write(f"\\newcommand{{\\semaEmbHighPairPct}}{{{pct(high_pairs)}}}\n")

                print(
                    f"Embedding stats: {n_emb} vectors, mean={mean_sim:.2f}, max={max_sim:.2f}, {high_pairs} pairs >= 0.70"
                )
        else:
            print(f"WARNING: {db_path} not found, skipping embedding stats")

    print(f"Stats written to {OUTPUT_TEX}")


if __name__ == "__main__":
    calculate_stats()
