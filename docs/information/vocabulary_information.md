# Vocabulary Information

## System Status

- **Semantic-set Root**: `d82b22077e275266e654a504132ac591836a22b11da9a187ce1c5bcac6f07db7`
- **Semantic-set Scheme**: `sema-semantic-set-v1`
- **Catalog Root**: `303011ee07f8720738081ac6567ad6fb1fbe6fc790bdffd1accbaefd3f59167a`
- **Catalog Scheme**: `sema-catalog-v1`
- **Pattern Count**: 643
- **Unique Definition Count**: 643
- **Verified Against Semantic Root**: `d82b22077e275266…`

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
semantic_root_A = "d82b22077e275266e654a504132ac591836a22b11da9a187ce1c5bcac6f07db7"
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

### Physics (19)

| Category | Count |
| :--- | :---: |
| Primitives | 13 |
| Dynamics | 6 |

### Mind (278)

| Category | Count |
| :--- | :---: |
| Strategy | 110 |
| Reasoning | 104 |
| Inference | 33 |
| Memory | 17 |
| Dynamics | 14 |

### Society (149)

| Category | Count |
| :--- | :---: |
| Protocols | 83 |
| Governance | 24 |
| Dynamics | 19 |
| Coordination | 14 |
| Economics | 9 |

### Infrastructure (197)

| Category | Count |
| :--- | :---: |
| Data Structures | 102 |
| Primitives | 66 |
| Verification | 24 |
| Dynamics | 4 |
| Safety | 1 |
