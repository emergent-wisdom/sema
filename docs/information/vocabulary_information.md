# Vocabulary Information

## System Status

- **Semantic-set Root**: `104b6891226063b0ff39301e5ac07dd53e73aa1286f182ada75ceba6c9fa02be`
- **Semantic-set Scheme**: `sema-semantic-set-v1`
- **Catalog Root**: `8cf80833e759f443af85231907b9ee63c065296a25b26bbea04d28b29f38cf81`
- **Catalog Scheme**: `sema-catalog-v1`
- **Pattern Count**: 642
- **Unique Definition Count**: 642
- **Verified Against Semantic Root**: `104b6891226063b0…`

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
semantic_root_A = "104b6891226063b0ff39301e5ac07dd53e73aa1286f182ada75ceba6c9fa02be"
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

### Mind (275)

| Category | Count |
| :--- | :---: |
| Strategy | 112 |
| Reasoning | 103 |
| Inference | 28 |
| Memory | 18 |
| Dynamics | 14 |

### Society (162)

| Category | Count |
| :--- | :---: |
| Protocols | 97 |
| Governance | 24 |
| Dynamics | 20 |
| Coordination | 12 |
| Economics | 9 |

### Infrastructure (183)

| Category | Count |
| :--- | :---: |
| Data Structures | 101 |
| Primitives | 54 |
| Verification | 24 |
| Dynamics | 3 |
| Safety | 1 |
