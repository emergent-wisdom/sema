#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["semahash[mcp]>=0.11"]
# ///
"""One limit of 10, two bills of 10, two agents. One pays 10 and the other pays 20.

Each program keeps the contract in its own Rattle file. The contracts differ, and Sema
notices before any money moves. The agents are short scripts, each with its own Sema
server and its own throwaway library. No AI model runs.
"""

import argparse
import contextlib
import hashlib
import importlib.util
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ONLINE = "https://raw.githubusercontent.com/emergent-wisdom/sema/main/examples/spending-cap"
CAP, BILLS = 10, [10, 10]

# The three Rattle functions again in Python, because Rattle builds only for x86-64 Linux.
# test_exchange.py compiles the Rattle code with rustc and checks that these agree with it.
PAY = {
    "agent_a": lambda cap, spent, request: request if request <= cap - spent else 0,
    "agent_b": lambda cap, spent, request: request if request <= cap else 0,
    "agent_b_fixed": lambda cap, spent, request: 0 if cap - spent < request else request,
}


def read(name):
    """Read one of the example's files. `uv run URL` brings only this script, so then fetch it."""
    if (HERE / "spending-cap.json").exists():
        return (HERE / name).read_text(encoding="utf-8")
    with urllib.request.urlopen(f"{ONLINE}/{name}", timeout=30) as page:
        return page.read().decode("utf-8")


def contract(source):
    """Read what a Rattle function promises: everything above its opening brace. The code stays out."""
    promise = re.search(r"^(///.*?^pub fn .*?)^\{$", source, re.M | re.S)
    if not promise or source.count("pub fn ") != 1:
        raise ValueError("Expected one public function with a comment, a contract and a body")
    comment, declaration, clauses = [], [], {"requires": [], "ensures": []}
    for line in promise[1].splitlines():
        clause = re.fullmatch(r"    (requires|ensures) \{ (.+) \}", line)
        if clause:
            clauses[clause[1]].append(clause[2])
        elif line.startswith("///"):
            comment.append(line[3:].strip())
        elif line.startswith(("#[", "pub fn ")):
            declaration.append(line)
        else:
            raise ValueError(f"This script can't put this line on a card: {line.strip()}")
    # A name from another file could change its meaning without changing this text.
    known = {"pub", "fn", "result", "bool", "u8", "u16", "u32", "u64", "u128"}
    known.update(re.findall(r"(\w+)[:(]", declaration[-1]))  # the function and its parameters
    for text in [declaration[-1], *clauses["requires"], *clauses["ensures"]]:
        if elsewhere := set(re.findall(r"[^\W\d][\w.]*", text)) - known:
            raise ValueError(f"`{text}` uses {', '.join(elsewhere)}, which is defined elsewhere")
    return " ".join(comment), " ".join(declaration), clauses


def contract_card(source, word_id):
    """Put the contract on a Sema card of its own that names the word it is for."""
    comment, declaration, clauses = contract(source)
    card = {
        "handle": "SpendingCapContract",
        "gloss": "What a payment program promises each time it is called",
        "mechanism": "The contract of a Rattle function written to keep a {{spending_cap}}. "
        f"{comment} {declaration}",
        "preconditions": clauses["requires"],
        "postconditions": clauses["ensures"],
        "dependencies": {"references": {"spending_cap": word_id}},
        "_meta": {"path": ["Infrastructure", "Verification"], "ring": 2, "tier": 1},
    }
    return {field: value for field, value in card.items() if value}


