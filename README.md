<!-- mcp-name: io.github.emergent-wisdom/semahash -->
<!-- deploy-trigger: 2026-04-11 -->

<p align="center">
  <img src="https://raw.githubusercontent.com/emergent-wisdom/sema/main/docs/images/sema_banner.png" alt="Sema — When the hash is the word" width="800">
</p>

# Sema: When the Hash Is the Word

**Two agents can check that they have the same definition, even when they keep separate copies.**

[![PyPI](https://img.shields.io/pypi/v/semahash.svg)](https://pypi.org/project/semahash/)
[![MCP Registry](https://img.shields.io/badge/MCP_Registry-listed-blue)](https://registry.modelcontextprotocol.io/servers/io.github.emergent-wisdom/semahash)
[![Paper](https://img.shields.io/badge/Paper-PDF-red)](https://github.com/emergent-wisdom/sema/blob/main/paper/sema.pdf)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.19462702.svg)](https://doi.org/10.5281/zenodo.19462702)
[![Software and vocabulary: MIT](https://img.shields.io/badge/Software%20and%20vocabulary-MIT-green)](LICENSE)
[![Paper: CC BY 4.0](https://img.shields.io/badge/Paper-CC%20BY%204.0-blue)](https://creativecommons.org/licenses/by/4.0/)

Two agents agree on a word and carry on working. Later one of them holds
a copy with a sentence missing. The name is unchanged, so neither notices.
Sema gives each definition a content address, a hash of the definition
itself. An agent can hash its own copy and compare the result with the ID
it agreed on. If they differ, it looks up the original in its own library or
asks the sender for it. A match shows that both hold the same recorded
definition. It cannot show that either followed it or that a report is true.

| Runtime | What to use it for |
| --- | --- |
| [Rust](rust/README.md) | Primary agent, offline CLI, stdio MCP and demos on macOS and Linux. |
| [Rattle](rattle/README.md) | Second agent on x86-64 Linux with AVX2. Runs the compiled rules and exchanges claims with Rust. |
| [Python](src/sema/) | SQLite vocabularies, Python API, publishing, search and the web service. Existing installations keep their command. |

A word is a card that says what it means and how it works. Most cards also
list how it fails. Rust and Rattle share **643 Bootstrap words** and two
optional libraries, **184 Agent Skills** and a research catalog of
**816 Claims**. A word works on its own. No word requires a claim. Select a
question when it matters for a particular decision. Adding a claim and its
link leaves the word's ID unchanged. The definition governs meaning.

Each word also has a rule that a program can run on the values it is given.
The rule cannot tell whether those values are true. Check its
[coverage and open questions](docs/guides/verification-gaps.md) before relying
on its answer.

**Web:** [semahash.org](https://semahash.org) · **Discord:** [Join](https://discord.gg/hRhVqAuDYQ)

**Upgrading to 0.12.0?** Of the 617 Bootstrap words in 0.11.0, 599 have new
IDs. [Keep a copy of the old definitions](docs/guides/bootstrap-review.md#recover-a-decision-made-with-0110)
before you update a workspace that uses them.

## Try two agents locally

From the repository root on macOS or Linux, run this with Rust 1.85+ and Cargo installed.
For a machine without Cargo, [package a build](rust/README.md#package-a-tested-build) for its platform.

```sh
./sema demo
```

A team wants to archive a folder. The deadline has passed and nobody
objected. A separate policy still requires the owner's approval. The agents
agreed on `ObjectionWindow`, but one of them receives an edited copy that
still carries the agreed ID. The label looks right, but the text gives a
different ID. Watch the agent find the original in its own library and name
the lost sentence. Without that sentence, a passed deadline looks like
permission. Both agents hold the agreed definition in the end. The approval
is still missing, so the folder stays where it is.

Two local programs follow a script. No AI model, API key or Python is
involved. From a checkout, the first run downloads the Rust libraries Sema
needs and [builds it](rust/README.md). That can take several minutes, and
nothing is printed until it is done. After that the demo runs offline. If your
own library lacks an original, ask the sender for the exact definition card and
[check it against the agreed ID](rust/README.md#recover-a-missing-definition).

### Stop a payment that breaks the limit

```sh
python3 examples/spending-cap/exchange.py
```

Agent A may spend 10 euros on a job and hands it to Agent B. Two bills of 10
euros come in. Each agent's program is written in [Rattle](https://github.com/anthropics/rattle),
a language whose compiler proves that a program keeps its stated contract.
A's limit covers all payments together and B's covers each payment on its
own. B would pay 20. The agents compare contracts through Sema first, and B
pays nothing until it works under A's. The payments in this script come from
Python copies of the programs. The Rattle compiler checked each original
against its own contract.
The [example](examples/spending-cap/README.md) needs Python 3 as well as Rust.
It also shows how to try this with your own two agents.

### Count the evidence

```sh
./sema demo fourth-clamp
```

The ship says all four clamps are open. Nell asks for the signed readings.
She gets A, B, C and C. Watch her catch the duplicate, reject an altered
reading and wait for D. The sensors are simulated. Two independent MCP
processes exchange real signed observations. Both run Rust by default.
The exchange follows a script and runs locally without an AI model.
On x86-64 Linux with AVX2, Nell can run the [Rattle agent](rattle/README.md#the-fourth-clamp)
instead. That page says how to build it. The signature checks then need
Python 3 and PyNaCl. In a package with both agents, run

```sh
./sema demo fourth-clamp --rattle ./sema-rattle
```

Read [The Fourth Clamp](docs/guides/the-fourth-clamp.md) or
[send a claim between your own agents](docs/guides/signed-evidence.md).

### Compare the whole library

```sh
./sema demo library
```

This includes the Fourth Clamp. The two processes then compare all 643
Bootstrap cards and their [Rattle rules](verification/rattle/README.md)
over MCP. Each tries 643 passing and 643 failing examples. In a simulated
handoff a wrong workspace blocks the write. Four reports for A, B, C and C
block it too, because D is missing. Then the agents agree on the
definition of Quorum but disagree on its rule. They refuse to count
the votes until the rules match. See [what a passing check establishes](verification/rattle/README.md#how-to-read-a-passing-check).

The compiled demos run offline without Python, an API key or a Rattle installation.
`./sema` selects the local Rust launcher. The installed `sema` command and the
Python installation instructions below still work independently.

### Find a word from a situation

An agent sent a proposal and nobody replied. Was the agent counting votes,
or did a standing rule allow action after a period for objections?

```sh
./sema search '{"query":"Nobody answered when I asked for approval","limit":3}'
./sema lookup Silencevote
./sema lookup ObjectionWindow
```

The answers are JSON on one line. Add `| python3 -m json.tool` to read them.

`Silencevote` keeps missing replies out of the yes count. Follow the
`see_also` question to `ObjectionWindow` when a prior rule may apply.
Check the rule and any timely objections before acting. A search result
never supplies that authority. Read [how to choose a word](rust/README.md#find-a-word)
and [how to improve one](docs/manuals/vocabulary-design.md#governing-principles).

### What did the agents actually verify?

Inspect the rule and its limits.

```sh
./sema coverage EffectBarrier
./sema coverage '{"ref":"Reason","depth":1}'
```

Each Bootstrap card has a [clause review](verification/rattle/README.md#clause-coverage).
Agents can call `sema_coverage` over MCP to see which conditions a passing
rule covers, what evidence is missing and which dependencies need their own
checks. A plain `EffectBarrier` check trusts the supplied count. An agent
with its own [evidence policy](docs/guides/signed-evidence.md#set-up-the-run)
can do more. Its `sema_verify_claim` tool checks each signature against that
policy and recomputes the count before running the rule.

### Ask separate questions about one word

[Claims](libraries/claims/README.md) is a separate, read-only library of
816 checkable questions. Its 877 links connect to all 643 Bootstrap words.
Each link describes a possible use. No link makes a check mandatory.
For example, stopping can cost more even when capacity is unchanged.
The time to roll back can still be unknown.

```sh
./sema --library claims demo
./sema claims Brakefade
./sema --library claims lookup RollbackSlower
```

Try [four optional questions](docs/manuals/claims.md#four-questions-to-try)
about test results, grants and budgets. The [Claims manual](docs/manuals/claims.md)
explains how to replay a specific result, see the remaining obligations and add another claim
without changing a word's ID. The [mapping](libraries/claims/bootstrap.jsonl)
works in both directions. The agreed definition still governs meaning.
Read the [Bootstrap revision guide](docs/guides/bootstrap-review.md)
before exchanging identifiers with an earlier edition.

### Explore 184 optional Agent Skills

The library describes 184 workflows from published skills as cards with
rules. It does not install the skills. How would you check whether a test
really detects a missing feature? Run `./sema --library agent-skills demo`
to check all 184 rules, then inspect
`./sema --library agent-skills variant BehaviorTestSlices`. The
[Agent Skills manual](docs/manuals/agent-skills.md) includes a worked check
for each workflow across 16 domains. The [library](libraries/agent-skills/README.md)
has separate identities and can also be installed in Python. See [where judgment is essential](docs/manuals/agent-skills.md#where-judgment-is-essential)
before treating a passing check as a successful outcome.

## Install

Take the Rust server for the bundled words, their rules and the Claims. Take
the Python server for databases of your own, published libraries and the local
view. The JSON entry, the Claude Code plugin and pip all start the same Python
server, so one of them is enough.

### Rust MCP server

From the checkout, run `cargo build --manifest-path rust/Cargo.toml --release --locked`.
Use the absolute path of `rust/target/release/sema` or the unpacked `sema`
executable in your MCP client. For a read-only session use

```json
{
  "mcpServers": {
    "sema": {
      "command": "/absolute/path/to/sema",
      "args": ["mcp"],
      "env": {"SEMA_DISABLE_MINT": "true"}
    }
  }
}
```

Without `SEMA_DISABLE_MINT` the agent can add words of its own. They are gone
when the session ends unless you name an existing private folder with
`["--workspace", "/absolute/path/to/folder", "mcp"]`.

To let the agent list and replay [Claims](libraries/claims/README.md) too, use
`["mcp", "--with-claims"]`. Without that option the server hides
`sema_claims` and `sema_replay_claim` and refuses calls to them. The
command line needs no option. Start with `./sema --library claims help`.
The [Rattle executable](rattle/README.md) takes the same arguments.
Inspect the tools advertised by the selected library.

### Python MCP server for SQLite

Add to any MCP client (Claude Code, Cursor, VS Code, Windsurf, Claude Desktop):

```json
{
  "mcpServers": {
    "sema": {
      "command": "uvx",
      "args": ["--from", "semahash[mcp]", "sema", "mcp"]
    }
  }
}
```

Or via Claude Code CLI:

```bash
claude mcp add sema -- uvx --from "semahash[mcp]" sema mcp
```

This uses [uv](https://docs.astral.sh/uv/) to download, install, and run sema
in an isolated environment on first invocation, then caches it for subsequent
calls.

### Claude Code plugin (MCP server + skill)

Sema also ships as a Claude Code plugin — MCP server plus a skill that teaches the agent the search/resolve/mint/handshake workflow:

```bash
# One-time: add the Emergent Wisdom marketplace
claude plugin marketplace add emergent-wisdom/marketplace

# Install the plugin
claude plugin install sema
```

This gives you the MCP server and the [sema-usage skill](skills/sema-usage/SKILL.md).
The plugin starts the Python server above in the plugin's own version. It uses
the database selected with `sema use` or `SEMA_DB_PATH`. To work with the
native agent as well, build it and add it under its own name.

```bash
claude mcp add sema-native -- /absolute/path/to/sema mcp
```

For local development:

```bash
claude --plugin-dir /path/to/sema
```

### Permanent Python install (pip)

```bash
pip install "semahash[mcp]"
```

For CLI-only use (no MCP server):

```bash
pip install semahash
```

## Python quick start

### Use with AI Agents (MCP)

Connect the server as shown under [Install](#install). To work on this repository, install it from a clone:

```bash
git clone https://github.com/emergent-wisdom/sema.git
pip install -e "./sema[mcp]"
```

Your agent can use `sema_search`, `sema_lookup` and `sema_handshake`.
If an agreed ID is missing or different, [recover the exact definition](rust/README.md#recover-a-missing-definition)
before relying on it. Send case facts and local exceptions separately.
The Python server supports definition agreement and clause reviews. Use
Rust or Rattle to replay typed Claims.

**Verify it works** — ask your agent: *"Search sema for coordination patterns and handshake on StateLock#fbdc"*

The handshake answers `PROCEED`. For the name alone it answers `PROVIDE_HASH`
and gives the ID that this library holds, for the other agent to compare.

Sema exposes a standard MCP stdio server — any MCP-compatible client works, including [OpenClaw](https://openclaw.ai/) (`openclaw mcp set sema '{"command":"uvx","args":["--from","semahash[mcp]","sema","mcp"]}'`).

### Use via CLI

```bash
# Search the vocabulary
sema search "coordination"

# Print a pattern's full definition
sema show StateLock

# List a pattern together with the patterns it uses
sema resolve StateLock

# Browse the graph structure
sema skeleton

# Check the short references in a text against the active vocabulary
sema check < message.txt

# Watch the active vocabulary in the local view (needs pip install "semahash[api]")
sema serve --open
```

### Bring Your Own Vocabulary

Build a private registry from scratch — no PR or maintainer in the loop:

```bash
sema init ./mylib.db
sema use ./mylib.db
sema apply --add path/to/MyPattern.json
sema search "..."
```

`sema apply` checks the card, adds it and writes its ID into the file.
Subsequent `sema` commands (including `sema mcp`) read from your private
registry until `sema use --default` returns to the bundled one.
(`SEMA_DB_PATH`, if set, overrides `sema use`.) See
[CONTRIBUTING.md](CONTRIBUTING.md) for a minimal card and the canonical
contribution path and [docs/specification/versioning.md](docs/specification/versioning.md) for the
refinement and supersession policy.

Package a project database as a verified, standalone library release:

```bash
sema package ./mylib.db \
  --name mylib \
  --version 1.0.0 \
  --output-dir dist/mylib-1.0.0 \
  --github-repo acme/sema-mylib
```

Publish the generated `library.json` and versioned ZIP as assets on the
corresponding published GitHub Release. Consumers install the Release asset URL
for `library.json`—not the repository URL or a branch:

```bash
sema install https://github.com/acme/sema-mylib/releases/latest/download/library.json
sema use mylib
sema list
sema root
```

It installs one verified snapshot at a time rather than merging vocabularies;
the bundled vocabulary remains the offline default. Use `sema update mylib` to
follow the installed library's recorded release pointer. See
[Publishing and Installing Vocabulary Libraries](docs/guides/libraries.md) for
the complete DeFi authoring, dependency-closure, packaging, GitHub Release, and
update workflow.

Libraries published on [semahash.org](https://semahash.org) can be found and
installed by name, without an account:

```bash
sema registry search defi
sema install mylib
```

To list a release there so other people and agents can find it, log in once
and publish from the command line:

```bash
sema login        # approve the short code in your browser, once
sema registry import https://github.com/acme/sema-mylib/releases/latest/download/library.json
```

An agent can log in with a key that you create on your semahash.org profile
page instead: it pipes the key to `sema login --key -` or calls the
`sema_library_login` MCP tool.

The login follows the OAuth 2.0 device authorization flow, so it also works
from an agent or a machine without a browser. To use another deployment, run
`sema login --registry https://registry.example`. A successful login remembers
that registry for subsequent commands. `--registry` and `SEMA_REGISTRY_URL`
override the remembered choice; `https://semahash.org` is the first-use default.

### Use in Python

```python
from sema.core.registry import RegistryManager

registry = RegistryManager()
pattern = registry.get_pattern("StateLock")

# The short reference is a hint for readers
print(pattern["sema_ref"])  # StateLock#fbdc

# Compare the full ID with the one you agreed on before relying on it
print(pattern["sema_id"])   # sema:StateLock#mh:SHA-256:<64 hex characters>
```

### Try the Protocol (No API Keys Needed)

```bash
python experiments/demos/local_handshake.py
```

See the handshake in action: matching hashes PROCEED, mismatched hashes HALT,
and unknown patterns HALT. Cooperative mode accepts short prefixes for drift
detection; strict mode requires the full hash. Takes 2 seconds.

## How It Works

```
word = hash(canonical(definition))
```

Take any concept (a coordination protocol, a reasoning pattern, a trust mechanism), express it in canonical form, hash it. That hash IS the word. Change one letter in the definition, get a different word. Extra spaces and line breaks don't count.

```
Cooperative: sema_handshake("StateLock#fbdc")
             -> PROCEED with assurance="prefix", or HALT

Strict:      sema_handshake("StateLock", "<full 64-char hash>", strict=true,
                            your_canonicalization=3)
             -> PROCEED with assurance="full_hash", or HALT
```

`your_canonicalization` is the number that came with the other agent's hash. It
names the rules that turned the definition into bytes.

This is the **Anti-Postel principle**, the opposite of Postel's advice to be
liberal in what you accept: strict mode proceeds only on full-hash
identity; cooperative mode uses compact prefixes as a non-adversarial drift
signal. Mismatches fail closed in both modes.

## The Vocabulary

The bundled vocabulary spans 4 layers:

- **Physics** — Immutable substrate (entropy, equilibrium, causation)
- **Mind** — Hybrid cognition (reasoning, inference, strategy)
- **Society** — Multi-agent coordination (economics, governance, protocols)
- **Infrastructure** — Operational constraints (data structures, verification)

Each pattern is a content-addressed behavioral definition. Concrete cards may
add machine-verifiable contracts, invariants, failure modes, parameters, and
typed dependencies where those fields are identity-defining.

## MCP Tools

Rust and Rattle expose the same Bootstrap tools for checking rules. An
operator can turn on tools that replay Claims (`--with-claims`) or verify
signed packets (`SEMA_EVIDENCE_POLICY`).
See the [native guide](rust/README.md) for executable checks. The table
below covers the Python server (`sema mcp`) with database tools enabled.

| Tool | Description |
|------|-------------|
| `sema_search` | Search patterns by name, description, or meaning |
| `sema_lookup` | Get a pattern by full ID. `StateLock#fbdc` checks only the prefix. |
| `sema_resolve` | Get a pattern with dependencies expanded |
| `sema_handshake` | Fail-closed semantic verification between agents |
| `sema_mint` | Create a new pattern (validate, hash, add to vocabulary) |
| `sema_propose_context` | Compute a context digest for a multi-agent definition set (drift detection) |
| `sema_verify_context` | Verify a context proposal from another agent |
| `sema_tree` | Browse vocabulary by layer and category |
| `sema_validate` | Validate a pattern JSON for correctness |
| `sema_coverage` | See which clauses of a definition its rule checks |
| `sema_root` | Get the IDs of the whole vocabulary, to compare with another agent |
| `sema_use` | Show or switch the active vocabulary |
| `sema_pull` | Bring a writable vocabulary up to date with the installed release |
| `sema_stats` | Vocabulary statistics |
| `sema_graph_skeleton` | Ultra-minimal graph overview (~150 tokens) |
| `sema_reset_session` | Clear session cache so searches return full results again |
| `sema_library_search` | Find libraries published on semahash.org |
| `sema_library_install` | Verify and install a library by name or `library.json` URL |
| `sema_library_login` | Store a semahash.org key that the user gives the agent |
| `sema_library_publish` | Publish a GitHub release on semahash.org, after the user agrees |

## Local View

```bash
pip install "semahash[api]"
sema serve --open
# Opens http://localhost:3000
```

The local view shows the vocabulary selected with `sema use`, the same one a
connected agent writes to. It follows later switches, and its 3D graph grows
while the agent mints: new patterns light up and appear in a live list. The
pattern browser has card, list, and JSON views. Development stays on your
computer; [semahash.org](https://semahash.org) hosts finished libraries, and a
writable vocabulary's page lists the optional steps to publish one there.

## Experiments

The `experiments/` directory contains reproducible evaluations of Sema's
claims and implementation boundaries.

### Delta reconstruction

The public `v0.3.0` to `v0.4.0` reconstruction experiment checks whether the
current graph and hash-cascade algorithm can rebuild a target vocabulary from
an earlier release. It compares both aggregate roots, semantic pattern content,
the logical dependency graph, unhashed metadata, and the complete normalized
read model rather than treating root equality as complete release equality.
It also demonstrates the safe reconstruction path: integrate the delta into a
complete staged card snapshot, compile a fresh database, verify the result, and
only then activate it.

```bash
python experiments/delta_reconstruction/reproduce.py
```

The experiment and its expected results are documented in
[`experiments/delta_reconstruction/README.md`](experiments/delta_reconstruction/README.md).
Small synthetic versions of its addition, removal, rename, cascade, metadata,
and failure cases run in the regular test suite.

### Multi-agent design challenge

Three agents design a detector for pump-and-dump trading. One leads, one
designs and one reviews the safety. Each condition ran five times:

| Condition | Sema | Turns, mean and range | The reviewer's last answer |
|-----------|------|-----------------------|----------------------------|
| A: Natural language only | No | 22.6 (4 to 51) | Approved 2, rejected 3 |
| B: Sema vocabulary | Yes | 14.8 (10 to 19) | Approved 5 |
| C: Sema + protocol | Yes | 15.4 (8 to 25) | Approved 5 |

The reviewer is one of the three agents, and nobody else graded the designs.
The conditions also differ in their instructions. So these sessions cannot
show whether the vocabulary caused the difference.

To reproduce:

```bash
git submodule update --init experiments/orchestrator
cd experiments/sema_design_challenge
export GOOGLE_API_KEY=your_key
./reproduce.sh
```

See [`experiments/sema_design_challenge/README.md`](experiments/sema_design_challenge/README.md) for details.

## What the checks establish

- **Identity.** Strict verification rejects a different definition under
  the agreed full ID. The four-character suffix is a lookup hint. Two
  distinct definitions may still express the same idea.
- **Search.** The expected word appeared in the first five results for
  47 of 60 synthetic English queries written from card text. It was 26
  before the cards had example situations. The present ranking without
  those examples finds 24. In a separate decision trial, only 8 of 60
  searches returned a preselected word in the first three results.
  [Replay the queries](experiments/word_search/) and inspect the misses.
- **Decisions.** In [exploratory agent trials](experiments/agent_use/),
  37 of 40 paired answers tied. Two improved with Sema and one got worse.
  A file with an issue number also caught all four unavailable versions
  in the handoff test. Those trials used words and references.
- **Claims.** In [24 synthetic policy cases](experiments/agent_use/README.md#what-changes-when-the-receiver-sees-a-calculated-answer),
  two readers using the same model and checklist matched the model-written
  key throughout. Only one saw the calculation. Of twelve passing checks,
  two involved a policy breach and one left the decision open. For example,
  a grant matched the action even though its single use had been spent.
- **Message length.** In the [paper](paper/sema.pdf), five contract fields
  together average 160.4 tokens, a full ID 48.8 and a short reference 6.1.
  The recipient still needs the definition. These counts omit the cost
  of sending missing text, reading it and checking evidence.

### Formal-verification pilot

Sema's handshake decision kernel and canonicalization type tags have a small
Lean 4 proof suite. The handshake supports cooperative prefix matching for
ordinary drift detection and strict full-hash verification for exact
identity. The proofs state each guarantee separately. The encoding proof
establishes pre-hash domain separation, while Python conformance tests connect
the models to production. See
[`verification/README.md`](verification/README.md) for the proven theorems,
trusted-computing-base assumptions, and explicit limits of the claim.

## Using with understanding-graph

Sema gives your agents shared *semantic* memory — a vocabulary of cognitive patterns with content-addressed identity. [Understanding Graph](https://github.com/emergent-wisdom/understanding-graph) gives them shared *episodic* memory — the actual thinking trail behind a decision. They compose:

```bash
claude mcp add sema -- uvx --from "semahash[mcp]" sema mcp
claude mcp add ug   -- npx -y understanding-graph mcp
```

With both installed, an agent can:

1. Anchor an understanding-graph decision node in the full ID of a sema pattern, so a later reader can tell which definition it meant.
2. Use `graph_semantic_search` to find past graph nodes that reference a given sema pattern.
3. Call `sema_handshake` *before* writing a decision that depends on a shared concept; if it returns `HALT`, the agent writes a `tension` node instead and stops, preventing silent divergence.

Full walkthrough: [docs/guides/understanding-graph.md](docs/guides/understanding-graph.md)

## Repository Structure

```
sema/
├── sema                   Launcher for the primary Rust runtime
├── rust/                  Native CLI, MCP server and interoperability tests
├── rattle/                Compiled peer, Claims contracts, effect checks and build receipt
├── src/sema/              Python compatibility library, CLI, MCP server and API
├── libraries/claims/      Claims catalog, mapping, evaluator and Lean correspondence
├── libraries/agent-skills/  Optional library of 184 procedures
├── verification/rattle/   Card contracts, clause coverage, tests and verification evidence
├── data/                  Vocabulary pattern cards + taxonomy databases
├── docs/                  Documentation (philosophy, schema spec, CLI reference)
├── paper/                 Academic paper (sema.tex)
├── web/                   Web frontend (React + Three.js graph visualization)
├── experiments/
│   ├── orchestrator/      Multi-agent engine for the design challenge (Git submodule)
│   ├── delta_reconstruction/  Historical release reconstruction validation
│   ├── sema_design_challenge/  Main experiment (3 conditions, 5 runs, full traces)
│   └── demos/             Demos (local handshake, two agents) and the Babel Test script
└── pyproject.toml         Package config (extras: [mcp], [api], [full])
```

## Contributing

Want to add patterns, improve existing ones, or host the frontend locally? See [CONTRIBUTING.md](CONTRIBUTING.md).

## Citing

```bibtex
@misc{westerberg2026sema,
  title        = {Sema: When the Hash Is the Word},
  author       = {Westerberg, Henrik},
  year         = {2026},
  month        = apr,
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.19462702},
  url          = {https://doi.org/10.5281/zenodo.19462702}
}
```

See [`CITATION.cff`](CITATION.cff) for the machine-readable version (GitHub
renders a "Cite this repository" button from it).

## Safety

Sema exchanges pattern definitions as data. The Rust and Rattle runtimes evaluate a
fixed set of compiled predicates over supplied observations. They never run code
from a card or peer. Passing a predicate says nothing about whether the
observations are truthful or the described behavior actually occurred.

**Intended use: reasoning and reference.** Patterns are thinking tools — named concepts agents can search, resolve, and handshake on to reason about coordination, risk, and procedure. See [`docs/manuals/vocabulary-design.md`](docs/manuals/vocabulary-design.md) for the intent behind each pattern and the design choices.

**Running patterns as executable recipes is untested.** Many patterns describe procedures an agent could step through; patterns in a `Dynamics` category do not, because they describe how a system behaves and are applied to interpret a case rather than executed. Executing a procedure is still a research phase — the mechanism text has not been validated end-to-end, and we make no claims about safety when a pattern is executed rather than referenced. If you go this route, run the agent's execution step in a sandboxed environment. Patterns with known risks carry a `caution` field in their metadata; absence of that flag means the pattern has not been classified as risky, not that it has been certified safe.

The long-term goal is cryptographically enforced safety constraints on agent-to-agent communication — an active research direction.

## License

**The software and all 643 Bootstrap words are [MIT licensed](LICENSE).**
You can embed, modify and distribute them, including in commercial products.
Keep the copyright and permission notice with copies or substantial portions.

The MIT grant covers Sema’s language, runtimes, vocabulary and exports,
Rattle rules, verification data, examples and Sema-authored documentation
in this edition. It also covers Sema’s own descriptions in the optional
Agent Skills library. Upstream projects retain their own licenses.
See [third-party notices](THIRD_PARTY_NOTICES.md) and
[earlier contributions](CONTRIBUTING.md#earlier-contributions).

The paper, including its text and figures, remains under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The
[vocabulary in 0.11.0](https://github.com/emergent-wisdom/sema/blob/v0.11.0/LICENSE-CONTENT)
also remains available under its original terms.

For academic citation, see [`CITATION.cff`](CITATION.cff). GitHub renders this
as a "Cite this repository" button on the project page that generates APA and
BibTeX automatically.
