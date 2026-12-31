# Paper v1 Experiment Artifacts

This directory contains the vocabulary database behind the first version of
the paper "Sema: When the Hash Is the Word."

## Files

- `taxonomy_v1.db` — The 450-pattern vocabulary (SQLite) against which
  the first version's experiments were run: hash stability, semantic
  embedding analysis, token compression, Babel test, and multi-agent
  demonstration.

The present paper measures hash stability, embeddings and token compression
again, on the current library. Only its account of the
[multi-agent sessions](../sema_design_challenge/README.md) still goes back to
these definitions.

## Why a separate DB?

The main vocabulary (`data/taxonomy.db`) was subsequently improved:
- 78 layer violations fixed (Infrastructure→Mind dependencies corrected)
- 3 patterns added (ToolDiscovery, TaskLifecycle, AuditTrail)
- 1 pattern removed (FractalContext, merged into HolographicShard)
- Parameter descriptions and ranges improved
- Category assignments reviewed (Bid remains Society/Economics)

These changes cascade through the Merkle DAG, changing 75% of pattern
hashes. The results of the first version correspond to the v1 hashes
in this DB, not the current vocabulary.

To look at a word as it was then, use this DB:
```bash
SEMA_DB_PATH=experiments/paper_v1/taxonomy_v1.db sema show StateLock
```
`sema search` works the same way. `sema skeleton` adds two columns to a
database of this age, so give it a copy.
