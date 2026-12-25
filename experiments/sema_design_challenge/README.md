# Sema Design Challenge

An experiment comparing three conditions for multi-agent coordination on a design task (Pump-and-Dump Detection Engine for DeFi).

## Experiment Design

| Condition | Config | Sema | Description |
|-----------|--------|------|-------------|
| A | `natural_language.yaml` | No | Agents coordinate using natural language only |
| B | `design_challenge.yaml` | Yes | Agents use Sema patterns (`PUREBrainstorming#55d8`, `PURECheck#0b12`, `MechanisticDesignProposal#ad31`) |
| C | `optimistic.yaml` | Yes | Agents use Sema patterns with optimistic coordination protocol |

All three conditions use the same team structure (Alice/Orchestrator, Bob/Designer, Charlie/Safety Engineer), same task, same model (Gemini 3.0 Flash Preview). The instructions, the workflow and the access to Sema vary together.

## Results

Each condition ran five times. The table counts all fifteen sessions in `traces/`.

| Condition | Turns, mean and range | Duration, mean | Charlie's last answer |
|-----------|-----------------------|----------------|-----------------------|
| A (Baseline) | 22.6 (4 to 51) | 317s | Approved 2, rejected 3 |
| B (Sema) | 14.8 (10 to 19) | 230s | Approved 5 |
| C (Sema + Protocol) | 15.4 (8 to 25) | 203s | Approved 5 |

In the second session of C, Charlie passed the design before it was written down as a proposal, and Alice submitted the proposal without asking again. In three sessions of A, Alice submitted a design although Charlie had rejected the last version.

### The last session of each condition

These are the traces in `run_20251229_183534`. Line numbers refer to each `swarm.jsonl`.

- **Without Sema (A):** 4 turns, 142s. Charlie rejected the first version for missing contract-level analysis and for latency, and later the circuit breaker and the dynamic fee. The approval went to the last version, which only alerts (line 79). Alice submitted it as the "Triple-Sieve" algorithm.
- **With Sema vocabulary (B):** 11 turns, 213s, 16 calls to `sema_search` and `sema_lookup`. The agents used `PUREBrainstorming#55d8` to structure exploration and `PURECheck#0b12` as quality gates. Charlie halted a proposal that traced funds between wallets (line 94) and approved the **Synthetic Inertia Mechanism**, which raises the fee for trades that look automated (line 126).
- **With Sema + protocol (C):** 25 turns, 310s, 19 calls to `sema_handshake` and `sema_lookup`. Charlie rejected most of the first concepts and two later proposals (lines 174 and 201), then approved the **SAD (Slippage-Adjusted Depletion) Engine** (line 228).

### What these sessions show

The sessions show agents using the vocabulary to propose a mechanism, find how it fails and revise it. They can't show that Sema made the designs better or the work faster. Charlie is one of the three agents, nobody else graded the designs, and several things differ between the conditions. Five sessions are also too few to say how often a long one like the 51 turns in A occurs.

Section 7 of the [Sema paper](../../paper/sema.pdf) discusses them and gives the turns and duration of every session.

## Reproducing

### Prerequisites

1. **Google API key** (experiments use Gemini):
   ```bash
   export GOOGLE_API_KEY=your_key_here
   ```

2. **Sema** installed with MCP support:
   ```bash
   pip install "semahash[mcp]"
   ```

3. **orchestrator**, a Git submodule at `../orchestrator/`. In a clone made
   without `--recurse-submodules`, fetch it first:
   ```bash
   git submodule update --init ../orchestrator
   ```

### Run

```bash
./reproduce.sh
```

This runs all three conditions in parallel. Results are saved to `traces/run_<timestamp>/`.

The script uses `gemini-3.1-flash-lite-preview`. The pre-recorded traces come from
`gemini-3-flash-preview`. Choose another model with:
```bash
MODEL=gemini-3-flash-preview ./reproduce.sh
```

## Pre-recorded Traces

The `traces/` directory contains 5 archived runs from the original experiments (December 2025). Each run directory has per-condition subdirectories containing:

- `summary.json` — run metadata (turns, duration, status)
- `swarm.jsonl` — full event trace (messages, tool calls, thoughts, submissions)

## Architecture

Agents communicate exclusively via `send_message` tool calls (Actor Model with mailbox-based message passing). All other text is internal monologue, invisible to teammates. The Sema MCP server runs as a subprocess, providing vocabulary tools to Condition B and C agents.
