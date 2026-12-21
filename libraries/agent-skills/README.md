# Agent Skills 0.2.0

This optional Sema library contains 184 workflow cards, separate from the 642
Bootstrap cards. Each card describes a workflow, a completion check and a
failure mode. Its `_meta.source` records the upstream repository, commit,
`SKILL.md` path and checksum. Installing the library adds the descriptions
to Sema. It does not install or run the upstream skills.

Sema's own workflow descriptions and checks in this edition are available
under [MIT](../../LICENSE). Keep the source links with the cards.
The linked instructions, tools and assets retain their upstream terms.

## Browse in Rust

The [Agent Skills companion](../../docs/manuals/agent-skills.md) includes one
review example, a caller decision and a clause review for every skill. The Rust executable
opens this library read-only. The [Rattle variants](../../verification/rattle/skills/variants.jsonl)
are bound to the same full card IDs. Their [checks and limits](../../verification/rattle/README.md)
are independent of the Python installation and the original ZIP.

```sh
./sema --library agent-skills demo
./sema --library agent-skills variant BehaviorTestSlices
./sema --library agent-skills coverage '{"ref":"BehaviorTestSlices","depth":1}'
./sema --library agent-skills search tdd
./sema --library agent-skills lookup BehaviorTestSlices
./sema --library agent-skills mcp
```

## Maintain the manual

For each new edition, keep the full identity in [design.json](design.json)
alongside each diagnostic example and caller decision. Review both whenever
the identity changes. Edit [introduction.md](introduction.md) for the scope
and promotion discussion. Review each rule, scope and example pair against
the same card ID. Update the [clause reviews](../../verification/rattle/skills/coverage.jsonl)
and their separate pins. Refresh the compiler evidence for any rule change.
Then run `python3 scripts/generate_design_manual.py`
from the repository root to regenerate both volumes. The verification workflow
checks them together. The skill definitions, library roots and native loader
remain pinned to this edition until a reviewed update.

## Rebuild offline

Run from the repository root with Python 3.10 or later. The packer reads
[cards.jsonl](cards.jsonl) and the checkout's Python hashing code. It needs
no third-party packages, network access or sibling repository.

```sh
work=$(mktemp -d)
python3 -B libraries/agent-skills/pack.py --output-dir "$work/release"
```

Keep `library.json` and `agent-skills-patterns-0.2.0.zip` together. The
manifest uses relative local paths. The packer checks every card ID, both
vocabulary roots and the complete ZIP checksum before writing either file.
It accepts an identical rebuild and refuses to replace different files.

## Try it in an isolated Python Sema session

With the [Python project dependencies](../../pyproject.toml) installed,
continue in the same shell. The subshell uses a fresh registry and database,
leaving the normal active library unchanged.

```sh
(
  set -e
  unset SEMA_DB_PATH
  export PYTHONPATH="$PWD/src"
  export XDG_CONFIG_HOME="$work/config"
  export SEMA_LIBRARY_DIR="$work/libraries"
  python3 -B -m sema.cli.main install "$work/release/library.json"
  python3 -B -m sema.cli.main use agent-skills
  python3 -B -m sema.cli.main show BehaviorTestSlices
  python3 -B -m sema.cli.main coverage BehaviorTestSlices --depth 1
)
```

## Provenance

The local source was `sema-agent-skills/release/agent-skills-patterns-0.2.0.zip`
from the November 25, 2026 catalog. The original schema 1 manifest implied
canonicalization v2. Each dependency alias already identifies its own target
unambiguously, so v3 reproduces every ID and both roots. This rebuild writes
a schema 2 manifest declaring v3 and reproduces the original ZIP byte for byte.
Sema can reuse an existing installation of the same version, which is why the
example uses a fresh registry.

| Check | SHA-256 |
| --- | --- |
| ZIP | `6d9f2f892ad500562663b957ec743d4884582315fa0bb4cd8f52e22fa3c1492c` |
| Semantic root | `0cba0b4b5b43dd987eff7fc6c8e5664b16a06762c86b868f28a4cc76d7a2fb2e` |
| Catalog root | `725a63774106169a64522dceb2e4e526712d9ec698e90570435eae40672be8f3` |
