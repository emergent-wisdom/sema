# Vocabulary Information

## System Status

- **Semantic-set Root**: `964fdc1a79e0631a85e03b4caa9cc62eb3bf65266c9cc468393aab4925f5751a`
- **Semantic-set Scheme**: `sema-semantic-set-v1`
- **Catalog Root**: `7d10c9f18cab1b2f9eec9cf1132683ab1e0790567e035eece773f22dce8821d1`
- **Catalog Scheme**: `sema-catalog-v1`
- **Pattern Count**: 620
- **Unique Definition Count**: 620
- **Verified Against Semantic Root**: `964fdc1a79e0631a…`

## Usage

### Handshake Protocol

Agents use the semantic-set root to compare sets of definition digests and
the catalog root when exact handle-to-definition bindings must also agree.
Both v2 and v3 include target handles in structured references, so renaming
a target can change dependent definitions. See the [canonicalization
rules](../specification/schema.md) for how v3 also preserves placeholder bindings.

```python
import json

# Agent A shares semantic-set root + scheme
semantic_root_A = "964fdc1a79e0631a85e03b4caa9cc62eb3bf65266c9cc468393aab4925f5751a"
scheme_A = "sema-semantic-set-v1"

# Agent B independently reads its local versioned roots
local = json.loads(sema_root())
semantic_root_B = local["semantic_root"]
scheme_B = local["semantic_root_scheme"]

if scheme_A == scheme_B and semantic_root_A == semantic_root_B:
    print("✅ PROCEED - Definition sets match")
else:
    print("🚫 HALT - Vocabulary mismatch")
```

## Vocabulary Statistics

Breakdown of patterns by Civilization Layer and Functional Category.

### Physics (22)

| Category | Count |
| :--- | :---: |
| Primitives | 15 |
| Dynamics | 6 |
| Time | 1 |

### Mind (267)

| Category | Count |
| :--- | :---: |
| Strategy | 106 |
| Reasoning | 102 |
| Inference | 27 |
| Memory | 18 |
| Dynamics | 14 |

### Society (158)

| Category | Count |
| :--- | :---: |
| Protocols | 93 |
| Governance | 24 |
| Dynamics | 20 |
| Coordination | 12 |
| Economics | 9 |

### Infrastructure (173)

| Category | Count |
| :--- | :---: |
| Data Structures | 101 |
| Primitives | 54 |
| Verification | 14 |
| Dynamics | 3 |
| Safety | 1 |
