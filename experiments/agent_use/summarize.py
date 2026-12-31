"""Recount the recorded pilot outcomes and the paper's archival comparisons."""

import argparse
import hashlib
import json
import subprocess
from collections import Counter
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def rows(path):
    return [json.loads(line) for line in path.read_bytes().splitlines()]


def source_digest():
    """Identify the candidate source and recorded data, including unhashed metadata."""
    patterns = (
        "data/vocabulary/*.json",
        "data/taxonomy.db",
        "src/sema/**/*.py",
        "rust/Cargo.toml",
        "rust/Cargo.lock",
        "rust/build.rs",
        "rust/src/**/*.rs",
        "rattle/*.py",
        "rattle/src/**/*.rt",
        "rattle/effects/src/*.rt",
        "rattle/**/*.antt",
        "libraries/agent-skills/cards.jsonl",
        "libraries/agent-skills/design.json",
        "libraries/claims/Cargo.toml",
        "libraries/claims/Cargo.lock",
        "libraries/claims/src/**/*.rs",
        "libraries/claims/*.jsonl",
        "libraries/claims/manifest.json",
        "verification/rattle/*.jsonl",
        "verification/rattle/skills/*.jsonl",
        "experiments/agent_use/*.json",
        "experiments/agent_use/*.jsonl",
        "experiments/agent_use/summarize.py",
        "experiments/word_search/*.json",
        "experiments/word_search/reproduce.py",
    )
    files = set()
    for pattern in patterns:
        paths = list(ROOT.glob(pattern))
        if not paths:
            raise FileNotFoundError(pattern)
        files.update(paths)
    digest = hashlib.sha256()
    for path in sorted(files, key=lambda p: p.relative_to(ROOT).as_posix()):
        digest.update(path.relative_to(ROOT).as_posix().encode("utf-8") + b"\0")
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def pilots():
    usage = json.loads((HERE / "usage.json").read_bytes())
    single = rows(HERE / "single.jsonl")
    assert sorted(x["id"] for x in single) == list(range(1, 41))
    print("Paired judgments", dict(Counter(x["paired"] for x in single)))
    print("Preselected method used", sum(x["selection"] in x["allow"] for x in single))
    print(
        "Literal tasks answered directly",
        sum(x["selection"] == "plain" for x in single if not x["allow"]),
    )
    tokens = {k: sum(v) for k, v in usage["single"].items()}
    print(
        "Model tokens, direct and assisted",
        tokens["control"],
        tokens["query"] + tokens["pick"] + tokens["use"],
    )

    review = rows(HERE / "review.jsonl")
    assert sorted(x["id"] for x in review) == list(range(1, 31))
    assert all(sorted(t["round"] for t in x["trials"]) == [1, 2, 3] for x in review)
    trials = [t for x in review for t in x["trials"]]
    assert all(len(set(t["returned"])) == len(t["returned"]) == 3 for t in trials)
    assert all(t["opened"] is None or t["opened"] in t["returned"] for t in trials)
    decisions = [(x["expected"], t) for x in review if x["expected"] for t in x["trials"]]
    print(
        "Decision trials / preselected word in first three / opened",
        len(decisions),
        sum(bool(set(expected).intersection(t["returned"])) for expected, t in decisions),
        sum(t["opened"] in expected for expected, t in decisions),
    )
    print("Trials and opened cards", len(trials), sum(bool(t["opened"]) for t in trials))
    for role in ("draft", "plain", "use"):
        print("Flagged", role, sum(role in t["flagged"] for t in trials))
    tokens = {k: sum(v) for k, v in usage["review"].items()}
    print(
        "Model tokens, second read and assisted",
        tokens["draft"] + tokens["plain"],
        tokens["draft"] + tokens["pick"] + tokens["use"],
    )

    chains = rows(HERE / "handoffs.jsonl")
    assert sorted(x["id"] for x in chains) == list(range(1, 13))
    assert Counter(len(x["steps"]) for x in chains) == {3: 10, 1: 2}
    for arm in ("exact", "file", "issue"):
        counts = Counter()
        for chain in chains:
            for index, event in enumerate(chain["steps"]):
                result = event["outcomes"][arm]
                decision = result["decision"]
                assert event["expected"] in {"pass", "fail"}
                assert decision in {"pass", "fail", "open"}
                success = event["expected"] == decision
                counts["correct" if success else "open" if decision == "open" else "wrong"] += 1
                if index:
                    counts["message"] += result["message_tokens"]
                    counts["reference"] += result["reference_tokens"]
                    counts[result["status"]] += 1
        print(
            arm,
            "correct / wrong / open",
            counts["correct"],
            counts["wrong"],
            counts["open"],
            "handoff tokens",
            counts["message"] + counts["reference"],
            "unavailable",
            counts["requested edition unavailable locally"],
        )


