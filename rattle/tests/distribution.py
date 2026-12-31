"""Exercise fail-closed behavior on a disposable copy of a built Rattle agent."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def check(launcher, cwd):
    agent = cwd / "agent"
    agent.mkdir()
    for name in (
        "sema-rattle",
        "sema-rattle-core",
        "bootstrap.jsonl",
        "agent-skills.jsonl",
        "claims.jsonl",
        "claim-links.jsonl",
        "claim-reviews.jsonl",
        "bootstrap-examples.jsonl",
        "agent-skills-examples.jsonl",
        "coverage.jsonl",
        "agent-skills-coverage.jsonl",
    ):
        shutil.copy(launcher.parent / name, agent / name)
    exe = agent / "sema-rattle"
    env = dict(os.environ)
    env.pop("SEMA_EVIDENCE_POLICY", None)
    env.pop("SEMA_VERIFIER_FDS", None)

    def invoke(*args, expected_error=None, command=(exe,), settings=env):
        run = subprocess.run(
            [*command, *args], cwd=cwd, env=settings, capture_output=True, timeout=30
        )
        if expected_error is None:
            assert run.returncode == 0, (args, run.stderr[:300])
            return json.loads(run.stdout)
        assert run.returncode and not run.stdout, (args, run.stdout[:200])
        assert expected_error.lower() in run.stderr.lower(), (args, run.stderr[:300])
        return None

    # Catalog lookup is relative to the installed agent. Workspaces belong to callers.
    (cwd / "mine").mkdir()
    assert invoke("--workspace", "mine", "use")["persistent"]
    assert invoke("root")["pattern_count"] == 643
    assert invoke("--library", "agent-skills", "root")["pattern_count"] == 184
    assert invoke("--library", "claims", "stats")["counts"] == {
        "bindings": 877,
        "claims": 816,
        "mapped_words": 643,
    }
    assert invoke("claims", "Brakefade")["definition_verification"] == "incomplete"
    # The independent agent can replay all rules without a launcher or any tools on PATH.
    core = agent / "sema-rattle-core"
    demo = subprocess.run(
        [core, "demo"],
        cwd=cwd,
        env={"PATH": ""},
        capture_output=True,
        timeout=60,
        check=True,
    )
    for result in (b"643 rules, 1286 examples", b"184 rules, 368 examples"):
        assert result in demo.stdout, demo.stdout[:500]
    for name, args in (
        ("bootstrap.jsonl", ("root",)),
        ("claims.jsonl", ("claims", "Brakefade")),
        ("claim-links.jsonl", ("--library", "claims", "stats")),
        ("claim-reviews.jsonl", ("--library", "claims", "review", "BeamSearchProfile")),
        ("agent-skills.jsonl", ("--library", "agent-skills", "root")),
        ("coverage.jsonl", ("coverage", "Think")),
        (
            "agent-skills-coverage.jsonl",
            ("--library", "agent-skills", "coverage", "BehaviorTestSlices"),
        ),
    ):
        path = agent / name
        original = path.read_bytes()
        path.write_bytes(original + b" ")
        invoke(*args, expected_error=b"digest")
        path.write_bytes(original)
    examples = agent / "bootstrap-examples.jsonl"
    examples.write_bytes(examples.read_bytes() + b" ")
    damaged = subprocess.run([core, "demo"], cwd=cwd, capture_output=True, timeout=30)
    assert damaged.returncode and b"digest mismatch" in damaged.stderr

    claim = '{"readings":[],"claimed_count":0}'
    invoke("create_claim", claim, expected_error=b"SEMA_EVIDENCE_POLICY")
    now = time.time_ns() // 1_000_000
    policy = {
        "run": "distribution-test",
        "target": "dock",
        "start_ms": now - 60_000,
        "deadline_ms": now + 60_000,
        "required": {"D": {"source": "sensor-D", "expected": "open", "key": "58" + "66" * 31}},
    }
    trusted = {**env, "SEMA_EVIDENCE_POLICY": json.dumps(policy), "SEMA_VERIFIER_FDS": "1,0"}
    packet = invoke("create_claim", claim, settings=trusted)
    assert invoke("verify_claim", json.dumps(packet), settings=trusted)["result"] == "FAIL"
    # Isolated Python without site-packages simulates a missing signature library.
    invoke(
        "create_claim",
        claim,
        settings=trusted,
        command=(sys.executable, "-I", "-S", exe),
        expected_error=b"verifier unavailable",
    )
    print("Both catalogs, coverage, relative workspace and missing verifier checks passed.")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("usage: python3 -B rattle/tests/distribution.py path-to-sema-rattle")
    with tempfile.TemporaryDirectory(prefix="sema-distribution-") as directory:
        check(Path(sys.argv[1]).resolve(), Path(directory))
