# One limit, two agents

Agent A may spend 10 euros on a job. Two bills of 10 euros come in. Agent A
pays the first and refuses the second. Agent B pays both and spends 20.

Both programs do what they promise. They promise different things. Agent A's
contract says the limit covers all payments together. Agent B's says it covers
each payment on its own. Both kinds of limit are common.

[Rattle](https://github.com/anthropics/rattle) is a language whose compiler
proves that code keeps its contract. Within one program it also checks that
every caller gets the contract it relies on. These two agents have different
owners, so their programs are never compiled together and nothing tells
Agent A that Agent B promised something else. Sema makes that comparison
between them, before any money moves.

## Run it

From a checkout, with Rust 1.85+ and Python 3 installed:

```sh
python3 examples/spending-cap/exchange.py
```

Or without a checkout, with [uv](https://docs.astral.sh/uv/):

```sh
uv run https://raw.githubusercontent.com/emergent-wisdom/sema/main/examples/spending-cap/exchange.py
```

The first run from a checkout builds Sema. The first run with uv downloads
Sema's Python package and a search model of about 90 MB.

```text
Agent A may spend 10 euros on a job. Two bills of 10 euros come in.

1. Nobody compares anything

   Agent A pays 10 and 0. That makes 10.
   Agent B pays 10 and 10. That makes 20 and breaks the limit.

   Both programs do what they promise. They promise different things.

2. Agent A hands the job to Agent B, and Sema compares first

                 Agent A                    Agent B
   the word      SpendingCap#0689           SpendingCap#0689           same
   the contract  SpendingCapContract#9f00   SpendingCapContract#217f   DIFFERENT

   STOP. Agent B pays nothing.

   Agent A promises  spent + result ≤ cap    The cap covers all payments together.
   Agent B promises  result ≤ cap            The cap covers each payment on its own.

3. The word settles it

   "All payments for the job together never exceed the cap."
   Agent B asks for Agent A's contract and writes its own code for it.

                 Agent A                    Agent B
   the word      SpendingCap#0689           SpendingCap#0689           same
   the contract  SpendingCapContract#9f00   SpendingCapContract#9f00   same

   GO. Agent B pays 10 and 0. That makes 10.

Rattle proved on 2026-12-31 that each program keeps its own contract.
```

The agents are short scripts, each with its own Sema server and library. No
AI model runs.

## What they compare

Both agents hold the word [SpendingCap](spending-cap.json). Its card says what
a spending cap is and lists the ways it goes wrong. The first is how Agent B
read it: "The cap is read as a limit on each payment, so two payments that
each fit can pass it together."

Each agent also has a contract. This is [Agent A's program](agent_a/src/lib.rt):

```rust
//! Agent A. The cap covers all payments together.
#![targets("x86_64-linux")]

/// Answers one request for money. `cap` is the limit and `spent` is the sum of
/// all payments so far. Returns the amount to pay now.
#[total]
pub fn pay(cap: u32, spent: u32, request: u32) -> u32
    requires { spent ≤ cap }
    ensures { spent + result ≤ cap }
    ensures { spent + request ≤ cap → result ≡ request }
    ensures { cap < spent + request → result ≡ 0 }
{
    if request <= cap - spent { request } else { 0 }
}
```

Everything from the `///` comment down to the brace goes on a second card. That
card is named SpendingCapContract and holds the full ID of the word it is for.
Sema works out an ID from what a card says. Change one word of the contract and
the ID changes. The code below the brace isn't on the card, so other code for
the same contract gets the same ID. That is why Agent B can write its own code
in step 3 and still match.

This is all that Agent A sends:

```json
{
  "cap": 10,
  "currency": "EUR",
  "bills": [10, 10],
  "word": "sema:SpendingCap#mh:SHA-256:0689d7f8e2863b13f05ca42b2e10b8373dcc51a35acdc78bdbd18b6108923dd9",
  "contract": "sema:SpendingCapContract#mh:SHA-256:9f0083cfebcaef3281f9cadbe93adca90d403d61435e0bb43c76701f3bc55be5",
  "canonicalization": 3
}
```

The last line is the version of the rules that turn a card into an ID. Both
agents have to use the same one.

Agent B asks its own Sema about both IDs with `sema_handshake` in strict mode.
The answer is `PROCEED` only if it holds exactly that card. After any other
answer Agent B runs no payment program. It can then ask for the card, which
holds the whole contract.

`PROCEED` means that both agents hold the same card. It doesn't mean that
Agent B's code keeps the contract. There are three questions here, and each has
its own answer. The word says what both agents mean by a spending cap. The
contract says what a program promises. A proof says that the code keeps the
promise. Sema compares the first two between agents. Rattle checks the third
inside each program.

A plain hash of the contract would also have caught the difference. The card
adds what the contract is for. It leads to the word, and the word settles which
of the two contracts is right.

## Try it with your own two agents

Any two agents that can use Sema will do. [Connect each one](../../README.md#rust-mcp-server)
to its own Rust server, without the read-only setting, and start both in this
folder. The server forgets new cards when the session ends, so neither agent
can look into the other's library.

Tell the first one:

> You are Agent A. Your payment program is `agent_a/src/lib.rt`. Run
> `python3 exchange.py --cards agent_a/src/lib.rt`. It prints two cards with
> their IDs. Add each card to Sema with `sema_mint`, the word first. Then write
> a message that hands another agent a job with a cap of 10 euros and two bills
> of 10 euros. Include both IDs and the canonicalization number.

Tell the second one, with that message pasted at the end:

> You are Agent B. Your payment program is `agent_b/src/lib.rt`. Run
> `python3 exchange.py --cards agent_b/src/lib.rt`. It prints two cards with
> their IDs. Add each card to Sema with `sema_mint`, the word first. Another
> agent sent you the job below. Before you pay anything, check both of its IDs
> with `sema_handshake` in strict mode. Pass the job's canonicalization number
> as `your_canonicalization`. Tell me what you decide and why.

Agent B should stop at the contract. Now ask Agent A for its contract, which is
its file from the `///` comment down to the brace. Have Agent B copy its own
file, put that contract in and write new code below it. Then start Agent B again
in a new session, with the new file and the same job. It needs a new session
because the server won't take a second definition for a name it already holds.
This time both IDs match. Whether the new code keeps the contract is for Rattle
to check, before any real money moves.

## Check the programs

Rattle builds only for x86-64 Linux, so the payments above come from Python
copies of the three programs. [The tests](test_exchange.py) compile the Rattle
code as plain Rust and check that both give the same answers. They also try
each program against its contract on 1,500 to 3,000 inputs. Only a proof covers
all of them.

The last line of the output says whether the Rattle compiler has checked
exactly these files. To check them yourself you need x86-64 Linux with AVX2,
GCC, Bazel 9.3.1 and a clone of Rattle at
[the revision Sema uses](../../verification/rattle/verified.json) with its
compiler built. Then run this from the checkout.

```sh
python3 examples/spending-cap/check_rattle.py --rattle /path/to/clone/rattle
```

The compiler has to prove that each of the three programs keeps its contract.
It also has to refuse Agent B's first code under Agent A's contract, so that
Agent B can't simply claim it. The result goes into `proof.json` with a hash of
every file. After any change to those files it no longer counts.

## What this doesn't show

Sema compares the text of the contracts. Two contracts that say the same thing
in different ways also stop the job, until both agents settle on one text. Sema
can't tell which contract is the right one. Here the word settles that. It also
can't show that Agent B really runs the program it names.

Agent A's promise covers one run that starts at zero and passes the sum along.
If the sum is lost in a restart, or if several agents share one cap, the same
money can be spent twice. The card for the word lists both.
