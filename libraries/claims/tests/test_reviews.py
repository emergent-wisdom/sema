"""A legible review must stay bound to the exact rule and use of the word."""

import unittest
from copy import deepcopy

from libraries.claims import verify


class ReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = verify.HERE
        cls.claims = {r["id"]: r for r in verify.records(root / "claims.jsonl")}
        cls.links = (root / "bootstrap.jsonl").read_bytes().splitlines()
        cls.reviews = verify.records(root / "reviews.jsonl")
        cls.revisions = verify.records(root / "revisions.jsonl")

    def test_require_exactly_one_answer_for_every_claim(self):
        for rows in (self.reviews[1:], self.reviews + self.reviews[:1]):
            with self.assertRaises(ValueError):
                verify.validate_reviews(self.claims, self.links, rows)

    def test_require_all_five_and_all_bindings(self):
        row = next(item for item in self.reviews if len(item["links"]) > 1)
        word = next(iter(row["links"]))
        for field in (
            "accept",
            "reject",
            "misleading_acceptance",
            "inappropriate_rejection",
            "evidence",
        ):
            altered = deepcopy(row)
            del altered[field]
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "Review fields"):
                verify.validate_reviews(self.claims, self.links, [altered])
        altered = deepcopy(row)
        altered["links"][word]["binding"] = "link:sha256:" + "0" * 64
        with self.assertRaisesRegex(ValueError, "Stale review"):
            verify.validate_reviews(self.claims, self.links, [altered])
        del altered["links"][word]
        with self.assertRaisesRegex(ValueError, "Review all links"):
            verify.validate_reviews(self.claims, self.links, [altered])

    def test_a_boolean_is_not_a_count(self):
        altered = deepcopy(self.reviews[0])
        values = altered["reject"]["inputs"]
        key = next(k for k, v in values.items() if type(v) is int)
        values[key] = True
        with self.assertRaisesRegex(ValueError, "Invalid reject observation"):
            verify.validate_reviews(self.claims, self.links, [altered])

    def test_incomplete_or_forged_prior_identities(self):
        verify.validate_revisions(self.claims, self.reviews, self.revisions)
        changed = deepcopy(self.revisions)
        edit = next(row for row in changed if row["bindings"])
        next(iter(edit["bindings"].values()))["previous"] = "link:sha256:" + "0" * 64
        for rows in (self.revisions[1:], changed):
            with self.assertRaisesRegex(ValueError, "Incomplete 0.1.0"):
                verify.validate_revisions(self.claims, self.reviews, rows)

    def test_decisive_input_pairs_require_distinct_typed_values(self):
        examples = verify.records(verify.HERE / "tests/input-pairs.jsonl")
        verify.validate_input_pairs(self.claims, examples)
        altered = deepcopy(examples[0])
        first = next(iter(altered["pairs"]))
        pair = altered["pairs"][first]
        pair[1] = -1
        with self.assertRaisesRegex(ValueError, "Invalid alternative"):
            verify.validate_input_pairs(self.claims, [altered])
        pair[1] = pair[0][0]
        with self.assertRaisesRegex(ValueError, "Unchanged input"):
            verify.validate_input_pairs(self.claims, [altered])
        del altered["pairs"][first]
        with self.assertRaisesRegex(ValueError, "Missing or reordered"):
            verify.validate_input_pairs(self.claims, [altered])

    def test_explicit_addition_leaves_old_identities_intact(self):
        extra = dict(next(iter(self.claims.values())), name="NewQuestion")
        extra["id"] = verify.claim_id(extra)
        claims = {**self.claims, extra["id"]: extra}
        pin = "link:sha256:" + "1" * 64
        review = {"claim": extra["id"], "links": {"Think": {"binding": pin}}}
        addition = {
            "previous": None,
            "current": extra["id"],
            "changed": ["kind", "scope", "program", "links", "examples"],
            "bindings": {"Think": {"previous": None, "current": pin}},
            "reason": "A new question on an existing word.",
        }
        reviews = [*self.reviews, review]
        verify.validate_revisions(claims, reviews, [*self.revisions, addition])
        with self.assertRaisesRegex(ValueError, "Incomplete 0.1.0"):
            verify.validate_revisions(claims, reviews, self.revisions)
        altered = deepcopy(self.revisions)
        altered[0]["previous"] = None
        with self.assertRaises(ValueError):
            verify.validate_revisions(self.claims, self.reviews, altered)
