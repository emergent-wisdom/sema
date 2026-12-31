"""Check both runtime catalogs and every compiled call site without a compiler."""

import io
import json
import re
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

from rattle import build, check_proofs


class ProofArchiveTests(unittest.TestCase):
    def test_include_the_unicode_notice_from_the_compiled_tables(self):
        with tempfile.TemporaryDirectory() as tmp:
            upstream, out = Path(tmp) / "upstream", Path(tmp) / "out"
            out.mkdir()
            (upstream / "rattle").mkdir(parents=True)
            for name in ("LICENSE", "NOTICE", "rattle/LICENSE", "rattle/NOTICE"):
                (upstream / name).write_text("upstream notice")
            build.notices(upstream, out)
            notice = (out / "notices/sema/unicode/LICENSE").read_text(encoding="utf-8")
            source = (REPO / "rattle/src/identity/unicode_data.rt").read_text(encoding="utf-8")
            header = "\n".join("// " + s if s else "//" for s in notice.splitlines())
            self.assertIn("UNICODE LICENSE V3", header)
            self.assertIn(header, source)

    def test_require_exact_entries_from_both_receipts(self):
        expected = check_proofs.expected_files()
        self.assertEqual(len(expected), 270 + 3)
        for name in ("bazel-bin/app/sema", "bazel-bin/examples/g00/examples_g00"):
            self.assertEqual(expected[name], expected[name + ".verdict"])

    def test_reject_substitution_omission_duplicates_and_links(self):
        wanted = {"a": build.sha(b"real")}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bundle.tar.gz"

            def verify(*items):
                with tarfile.open(path, "w:gz") as archive:
                    for name, body in items:
                        info = tarfile.TarInfo("proofs/" + name)
                        if body is None:
                            info.type = tarfile.SYMTYPE
                            info.linkname = "a"
                            archive.addfile(info)
                        else:
                            info.size = len(body)
                            archive.addfile(info, io.BytesIO(body))
                check_proofs.check_bundle(path, wanted)

            real = ("a", b"real")
            verify(real)
            for attempt in ([], [("a", b"fake")], [real, real], [("a", None)], [real, ("b", b"")]):
                with self.subTest(attempt=attempt), self.assertRaises(ValueError):
                    verify(*attempt)


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        packages, _, _ = build.proof.reconstruct()
        cls.files, cls.data = build.assemble(packages)
        cls.dispatch = cls.files["app/src/dispatch.rt"].decode()

    def test_exact_native_catalogs(self):
        # The Rust build separately constructs and checks its byte streams.
        rust = (REPO / "rust/build.rs").read_text()
        for filename, pin in (
            ("bootstrap.jsonl", "BOOTSTRAP_CATALOG_PIN"),
            ("agent-skills.jsonl", "SKILL_CATALOG_PIN"),
            ("coverage.jsonl", "COVERAGE_PIN"),
            ("agent-skills-coverage.jsonl", "SKILL_COVERAGE_PIN"),
        ):
            digest = build.sha(self.data[filename])
            self.assertRegex(rust, rf'const {pin}: &str =\s*"{digest}"')
            self.assertIn(f'"{digest}"', self.dispatch)

    def test_dispatch_matches_order_and_types(self):
        # Additions can land in a different proof crate than their sorted peers.
        cases = re.findall(r"^ +(\d+) => (\w+)::(\w+)\((.*)\),$", self.dispatch, re.M)
        names = []
        for rows in [
            list(map(json.loads, self.data["bootstrap.jsonl"].splitlines())),
            list(map(json.loads, self.data["agent-skills.jsonl"].splitlines())),
            build.claim_rules.edition()[2],
        ]:
            for i, row in enumerate(rows):
                index, crate, fn, arguments = cases[len(names)]
                v = row["variant"]
                self.assertEqual((index, crate, fn), (str(i), v["crate"], v["function"]))
                args = arguments.split(", ")
                self.assertEqual(len(args), len(v["inputs"]))
                for j, kind in enumerate(v["inputs"].values()):
                    self.assertEqual(args[j], f"a[{j}]" + (" != 0" if kind == "bool" else ""))
                names.append(fn)
        self.assertEqual(len(cases), len(set(names)))
        self.assertEqual(len(cases), 643 + 184 + 173)

    def test_claim_data_and_routing(self):
        catalog = list(map(json.loads, self.data["claims.jsonl"].splitlines()))
        words = list(map(json.loads, self.data["bootstrap.jsonl"].splitlines()))
        links = list(map(json.loads, self.data["claim-links.jsonl"].splitlines()))
        self.assertEqual(len(catalog), 816)
        self.assertEqual(len(links), 877)
        self.assertEqual(sorted(row["route"] for row in catalog), list(range(816)))
        self.assertIn(build.sha(self.data["claims.jsonl"]), self.dispatch)
        self.assertIn(build.sha(self.data["claim-links.jsonl"]), self.dispatch)
        reviews = self.data["claim-reviews.jsonl"]
        self.assertIn(build.sha(reviews), self.dispatch)
        # Agents find a review by its Claim, so the order of the lines is free.
        self.assertEqual(
            sorted(json.loads(line)["claim"] for line in reviews.splitlines()),
            sorted(item["rule"]["id"] for item in catalog),
        )
        profiles = {link["claim"]: link for link in links if "variant_sha256" in link}
        extra = build.claim_rules.edition()[2]
        for entry in catalog:
            i = entry["route"]
            ref = entry["rule"]["id"]
            if i < len(words):
                self.assertEqual(profiles[ref]["definition"], words[i]["bootstrap"]["sema_id"])
                self.assertEqual(profiles[ref]["variant_sha256"], words[i]["variant_sha256"])
            else:
                self.assertEqual(ref, extra[i - len(words)]["variant"]["ref"])

    def test_every_additional_claim_has_a_negative_proof_test(self):
        _, _, rows, cases, _ = build.claim_rules.edition()
        files, paths, mutants, names = build.claim_rules.crates(rows, cases)
        self.assertEqual(len(paths), 48)
        self.assertEqual(len(names), 173)
        self.assertEqual(sum(m.count(b"\n    !(") for m in mutants.values()), 173)
        for name, mutant in mutants.items():
            self.assertNotEqual(mutant, files[name])

    def test_examples_are_pinned_to_the_verified_corpora(self):
        for file, label in (("bootstrap", "bootstrap"), ("agent-skills", "skills")):
            data = self.data[f"{file}-examples.jsonl"]
            pin = build.proof.RECORD[label]["fixtures_sha256"]
            self.assertEqual(build.sha(data), pin)
            self.assertIn(f'"{pin}"', self.dispatch)

    def test_effect_mutations_have_one_fault_per_gate(self):
        broken, names = build.break_effects(self.files)
        self.assertEqual(names, {"observe", "credit", "release"})
        path = "effects/src/lib.rt"
        changed = broken[path].split(b"#[total]")[1:]
        original = self.files[path].split(b"#[total]")[1:]
        self.assertEqual(len(changed), len(names))
        for before, after in zip(original, changed, strict=True):
            self.assertEqual(before.split(b"\n{")[0], after.split(b"\n{")[0])
            self.assertNotEqual(before, after)

    def test_receipt_requires_matching_verdict_and_all_theorems(self):
        outputs = dict.fromkeys(build.OUTPUTS, "a" * 64)
        receipt = {"compiler_outputs": outputs}
        build.check_receipt(receipt, {})
        for faulty in (
            {**outputs, "app/sema.verdict": "b" * 64},
            {**outputs, "effects/effects.typing": "unavailable"},
            {key: value for key, value in outputs.items() if not key.endswith(".theorem")},
        ):
            with self.assertRaises(SystemExit):
                build.check_receipt({"compiler_outputs": faulty}, {})
        with self.assertRaises(SystemExit):
            build.check_receipt(receipt, {"distribution_inputs": {}})


if __name__ == "__main__":
    unittest.main()