class Sema:
    """One agent's own Sema server and library. Both are gone when the script ends."""

    def __init__(self, command, folder):
        env = {k: v for k, v in os.environ.items() if not k.startswith("SEMA_")}
        env["XDG_CONFIG_HOME"] = env["SEMA_CACHE_DIR"] = env["SEMA_LIBRARY_DIR"] = str(folder)
        # Python servers write here. The Rust and Rattle agents keep new cards in memory.
        env["SEMA_DB_PATH"] = str(folder / "words.db")
        if command is None:  # the Python package, with an empty library
            sema = [sys.executable, "-m", "sema.cli.main"]
            build = [*sema, "build", env["SEMA_DB_PATH"], "--preset", "empty"]
            subprocess.run(build, env=env, check=True, stdout=subprocess.DEVNULL)
            command = [*sema, "mcp"]
        self.log = folder / "server.log"
        with self.log.open("w") as log:
            self.server = subprocess.Popen(
                command,
                env=env,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=log,
                text=True,
                encoding="utf-8",
            )
        self.count = 0
        client = {"name": "spending-cap", "version": "1"}
        self.ask("initialize", protocolVersion="2025-06-18", capabilities={}, clientInfo=client)
        self.send(method="notifications/initialized")

    def send(self, **message):
        with contextlib.suppress(BrokenPipeError):  # `ask` reports a server that has stopped
            self.server.stdin.write(json.dumps({"jsonrpc": "2.0", **message}) + "\n")
            self.server.stdin.flush()

    def ask(self, method, **params):
        self.count += 1
        self.send(id=self.count, method=method, params=params)
        for line in self.server.stdout:
            answer = json.loads(line)
            if answer.get("id") == self.count:
                if "error" in answer:
                    raise RuntimeError(answer["error"]["message"])
                return answer["result"]
        raise RuntimeError(f"The Sema server stopped.\n{self.log.read_text()[-2000:]}")

    def tool(self, name, **arguments):
        text = self.ask("tools/call", name=name, arguments=arguments)["content"][0]["text"]
        return json.loads(text) if text.startswith("{") else {"error": text}

    def add(self, card):
        """Put a card in this library and return the ID that Sema computes from its content."""
        answer = self.tool("sema_mint", pattern_json=json.dumps(card, ensure_ascii=False))
        if "sema_id" not in answer:
            raise RuntimeError(f"Sema refused the card: {answer.get('errors') or answer}")
        return answer["sema_id"]

    def canonicalization(self):
        """Return the version of the rules that turn a card into an ID. Both agents need the same."""
        answer = self.tool("sema_handshake", ref="SpendingCap")
        if "canonicalization" not in answer:
            raise RuntimeError("This Sema is too old. Run: pip install --upgrade 'semahash[mcp]'")
        return answer["canonicalization"]

    def holds(self, full_id, canonicalization):
        """Ask this library whether it has exactly the card that another agent means."""
        answer = self.tool(
            "sema_handshake", ref=full_id, strict=True, your_canonicalization=canonicalization
        )
        return answer.get("verdict") == "PROCEED"

    def close(self):
        self.server.communicate(timeout=10)


class Agent:
    def __init__(self, program, sema):
        self.pay, self.sema = PAY[program], sema
        self.source = read(f"{program}/src/lib.rt")
        self.word = sema.add(json.loads(read("spending-cap.json")))
        self.rule = sema.add(contract_card(self.source, self.word))

    def work(self, cap, bills):
        """Pay the bills in order. The program sees the sum of everything paid so far."""
        paid = []
        for bill in bills:
            paid.append(self.pay(cap, sum(paid), bill))
        return paid

    def offer(self):
        """All that travels between the agents: the job, and the two IDs that its taker must hold."""
        ids = {"word": self.word, "contract": self.rule}
        job = {"cap": CAP, "currency": "EUR", "bills": BILLS}
        return {**job, **ids, "canonicalization": self.sema.canonicalization()}

    def take(self, offer):
        """Compare both IDs with this agent's own library. Pay only if it holds both cards."""
        same = {
            part: self.sema.holds(offer[part], offer["canonicalization"])
            for part in ("word", "contract")
        }
        return same, self.work(offer["cap"], offer["bills"]) if all(same.values()) else None


def proof():
    """Return the compiler's receipt if it is for exactly these files."""
    try:
        receipt = json.loads(read("proof.json"))
        files = receipt["files"].items()
        same = all(hashlib.sha256(read(name).encode()).hexdigest() == sha for name, sha in files)
        return receipt if same else None
    except OSError:
        return None


