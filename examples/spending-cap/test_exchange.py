"""Test the example against one Sema server: python3 test_exchange.py [COMMAND ...]

Without a command, the installed Python package answers.
"""

import contextlib
import functools
import http.server
import importlib.util
import io
import itertools
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

import exchange
from exchange import HERE, PAY, contract, contract_card

COMMAND = sys.argv[1:] or None
sys.argv[1:] = []
SOURCE = {name: exchange.read(f"{name}/src/lib.rt") for name in PAY}
EDGES = [0, 1, 2, 9, 10, 11, 2**31, 2**32 - 2, 2**32 - 1]


def split(source):
    above, _, code = source.partition("\n{\n")
    return above, code


def true(clause, **names):
    """Evaluate one clause. Python has every sign in these contracts except the arrow."""
    condition, arrow, then = clause.replace("≤", "<=").replace("≡", "==").rpartition(" → ")
    return bool(arrow and not eval(condition, {}, names) or eval(then, {}, names))


def keeps(pay, clauses, values):
    """Whether a program keeps its promises for every cap, sum and request that it may be given."""
    for cap, spent, request in values:
        given = {"cap": cap, "spent": spent, "request": request}
        if all(true(clause, **given) for clause in clauses["requires"]):
            result = pay(cap, spent, request)
            if not all(true(clause, **given, result=result) for clause in clauses["ensures"]):
                return False
    return True