def archived_runs():
    folder = HERE.parent / "sema_design_challenge/traces"
    for arm in "ABC":
        paths = sorted(folder.glob(f"run_*/{arm}_*/summary.json"))
        summaries = [json.loads(p.read_bytes()) for p in paths]
        assert len(summaries) == 5 and all(s["status"] == "completed" for s in summaries)
        for field in ("turns_executed", "duration_seconds"):
            values = [s[field] for s in summaries]
            print(
                arm,
                field,
                [round(x, 1) for x in values],
                "mean",
                round(mean(values), 1),
                "median",
                round(median(values), 1),
            )
            if arm == "A":
                remaining = [s[field] for s in summaries if s["turns_executed"] != 51]
                assert len(remaining) == 4
                print("Sensitivity only, mean of the other four", round(mean(remaining), 1))


def policy_trial(agent):
    examples = rows(HERE / "policy.jsonl")
    assert [x["id"] for x in examples] == [f"P{i:02}" for i in range(1, 25)]
    assert sorted(x["order"] for x in examples) == list(range(1, 25))
    assert len({x["task"] for x in examples}) == 6
    assert len({(x["task"], x["case_type"]) for x in examples}) == 24
    # This deliberately unsafe shortcut is a comparison, never an agent decision.
    shortcut = {"supported": "met", "contradicted": "breached", "unresolved": "undetermined"}
    counts = {name: Counter() for name in ("first", "checklist", "with_answer", "shortcut")}
    for row in examples:
        recorded = row["calculation"]
        if agent:
            request = row["request"]
            result = json.loads(
                subprocess.check_output(
                    [agent, "replay_claim", "-"], input=json.dumps(request).encode(), timeout=30
                )
            )
            assert result["binding_checked"] is True, row["id"]
            assert all(result["link"][k] == request[k] for k in ("definition", "claim", "binding"))
            assert result["inputs_authenticated"] is result["action_authorized"] is False
            assert result["definition_verification"] == "incomplete"
            assert result["state"] == recorded["state"], row["id"]
            assert result["missing"] == recorded["missing"], row["id"]
        answers = dict(row["decisions"], shortcut=shortcut[recorded["state"]])
        assert answers.keys() == counts.keys()
        truth = row["expected"]
        for arm, answer in answers.items():
            assert truth in shortcut.values() and answer in shortcut.values()
            counts[arm]["correct"] += answer == truth
            counts[arm]["false acceptance"] += answer == "met" and truth != "met"
            counts[arm]["needless hold"] += answer != "met" and truth == "met"
            counts[arm]["unsupported breach"] += answer == "breached" and truth == "undetermined"
    print("Policy cases", len(examples), "replayed" if agent else "recounted")
    for name, result in counts.items():
        print(name, dict(result))


def clause_counts():
    cards = {
        row["sema_id"]: row
        for path in (ROOT / "data/vocabulary").glob("*.json")
        for row in [json.loads(path.read_bytes())]
    }
    reviews = {
        row["ref"]: row["clauses"] for row in rows(ROOT / "verification/rattle/coverage.jsonl")
    }
    assert cards.keys() == reviews.keys()
    checked = {ref: set() for ref in cards}
    links = Counter()
    for link in rows(ROOT / "libraries/claims/bootstrap.jsonl"):
        ref = link["definition"]
        links[ref] += 1
        checked[ref].update(link["checked"])
    print("Linked claims per word", dict(sorted(Counter(links.values()).items())))
    print(
        "Tier / words / checked / partial / unchecked / no checked clause / checked by any linked Claim"
    )
    for tier in (0, 1, 2, 3, "all"):
        group = [k for k, c in cards.items() if tier == "all" or c["_meta"].get("tier") == tier]
        totals = Counter(c["status"] for k in group for c in reviews[k])
        empty = sum(all(c["status"] != "checked" for c in reviews[k]) for k in group)
        for ref in group:
            assert checked[ref] <= {c["path"] for c in reviews[ref]}
        print(
            tier,
            len(group),
            totals["checked"],
            totals["partial"],
            totals["unchecked"],
            empty,
            sum(len(checked[k]) for k in group),
        )
    print(
        "Words with no checked clause under any linked Claim", sum(not s for s in checked.values())
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", type=Path, help="Local Sema executable for the 24 policy cases")
    args = parser.parse_args()
    print("Source and recorded data SHA-256", source_digest())
    pilots()
    policy_trial(args.agent.resolve() if args.agent else None)
    archived_runs()
    clause_counts()
