# Vocabulary Information

## System Status

- **Semantic-set Root**: `efef6b018277948076055bdab45b3f81dcea7b861a2b7845a5b8d78135811bd4`
- **Semantic-set Scheme**: `sema-semantic-set-v1`
- **Catalog Root**: `4f22a77720c0a8f6d0f5b3f879e2a11a5b038967f36f39291e59b9ae294db2c2`
- **Catalog Scheme**: `sema-catalog-v1`
- **Pattern Count**: 642
- **Unique Definition Count**: 642
- **Verified Against Semantic Root**: `efef6b0182779480…`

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
semantic_root_A = "efef6b018277948076055bdab45b3f81dcea7b861a2b7845a5b8d78135811bd4"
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

### Mind (277)

| Category | Count |
| :--- | :---: |
| Strategy | 109 |
| Reasoning | 104 |
| Inference | 33 |
| Memory | 17 |
| Dynamics | 14 |

### Society (148)

| Category | Count |
| :--- | :---: |
| Protocols | 82 |
| Governance | 24 |
| Dynamics | 19 |
| Coordination | 14 |
| Economics | 9 |

### Infrastructure (198)

| Category | Count |
| :--- | :---: |
| Data Structures | 102 |
| Primitives | 67 |
| Verification | 24 |
| Dynamics | 4 |
| Safety | 1 |