class Exchange(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def server(self):
        sema = exchange.Sema(COMMAND, Path(tempfile.mkdtemp(dir=self.folder)))
        self.addCleanup(sema.close)
        return sema

    def agent(self, program):
        return exchange.Agent(program, self.server())

    def test_an_old_sema_is_named_as_the_reason(self):
        """Sema 0.10.0 and earlier don't say which rules they turn a card into an ID with."""
        old = mock.Mock(**{"tool.return_value": {"verdict": "PROVIDE_HASH"}})
        with self.assertRaisesRegex(RuntimeError, "too old.*pip install --upgrade"):
            exchange.Sema.canonicalization(old)

    @unittest.skipUnless(
        importlib.util.find_spec("sema") and importlib.util.find_spec("mcp"), "needs the package"
    )
    def test_a_python_server_that_you_name_writes_no_other_library(self):
        """`--sema "sema mcp"` put the example's cards into the vocabulary in use."""
        elsewhere = self.folder / "elsewhere.db"
        elsewhere.touch()
        command = [sys.executable, "-m", "sema.cli.main", "mcp"]
        with mock.patch.dict(os.environ, SEMA_DB_PATH=str(elsewhere)):
            sema = exchange.Sema(command, Path(tempfile.mkdtemp(dir=self.folder)))
        self.addCleanup(sema.close)
        sema.add(json.loads(exchange.read("spending-cap.json")))
        self.assertIn(str(self.folder), sema.tool("sema_stats").get("database", str(self.folder)))
        self.assertEqual(sema.tool("sema_stats")["total_patterns"], 1)
        self.assertEqual(elsewhere.stat().st_size, 0)

    def test_page_shows_what_the_script_prints(self):
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            exchange.story(self.agent)
        page = (HERE / "README.md").read_text(encoding="utf-8")
        self.assertIn(f"```text\n{printed.getvalue()}```", page)
        self.assertIn(f"```rust\n{SOURCE['agent_a']}```", page)
        sent = json.loads(page.partition("```json\n")[2].partition("```")[0])
        self.assertEqual(sent, self.agent("agent_a").offer())
        first_mistake = json.loads(exchange.read("spending-cap.json"))["failure_modes"][0]
        self.assertIn(first_mistake, " ".join(page.split()))

    def test_no_program_runs_while_the_contracts_differ(self):
        a, b = self.agent("agent_a"), self.agent("agent_b")
        b.pay = mock.Mock()
        same, paid = b.take(a.offer())
        self.assertEqual((same, paid), ({"word": True, "contract": False}, None))
        b.pay.assert_not_called()

    def test_other_code_for_the_same_contract_is_accepted(self):
        a, b = self.agent("agent_a"), self.agent("agent_b_fixed")
        self.assertNotEqual(split(a.source)[1], split(b.source)[1])
        self.assertEqual(b.take(a.offer()), ({"word": True, "contract": True}, [10, 0]))

    def test_another_word_also_stops_the_job(self):
        offer = self.agent("agent_a").offer()
        offer["word"] = offer["word"][:-1] + ("0" if offer["word"][-1] != "0" else "1")
        same, paid = self.agent("agent_b_fixed").take(offer)
        self.assertEqual((same["word"], paid), (False, None))


class Contracts(unittest.TestCase):
    small = list(itertools.product(range(13), repeat=3))
    values = small + list(itertools.product(EDGES, repeat=3))

    def test_each_program_keeps_its_own_contract(self):
        for name, pay in PAY.items():
            self.assertTrue(keeps(pay, contract(SOURCE[name])[2], self.values), name)

    def test_neither_first_program_keeps_the_other_contract(self):
        a, b = (contract(SOURCE[name])[2] for name in ("agent_a", "agent_b"))
        self.assertFalse(keeps(PAY["agent_b"], a, self.small))
        self.assertFalse(keeps(PAY["agent_a"], b, self.small))

    def test_only_what_stands_above_the_brace_is_on_the_card(self):
        card = functools.partial(contract_card, word_id="sema:SpendingCap#mh:SHA-256:" + "0" * 64)
        above, code = split(SOURCE["agent_a"])
        self.assertEqual(card(SOURCE["agent_a"]), card(SOURCE["agent_b_fixed"]))
        self.assertEqual(card(SOURCE["agent_a"]), card(above + "\n{\n    0\n}\n"))
        for old, new in [("spent + result", "result"), ("#[total]\n", ""), ("so far", "today")]:
            self.assertIn(old, above)
            changed = above.replace(old, new, 1) + "\n{\n" + code
            self.assertNotEqual(card(SOURCE["agent_a"]), card(changed), old)

    def test_a_promise_it_cannot_read_is_refused(self):
        source, clause = SOURCE["agent_a"], "    ensures { spent + result ≤ cap }\n"
        for other in [
            "    ensures { specs.within spent result cap }\n",
            "    ensures { result ≤ LIMIT }\n",
            "    ensures io { io.new ≡ [] }\n",
            "    panics_only_if { cap ≡ 0 }\n",
            "    ensures {\n        result ≤ cap\n    }\n",
        ]:
            with self.assertRaises(ValueError, msg=other):
                contract(source.replace(clause, other))
        for other in [source + source, source.replace("cap: u32", "cap: Money")]:
            with self.assertRaises(ValueError):
                contract(other)

    @unittest.skipUnless(shutil.which("rustc"), "needs rustc")
    def test_the_python_copies_agree_with_the_rattle_code(self):
        """Rattle's code here is also Rust once the contracts are taken out."""
        modules = []
        for name, source in SOURCE.items():
            code = re.sub(
                r"^(#!\[|//|#\[total|    (requires|ensures) \{).*\n", "", source, flags=re.M
            )
            modules.append(f"mod {name} {{\n#![allow(unused_variables)]\n{code}}}\n")
        calls = "".join(f'print!("{{}} ", {name}::pay(cap, spent, request));' for name in PAY)
        main = f"""fn main() {{
    let values: [u32; {len(EDGES)}] = {EDGES};
    for cap in values {{ for spent in values {{ for request in values {{
        if spent <= cap {{ {calls} println!(); }}
    }} }} }}
}}
"""
        with tempfile.TemporaryDirectory() as folder:
            file, program = Path(folder, "pay.rs"), Path(folder, "pay")
            file.write_text("".join(modules) + main, encoding="utf-8")
            build = ["rustc", "--edition=2021", "-Coverflow-checks=yes", "-o", program, file]
            subprocess.run(build, check=True)
            printed = subprocess.run([program], check=True, capture_output=True, text=True).stdout
        expected = [
            [str(pay(cap, spent, request)) for pay in PAY.values()]
            for cap, spent, request in itertools.product(EDGES, repeat=3)
            if spent <= cap
        ]
        self.assertEqual([line.split() for line in printed.splitlines()], expected)


class Files(unittest.TestCase):
    def test_a_receipt_counts_only_for_the_files_it_names(self):
        if (HERE / "proof.json").exists():
            self.assertIsNotNone(exchange.proof(), "Run check_rattle.py again after an edit")
        with (
            tempfile.TemporaryDirectory() as folder,
            mock.patch.object(exchange, "HERE", Path(folder)),
        ):
            Path(folder, "spending-cap.json").touch()  # marks a checkout
            Path(folder, "lib.rt").write_bytes(b"code")
            digest = exchange.hashlib.sha256(b"code").hexdigest()
            receipt = {"date": "2026-12-24", "files": {"lib.rt": digest}}
            Path(folder, "proof.json").write_text(json.dumps(receipt))
            self.assertEqual(exchange.proof(), receipt)
            Path(folder, "lib.rt").write_bytes(b"other code")
            self.assertIsNone(exchange.proof())

    def test_a_checkout_never_uses_the_network(self):
        with mock.patch("urllib.request.urlopen", side_effect=AssertionError("network")):
            exchange.proof()
            with self.assertRaises(FileNotFoundError):
                exchange.read("missing.json")

    def test_the_script_alone_fetches_the_other_files(self):
        class Quiet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *args):
                pass

        site = functools.partial(Quiet, directory=str(HERE))
        with http.server.ThreadingHTTPServer(("127.0.0.1", 0), site) as web:
            threading.Thread(target=web.serve_forever, daemon=True).start()
            address = f"http://127.0.0.1:{web.server_port}"
            with mock.patch.multiple(exchange, HERE=HERE / "nowhere", ONLINE=address):
                self.assertEqual(exchange.read("agent_b/src/lib.rt"), SOURCE["agent_b"])
                self.assertEqual(exchange.proof() is None, not (HERE / "proof.json").exists())
            web.shutdown()


if __name__ == "__main__":
    unittest.main()