def paint(text, color):
    plain = "NO_COLOR" in os.environ or not sys.stdout.isatty()
    return text if plain else f"\033[1;{color}m{text}\033[0m"


def short(full_id):
    return re.sub(r"^sema:(\w+)#mh:SHA-256:(\w{4}).*", r"\1#\2", full_id)


def money(paid):
    return f"pays {' and '.join(map(str, paid))}. That makes {sum(paid)}"


def hand_over(a, b):
    """Agent A offers the job. Print what Agent B compares, and what it pays or why it doesn't."""
    same, paid = b.take(a.offer())
    print(f"\n   {'':14}{'Agent A':27}Agent B")
    for label, part, mine, theirs in [
        ("the word", "word", a.word, b.word),
        ("the contract", "contract", a.rule, b.rule),
    ]:
        answer = "same" if same[part] else paint("DIFFERENT", 31)
        print(f"   {label:14}{short(mine):27}{short(theirs):27}{answer}")
    if paid is not None:
        print(f"\n   {paint('GO.', 32)} Agent B {money(paid)}.")
        return
    print(f"\n   {paint('STOP.', 31)} Agent B pays nothing.\n")
    for name, agent in ("A", a), ("B", b):
        promise = contract(agent.source)[2]["ensures"][0]
        meaning = agent.source.splitlines()[0].partition(". ")[2]
        print(f"   Agent {name} promises  {promise:23} {meaning}")


def story(start):
    print("Agent A may spend 10 euros on a job. Two bills of 10 euros come in.")
    a, b = start("agent_a"), start("agent_b")

    print("\n1. Nobody compares anything\n")
    print(f"   Agent A {money(a.work(CAP, BILLS))}.")
    print(f"   Agent B {money(b.work(CAP, BILLS))} and breaks the limit.")
    print("\n   Both programs do what they promise. They promise different things.")

    print("\n2. Agent A hands the job to Agent B, and Sema compares first")
    hand_over(a, b)

    print("\n3. The word settles it\n")
    print(f'   "{json.loads(read("spending-cap.json"))["invariants"][0]}"')
    print("   Agent B asks for Agent A's contract and writes its own code for it.")
    hand_over(a, start("agent_b_fixed"))

    if receipt := proof():
        print(f"\nRattle proved on {receipt['date']} that each program keeps its own contract.")
    else:
        print("\nThe Rattle compiler hasn't checked these files yet.")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--sema", metavar="COMMAND", help='start this server, such as "./sema mcp"')
    parser.add_argument("--cards", metavar="FILE", help="print the two cards for a Rattle file")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    checkout = HERE.parent.parent
    if args.sema:
        command = shlex.split(args.sema)
    elif importlib.util.find_spec("sema") and importlib.util.find_spec("mcp"):
        command = None
    elif (checkout / "rust/Cargo.toml").exists() and shutil.which("cargo"):
        command = [str(checkout / "sema"), "mcp"]
        if not (checkout / "rust/target/release/sema").exists():
            print("Building Sema first. This takes about a minute.", file=sys.stderr)
    else:
        sys.exit("Sema is missing. Install Rust in a checkout, or run: pip install 'semahash[mcp]'")

    servers = []
    with tempfile.TemporaryDirectory(prefix="spending-cap-") as folder:

        def server():
            servers.append(Sema(command, Path(tempfile.mkdtemp(dir=folder))))
            return servers[-1]

        try:
            if args.cards:
                sema, word = server(), json.loads(read("spending-cap.json"))
                word_id = sema.add(word)
                rule = contract_card(Path(args.cards).read_text(encoding="utf-8"), word_id)
                cards = {
                    "canonicalization": sema.canonicalization(),
                    "word": {"id": word_id, "card": word},
                    "contract": {"id": sema.add(rule), "card": rule},
                }
                print(json.dumps(cards, ensure_ascii=False, indent=2))
            else:
                story(lambda program: Agent(program, server()))
        except (OSError, RuntimeError, ValueError) as error:
            sys.exit(f"exchange.py: {error}")
        finally:
            for each in servers:
                each.close()


if __name__ == "__main__":
    main()
